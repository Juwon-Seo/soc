# kassiesa 팀 이름 ↔ 상대 Elo 통합표 팀 이름 맞추기
# python3 tools/euro_check/match_names.py <작업 폴더> <저장소 루트>  → elo/uefa_cups/name_map.json
import csv, re, sys, json, unicodedata, collections
S, ROOT = sys.argv[1], sys.argv[2]
SPECIAL = {'프리미어리그':'잉글랜드','챔피언십':'잉글랜드','라리가':'스페인','세군다':'스페인','세리에A':'이탈리아','세리에B':'이탈리아',
 '분데스리가':'독일','2. 분데스리가':'독일','리그1':'프랑스','리그2':'프랑스','에레디비시':'네덜란드','에이르스터 디비시(네덜란드 2부)':'네덜란드',
 '쉬페르리그':'튀르키예','오스트리아 분데스리가':'오스트리아','엑스트라클라사':'폴란드','세르비아·몬테네그로':'세르비아','소련 1부':'러시아'}
CC = {'Esp':['스페인'],'Ger':['독일'],'Eng':['잉글랜드'],'Ita':['이탈리아'],'Fra':['프랑스'],'Ned':['네덜란드'],'Por':['포르투갈'],'Bel':['벨기에'],
 'Sco':['스코틀랜드'],'Gre':['그리스'],'Aut':['오스트리아'],'Sui':['스위스'],'Tur':['튀르키예'],'Rom':['루마니아'],'Den':['덴마크'],'Pol':['폴란드'],
 'Swe':['스웨덴'],'Nor':['노르웨이'],'Hun':['헝가리'],'Bul':['불가리아'],'Ukr':['우크라이나'],'Rus':['러시아'],'Cze':['체코'],'Cyp':['키프로스'],
 'Isr':['이스라엘'],'Fin':['핀란드'],'Cro':['크로아티아'],'Srb':['세르비아'],'YUG':['세르비아','크로아티아','보스니아 헤르체고비나','슬로베니아','북마케도니아','몬테네그로'],
 'Irl':['아일랜드'],'Svk':['슬로바키아'],'Isl':['아이슬란드'],'Slo':['슬로베니아'],'Lux':['룩셈부르크'],'Nir':['북아일랜드'],'TCH':['체코','슬로바키아'],
 'GDR':['독일'],'Mlt':['몰타'],'Bls':['벨라루스'],'URS':['러시아','우크라이나','조지아','벨라루스','아르메니아','아제르바이잔','리투아니아','라트비아','에스토니아','몰도바','카자흐스탄','우즈베키스탄'],
 'Azb':['아제르바이잔'],'Alb':['알바니아'],'Mol':['몰도바'],'Lat':['라트비아'],'Wal':['웨일스','잉글랜드'],'Kaz':['카자흐스탄'],'Geo':['조지아'],'Lit':['리투아니아'],
 'Bos':['보스니아 헤르체고비나'],'Mac':['북마케도니아'],'Arm':['아르메니아'],'Est':['에스토니아'],'Far':['페로 제도'],'Mon':['몬테네그로'],'And':['안도라'],
 'Sma':['산마리노'],'Kos':['코소보'],'Gib':['지브롤터'],'Lie':['스위스'],'Saa':['독일']}
def country_of(lv):
    m = re.match(r'^(.*?)\s+(\d{4}(?:-\d{2})?)\b', lv); p = m.group(1) if m else ''
    if p in SPECIAL: return SPECIAL[p]
    m2 = re.match(r'^(.*?)\s+\d+부', p)
    return m2.group(1) if m2 else p
STOP = set('fc cf sc ac as afc cd ud sd rc rcd club de del la le les fk sk nk if ik bk ff gk hk ks kv kaa krc rsc sv vfb vfl tsv fsv ssc us ss sl cs csm sporting? the of and 1 1. calcio football futbol fútbol cp sad spa'.split())
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"[^a-z0-9 ]", ' ', s)
    return [t for t in s.split() if t not in STOP and not re.fullmatch(r'(19|20)\d\d', t)]
import os
ALIAS = json.load(open(f'{ROOT}/elo/uefa_cups/name_alias.json')) if os.path.exists(f'{ROOT}/elo/uefa_cups/name_alias.json') else {}
R = list(csv.DictReader(open(f'{ROOT}/elo/opponent_elo_by_team_season.csv', encoding='utf-8-sig')))
teams = collections.defaultdict(lambda: {'names': set(), 'cty': collections.Counter(), 'seasons': {}})
for r in R:
    t = teams[r['팀']]; t['names'].add(r['팀']); t['names'].update(x for x in r['이름 표기'].split('|') if x)
    t['cty'][country_of(r['수준 라벨(lv)'])] += 1; t['seasons'][r['시즌']] = int(r['Elo'])
bycty = collections.defaultdict(list)
for k, t in teams.items():
    for c in t['cty']: bycty[c].append(k)
K = list(csv.DictReader(open(f'{ROOT}/elo/uefa_cups/matches.csv')))
kt = collections.Counter()
for r in K:
    kt[(r['home'], r['home_cc'])] += 1; kt[(r['away'], r['away_cc'])] += 1
import difflib
def tsim(x, y):
    if x == y: return 1
    if len(x) >= 4 and len(y) >= 4 and (x.startswith(y[:4]) and difflib.SequenceMatcher(None, x, y).ratio() >= 0.75): return 1
    return 1 if difflib.SequenceMatcher(None, x, y).ratio() >= 0.8 else 0
def score(a, b):
    A, B = list(dict.fromkeys(a)), list(dict.fromkeys(b))
    if not A or not B: return 0
    ma = sum(1 for x in A if any(tsim(x, y) for y in B)); mb = sum(1 for y in B if any(tsim(x, y) for x in A))
    j = (ma + mb) / (len(A) + len(B))
    sub = 1 if (ma == len(A) or mb == len(B)) else 0
    return j + 0.3 * sub
res = {}
for (n, cc), cnt in kt.items():
    if not cc: continue
    key = f'{n}|{cc}'
    if key in ALIAS: res[key] = ALIAS[key]; continue
    best = (0, None)
    for c in CC.get(cc, []):
        for tk in bycty[c]:
            s = max(score(norm(n), norm(x)) for x in teams[tk]['names'])
            if s > best[0]: best = (s, tk)
    res[key] = best[1] if best[0] >= 0.6 else None
    res[key + '#s'] = round(best[0], 2); res[key + '#cand'] = best[1]
json.dump({k: v for k, v in res.items() if '#' not in k}, open(f'{ROOT}/elo/uefa_cups/name_map.json', 'w'), ensure_ascii=False, indent=0)
json.dump(res, open(f'{S}/name_map_debug.json', 'w'), ensure_ascii=False, indent=0)   # 점수·후보 포함(검토용)
m = sum(cnt for (n, cc), cnt in kt.items() if cc and res.get(f'{n}|{cc}'))
print('팀', len([k for k in kt if k[1]]), '맞춘 팀', sum(1 for (n, cc) in kt if cc and res.get(f'{n}|{cc}')), '경기 비율', round(m / sum(kt.values()), 3))
