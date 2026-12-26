#!/usr/bin/env python3
"""나카타 히데토시 (中田英寿, Hidetoshi Nakata, Transfermarkt 5875): raw/ -> nakata.json + players/nakata/nhd.js (판정 근거는 judgments.md)

  python3 players/nakata/build_nakata.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/nakata/build_nakata.py --debug | --stat | --ties

오코차 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 시니어 클럽 공식 경기 365(벨마레 히라쓰카·페루자·로마·파르마·볼로냐·피오렌티나·볼턴)
+ 1995.12.3 천황배 1회전(TM 명단 자료 없음, 영어 위키백과 경기 상자 득점자 표기로 출전 확인, 90분 추정).
J리그(1995~98 벨마레 J1·나비스코컵·슈퍼컵)는 J리그 공식 경기 기록(data.j-league)과 TM이 출전·교체 분·골 모두 같음(raw/tm_vs_jleague.csv).
골은 TM 경기 기록 + J리그 공식·UEFA·soccerbase·위키백과 경기 상자(raw/goals_check.csv).
도움은 모두 2014.8 전이라 TM(선례), 슈팅 리바운드 제외, TM 밖 도움 1개(ESPN·아이리시 타임스 두 출처)를 더함.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "nhd.js")
OUT_JSON = os.path.join(HERE, "nakata.json")
ME = "5875"
ME_KO = "나카타 히데토시"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0), sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 다른 출처가 TM과 다른 경기는 고침(raw/date_source_diffs.csv, judgments.md).
DATE_FIX = {
    "3039764": "1997-03-08",   # 나비스코컵 예선 시미즈 원정: TM 1996-03-08(TM 시즌 표기는 1997) = J리그 공식 기록 1997-03-08(연도 오기)
    "38103": "2006-04-30",     # 토트넘 원정: TM 04-29, 영어 위키백과 볼턴 2005-06 시즌 문서·soccerbase·토트넘 선수 자료 5명·오코차 자료 04-30
}
# 1995.3.11 슈퍼컵(베르디 가와사키): 연장 없이 2-2 뒤 바로 승부차기(J리그 공식 기록). 82분 투입 → 8분(TM은 120분 경기로 셈해 38분)
MIN_FIX = {"3014183": 8}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 같은 팀을 다른 선수 자료와 같은 이름으로(통합표 팀 이름 맞춤)
OPP_RENAME = {"Red Bull Salzburg": "SV Austria Salzburg"}   # 2003.11.6 경기 당시 이름(질라르디노 자료 같은 경기 표기)
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*-\s*\d{4}\s*\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["nakata_gameId"])
    if g and r["other_date"] in (r["nakata_date"], ldate(g)): _OC[r["nakata_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"JL11", "JL12", "JAP1", "IT1", "GB1"}
SUPER = {"JASP", "SCI"}   # J리그 슈퍼컵(제록스)·수페르코파 이탈리아나 = 국내컵 결승 비중
JAPC_IDS = {g["gameId"] for g in GAMES if g["competitionId"] == "JAPC"}
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·위키백과·RSSSF.
CUP_CODE = {
    # 나비스코컵 1996(16팀 두 조 리그)·1997(4팀 조 리그) 조별 = 국내컵(리그식)
    **{gid: "dc" for gid in JAPC_IDS},
    "3772772": "ac2f",                     # 아시아 컵위너스컵 1995-96 결승(알 탈라바, 단판) — AFC 2부 대회(지금의 AFC 챔스 투) 결승 비중
    "2233431": "elq", "2233320": "elq", "2233321": "elq",   # 인터토토 1999 2·3라운드(다른 선수 자료 인터토토 = elq)
    "2687136": "dc", "2687137": "dc",      # 코파 이탈리아 1999-2000 2라운드 테르나나(두 경기)
    "983087": "elq",                       # UEFA컵 2002-03 1라운드 1차전 CSKA(2차전은 아드리아누 자료 elq)
    "2551534": "dc",                       # 코파 이탈리아 2002-03 1라운드 조별 비첸차(리그식)
    "2427433": "dc", "2427440": "dc",      # 코파 이탈리아 2003-04 16강 베네치아(두 경기)
    "237": "elk",                          # UEFA컵 2003-04 2라운드 1차전 잘츠부르크(질라르디노 자료 같은 경기 elk)
    "2498318": "dc",                       # 코파 이탈리아 2004-05 1라운드 1차전 브레시아(2차전은 다른 선수 자료 dc)
}
GROUP = JAPC_IDS | {"2551534"}
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CLQ", "UEFA", "UI"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만 필요). 다른 차전 스코어는 TM 경기 목록·UEFA·위키백과.
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
    "2233320": (1, "1999-07-24", (0, 0)),   # 인터토토 3라운드 트라브존스포르 원정 1차전(2차전 홈, 연장 중 중단·몰수)
    "2687136": (1, "1999-10-27", (0, 0)),   # 코파 이탈리아 2라운드 테르나나 원정 1차전(2차전 홈 1-1)
    "2264728": (2, "2000-10-26", (1, 0)),   # UEFA컵 2라운드 보아비스타: 1차전 원정 1-0
    "1173213": (2, "2001-09-20", (1, 0)),   # UEFA컵 1라운드 HJK: 1차전 홈 1-0
    "1173370": (2, "2001-11-22", (1, 1)),   # UEFA컵 3라운드 브뢴뷔: 1차전 홈 1-1
    "237": (1, "2003-11-27", (0, 0)),       # UEFA컵 2라운드 잘츠부르크 원정 1차전(2차전 홈, 나카타 벤치)
}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1, 1)   # UEFA 대회: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CIT": return (1, 1)       # 코파 이탈리아 두 경기 합산: 2021-22까지 원정 다득점·연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    if gid in MANUAL_TIE: return MANUAL_TIE[gid][1], MANUAL_TIE[gid][2]
    j = _legj(gid)
    if not j: sys.exit("다른 차전 없음 " + gid)
    og = j["gameId"]; club = G[gid]["clubId"]
    ours, theirs = (j["home"], j["away"]) if j["homeClubId"] == club else (j["away"], j["home"])
    od = ldate(G[og]) if og in G else ("0000" if MI[gid]["secondLegScore"] else "9999")
    return od, (ours, theirs)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 벨마레 히라쓰카(1995~1998.6) → 페루자(1998.7~2000.1) → 로마(2000.1~2001.6) → 파르마(2001.7~2004.1) → 볼로냐(2004.1~6 임대)
# → 피오렌티나(2004.7~2005.6) → 볼턴(2005~06 임대, 2006.7 은퇴)
CLUBS = [("belnh", "1998-07-01"), ("pernh", "2000-01-12"), ("romnh", "2001-07-01"), ("parnh", "2004-01-05"), ("bgnnh", "2004-07-01"),
         ("fionh", "2005-07-01"), ("bwnh", None)]
TM_CLUB = {"8457": "belnh", "839": "pernh", "12": "romnh", "130": "parnh", "1025": "bgnnh", "430": "fionh", "355": "bwnh"}
CAL = {"belnh"}          # J리그 달력 연도
JUL1 = {"pernh"}         # 1999.7 인터토토(1999-2000 시즌)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    return eu(d, 7 if club_of(d) in JUL1 else 8)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 명단 자료가 없는 경기: 경기 단위 근거(그 경기 골 표기)가 있는 것만, 90분 추정(다섯째 값 1)
EXTRA_GAME = {"date": "1995-12-03", "opp": "FC Kariya", "comp": "dc", "gameId": "3134514"}   # 천황배 1회전 닛폰덴소(현 FC 가리야) 홈 3-0
M.append([EXTRA_GAME["date"], EXTRA_GAME["opp"], EXTRA_GAME["comp"], 90, 1])
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m

EV_MIN_FIX = {}
PK_FIX = {}
GOAL_EXCL = {}

A_CHECK = {}
SEC = {}
for r in rd("assists_second_sources.csv"):
    if r["tm_minute"]: SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal":
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "뺌: 슈팅 리바운드('Shot on goal')")); return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, tm_min(e))) or {}
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    src = "; ".join(x for x in [s.get("assist_second_source", ""), s.get("espn", ""), s.get("repo_teammate_row", "")] if x)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src[:90] or "?"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = PK_FIX.get((gid, tm_min(e), e["scorer_id"]), 1 if e["penalty"] == "1" else 0)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    fin = MI[gid]["final"].split(" ")[0]
    if (cnt["h"], cnt["a"]) != tuple(map(int, fin.split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

# TM에 나카타 도움 행이 없는 도움(다른 출처 2곳): (gameId, 분, 골 전 우리-상대, 득점자, 근거)
ADD_A = [("38089", 14, (0, 0), "Ricardo Vaz Tê",
          "ESPN 경기 통계 도움 1 + 아이리시 타임스 경기 기사('a delightful cross from Nakata'); TM 이 경기 골 다섯 개 모두 도움 칸 비어 있음")]
for gid, mi, (gf, ga), sc, why in ADD_A:
    raw_rows.append(("a", gid, mi, 0, gf, ga, 0, sc))
    A_STATUS.append((ldate(G[gid]), gid, str(mi), sc, "넣음(TM 밖): " + why))
cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + sum(1 for k in PK_FIX if k[0] == gid) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "nhd.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만): src/data에 아직 없는 players/*/*.js
for pth in glob.glob(os.path.join(os.path.dirname(HERE), "*", "*.js")):
    b = os.path.basename(pth)
    if os.path.dirname(pth) == HERE or "src/data/" + b in TRACKED: continue
    try: P, oe, om = load_js(pth)
    except Exception: continue
    PAR[os.path.relpath(pth, os.path.dirname(os.path.dirname(HERE)))] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie",
        "yokohama", "osaka", "tokyo", "austria", "verona", "hotspur", "albion"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False   # 서로 다른 두 팀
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
        ent = (PTS.O["seasons"].get(hd.group(1)) if hd else None)
        if vp is None and ent and "skip" not in ent and not ent.get("ongoing"):
            MAPNEED.append((hd.group(1), o, lv))
        if vp is not None: v = vp
    return v

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
MANV = {}
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_nakata.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md)

def seasons_for(cid, d):
    return [season_of(d), d[:4]]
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
            lv = MAN[(k, s)]; e = MANV[(k, s)] if (k, s) in MANV else lv_value(lv, d, o)
            if (k, s) in TABLE:
                (e0, lv0), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
                if (e0, lv0) != (e, lv): TABLE_DIFF.append((o, s, e0, lv0, e, lv))
                ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e0, lv0, s); return e0, lv0
            ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, cid, season_of(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid = g["competitionId"]
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
# 1995.12.3 천황배 1회전 닛폰덴소전 골(영어 위키백과 경기 상자: 베치뉴·나쓰카·나카타 득점, 시각 미상; 일본어·영어·이탈리아어 위키백과 천황배 1995 2경기 1골).
# 시각 추정: 0~90분 안 세 골을 고르게(23·45·68분) 두고 나카타 골은 가운데(45분, 1-0에서) — 순서 미상이라 가운데 자리
_e, _lv = opp_elo(EXTRA_GAME["opp"], EXTRA_GAME["date"], "JEMP")
E.append(["g", EXTRA_GAME["opp"], _e, "dc", 45, 1, 0, 1, 0, EXTRA_GAME["date"], 0, 0, _lv, 0])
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

# ---------------------------------------------------------------- 골 대조
GC = rd("goals_check.csv")
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["minute_note"]) for r in GC if r["minute_note"]]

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
VRE = re.compile(r"Nakata|나카타")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(나카타 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("나카타 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 나카타 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
DATE_DIFF = []
import datetime as _dt
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
MIN_DIFF = []   # 같은 경기 다른 선수 자료의 출전 분과 크게 다른 경우는 동료 대조용(정보)

# ---------------------------------------------------------------- 클럽·시즌 점검
# TM 시즌 표기와 다른 경기: 1995.12.27 아시아 컵위너스컵 결승(TM 95/96, 달력 연도 클럽이라 1995)
SEASON_OK = {"3772772"}
def tm_season(s):
    return s if len(s) == 4 else s
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    so = season_of(ldate(g)); want = so if len(so) == 4 else so[2:4] + "/" + so[5:7]
    if g["gameId"] not in SEASON_OK and want != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"belnh": "벨마레 히라쓰카", "pernh": "페루자", "romnh": "로마", "parnh": "파르마", "bgnnh": "볼로냐", "fionh": "피오렌티나", "bwnh": "볼턴"}
SPELLS = []
_st = "0000"
for k_, u in CLUBS:
    SPELLS.append((k_, _st, u or "9999")); _st = u or "9999"
def per(sp):
    k_, a_, b_ = sp
    inr = lambda d: a_ <= d < b_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
def yrs(sp):
    ds = [m[0] for m in M if sp[1] <= m[0] < sp[2]]
    a_, b_ = ds[0][:4], ds[-1][:4]
    return a_ if a_ == b_ else a_ + "~" + b_
ST = [(CLUB_KO[sp[0]], yrs(sp), per(sp)) for sp in SPELLS if per(sp)[0]]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("GOAL 2nd", GC2_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_nakata.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ac2", "ac2f", "acl", "JL11", "JL12", "JAP1", "JAPC", "JASP", "ACWC", "IT1", "CIT", "SCI", "GB1", "UI", "CLQ", "CGB", "FAC", "UEFA_CIDS", "CUP_CODE", "MANUAL_TIE", "PK_FIX",
            "belnh", "pernh", "romnh", "parnh", "bgnnh", "fionh", "bwnh", "lg", "EXTRA_M", "DATE_FIX", "MIN_FIX", "ADD_A", "elsf", "elf"]:
    if re.search(r"(?<![A-Za-z0-9])" + re.escape(bad) + r"(?![A-Za-z0-9])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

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
    open(OUT_JS, "w", encoding="utf-8").write(f"const NHD_E={J(E)};\nconst NHD_M={J(M)};\nconst NHD_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "goal_minute_diffs": GOAL_MIN_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
