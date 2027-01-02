#!/usr/bin/env python3
"""이영표 (Lee Young-pyo, Transfermarkt 6156, ESPN 21675): raw/ -> leeyoungpyo.json + players/leeyoungpyo/lyp.js (판정 근거는 judgments.md)

  python3 players/leeyoungpyo/build_leeyoungpyo.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/leeyoungpyo/build_leeyoungpyo.py --debug | --stat | --ties

판보멀·베르통언 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 TM 대회 id·라운드로 정하고 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)와 대조(다르면 멈춤).
경기·출전 분은 TM 452경기(건국대 1998 FA컵 1경기는 대학 팀이라 범위 밖) + TM에 없는 2000 대한화재컵(리그컵) 3경기(K리그 데이터 포털 공식 경기기록부 선발 풀타임).
골은 TM 경기 기록(6, K리그 공식 기록·ESPN과 같은 시각). 도움은 모두 2014.8 전이라 TM 기준(빼는 유형 없음). MLS 공식 2차 도움·ESPN 단독 도움은 넣지 않음.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lyp.js")
OUT_JSON = os.path.join(HERE, "leeyoungpyo.json")
ME = "6156"
ME_KO = "이영표"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 건국대(amateur) 1998-11-18 FA컵 제외
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv") if r["other_leg"].strip()}   # UEFA 두 경기(TM 경기 정보에 합산 칸이 없는 경기)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 시간대). 고친 날짜(raw/date_source_diffs.csv, judgments.md 2절):
DATE_FIX = {
    "38103": "2006-04-30",    # 토트넘-볼턴: thfcdb·Spurs Odyssey(30.04.06)·RTÉ·en.wiki 본문·동료 파일 jdf·rkn·mck·len 4월 30일(일). TM 29일
    "55610": "2006-12-17",    # 맨시티 원정: ESPN·en.wiki·jdf·brb 12-17. TM 하루 이름
    "55663": "2007-01-14",    # 뉴캐슬: ESPN·en.wiki·jdf·rkn·brb·len 01-14
    "55693": "2007-02-04",    # 맨유 원정: ESPN·en.wiki·동료 파일 13개 02-04
    "1169349": "2012-03-10",  # 몬트리올전(MLS 데뷔): TM 시각 없음(중부유럽 자정 자리표시) 03-11; ESPN·en.wiki·구단 03-10
    "2210969": "2012-05-23",  # 캐나디안 챔피언십 결승 2차전 토론토 원정: TM 자리표시 05-26; en.wiki 시즌 경기 상자 5월 23일 17:00 PDT
    "2312499": "2013-04-27",  # 댈러스전: TM 자리표시 04-28; ESPN·en.wiki 04-27
    "2368328": "2013-10-19",  # 콜로라도 원정: TM 자리표시 10-20; ESPN·en.wiki 10-19
}
MIN_FIX = {}
# 출전 분은 모두 TM. 2000 정규리그 무승부(승부차기) 3경기는 연장 없이 승부차기라 90(TM·포털 같음). 2000-11-15 챔피언결정전 2차전·2001-04-14 리그컵 전남 원정 120,
# 2001-04-11 리그컵 포항전 골든골 104(포털 연장 전반 14분에 종료). 2011-04-05 알자지라전(TM 풀타임, ESPN 46분 교체)·2011-05-24 알이티하드 원정(TM 66, ESPN 62)·
# 2003-05-25 위트레흐트전(TM 87분 교체, ESPN 교체 없음)은 TM.
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# TM에 없는 경기(경기 단위 근거): 2000 대한화재컵(K리그 리그컵) A조 3경기 — K리그 데이터 포털 공식 경기기록부 선발·교체 칸 빈칸(풀타임)
MANUAL_M = [("2000-03-19", "Pohang Steelers", "dc", 90),           # 포항 원정 1-0 승(이동국 자료 같은 경기 dc 90분)
            ("2000-03-25", "Jeonbuk Hyundai Motors", "dc", 120),   # 홈(진주) 2-2, 연장 전후반 뒤 승부차기 → 120
            ("2000-04-29", "Jeonbuk Hyundai Motors", "dc", 90)]    # 전북 원정 1-2 패

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"RSK1", "NL1", "GB1", "L1", "SA1", "MLS1"}
CUP_CODE = {
    # 한국 FA컵(TM 라운드): 2001 8강 대전, 2002 1라운드(4라운드 표기) 울산 미포조선
    "3383005": "dk", "3382994": "dc",
    # KNVB컵
    "1154031": "dk", "1154034": "dsf", "1153719": "dc", "1153730": "dk",
    "1153157": "dc", "1153168": "dk", "1153169": "dsf", "1153171": "df",
    # UEFA컵: 1라운드 = 유로파 예선, 2007-08 조별, 3라운드·16강·8강 = 유로파 토너먼트
    "986217": "elk", "986233": "elk", "986245": "elk", "986253": "elk", "986260": "elk", "986264": "elk",
    "66074": "elq", "66658": "elk", "67380": "elk", "67669": "elk",
    "84504": "elq", "85469": "elg", "85485": "elg", "87755": "elg", "88161": "elg", "89586": "elk",
    "923759": "elq", "926463": "elq",
    # 잉글랜드 리그컵: 2라운드·16강(4라운드) dc, 8강(5라운드) dk, 준결승 dsf / FA컵: 3~5라운드 dc, 6라운드·재경기 dk
    "2524602": "dc", "1161368": "dc", "947048": "dc", "947050": "dk", "947054": "dsf", "947055": "dsf",
    "66771": "dc", "66824": "dc", "66841": "dc", "67382": "dk", "67531": "dk", "88452": "dc", "88672": "dc",
    # 사우디 왕세자컵: 16강 dc, 8강 dk, 준결승 dsf, 결승 df
    "2573606": "dc", "2573615": "dk", "2573618": "dsf", "2573619": "df", "1092118": "dk", "1092122": "dsf", "1092124": "df",
    # 사우디 킹스컵(챔피언스컵): 8강 dk, 준결승 dsf, 결승 df, 3·4위전 dk(판니스텔로이 KNVB컵 3·4위전 선례: 국내컵 8강 이후 단판)
    "2577822": "dk", "2577826": "dsf", "2577828": "dsf", "2577830": "df",
    "2577831": "dk", "2577835": "dk", "2577839": "dsf", "2577841": "dsf", "4034168": "dk",
    # AFC 챔스 2010·2011: 조별·16강 acl, 8강 aclk, 준결승 aclsf / 아시안 클럽 챔피언십 2001-02: 8강 조별 acl, 준결승 aclsf, 결승 aclf
    "1024941": "aclk", "1028767": "aclk", "1055309": "aclsf", "1055311": "aclsf",
    "3532932": "acl", "3532934": "acl", "3532936": "acl", "3532938": "aclsf", "3532940": "aclf",
}
def comp_of(g):
    cid, gd, gid = g["competitionId"], int(g["gameDay"]), g["gameId"]
    if cid in LEAGUE: return "lg"
    if gid in CUP_CODE: return CUP_CODE[gid]
    if cid == "KREL": return "mlpf"                          # 2000 K리그 챔피언결정전(두 경기) = 리그 플레이오프 결승(기성용·이청용 선례)
    if cid == "KLCP": return "dc"                            # 2001 아디다스컵 A조(조별 = 리그식, 김주찬·이청용 선례)
    if cid == "NLSC": return "df"                            # 요한 크라위프 스할
    if cid == "CLQ": return "clq"
    if cid == "CL": return {1: "clg", 2: "clg", 3: "clg", 4: "clg", 5: "clg", 6: "clg", 7: "cl16", 8: "cl16", 9: "clk", 10: "clk", 11: "clsf", 12: "clsf"}[gd]
    if cid == "DFB": return "dc"                             # 2라운드·16강
    if cid == "AFCL": return "acl"                           # 조별·16강(단판)
    if cid == "CAN": return "df"                             # 캐나디안 챔피언십 결승 두 경기
    if cid == "POUS": return "mlp"                           # MLS 플레이오프 단판 예선 라운드
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
GROUP_GIDS = {gid for gid, g in G.items() if g["competitionId"] in ("KLCP",)} | {"3532932", "3532934", "3532936"}

def is_leg(gid):
    """두 경기 합산 라운드: TM 경기 정보의 합산 칸 또는 같은 상대 다른 차전(조별 같은 상대 두 경기는 제외)"""
    if gid in TIES: return True
    return gid in TIES_X and comp_of(G[gid]) not in ("clg", "elg", "acl", "lg")
def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if g["gameId"] in GROUP_GIDS: return 0
    if comp_of(g) in ("clg", "elg") or (g["competitionId"] == "AFCL" and comp_of(g) == "acl" and int(g["gameDay"]) <= 6): return 0
    if is_leg(g["gameId"]): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장) — 당시 UEFA 대회 두 경기 모두 원정 다득점·연장"""
    if cid in ("CL", "CLQ", "UEFA"): return (1, 1)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def tie_of(gid):
    if not is_leg(gid): return None
    g = G[gid]; s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if gid not in TIES:
        m = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", TIES_X[gid]["other_leg"])
        if ldate(g) < m.group(2): return [1, 1 if s == "h" else 0, 0, 0, ag, et]
        return [2, 1 if s == "h" else 0, int(m.group(3)), int(m.group(4)), ag, et]
    t = TIES[gid]
    if not t["firstLegScore"]: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    j = json.loads(t["firstLegScore"]); club = g["clubId"]
    ours, theirs = (j["home"], j["away"]) if j["homeClubId"] == club else (j["away"], j["home"])
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# 같은 경기 다른 선수 자료의 출전 행 대회 코드와 대조(날짜가 같고 오탐 표시가 없는 행)
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    gid = r["lyp_gameId"]
    if gid in G and r["other_date"] == ldate(G[gid]) and not r["flag"]: _OC[gid].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
