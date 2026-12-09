# 남미–유럽 클럽 맞대결: 모델 Elo 차로 본 예상 골 차와 실제 골 차를 시대별로 비교
# python3 tools/euro_check/sa_eu_gap.py <저장소 루트> elo/uefa_cups/sa_eu_2017_2025.csv <상세 json 출력>  (1960~2016은 elo/continental 의 ICC·CWC)
import csv, json, sys, re, collections, unicodedata, statistics as st, importlib.util, glob
ROOT, EXTRA = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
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
    rows.append(dict(m, y=y, ee=ee, se=se, be=be, bs=bs))
# 통합표에 값이 없을 때: 같은 쪽 대회 출전 팀의 '리그 평균 대비 높이' 중앙값을 더함
print('못 찾은 이름', MISS.most_common(40))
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
json.dump([[x[5]['date'], x[5]['eu'], x[5]['sa'], x[1], round(x[2], 2), x[4]] for e in sorted(out) for x in out[e]], open(sys.argv[3] if len(sys.argv) > 3 else '/dev/null', 'w'), ensure_ascii=False)
