# 남미 리그의 시대별 대륙 간 보정(v1.366, 사용자 결정: 추정값의 50% 반영, 시대별로 매끄럽게)
# 자료: 유럽(UEFA) 대 남미(CONMEBOL) 클럽 맞대결 — elo/continental 의 인터콘티넨털컵·클럽 월드컵(1960~2016) + elo/uefa_cups/sa_eu_2017_2025.csv
# 방법: 잔차(골) = 실제 골 차(유럽 기준) − [홈 이점 + (유럽 Elo − 남미 Elo)/260]. 남미 Elo는 이미 들어간 이 보정을 뺀 값(다시 돌려도 같은 곡선).
#       통합표에 값이 없는 팀은 리그 기준점 + 같은 쪽 대회 출전 팀의 중앙 높이. 해마다 가우스 가중(표준편차 8년) 평균 K(y),
#       기준 KREF = 2016~2025 평균(모델이 맞는 최근 시대). 보정(y) = max(0, −(K(y) − KREF)) × 260/260(Elo), 2020년 이후 0.
# 결과: elo/continental/intercont_sa.json {'보정': {해: Elo(100%)}, '반영 비율': 0.5}. tools/league_world_normalize.py 의 target()이
#       남미 10개 나라 1부 목표 평균에 반영 비율 × 보정(y)을 더한다(하부 리그는 기존 규칙대로 1부 이동의 절반을 따름).
#   python3 tools/league_intercont_sa.py            # 곡선 출력
#   python3 tools/league_intercont_sa.py --write    # json 저장(그 뒤 league_world_normalize.py --apply → league_rank_apply.py --apply)
import csv, json, sys, re, collections, unicodedata, statistics as st, importlib.util, glob, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EXTRA = os.path.join(ROOT, 'elo', 'uefa_cups', 'sa_eu_2017_2025.csv')
CJ = os.path.join(ROOT, 'elo', 'continental', 'intercont_sa.json')
_CUR = json.load(open(CJ, encoding='utf-8')) if os.path.exists(CJ) else {'보정': {}, '반영 비율': 0}
def applied(y): return _CUR['반영 비율'] * _CUR['보정'].get(str(y), 0.0)
spec = importlib.util.spec_from_file_location('lra', f'{ROOT}/tools/league_rank_apply.py'); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
EUK = {'ESP': 'Spain', 'ENG': 'England', 'ITA': 'Italy', 'GER': 'Germany', 'FRG': 'Germany', 'FRA': 'France', 'NED': 'Netherlands', 'POR': 'Portugal',
       'SCO': 'Scotland', 'YUG': 'Serbia', 'SRB': 'Serbia', 'ROU': 'Romania', 'TCH': 'Czechia', 'BEL': 'Belgium', 'URS': 'Russia', 'RUS': 'Russia', 'GRE': 'Greece', 'SWE': 'Sweden', 'AUT': 'Austria', 'TUR': 'Turkey'}
SA = set('BRA ARG URU PAR CHI COL PER ECU VEN BOL'.split())
H = {1960: 0.88, 1970: 0.82, 1980: 0.86}
GPE = 260.0
TS = {}; REP = {}
for r in csv.DictReader(open(f'{ROOT}/elo/opponent_elo_by_team_season.csv', encoding='utf-8-sig')):
    TS[(r['팀'], r['시즌'])] = int(r['Elo']); REP[r['팀']] = r['팀']
    for x in r['이름 표기'].split('|'):
        if x: REP.setdefault(x, r['팀'])
