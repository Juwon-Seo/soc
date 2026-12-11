#!/usr/bin/env python3
"""비유럽 리그 시즌 수준(v1.217, 사용자 결정 2026-11-19)

유럽 15개 리그(tools/league_era_normalize.py)와 같은 척도에 비유럽 리그를 올린다.
  목표 평균(리그 L, 시즌 y) = Opta_L → Elo  +  0.5 × 144.5 × [ln 몸값비율_L(y) − ln 몸값비율_L(기준)]
  - Opta_L → Elo: 2026-11-19 Opta 파워 랭킹 리그 평균을 유럽 13개 리그의 v1.216 2025-26 목표 평균에 회귀(Elo = a + b × Opta, r≈0.96).
    대륙 사이 수준은 Opta(경기 결과 기반)로 정한다(Transfermarkt 몸값은 남미·일본을 200~320 낮게, 걸프를 50~70 높게 봄).
  - 몸값비율_L(y) = 그 시즌 Transfermarkt 리그 팀 평균 몸값 ÷ 그 시즌 5대 리그 평균(기하평균). 유럽 15개 리그에서
    Elo = 1748.3 + 144.5 × ln(비율), r = 0.91. 시즌 사이 변화만 쓰고(대륙 쏠림 제거), 경제 요인이 섞여 있어 절반(0.5)만 반영.
  - 기준 = 2025-26(달력 연도 리그는 2026). 몸값 자료가 없는 시즌은 가장 가까운 시즌 값.
  - 라벨이 그 나라 이름(리그 이름)으로 시작하는 모든 행(2부 이하·순위 없는 추정값 포함)을 그 나라·시즌 이동량만큼 옮긴다.
    시즌 평균은 'YYYY(-YY) … N위' 라벨 행으로 계산(공통 흩어짐 × 순위 곡선을 뺀 평균). 순위 없는 행은 경기 날짜로 시즌.
  - 다시 돌리면 이동 0. 결과 목표 평균은 elo/league_world_mean.json.

  python3 tools/league_world_normalize.py            # 표만
  python3 tools/league_world_normalize.py --apply
자료: elo/opta_league_2026-11-19.json, elo/tm_league_values.csv(Transfermarkt 리그 시작 페이지, 2004-05~2026-27, 2026-11 수집)
"""
import json, re, glob, os, sys, csv, math, statistics as st, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); import league_points as _LP   # v1.290: 승점·득실 모형 행은 평균 추정에서 뺌
LC = [2.51, 1.668, 1.189, 0.842, 0.664, 0.555, 0.43, 0.259, 0.079, -0.096, -0.231, -0.321, -0.412, -0.502, -0.531, -0.649, -0.814, -0.999, -1.103, -1.177, -1.378]
def cv(r, n):
    n = max(n, 2); r = min(max(r, 1), n)
    x = (r - 1) / (n - 1) * 20; i = min(19, int(x)); t = x - i
    return LC[i] + (LC[i + 1] - LC[i]) * t
