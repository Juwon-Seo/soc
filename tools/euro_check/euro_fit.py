# 유럽 대항전 결과로 팀-시즌 Elo 보정의 예측력 검증 (5겹 교차검증, 사전에 npm run elo · elo_page/make_data.py dist/elo-page 필요)
# python3 tools/euro_check/euro_fit.py <작업 폴더> <저장소 루트> [골 차 상한=3]  → 작업 폴더/euro_delta_K20.json
import csv, json, sys, re, collections, random
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import lsqr
S, ROOT = sys.argv[1], sys.argv[2]
GDCAP = float(sys.argv[3]) if len(sys.argv) > 3 else 3
CC = json.load(open(f'{ROOT}/tools/euro_check/cc.json'))
NM = json.load(open(f'{ROOT}/elo/uefa_cups/name_map.json'))
EARLY = re.compile(r'qualif|preliminary|round 1$|round 2$|1st round|2nd round|group|league stage|play-off round', re.I)
# 통합표 팀-시즌 Elo
TS = collections.defaultdict(dict)
for r in csv.DictReader(open(f'{ROOT}/elo/opponent_elo_by_team_season.csv', encoding='utf-8-sig')):
    TS[r['팀']][r['시즌']] = int(r['Elo'])
# 나라 1부 기준점(사전값)
ER = json.load(open(f'{ROOT}/dist/elo-page/elo_rows.json'))
LIDX = {}
for cc, cl in CC.items():
    for i, l in enumerate(ER['leagues']):
        if l.startswith(cl[0] + ' 1부'): LIDX[cc] = i; break
BASE = collections.defaultdict(dict)
for k, v in ER['bases'].items():
    i, s = k.split('|'); BASE[int(i)][s] = v[0]
def base(cc, y):
    i = LIDX.get(cc)
    if i is None or not BASE[i]: return 1350.0
    b = BASE[i]
    for s in (f'{y-1}-{str(y)[2:]}', str(y-1), str(y)):
        if s in b: return float(b[s])
    yrs = sorted(b, key=lambda s: abs(int(s[:4]) + (1 if '-' in s else 0) - y))
    return float(b[yrs[0]])
def ts_key(name, cc, y, rnd):
    t = NM.get(f'{name}|{cc}')
    if t and t in TS:
        cand = [f'{y-1}-{str(y)[2:]}'] + ([str(y-1), str(y)] if EARLY.search(rnd or '') else [str(y), str(y-1)])
        for s in cand:
            if s in TS[t]: return ('K', t, s), float(TS[t][s])
    return ('U', f'{name}|{cc}', y), base(cc, y)
M = list(csv.DictReader(open(f'{ROOT}/elo/uefa_cups/matches.csv')))
# 세 번째 경기(중립) 나라 코드 채우기
ccof = {}
for r in M:
    if r['home_cc']: ccof[(r['home'], int(r['season']))] = r['home_cc']
    if r['away_cc']: ccof[(r['away'], int(r['season']))] = r['away_cc']
rows = []
for r in M:
    y = int(r['season'])
    hc = r['home_cc'] or ccof.get((r['home'], y), ''); ac = r['away_cc'] or ccof.get((r['away'], y), '')
    kh, eh = ts_key(r['home'], hc, y, r['round']); ka, ea = ts_key(r['away'], ac, y, r['round'])
    gd = max(-GDCAP, min(GDCAP, int(r['hg']) - int(r['ag'])))
    rows.append(dict(y=y, kh=kh, ka=ka, eh=eh, ea=ea, gd=gd, neu=int(r['neutral']), comp=r['comp']))
keys = sorted({r['kh'] for r in rows} | {r['ka'] for r in rows}, key=str)
kid = {k: i for i, k in enumerate(keys)}
known = np.array([k[0] == 'K' for k in keys])
ERAS = list(range(1950, 2030, 10))
def era(y): return (y - 1 - 1950) // 10
nE = len(ERAS); nT = len(keys)
print('경기', len(rows), '팀-시즌', nT, '통합표 값 있는 팀-시즌', int(known.sum()),
      '양쪽 다 있는 경기', sum(1 for r in rows if r['kh'][0] == 'K' and r['ka'][0] == 'K'))
def design(idx):
    I, J, V = [], [], []
    for n, m in enumerate(idx):
        r = rows[m]
        if not r['neu']: I.append(n); J.append(era(r['y'])); V.append(1.0)
        I.append(n); J.append(nE); V.append((r['eh'] - r['ea']) / 100.0)
        I += [n, n]; J += [nE + 1 + kid[r['kh']], nE + 1 + kid[r['ka']]]; V += [1.0, -1.0]
    return sp.csr_matrix((V, (I, J)), shape=(len(idx), nE + 1 + nT))
