#!/usr/bin/env python3
"""디디에 데샹 (Didier Deschamps, Transfermarkt 75553): raw/ -> deschamps.json + players/deschamps/dds.js (판정 근거는 judgments.md)

  python3 players/deschamps/build_deschamps.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/deschamps/build_deschamps.py --debug | --stat | --ties

잠브로타 build(같은 수집기 raw 형식)를 데샹에 맞춰 고친 것. 컵·유럽 대회 코드는 같은 경기 다른 선수 자료와 대조.
경기·출전 분은 TM 562경기 전부(TM에 없는 경기 없음). 골은 TM 경기 기록, deux-zero 경기 fiche·UEFA 경기 기록·위키백과 경기 상자와 대조.
도움은 모두 2014.8 전이라 TM 기준(Shot on goal·상대 자책골 유도 제외).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "dds.js")
OUT_JSON = os.path.join(HERE, "deschamps.json")
ME = "75553"
ME_KO = "디디에 데샹"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
GAMES = ALL_GAMES
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM 경기 시각(UTC)을 경기장 시간대로 바꾼 현지 날짜(date_local). TM이 시각 없이 날짜만 넣은 경기는 중부유럽 날짜(=TM 날짜).
# 다른 출처와 날짜가 다른 경기(judgments.md 2절): 다른 선수 자료에 같은 경기가 있으면 그 날짜, 없으면 deux-zero(요일·시각·경기장이 있는 경기 fiche)·프랑스어 위키백과 날짜.
DATE_FIX = {
    "1016349": "1987-10-31",   # 낭트-칸 D1 15R: TM 11-01, deux-zero '토요일 1987.10.31 20:30'
    "3938792": "1989-03-28",   # 쿠프 16강 2차전 쿠루(르 겔다르): TM 03-29, deux-zero '화요일 1989.3.28 20:00'
    "3156894": "1992-04-07",   # 쿠프 8강 전 발랑시엔 원정: TM 04-09, deux-zero '화요일 1992.4.7 20:30'
    "1012699": "1993-01-06",   # 릴 원정 D1 17R(연기 경기): TM 1992-12-04, deux-zero '수요일 1993.1.6 19:30'·프랑스어 위키 시즌 문서 1993-01-06
    "1169660": "1996-11-26",   # 인터콘티넨털컵 리버 플레이트(도쿄): TM 11-28, 위키백과·델 피에로·지단 자료 11-26
    "3051770": "2000-01-30",   # FA컵 5라운드 레스터: TM 01-31, 존 테리 자료 01-30
}
# 그대로 둔 차이(다른 선수 자료와 같은 날짜): 1991-11-23 칸 원정(deux-zero 11-24 일요일, 지단 자료 11-23), 1994-04-23 리옹 홈(deux-zero 04-26 화요일, 소니 앤더슨 자료 04-23).
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# ---------------------------------------------------------------- 대회 코드
# 국내컵: 쿠프 드 프랑스 라운드는 deux-zero 라운드 이름(1/32·1/16·1/8 = 16강까지, 1/4 = 8강, 1/2 = 준결승), 코파 이탈리아·FA컵·코파 델 레이는 경기별.
LEAGUE = {"FR1", "IT1", "GB1", "ES1"}
CUP = {
    "3947587": "dc",                                                     # 1987 쿠프 1/32 브레스트(프랑스어 위키)
    "3943722": "dc", "3943681": "dc", "3943429": "dc",                   # 1988 1/32 보르도, 1/16 오세르 두 경기
    "3939824": "dc", "3938823": "dc", "3938792": "dc", "3150201": "dc", "3150193": "dc",   # 1989 1/32, 1/16 쿠루 두 경기, 1/8 모나코 두 경기
    "3934142": "dc", "3934067": "dc", "3150219": "dc", "3150210": "dk", "3150208": "dsf", # 1990 마르세유 1/32·1/16·1/8·8강·준결승
    "3930543": "dc",                                                     # 1991 보르도 1/32
    "3166471": "dc", "3156741": "dc", "3156894": "dc", "3156725": "dk",  # 1992 1/32·1/16·1/8·8강
    "3930496": "dc", "3156706": "dc", "3156663": "dk",                   # 1993 1/32·1/16·8강(연장)
    "3903894": "dc", "3903798": "dc", "3903783": "dc", "3903780": "dk",  # 1994 1/32·1/16·1/8·8강(소니 앤더슨 자료와 같음)
    "2816052": "dc", "2816098": "df", "2816099": "df",                   # 코파 이탈리아 1994-95 2라운드, 결승 두 경기
    "2815984": "dc", "2428386": "dc", "2428404": "dk", "2428408": "dk", "2428192": "dk",   # 1995-96 2라운드, 1996-97 2라운드·8강 인테르, 1998-99 8강 볼로냐
    "4121235": "dc", "3051788": "dc", "3051770": "dc", "3051760": "dk", "3051758": "dsf", "2301409": "df",  # FA컵 1999-00 3·4·5라운드·6라운드·준결승·결승
    "2422894": "dc",                                                     # 코파 델 레이 2000-01 2라운드 과딕스
}
EURO = {   # 1980~90년대 유럽 대회: 1라운드 예선 비중, 2라운드 16강(챔피언스컵)·토너먼트(UEFA컵), 이후 단계별
    "2370270": "elk",                                    # UEFA컵 1985-86 3라운드 스파르타크(1차전 원정 1-0 승 뒤 홈 1-1)
    "2366746": "elq", "2366747": "elq",                  # UEFA컵 1986-87 1라운드 토리노
    "1081801": "clk", "1081802": "clk", "1081805": "clsf", "1081806": "clsf",   # 챔피언스컵 1989-90 8강 CSKA 소피아·준결승 벤피카
    "2289502": "elq", "2289471": "elq", "2289458": "elk", "2289443": "elk", "2289425": "elk",   # UEFA컵 1990-91 1라운드·2라운드·3라운드
    "2562903": "clq", "2562904": "clq", "1083740": "cl16", "1083741": "cl16",   # 챔피언스컵 1991-92 1라운드·2라운드
    "1019685": "clq", "1019701": "clq", "1019708": "cl16", "1019716": "cl16",   # 챔스 1992-93 1라운드·2라운드
    "1169715": "elq", "1169773": "elk", "1169774": "elk", "1169781": "elsf", "1169782": "elsf", "1169783": "elf",   # UEFA컵 1994-95
}

def season_of(d):
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10])
    if d < "1994-07-01":   # 낭트·마르세유·보르도: 7월 10일 기준(프랑스 리그 7월 중순 개막)
        s_ = y if (m > 7 or (m == 7 and dd >= 10)) else y - 1
    else:
        s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in ("FRC", "CIT", "FAC", "CDR"): return CUP[g["gameId"]]
    if cid in ("SCI", "USC"): return "df"
    if cid == "WEPO": return "cwc"
    if cid == "CLQ": return "clq"
    if g["gameId"] in EURO: return EURO[g["gameId"]]
    if cid == "CL":
        if s == "92/93":                                  # 조별(4~11), 결승 12
            return "clg" if gd <= 11 else "clf"
        if s in ("99/00", "00/01"):                       # 1·2차 조별 1~12, 8강 13·14, 준결승 15·16
            if gd <= 12: return "clg"
            return "clk" if gd <= 14 else "clsf"
        if gd <= 6: return "clg"
        if gd <= 8: return "clk"
        if gd <= 10: return "clsf"
        return "clf"
    sys.exit("모르는 대회 " + cid + " " + g["gameId"])

def is_leg(gid): return gid in TIES or gid in TIES_X and TIES_X[gid]["other_leg"].strip() != ""

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if comp_of(g) in ("clg", "elg"): return 0
    if is_leg(g["gameId"]): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장) — 당시 UEFA 대회·코파 이탈리아·쿠프 드 프랑스 두 경기 라운드 모두 원정 다득점·연장"""
    if cid in ("CL", "CLQ", "EPL", "UEFA", "CIT", "FRC", "USC"): return (1, 1)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def leg_no(gid):
    t = TIES.get(gid)
    if t: return 2 if t["firstLegScore"] else 1
    x = TIES_X[gid]; od = x["other_leg"].split()[1]
    return 1 if ldate(G[gid]) < od else 2