MV_SLOPE, SHRINK = 144.5, 0.5
# 나라: (라벨 앞부분들, Opta 리그 키, TM 코드들, 달력 연도 여부, 기본 팀 수)
LG = {
 'USA':  (['MLS', 'USL', 'NASL', '미국'], 'US Major League Soccer|USA', ['MLS1'], True, 20),
 'BRA':  (['브라질', '리우 주', '가우슈 주', '파울리스타', '카리오카'], 'Brazilian Serie A|Brazil', ['BRA1'], True, 20),
 'ARG':  (['아르헨티나'], 'Liga Profesional Argentina|Argentina', ['ARG1', 'ARGC', 'AR1N'], True, 20),
 'MEX':  (['리가MX', '멕시코'], 'Mexican Primera|Mexico', ['MEXA', 'MEX1'], False, 18),
 'KSA':  (['사우디'], 'Saudi Arabian League|Saudi Arabia', ['SA1'], False, 16),
 'QAT':  (['카타르'], 'Qatar Stars League|Qatar', ['QSL'], False, 12),
 'UAE':  (['UAE'], 'UAE Pro League|United Arab Emirates', ['UAE1'], False, 14),
 'JPN':  (['J1', 'J2', 'J3', '일본'], 'Japanese J1 League|Japan', ['JAP1'], True, 18),
 'KOR':  (['K리그', '한국'], 'Korean K-League 1|Korea Republic', ['RSK1'], True, 12),
 'CHN':  (['중국'], 'Chinese Super League|China PR', ['CSL'], True, 16),
 'AUS':  (['호주', 'A리그'], 'Australian A-League Men|Australia', ['AUS1'], False, 10),
 'IND':  (['인도 '], 'Indian Super League|India', ['IND1'], False, 10),
 'URU':  (['우루과이'], 'Uruguay Liga AUF|Uruguay', ['URU1', 'URUC'], True, 16),
 'COL':  (['콜롬비아'], 'Colombia Primera A|Colombia', ['COLP', 'COL1'], True, 20),
 'CHI':  (['칠레'], 'Chile Primera|Chile', ['CHLA', 'CHL1', 'CLPD'], True, 16),
 'PAR':  (['파라과이'], 'Paraguay Primera División|Paraguay', ['PR1A', 'PR1C'], True, 12),
 'PER':  (['페루'], 'Peru Liga 1|Peru', ['PERC', 'TDeA', 'TDeC'], True, 18),
 'ECU':  (['에콰도르'], 'Ecuador Liga Pro|Ecuador', ['ECPE', 'ECSE', 'EL1A', 'EL1S', 'EC1N'], True, 16),
 'VEN':  (['베네수엘라'], 'Venezuela Primera División|Venezuela', ['VZ1A', 'VZ1C', 'VZ1L'], True, 18),
 'BOL':  (['볼리비아'], 'Bolivia Primera División|Bolivia', [], True, 16),
 'UZB':  (['우즈베키스탄'], 'Super League|Uzbekistan', ['UZ1'], True, 14),
 'EGY':  (['이집트'], 'Egyptian Premier League|Egypt', ['EGY1'], False, 18),
 'IRN':  (['이란'], 'Persian Gulf Pro League|Iran', ['IRN1'], False, 16),
 'IRQ':  (['이라크'], 'Iraqi League|Iraq', [], False, 20),
 'HON':  (['온두라스'], 'Honduras Liga Nacional|Honduras', [], False, 10),
 'CAN':  (['캐나다'], 'Canadian Premier League|Canada', [], True, 8),
 'HKG':  (['홍콩'], 'Premier League|Hong Kong, China', [], False, 10),
}
OPTA = json.load(open(os.path.join(ROOT, 'elo', 'opta_league_2026-11-19.json')))['리그']
# Opta → Elo: 유럽 13개 리그 v1.216 2025-26 목표 평균에 회귀
EU_OPTA = {'English Premier League|England': 'GB', 'Spanish La Liga|Spain': 'ES', 'German Bundesliga|Germany': 'DE', 'Italian Serie A|Italy': 'IT', 'French Ligue 1|France': 'FR'}
def opta_fit():
    sys_argv = sys.argv; sys.argv = ['x']
    import io, contextlib
    G = {'__file__': os.path.join(ROOT, 'tools', 'league_era_normalize.py'), '__name__': 'x'}
    src = open(G['__file__'], encoding='utf-8').read().rsplit("if '--apply' in sys.argv:", 1)[0]
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'era', 'exec'), G)
    sys.argv = sys_argv
    pairs = [('English Premier League', '프리미어리그', None), ('Spanish La Liga', '라리가', None), ('German Bundesliga', '분데스리가', None), ('Italian Serie A', '세리에A', None),
             ('French Ligue 1', '리그1', None), ('Dutch Eredivisie', '에레디비시', None), ('Portuguese Primeira Liga', '포르투갈 1부', None), ('Turkish Super Lig', None, 'Turkey'),
             ('Belgian Pro League', None, 'Belgium'), ('Austrian Bundesliga', None, 'Austria'), ('Greek Super League', None, 'Greece'), ('Scottish Premiership', None, 'Scotland'), ('Ukrainian Premier League', None, 'Ukraine')]
    xs, ys = [], []
    for name, lg, cn in pairs:
        k = next((k for k in OPTA if k.split('|')[0].lower().startswith(name.lower()[:12]) and any(w in k for w in name.split()[:1])), None)
        if not k: continue
        xs.append(OPTA[k]); ys.append(G['target'](lg, 2026) if lg else G['otarget'](cn, 2026))
    mx, my = st.mean(xs), st.mean(ys); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return my - b * mx, b, r, len(xs)