for d, o, c, mi in MANUAL_M: M.append([d, o, c, mi])
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = str(s).strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# 골 시각: TM 그대로(K리그 3골은 공식 기록부, 2010 AFC 챔스·2012 MLS 골은 ESPN과 같은 분). 고친 시각 없음.
GOAL_FIX = {}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["minute"])] = r
A_CHECK = {}   # 개별 판정이 필요한 TM 도움 없음(모두 넣음)
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = f"{gid}|{mins(mstr)[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, mstr, e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if e["penalty"] == "1" or e["api_actionId"] == "204": return "PK 골(도움 유형 " + (t or "빈칸") + ") — PK 관련 칸이라 도움 아님"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, mstr)) or {}
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 등급 " + (s.get("grade") or "?") + ", 두 번째 출처: " + ((s.get("kleague_portal") or s.get("espn") or s.get("official_or_article") or "")[:80] or "없음")))
    return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    # 같은 분 골 순서는 골 뒤 스코어 합으로(TM 목록 순서가 바뀐 경기: 2004-02-21 헤이렌베인 45분)
    for e in sorted(EVS[gid], key=lambda e: (mins(tm_min(e))[0], sum(map(int, e["score_home_away_after"].split("-"))))):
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
            fx = GOAL_FIX.get((gid, tm_min(e)))
            if fx:
                judg.append(("골 시각 고침", ldate(g), opp(g), tm_min(e), fx)); mi, dm = fx
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