def nz(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip()
NREP = {nz(k): v for k, v in REP.items()}
ALIAS = {'milan': 'AC Milan', 'ac milan': 'AC Milan', 'internazionale': 'Inter Milan', 'inter': 'Inter Milan', 'bayern munchen': 'FC Bayern Munich', 'bayern munich': 'FC Bayern Munich',
         'juventus': 'Juventus FC', 'manchester united': 'Manchester United', 'liverpool': 'Liverpool FC', 'barcelona': 'FC Barcelona', 'fc barcelona': 'FC Barcelona',
         'porto': 'FC Porto', 'fc porto': 'FC Porto', 'ajax': 'Ajax Amsterdam', 'chelsea': 'Chelsea FC', 'manchester city': 'Manchester City', 'real madrid': 'Real Madrid'}
def team(name):
    k = nz(name)
    if k in ALIAS and ALIAS[k] in REP: return ALIAS[k]
    return REP.get(name) or NREP.get(k)
BYS = collections.defaultdict(list)
for (t, s) in TS: BYS[s].append(t)
MISS = collections.Counter()
def elo(name, seasons):
    t = team(name)
    if t:
        for s in seasons:
            if (t, s) in TS: return TS[(t, s)], t
    k = nz(name); toks = set(k.split()) - {'fc', 'cf', 'ac', 'sc', 'club', 'de', 'atletico', 'ca', 'cr', 'se', 'ec', 'real'}
    for s in seasons:
        c = [u for u in BYS[s] if toks and (toks <= set(nz(u).split()) or nz(u) in k or k in nz(u))]
        if len(c) == 1: return TS[(c[0], s)], c[0]
    MISS[name] += 1
    return None, t
M = []
seen = set()
for f in glob.glob(f'{ROOT}/elo/continental/*.csv'):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if r['comp'] not in ('ICC', 'CWC'): continue
        h, a = r['home_cc'], r['away_cc']
        if not ((h in EUK and a in SA) or (h in SA and a in EUK)): continue
        k = (r['date'], r['home'], r['away'])
        if k in seen: continue
        seen.add(k)
        eu_home = h in EUK
        gd = int(r['hg']) - int(r['ag']); gd = gd if eu_home else -gd
        home = 0 if r['neutral'].strip() == '1' else (1 if eu_home else -1)
        M.append(dict(date=r['date'], comp=r['comp'], eu=r['home'] if eu_home else r['away'], euc=h if eu_home else a, sa=r['away'] if eu_home else r['home'], sac=a if eu_home else h, gd=gd, home=home))
if EXTRA:
    for r in csv.DictReader(open(EXTRA, encoding='utf-8')):
        M.append(dict(date=r['date'], comp=r['comp'], eu=r['eu'], euc=r['euc'], sa=r['sa'], sac=r['sac'], gd=int(r['gd']), home=int(r['home'])))
rows = []
for m in M:
    y, mo = int(m['date'][:4]), int(m['date'][5:7])
    eus = [f'{y}-{str(y+1)[2:]}', f'{y-1}-{str(y)[2:]}'] if mo >= 7 else [f'{y-1}-{str(y)[2:]}', f'{y}-{str(y+1)[2:]}']
    sas = [str(y), f'{y}/Clausura', f'{y}/Apertura', f'{y}/Final', f'{y}/Inicial', f'{y-1}-{str(y)[2:]}', f'{y}-{str(y+1)[2:]}', str(y - 1)]
    ee, et = elo(m['eu'], eus); se, stt = elo(m['sa'], sas)
    ey = y + 1 if mo >= 7 else y
    be = L.T1(EUK[m['euc']], ey) if EUK[m['euc']] in L.ERA['C'] or EUK[m['euc']] in L.BIG else None
    bs = L.T1(m['sac'], y, True)
    if se is not None: se -= applied(y)
    if bs is not None: bs -= applied(y)
    rows.append(dict(m, y=y, ee=ee, se=se, be=be, bs=bs))
# 통합표에 값이 없을 때: 같은 쪽 대회 출전 팀의 '리그 평균 대비 높이' 중앙값을 더함
ue = st.median([r['ee'] - r['be'] for r in rows if r['ee'] and r['be']]); us = st.median([r['se'] - r['bs'] for r in rows if r['se'] and r['bs']])
import os
if os.environ.get('UE'): ue = float(os.environ['UE'])
if os.environ.get('US'): us = float(os.environ['US'])
print('경기', len(rows), '유럽 값 있음', sum(1 for r in rows if r['ee']), '남미 값 있음', sum(1 for r in rows if r['se']), '보충 높이 유럽', round(ue), '남미', round(us))
def era(y): return 1960 if y < 1970 else 1970 if y < 1980 else 1980 if y < 1990 else 1990 if y < 2000 else 2000 if y < 2010 else 2010 if y < 2020 else 2020
out = collections.defaultdict(list)
for r in rows:
    E = r['ee'] if r['ee'] else (r['be'] + ue if r['be'] else None)
    Sv = r['se'] if r['se'] else (r['bs'] + us if r['bs'] else None)
    if E is None or Sv is None: continue
    hv = H.get(era(r['y']), 0.5) * r['home']
    exp = hv + (E - Sv) / GPE
    out[era(r['y'])].append((r['gd'] - exp, r['gd'], exp, E - Sv, bool(r['ee'] and r['se']), r))
print('시대 경기 (양쪽 통합표) 실제골차 예상골차 모델Elo차 | 잔차(골) ± 표준오차 → Elo 환산')
allres = []
for e in sorted(out):
    v = out[e]; res = [x[0] for x in v]; allres += res
    se_ = st.stdev(res) / len(res) ** 0.5 if len(res) > 1 else float('nan')
    print(e, len(v), f"({sum(x[4] for x in v)})", round(st.mean(x[1] for x in v), 2), round(st.mean(x[2] for x in v), 2), round(st.mean(x[3] for x in v)),
          '|', f'{st.mean(res):+.2f} ± {se_:.2f}', '→', f'{GPE * st.mean(res):+.0f} Elo')
print('전체', len(allres), f'{st.mean(allres):+.2f}', '±', round(st.stdev(allres) / len(allres) ** 0.5, 2))
pts = []
for e in out:
    for x in out[e]:
        d = x[5]['date']; pts.append((int(d[:4]) + (int(d[5:7]) - 0.5) / 12, x[0] * GPE))
def K(y, bw=8.0):
    w = [math.exp(-0.5 * ((y - t) / bw) ** 2) for t, _ in pts]
    return sum(wi * r for wi, (t, r) in zip(w, pts)) / sum(w)
KREF = sum(K(y + 0.5) for y in range(2016, 2026)) / 10
CURVE = {y: (0.0 if y >= 2020 else round(max(0.0, -(K(y + 0.5) - KREF)), 1)) for y in range(1950, 2020)}
print('보정 곡선(100%, Elo):', {y: CURVE[y] for y in range(1955, 2020, 5)})
if '--write' in sys.argv:
    json.dump({'설명': '남미(CONMEBOL) 리그 1부 목표 평균에 더하는 대륙 간 보정(Elo, 100% 값). tools/league_intercont_sa.py가 만듦. 2020년 이후 0',
               '반영 비율': 0.5, '경기 수': len(pts), '기준(2016~2025 평균 잔차, Elo)': round(KREF, 1), '보정': {str(y): v for y, v in CURVE.items()}},
              open(CJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('저장', CJ)
