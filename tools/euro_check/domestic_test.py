# 대항전으로 구한 팀-시즌 보정이 선수 국내 경기 결과(최종 스코어) 예측을 낫게 하는지
import re, json, csv, sys, glob, os, collections
import numpy as np
S, ROOT, DF = sys.argv[1], sys.argv[2], sys.argv[3]
D = json.load(open(DF)); COMPS = tuple(sys.argv[4].split(','))
TS = {}; REP = {}
for r in csv.DictReader(open(f'{ROOT}/elo/opponent_elo_by_team_season.csv', encoding='utf-8-sig')):
    TS[(r['팀'], r['시즌'])] = int(r['Elo']); REP[r['팀']] = r['팀']
    for x in r['이름 표기'].split('|'):
        if x: REP.setdefault(x, r['팀'])
fin = open(f'{ROOT}/src/data/finals.js', encoding='utf-8').read()
FIN = json.loads(re.search(r'const FINALS=(\{.*?\});', fin, re.S).group(1))
spec = {l.split(':')[1].lower(): l.split(':')[0] for l in open(f'{ROOT}/tools/final_scores_specs.txt') if l.count(':') >= 2}
rows = []
for f in glob.glob(f'{ROOT}/src/data/*.js'):
    pre = os.path.basename(f)[:-3]
    if pre not in spec: continue
    txt = open(f, encoding='utf-8').read()
    m = re.search(r'const [A-Z0-9_]+_M=(\[.*?\]);', txt, re.S)
    if not m: continue
    M = json.loads(m.group(1))
    sc = {}
    for e in FIN.get(spec[pre], '').split(';'):
        p = e.split(',')
        if len(p) >= 3 and p[1].lstrip('-').isdigit(): sc['20' + p[0][:2] + '-' + p[0][2:4] + '-' + p[0][4:6] if int(p[0][:2]) < 50 else '19' + p[0][:2] + '-' + p[0][2:4] + '-' + p[0][4:6]] = int(p[1]) - int(p[2])
    for x in M:
        d, opp, comp = x[0], x[1], x[2]
        if d not in sc or comp not in COMPS: continue
        t = REP.get(opp)
        if not t: continue
        y, mo = int(d[:4]), int(d[5:7])
        cands = [f'{y}-{str(y+1)[2:]}' if mo >= 8 else f'{y-1}-{str(y)[2:]}', str(y)]
        s = next((c for c in cands if (t, c) in TS), None)
        if not s: continue
        grp = (pre, cands[0])
        rows.append((grp, max(-3, min(3, sc[d])), TS[(t, s)], D.get(f'{t}|{s}', [0, 0])[0], f'{t}|{s}' in D))
print('리그 경기', len(rows), '상대가 대항전 팀-시즌', sum(r[4] for r in rows))
g = collections.defaultdict(list)
for i, r in enumerate(rows): g[r[0]].append(i)
y = np.array([r[1] for r in rows], float); e0 = np.array([r[2] for r in rows], float); dl = np.array([r[3] for r in rows], float)
def demean(v):
    out = v.copy()
    for ix in g.values(): out[ix] = v[ix] - v[ix].mean()
    return out
yd = demean(y)
def sse(x):
    xd = demean(x); b = (xd @ yd) / (xd @ xd); r = yd - b * xd; return (r @ r), b
for lab, sc_ in [('기준', 0), ('보정 1배', 1), ('보정 0.5배', 0.5), ('보정 1.5배', 1.5)]:
    s, b = sse(e0 + sc_ * dl); print(lab, '잔차 제곱합', round(s, 1), '기울기(골/100Elo)', round(-b * 100, 3))
# 부트스트랩(선수-시즌 묶음)으로 1배 개선의 불확실성
keys = list(g); rng = np.random.default_rng(1); diffs = []
for _ in range(200):
    pick = rng.choice(len(keys), len(keys))
    ix = np.concatenate([g[keys[k]] for k in pick])
    def s2(x):
        xs, ys = x[ix], y[ix]; grp = np.repeat(np.arange(len(pick)), [len(g[keys[k]]) for k in pick])
        mx = np.bincount(grp, xs) / np.bincount(grp); my = np.bincount(grp, ys) / np.bincount(grp)
        xd, yd2 = xs - mx[grp], ys - my[grp]; b = (xd @ yd2) / (xd @ xd); r = yd2 - b * xd; return r @ r
    diffs.append(s2(e0) - s2(e0 + dl))
diffs = np.array(diffs); print('개선(기준−보정) 평균', round(diffs.mean(), 1), '95% 범위', np.percentile(diffs, [2.5, 97.5]).round(1))