# TM 밖 도움 후보(넣지 않음, judgments.md 4절)
NOT_ADDED_A = [
    ("2005-12-18", "Middlesbrough FC", 25, "로비 킨 골: ESPN 선수 통계만 도움 1 — thfcdb·Irish Times는 이영표 크로스를 골키퍼 슈워처가 놓친 뒤 킨이 빈 골문에 넣은 골(골키퍼 실책 뒤 흐른 공), TM 도움 없음"),
    ("2013-03-02", "Toronto FC", 59, "코피 골: 구단 기록 득점 요약의 두 번째 도움(1차 도움 고바야시, TM·ESPN 고바야시 도움)"),
    ("2013-06-08", "Seattle Sounders FC", 10, "카밀루 골: 구단 기록 두 번째 도움(1차 도움 테이버트, ESPN 테이버트)"),
    ("2013-07-20", "Los Angeles Galaxy", 19, "카밀루 골: 구단 경기 예고 기사의 '세 번째 도움'(MLS 집계, 두 번째 도움 포함) — ESPN 1차 도움 테이버트, TM 도움 없음"),
    ("2013-10-09", "Seattle Sounders FC", 42, "마네 골: 구단 기록 두 번째 도움(1차 도움 카밀루, ESPN 카밀루)"),
]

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "lyp.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "madrid", "munich", "manchester",
        "al", "sfc", "hyundai", "samsung", "los", "angeles", "san"}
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
exec(open(os.path.join(HERE, "man_leeyoungpyo.py"), encoding="utf-8").read())