def fit(idx, Kk, Ku=1.0):
    A = design(idx); b = np.array([rows[m]['gd'] for m in idx], float)
    lam = np.where(known, np.sqrt(Kk) if np.isfinite(Kk) else 1e4, np.sqrt(Ku))
    R = sp.hstack([sp.csr_matrix((nT, nE + 1)), sp.diags(lam)])
    x = lsqr(sp.vstack([A, R]).tocsr(), np.concatenate([b, np.zeros(nT)]), atol=1e-10, btol=1e-10, iter_lim=20000)[0]
    return x
def pred(x, idx): return design(idx) @ x
random.seed(7); allidx = list(range(len(rows))); random.shuffle(allidx)
F = 5; folds = [allidx[i::F] for i in range(F)]
Ks = [float('inf'), 80, 40, 20, 10, 5, 2]
res = {K: collections.defaultdict(list) for K in Ks}
for f in range(F):
    test = folds[f]; train = [m for g in range(F) if g != f for m in folds[g]]
    for K in Ks:
        x = fit(train, K); p = pred(x, test)
        for m, pv in zip(test, p):
            r = rows[m]; e = (r['gd'] - pv) ** 2
            res[K]['all'].append(e)
            if r['kh'][0] == 'K' and r['ka'][0] == 'K': res[K]['both'].append(e); res[K]['bothm'].append(m)
            if r['kh'][0] == 'K' or r['ka'][0] == 'K': res[K]['one'].append(e)
            if r['y'] >= 2000: res[K]['2000+'].append(e)
print('평균 제곱 오차(골 차, 시험 자료)')
print('K', *['all', 'one', 'both', '2000+'])
for K in Ks: print(K, *[f"{np.mean(res[K][s]):.4f}" for s in ['all', 'one', 'both', '2000+']])
for K in [40, 20, 10]:
    a = dict(zip(res[float('inf')]['bothm'], res[float('inf')]['both'])); b = dict(zip(res[K]['bothm'], res[K]['both']))
    d = np.array([a[m] - b[m] for m in a]); print('K', K, '오차 감소(양쪽 있음)', round(d.mean(), 4), '±', round(d.std() / np.sqrt(len(d)), 4), 't', round(d.mean() / (d.std() / np.sqrt(len(d))), 1))
print('골 차 분산(양쪽 있음)', round(np.var([rows[m]['gd'] for m in res[20]['bothm']]), 3))
x20 = fit(allidx, 20.0)
x = fit(allidx, float('inf'))
beta = x[nE]
D = {}
cnt = collections.Counter()
for r in rows: cnt[r['kh']] += 1; cnt[r['ka']] += 1
for k, i in kid.items():
    if k[0] == 'K': D[f'{k[1]}|{k[2]}'] = [round(100 * x20[nE + 1 + i] / x20[nE], 1), cnt[k]]
json.dump(D, open(f'{S}/euro_delta_K20.json', 'w'), ensure_ascii=False, indent=0)
v = np.array([d[0] for d in D.values()]); print('보정량(Elo) K=20: 팀-시즌', len(v), '평균', round(v.mean(), 1), 'SD', round(v.std(), 1), '최대', v.max(), '최소', v.min(), '|>50|', int((abs(v) > 50).sum()))
for k in ['Leicester City|2016-17', 'Atalanta BC|2019-20', 'Ajax Amsterdam|2018-19', 'Tottenham Hotspur|2018-19', 'RB Leipzig|2019-20', 'FC Porto|2003-04', 'AS Monaco|2003-04', 'AS Monaco|2016-17', 'Real Madrid|2016-17', 'Manchester United|2007-08', 'Villarreal CF|2005-06', 'Celtic FC|2002-03']:
    print(k, D.get(k))
print('상위', sorted(D.items(), key=lambda t: -t[1][0])[:12]); print('하위', sorted(D.items(), key=lambda t: t[1][0])[:12])
print('β(골/100Elo)', round(x[nE], 4), '→ 1골 =', round(100 / x[nE], 1), 'Elo', ' 홈 이점(시대별)', [round(v, 2) for v in x[:nE]])
json.dump({'nE': nE, 'keys': [list(k) for k in keys]}, open(f'{S}/euro_keys.json', 'w'), ensure_ascii=False)
np.save(f'{S}/euro_rows_gd.npy', np.array([r['gd'] for r in rows]))