def other_leg(gid):
    t = TIES.get(gid); club = G[gid]["clubId"]
    if t and t["firstLegScore"]:
        j = json.loads(t["firstLegScore"])
        if j["homeClubId"] == club: return (j["home"], j["away"])
        if j["awayClubId"] == club: return (j["away"], j["home"])
    x = TIES_X.get(gid)
    if x:
        m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    if not is_leg(gid) or ko_of(G[gid]) == 1 or comp_of(G[gid]) in ("clg", "elg"): return None
    g = G[gid]; s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if leg_no(gid) == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), int(g["playedMinutes"])])
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tm_min(e): return e["minute"] + (("+" + e["addedTime"]) if e["addedTime"] not in ("", "0") else "")
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
# 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
A_CHECK = {}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = f"{gid}|{mins(mstr)[0]}"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if e["penalty"] == "1" or e["api_actionId"] == "204": return "PK 골(도움 유형 " + (t or "빈칸") + ") — PK 관련 칸이라 도움 아님"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, mstr, e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    s = SEC.get((d, mstr)) or {}
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처 " + (s.get("second_sources", "?") or "?")[:80])); return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(tm_min(e))
        if is_a:
            if sd != side:
                judg.append(("상대 골 관련 선수 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

MANUAL_E = []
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
        if r["선수"] == ME_KO: continue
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "dds.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "madrid", "munich", "manchester"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False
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
    mm = re.match(r"^(\S+) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
    if mm:
        cal = mm.group(4) is None; y = int(mm.group(3)) + (0 if cal else 1)
        return int(round(_LRA["base"](_LRA["KO"][mm.group(1)], int(mm.group(2)), y, cal)))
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
exec(open(os.path.join(HERE, "man_deschamps.py"), encoding="utf-8").read())

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in (season_of(d), d[:4]):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, season_of(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g)
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
for d, o, comp, mi, gf, ga, t in MANUAL_E:
    elo, lv = opp_elo(o, d)
    E.append(["g", o, elo, comp, mi, gf, ga, 0, 0, d, 0, 0, lv, 0, t])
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

# ---------------------------------------------------------------- 두 번째 출처 골 대조
GA_EV = [r for r in rd("deschamps_goal_assist_events.csv") if r["role"] == "goal"]
DZ_N = sum(1 for r in GA_EV if r["deuxzero_scorer_line"])
UEFA_N = sum(1 for r in GA_EV if r["uefa_goal_line"])
WIKI_N = sum(1 for r in GA_EV if r["enwiki_matchbox"] or r["frwiki_season_row"])
# 골 전 스코어 대조(수집 표와)
GB_CHECK = []
for r in GA_EV:
    if not r["tm_minute"]: continue
    hit = [x for x in raw_rows if x[0] == "g" and x[1] == r["gameId"] and str(x[2] if not x[3] else x[3]) == r["tm_minute"]]
    if not hit: GB_CHECK.append(("골 없음", r["date_local"], r["tm_minute"])); continue
    if f"{hit[0][4]}-{hit[0][5]}" != r["score_before_club_opp"]: GB_CHECK.append(("골 전 스코어 다름", r["date_local"], r["tm_minute"], hit[0][4:6], r["score_before_club_opp"]))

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
VRE = re.compile(r"Deschamps|데샹")
G_DATES = {m[0] for m in M}
for b, (oe, om) in OTHERS.items():
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(데샹 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("데샹 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 데샹 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
DATE_DIFF = []
for b, (oe, om) in OTHERS.items():
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("nandd", "1989-11-20"), ("omdd", "1990-07-01"), ("bordd", "1991-07-01"), ("omdd", "1994-07-01"), ("juvdd", "1999-07-01"), ("chedd", "2000-07-01"), ("valdd", None)]
TM_CLUB = {"995": "nandd", "244": "omdd", "40": "bordd", "506": "juvdd", "631": "chedd", "1049": "valdd"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
PERIODS = [("낭트", "1985~1989", "", "1989-11-20"), ("마르세유", "1989~1990", "1989-11-20", "1990-07-01"), ("보르도(임대)", "1990~1991", "1990-07-01", "1991-07-01"),
           ("마르세유", "1991~1994", "1991-07-01", "1994-07-01"), ("유벤투스", "1994~1999", "1994-07-01", "1999-07-01"), ("첼시", "1999~2000", "1999-07-01", "2000-07-01"),
           ("발렌시아", "2000~2001", "2000-07-01", "9999")]
def per(a, b):
    inr = lambda d: a <= d < b
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per(a, b)) for n, y, a, b in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "DZ", DZ_N, "UEFA", UEFA_N, "WIKI", WIKI_N)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("GB_CHECK", GB_CHECK)
    print("SHARED", SHARED.most_common(25))
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_deschamps.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const DDS_E={J(E)};\nconst DDS_M={J(M)};\nconst DDS_NOTE={J(NOTE)};\n")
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