CLUBS = [("anylyp", "2003-01-01"), ("psvlyp", "2005-09-01"), ("totlyp", "2008-07-01"), ("bvblyp", "2009-07-01"), ("hillyp", "2012-01-01"), ("vanlyp", None)]
TM_CLUB = {"6500": "anylyp", "383": "psvlyp", "148": "totlyp", "16": "bvblyp", "1114": "hillyp", "6321": "vanlyp"}
CAL = {"anylyp", "vanlyp"}   # K리그·MLS = 달력 연도 시즌
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d): return d[:4] if club_of(d) in CAL else eu(d)
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in (season_of(d), eu(d), d[:4]):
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
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout", "golden_goal") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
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

# ---------------------------------------------------------------- 두 번째 출처 골 대조(raw/goals_check.csv)
GC = rd("goals_check.csv")
KL_N = sum(1 for r in GC if "K리그 포털" in r["second_sources"])
ESPN_N = sum(1 for r in GC if "ESPN" in r["second_sources"])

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
VRE = re.compile(r"Young-pyo Lee|Lee Young-pyo|이영표", re.I)
G_DATES = {m[0] for m in M}
for b, (oe, om) in OTHERS.items():
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(이영표 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("이영표 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
            for d0, o0, mi0, why0 in NOT_ADDED_A:
                if x[9] == d0 and abs(x[4] - mi0) <= 3 and same_team(x[1], o0):
                    CROSS.append(("넣지 않은 도움 후보의 타인 골", b, x[9], x[4], x[13] if len(x) > 13 else ""))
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

# ---------------------------------------------------------------- 클럽·시즌 점검
for g in GAMES:
    d = ldate(g)
    if club_of(d) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
    s = season_of(d); tms = g["season"]
    if club_of(d) in CAL:
        if g["competitionId"] == "ACCS": continue            # 아시안 클럽 챔피언십 2001-02(2002.2·4 경기 = 2002 시즌)
        if s != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + d)
    elif g["competitionId"] != "AFCL" and s[2:4] + "/" + s[5:7] != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + d)
CLUB_KO = {"anylyp": "안양 LG", "psvlyp": "PSV", "totlyp": "토트넘", "bvblyp": "도르트문트", "hillyp": "알힐랄", "vanlyp": "밴쿠버"}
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
ST = [(CLUB_KO[sp[0]], yrs(sp), per(sp)) for sp in SPELLS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "KL", KL_N, "ESPN", ESPN_N, "COMP_CHECK", COMP_CHECK)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common(25))
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_leeyoungpyo.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "elsf", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf",
            "acl", "aclk", "aclsf", "aclf", "mlp", "mlpf", "RSK1", "KREL", "KLCP", "RKPO", "ACCS", "AFCL", "SAUP", "SAKC", "CAN", "POUS", "CGB", "FAC", "DFB", "NLP", "NLSC", "CLQ",
            "anylyp", "psvlyp", "totlyp", "bvblyp", "hillyp", "vanlyp"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LYP_E={J(E)};\nconst LYP_M={J(M)};\nconst LYP_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "not_added_assists": NOT_ADDED_A, "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