OA, OB, OR, ON = opta_fit()
# 몸값 비율
TV = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(ROOT, 'elo', 'tm_league_values.csv'))):
    TV[r['code']][int(r['saison_id']) + 1] = float(r['mean_club_value_m'])   # 끝 연도(달력 연도 리그는 그 연도)
def big5(end):
    v = [TV[c][end] for c in ('GB1', 'ES1', 'L1', 'IT1', 'FR1') if end in TV[c]]
    return math.exp(st.mean(math.log(x) for x in v)) if len(v) == 5 else None
def big5cal(C):
    a = [big5(e) for e in (C, C + 1) if big5(e)]
    return math.exp(st.mean(math.log(x) for x in a)) if a else None
LR = {}   # (나라, 연도) -> ln 비율
for cc, (pre, ok, codes, cal, nt) in LG.items():
    tmp = collections.defaultdict(list)
    for c in codes:
        for y, m in TV.get(c, {}).items():
            b = big5cal(y) if cal else big5(y)
            if b and m > 0: tmp[y].append(math.log(m / b))
    for y, v in tmp.items(): LR[(cc, y)] = st.mean(v)
def lr(cc, y):
    ys = [y2 for (c, y2) in LR if c == cc]
    if not ys: return None
    return LR[(cc, min(ys, key=lambda y2: (abs(y2 - y), -y2)))]
def target_mv(cc, y):
    lv0 = OA + OB * OPTA[LG[cc][1]]
    a, ref = lr(cc, y), lr(cc, 2026)
    return lv0 if a is None or ref is None else lv0 + SHRINK * MV_SLOPE * (a - ref)
# 몸값 자료 이전 시즌 보완(대륙 클럽대회 맞대결, tools/league_cont_coef.py → elo/continental/strength.json)
#   target(y < 첫 몸값 시즌 y0) = target(y0) + CB × (상대 실력[y] − 상대 실력[y0])
#   CB(Elo/골) = 몸값 자료가 있는 2007~2016 시즌에서, 같은 연맹 나라들의 (목표 평균 − 연맹 평균)을 (상대 실력 − 연맹 평균)에 회귀(원점 통과)
_CP = os.path.join(ROOT, 'elo', 'continental', 'strength.json')
_CJ = json.load(open(_CP, encoding='utf-8')) if os.path.exists(_CP) else {}
CONT = _CJ.get('상대실력', {}); CONT_Y = tuple(_CJ.get('설정', {}).get('해', [1985, 2016]))
CONT_APPLY = tuple(c for c in LG if c not in ('CAN', 'IND', 'HKG'))   # v1.356 주요 6개 → v1.357 전체. 캐나다 CPL(MLS 캐나다 팀과 다른 리그)·인도(ISL 이전 I리그)·홍콩(AFC컵 위주라 큰 연맹과 연결 약함) 제외
CONF3 = {'CONMEBOL': ('BRA', 'ARG', 'URU', 'PAR', 'CHI', 'COL', 'PER', 'ECU', 'VEN', 'BOL'), 'CONCACAF': ('MEX', 'USA', 'HON', 'CAN'),
         'AFC': ('JPN', 'KOR', 'CHN', 'KSA', 'QAT', 'UAE', 'IRN', 'IRQ', 'UZB', 'AUS', 'IND', 'HKG')}
def tm_first(cc):
    ys = [y for (c, y) in LR if c == cc]
    return min(ys) if ys else None
def cs(cc, y):
    s = CONT.get(cc)
    return None if not s else s[str(min(max(y, CONT_Y[0]), CONT_Y[1]))]
def cont_slope():
    num = den = 0.0; npt = 0
    for k, ccs in CONF3.items():
        for y in range(2007, 2017):
            pts = [(cs(c, y), target_mv(c, y)) for c in ccs if c in LG and (c, y) in LR and cs(c, y) is not None]
            if len(pts) < 3: continue
            mx = st.mean(p[0] for p in pts); mt = st.mean(p[1] for p in pts)
            num += sum((x - mx) * (t - mt) for x, t in pts); den += sum((x - mx) ** 2 for x, _ in pts); npt += len(pts)
    return (num / den if den else 0.0), npt
