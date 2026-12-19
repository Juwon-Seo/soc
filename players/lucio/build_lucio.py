#!/usr/bin/env python3
"""루시우 (Lúcio, Lucimar da Silva Ferreira, Transfermarkt 77): raw/ -> lucio.json + players/lucio/lcs.js (판정 근거는 judgments.md)

  python3 players/lucio/build_lucio.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/lucio/build_lucio.py --debug | --stat | --ties

비디치 build 스크립트(같은 수집기 raw 형식)를 루시우에 맞춰 고친 것. 경기·출전 분·골·도움은 Transfermarkt 선수 경기 성적·경기 기록,
골은 DFB 데이터센터·ESPN·영어 위키백과 시즌 문서와 대조. Transfermarkt에 없는 경기는 경기 단위 출전 근거(라인업)가 있는 2경기만 추가.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lcs.js")
OUT_JSON = os.path.join(HERE, "lucio.json")
ME = "77"
ME_KO = "루시우"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 레버쿠젠 2군(2003.4.12 레기오날리가) 1경기 제외
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
GA = {}   # (gameId, minute, role) -> 루시우 골·도움 원자료 줄(유형·ESPN·플래그)
for r in rd("lucio_goal_assist_events.csv"): GA[(r["gameId"], r["tm_minute"], r["role"])] = r

# ---------------------------------------------------------------- 날짜·출전 분
DATE_FIX = {}
# 1999.11.4 파라나전: Transfermarkt 교체 투입 시각 없음(출전 분 빈칸) → 경력 교체 투입 평균 34분(교체 투입 8경기, 2000.11.5 바스쿠전 교체 아웃은 Transfermarkt 90분 그대로)
MIN_FIX = {"4405880": 34}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(diss\.\)", "", o).strip()
    return o
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "BRA4", "L1", "IT1", "IND1"}   # 세리에 A·세리에 D(조별·결선 모두 리그 비중, 2002 브라질 결선 선례)·분데스리가·세리에A·인도 슈퍼리그
STATE = {"BCP1", "BCPF", "BRDF"}                  # 파울리스타·브라질리엔시(연방구) 주 리그: 단계와 관계없이 국내컵 낮은 비중(카푸·카세미루·다니 아우베스 선례)
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in ("SCI", "USC", "RECO"): return "df"            # 수페르코파 이탈리아나·UEFA 슈퍼컵·헤코파 = 국내컵 결승 비중(카푸 선례)
    if cid == "KLUB": return "cwc"
    if cid in ("DFB", "CIT", "BRC", "BRVE", "INDP", "LPO"):  # 코파 베르지(지역 컵, 코파 두 브라질 출전권)도 국내컵
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or (cid == "LPO" and r.startswith("intermediate")): return "dk"   # 리가포칼 첫 경기 = 8강(발라크·클로제 선례)
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"        # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                        # 3라운드(32강)·16강·8강
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"                                        # 예선·조별·16강
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE and not r: return 0
    if "leg" in r: return 0
    if r.startswith("group"): return 0
    if cid in STATE and not r: return 0                     # 주 리그 1단계(리그식)
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "UEFA", "CLQ"): return (1, 1)
    if cid == "INDP": return (0, 1)                          # 인도 슈퍼리그 준결승(네스타·포를란 선례)
    if cid in ("BRA4", "BRDF", "BRVE"): return (0, 0)        # 브라질 국내 두 경기: 원정 다득점·연장 없이 승부차기
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)   # 코파 두 브라질 2017까지 원정 다득점(다니 아우베스·호비뉴 선례)
    if cid in ("CLI", "RECO"):
        if rnd.lower().startswith("final"): return (0, 1)
        return (1, 0)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

# 두 경기 합산에서 다른 차전 스코어(Transfermarkt other_leg). 브라질리엔시 주 리그 결선은 Transfermarkt가 1단계 경기를 다른 차전으로 잘못 짝지어 쓰지 않음.
NO_TIE = {"4935514"}   # 2019.4.7 파라카투전(준결승 2차전): 1차전 스코어 확인 못 함 → 단판으로 계산(judgments.md)
def other_leg(gid):
    m = MI[gid]
    mm = re.match(r"(\d+)-(\d+) \(home-away", m["other_leg_score"])
    if not mm: sys.exit("다른 차전 없음 " + gid)
    h, a = int(mm.group(1)), int(mm.group(2))
    # 다른 차전은 홈·원정이 바뀜: 이번 경기 홈이면 다른 차전은 원정
    return (a, h) if side_of(gid) == "h" else (h, a)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd or gid in NO_TIE: return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("gualc", "1997-07-01"), ("intlc", "2001-01-01"), ("levlc", "2004-07-01"), ("baylc", "2009-07-01"), ("inmlc", "2012-07-01"),
         ("juvlc", "2013-01-01"), ("splc", "2014-01-01"), ("pallc", "2015-07-01"), ("goalc", "2018-01-01"), ("gamlc", "2018-04-01"), ("brslc", None)]
TM_CLUB = {"6600": "intlc", "15": "levlc", "27": "baylc", "46": "inmlc", "506": "juvlc", "585": "splc", "1023": "pallc", "45321": "goalc", "7014": "gamlc", "3973": "brslc"}
CAL = {"gualc", "intlc", "splc", "pallc", "goalc", "gamlc", "brslc"}   # 브라질·인도 클럽: 달력 연도
JUL10 = {"levlc", "baylc"}   # 레버쿠젠·바이에른: 7월 10일 기준(2001.7.28 개막전·7월 리가포칼, 발라크·클로제 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"] or 0))])
# Transfermarkt에 없는 경기: 경기 단위 출전 근거(라인업)가 있는 2경기만, 출전 분 90분 추정(다섯째 값 1). 근거는 raw/internacional_domestic.csv·judgments.md 1절.
ADD_M = [
 ["1997-02-18", "Sport Club Internacional", "dc", 90, 1],          # 과라 0-7 인테르나시오나우, 코파 두 브라질 예선(2차전 없음): Correio Braziliense 블로그 라인업 선발(교체 표시 없음), 날짜 RSSSF·영어 위키백과(futpedia 인용)
 ["1999-06-20", "Grêmio Foot-Ball Porto Alegrense", "dc", 90, 1],  # 가우슈 주 리그 결승 3차전 그레미우 1-0 인테르나시오나우: RSSSF 라인업 선발(교체 표시 없음)
]
ADD_G = []
M += ADD_M
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def is_og(e): return e["own_goal"] == "1" or e["goal_actionId"] == "206"
def mins(m, add):
    m = int(m); a = int(add or 0)
    return (m + a, f"{m}+{a}") if a else (m, 0)
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

EV_MIN_FIX = {}   # 골 시각: Transfermarkt 그대로(2004.9.18 도르트문트 88분 — DFB 89분·영어 위키백과 67분; judgments.md 3절)
G_DROP = {}       # 빼는 Transfermarkt 골 없음(본인 자책골 3개는 처음부터 골 아님)
# 2014.8 이후 Transfermarkt 단독 도움 판정: (gameId, 분) -> (넣음?, 근거)
A_CHECK = {("2454525", "48"): (True, "Transfermarkt + ESPN 경기 기록(루시우 도움)")}
A_STATUS = []
def assist_reason(e, d, gid):
    r = GA.get((gid, e["minute"], "assist"), {})
    t = r.get("tm_assist_type", "")
    k = (gid, e["minute"])
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: fouled player')"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    esp = r.get("espn", "")
    if "assist=Lúcio" in esp:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "Transfermarkt+ESPN 도움(유형 " + (t or "빈칸") + ")")); return None
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 Transfermarkt 단독(유형 " + (t or "빈칸") + ") 선례대로 넣음")); return None
    sys.exit("2014.8 이후 판정 없는 도움 " + str(k))

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    evs = sorted(EVS[gid], key=lambda e: (int(e["minute"]), int(e["addedTime"] or 0)))
    for e in evs:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(*EV_MIN_FIX.get((gid, e["minute"]), (e["minute"], e["addedTime"])))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), e["minute"], e["scorer"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
@functools.lru_cache(maxsize=None)
def key(n):
    k = norm(n)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 이 선수만 쓴 팀-시즌만 건너뜀
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

KNOWN = {k for (k, s) in TABLE}
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "lcs.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ():
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False   # 서로 다른 두 팀(예: RCD Espanyol Barcelona / FC Barcelona)
    return bool(toks(a)) and bool(toks(b)) and (toks(a) <= toks(b) or toks(b) <= toks(a))
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if same_team(x[1], o)]
    return cand, {(x[2], x[12]) for b, x in cand}

# ---------------------------------------------------------------- 순위 라벨 → Elo (tools/league_rank_apply.py)
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools"))
import league_points as PTS
MAPNEED = []
def lv_value(lv, d, o=None):
    if " 순위 없음" in lv:
        v = _LRA["norank_value"](lv)   # 브라질 '5부'(전국 리그에 없는 주 리그 팀)는 세리에 D 기준점
        if v is None: sys.exit("순위 없음 라벨 값 없음 " + lv)
        return v
    p = _LRA["parse"](lv, d)
    if not p: sys.exit("라벨 해석 실패 " + lv)
    v = _LRA["value"](*p)
    if v is None: sys.exit("라벨 값 없음 " + lv)
    if o is not None:
        b = _LRA["base"](p[0], p[1], p[2], p[3]); sdv = _LRA["sd"](p[0], p[1])
        if p[1] == 1 and p[0] in _LRA["BIG"]:
            vp = PTS.value(lv, o, b, sdv, _LRA["cv"])
        else:
            vp = PTS.value_other(lv, o, p[0], p[1], b, sdv, _LRA["cv"])
            hd = re.match(r"^(.*?) \d+위", lv.split(" (")[0])
            ent = PTS.O["seasons"].get(hd.group(1)) if hd else None
            if vp is None and ent and "skip" not in ent and not ent.get("ongoing"):
                MAPNEED.append((hd.group(1), o, lv))
        if vp is not None: v = vp
    return v

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_lucio.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

SA = {"BRA1", "BRA4", "BRC", "BCP1", "BCPF", "BRDF", "BRVE", "CLI", "RECO", "IND1", "INDP"}
def seasons_for(cid, d):
    if cid in SA: return [d[:4], eu(d)]   # 브라질·인도 상대: 달력 연도 먼저
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(cid, d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, cid, eu(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    if gid in NO_TIE: ko = 1
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

# ---------------------------------------------------------------- 같은 경기 다른 선수 자료 대조(수정 없음)
def cmp_rows(a, b):
    d = []
    if abs(a[4] - b[4]) > 2: d.append(f"분 {a[4]}/{b[4]}")
    if (a[5], a[6]) != (b[5], b[6]): d.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: d.append(f"대회 {a[3]}/{b[3]}")
    if a[2] != b[2]: d.append(f"Elo {a[2]}/{b[2]}")
    if a[12] != b[12]: d.append(f"lv {a[12]}/{b[12]}")
    if a[7] != b[7] or (a[14] if len(a) > 14 else None) != (b[14] if len(b) > 14 else None): d.append(f"단판/합산 {a[7]}{a[14] if len(a) > 14 else ''}/{b[7]}{b[14] if len(b) > 14 else ''}")
    if a[10] != b[10]: d.append("연장")
    return d
CROSS = []
VRE = re.compile(r"^L[uú]cio$|^루시우$")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(루시우 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("루시우 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
            ha = [x for x in OED.get(r[9], []) if x[0] == "a" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if ha: CROSS.append(("같은 골에 다른 도움자", b, r[9], r[4], r[13], [x[13] for x in ha]))
        if r[0] == "g":
            hg = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 1 and same_team(x[1], r[1])]
            if hg: CROSS.append(("같은 골을 다른 선수도 득점", b, r[9], r[4], [x[4] for x in hg]))
    for r in E:
        for x in OED.get(r[9], []):
            if same_team(x[1], r[1]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회", "단판"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], x[1], dd))
                break
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        for mm in OMD.get(m[0], []):
            if same_team(mm[1], m[1]) and mm[2] != m[2]:
                CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(int(j[3]) - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 루시우 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
# 같은 상대·하루 차이 날짜(날짜 표기 차이 점검)
DATE_DIFF = []
import datetime as _dt
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
# 같은 날·같은 상대 출전 행이 있는데 상대 이름으로 같은 팀 판정이 안 된 경우는 SHARED에서 빠짐(참고용)

# ---------------------------------------------------------------- 클럽·시즌 점검
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s_ = season_of(ldate(g)); ts = g["season"]
    if club_of(ldate(g)) in CAL:
        if ts != s_: sys.exit("시즌 불일치 " + g["gameId"] + " " + ts + " " + ldate(g))
    elif ldate(g)[5:7] != "07" and s_[2:4] + "/" + s_[5:7] != ts: sys.exit("시즌 불일치 " + g["gameId"] + " " + ts + " " + ldate(g))
CLUB_KO = {"gualc": ("과라", "1997"), "intlc": ("인테르나시오나우", "1997~2000"), "levlc": ("바이어 레버쿠젠", "2001~2004"),
           "baylc": ("바이에른 뮌헨", "2004~2009"), "inmlc": ("인테르", "2009~2012"), "juvlc": ("유벤투스", "2012"),
           "splc": ("상파울루", "2013"), "pallc": ("팔메이라스", "2014"), "goalc": ("FC 고아", "2015~2016"),
           "gamlc": ("가마", "2018"), "brslc": ("브라질리엔시", "2018~2019")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
_order = []
for m in M:
    if club_of(m[0]) not in _order: _order.append(club_of(m[0]))
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_ in _order]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
ESPN_N = sum(1 for (gid, mn, role), r in GA.items() if role == "goal" and gid in G and re.search(r"\d+' Lúcio assist=", r["espn"]))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "ESPN_N", ESPN_N)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_lucio.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "cwc", "clg", "cl16", "clq", "lib"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []
seen = set()
for r in E:
    k = (r[0], r[9], r[4], r[5], r[6], r[13])
    if k in seen: problems.append(("중복", r))
    seen.add(k)
mdates = collections.Counter(m[0] for m in M)
for d, c in mdates.items():
    if c > 1: problems.append(("같은 날 두 경기", d))
by = collections.defaultdict(list)
for r in E: by[r[9]].append(r)
for d, rs in by.items():
    if d not in mdates: problems.append(("E 날짜가 M에 없음", d))
    gl = sorted(rs, key=lambda r: (r[4], r[5] + r[6]))
    for a, b in zip(gl, gl[1:]):
        if b[5] < a[5] or b[6] < a[6]: problems.append(("스코어 역순", d, a[4], b[4]))
for r in E:
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if not r[2] or r[12] == "?": problems.append(("Elo 없음", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const LCS_E={J(E)};\nconst LCS_M={J(M)};\nconst LCS_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