CB, CB_N = cont_slope() if CONT else (0.0, 0)
BLEND = os.environ.get('CONT_BLEND') == '1'   # 시험: 몸값·대회 자료가 겹치는 시즌(첫 몸값 시즌~2016)은 두 방식 평균
def cup_series(cc, y):
    """대회 성적 방식 리그 수준: 겹치는 시즌의 평균이 몸값 방식 평균과 같도록 맞춘 값"""
    y0 = tm_first(cc) or 2017
    ov = list(range(y0, 2017))
    m_mv = st.mean(target_mv(cc, v) for v in ov); m_cs = st.mean(cs(cc, v) for v in ov)
    return m_mv + CB * (cs(cc, y) - m_cs)
# v1.366: 남미 리그의 대륙 간 시대 보정(유럽 대 남미 클럽 맞대결, tools/league_intercont_sa.py → elo/continental/intercont_sa.json).
#   남미 10개 나라 1부 목표 평균 += 반영 비율(0.5, 사용자 결정) × 보정(y). 2020년 이후 0, 1950년 이전은 1950년 값.
_IP = os.path.join(ROOT, 'elo', 'continental', 'intercont_sa.json')
_IJ = json.load(open(_IP, encoding='utf-8')) if os.path.exists(_IP) else {'보정': {}, '반영 비율': 0}
SA_CONF = ('BRA', 'ARG', 'URU', 'PAR', 'CHI', 'COL', 'PER', 'ECU', 'VEN', 'BOL')
def intercont(cc, y):
    if cc not in SA_CONF or y >= 2020: return 0.0
    return _IJ['반영 비율'] * _IJ['보정'].get(str(max(y, 1950)), 0.0)
def target(cc, y):
    return _target(cc, y) + intercont(cc, y)
def _target(cc, y):
    t = target_mv(cc, y)
    if CONT and cc in CONT_APPLY and cc in CONT:
        y0 = tm_first(cc) or 2017   # 몸값 자료가 아예 없는 나라는 대회 자료 끝(2016) 다음 시즌 기준
        if BLEND and y0 <= 2016:
            if y0 <= y <= 2016: return 0.5 * (t + cup_series(cc, y))
            if y < y0: return cup_series(cc, y) + 0.5 * (target_mv(cc, y0) - cup_series(cc, y0))
            return t
        if y < y0: t += CB * (cs(cc, y) - cs(cc, y0))
    return t
X2 = ('브라질 세리에 B', 'J2리그', '아르헨티나 2부', 'USL', 'NASL', '사우디 2부', '카타르 2부')   # v1.219부터 tools/league_second_tier_x.py가 맡음
def country(lv):
    if lv.startswith(X2): return None
    for cc, (pre, *_r) in LG.items():
        for p in pre:
            if lv.startswith(p): return cc
    return None
YPAT = re.compile(r'(\d{4})(?:-(\d{2}))?[^\d(]*?(\d+)위(?:/(\d+)팀)?')
def label_year(lv, cal):
    m = re.search(r'(\d{4})(?:-(\d{2}))?', lv)
    if not m: return None
    y = int(m.group(1))
    if m.group(2): return y + 1
    # v1.372: 가을~봄 시즌 나라(멕시코 등)의 '아페르투라 YYYY'는 YYYY-(YYYY+1) 시즌의 전반기 → 시즌 끝 해 YYYY+1
    if not cal and re.search(r'아페르투라|Apertura', lv.split(' (')[0]): return y + 1
    return y
def date_year(d, cal):
    y, mo = int(d[:4]), int(d[5:7])
    return y if cal else (y + 1 if mo >= 8 else y)
def is_lower(lv): return bool(re.search(r'[2-9]부|세리에 [BCD]|J[23]|2부|하위|주 리그|USL|NASL', lv.split(' (')[0]))
data = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'src', 'data', '*.js'))):
    t = open(f, encoding='utf-8').read(); m = re.search(r'const (\w+)_E=(\[.*?\]\]);', t, re.S)
    if m: data[f] = (t, m, json.loads(m.group(2)))
PTS = collections.defaultdict(dict)
for f, (t, m, E) in data.items():
    for r in E:
        lv = str(r[12]); cc = country(lv)
        if not cc or is_lower(lv): continue
        if _LP.covered(lv, r[1]): continue
        mm = YPAT.search(lv)
        if not mm: continue
        if LG[cc][3] and re.search(r'\d{4}-\d{2}', lv): continue   # v1.372: 달력 연도 나라의 두 해 걸친 시즌 라벨은 두 해 평균이라 해별 평균 추정에서 뺌
        y = label_year(lv, LG[cc][3]); rk = int(mm.group(3)); n = int(mm.group(4)) if mm.group(4) else LG[cc][4]
        if y and rk <= n: PTS[(cc, y)][r[1]] = (rk, n, r[2])
SD, MEAN = {}, {}
for cc in LG:
    num = den = 0
    for (c, y), v in PTS.items():
        if c != cc or len(v) < 2: continue
        L = [(cv(rk, n), e) for rk, n, e in v.values()]
        mx = st.mean(a for a, _ in L); my = st.mean(e for _, e in L)
        num += sum((a - mx) * (e - my) for a, e in L); den += sum((a - mx) ** 2 for a, _ in L)
    SD[cc] = _LP.sd_fix(cc, 1)   # v1.290: 고정 흩어짐
    for (c, y), v in PTS.items():
        if c == cc: MEAN[(cc, y)] = st.mean(e - SD[cc] * cv(rk, n) for rk, n, e in v.values())
SHIFT = {k: int(round(target(k[0], k[1]) - MEAN[k])) for k in MEAN}
def shift_for(cc, y):
    if (cc, y) in SHIFT: return SHIFT[(cc, y)]
    ys = [y2 for (c, y2) in SHIFT if c == cc]
    return SHIFT[(cc, min(ys, key=lambda y2: abs(y2 - y)))] if ys else 0
print(f'Opta → Elo = {OA:.1f} + {OB:.2f} × Opta (유럽 {ON}개 리그, r={OR:.3f})')
if CONT: print(f'대륙 클럽대회 기울기 CB = {CB:.1f} Elo/골 (나라·시즌 {CB_N}개), 적용 {CONT_APPLY}')
for cc in LG:
    ys = sorted(y for (c, y) in MEAN if c == cc)
    if ys: print(cc, f'Opta {OPTA[LG[cc][1]]:.1f} → {OA + OB * OPTA[LG[cc][1]]:.0f} |', ' '.join(f'{y}:{target(cc, y):.0f}({SHIFT[(cc, y)]:+d})' for y in ys))
if '--apply' in sys.argv:
    cnt = 0
    for f, (t, m, E) in data.items():
        n = 0
        for r in E:
            lv = str(r[12]); cc = country(lv)
            if not cc: continue
            cal = LG[cc][3]
            y = label_year(lv, cal) or date_year(str(r[9]), cal)   # 라벨에 시즌이 있으면 그 시즌(같은 팀·시즌 값이 갈리지 않게)
            d = shift_for(cc, y)
            if d: r[2] = int(r[2]) + d; n += 1
        if n:
            open(f, 'w', encoding='utf-8').write(t[:m.start(2)] + json.dumps(E, ensure_ascii=False, separators=(',', ':')) + t[m.end(2):]); cnt += n
    out = {'설명': '비유럽 리그 시즌 목표 평균(Opta 수준 + 몸값 변화 절반). 키 = 나라|연도(달력 연도 리그는 그 해, 그 밖은 시즌 끝 연도)',
           'Opta→Elo': [round(OA, 1), round(OB, 3)], '흩어짐': {c: round(v, 1) for c, v in SD.items()},
           '평균': {f'{cc}|{y}': round(target(cc, y), 1) for cc in LG for y in range(1990, 2028) if LG[cc][1] in OPTA}}
    json.dump(out, open(os.path.join(ROOT, 'elo', 'league_world_mean.json'), 'w'), ensure_ascii=False, indent=0)
    print('적용:', cnt, '행')
