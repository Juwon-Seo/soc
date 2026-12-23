#!/usr/bin/env python3
"""오노 신지 (小野伸二, Transfermarkt 4379): raw/ -> onoshinji.json + players/onoshinji/sjo.js (판정 근거는 judgments.md)

  python3 players/onoshinji/build_onoshinji.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/onoshinji/build_onoshinji.py --debug | --stat | --ties

살가도 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 경기별 지정(comp_of·CUP_CODE)이고, 같은 경기 다른 선수 자료의 코드와 다르면 멈춤.
범위: Transfermarkt 1군 클럽 공식 경기 600경기 + Transfermarkt에 명단이 없는 우라와 일왕배 5경기(구단 공식 시즌 표, raw/urawa_emperors_cup_extra.csv).
도움은 2014.8 전 Transfermarkt(선례), 그 뒤는 두 번째 출처 확인(assists: A_CHECK).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "sjo.js")
OUT_JSON = os.path.join(HERE, "onoshinji.json")
ME = "4379"
ME_KO = "오노 신지"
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
# 날짜: TM date_local(경기장 나라 시간대로 바꾼 현지 날짜, 중부유럽 자정 자리표시 100경기는 하루 뒤 현지 날짜 — raw/date_source_diffs.csv). 더 고친 경기 없음.
DATE_FIX = {}
# 출전 분: TM 기준. 2분 넘게 다르거나 공식 기록이 확인된 5경기만 고침(1분 차이는 TM 그대로).
MIN_FIX = {
    "27512": 45,     # 2004.9.16 UEFA컵 오드 원정: UEFA 공식 기록·ESPN 46분(후반 시작) 투입, TM 62분 투입(28분)
    "3134122": 75,   # 2006.12.23 일왕배 8강 이와타: 일본축구협회 공식 기록·우라와 공식 표 75분 아웃, TM 74
    "1081250": 67,   # 2011.4.23 후쿠오카: J리그 공식·soccer-db 67분 아웃, TM 57
    "2554248": 25,   # 2015.8.15 오카야마: J리그 공식 65분 투입·soccer-db 25분, TM은 출전 분 빈칸
    "2659013": 24,   # 2016.5.3 가나자와: J리그 공식 66분 투입·soccer-db 24분, TM 69분 투입(21분)
}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {"Beijing Chengfeng": "Guizhou Renhe", "Sony Sendai (–2024)": "Sony Sendai"}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
def _wraw(n): return set(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).split())
_WSTOP = {"manchester", "olympique", "fc", "sc", "fcs", "ca", "club", "atletico", "cd", "barcelona", "rcd", "de", "ud", "cf", "afc", "real"}
def _same_opp(a, b):
    wa, wb = _wraw(a) - _WSTOP, _wraw(b) - _WSTOP
    if wa and wb: return bool(wa & wb)
    return _wraw(a) == _wraw(b)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["gameId"])
    if not g or r["other_date"] != ldate(g): continue
    if r["relation"].startswith("동료") and not _same_opp(r["other_opponent"], r["opponent"]): continue
    if r["relation"].startswith("상대") and not _same_opp(r["other_opponent"], g["club"]): continue
    _OC[r["gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v} {ldate(G[gid])} {opp(G[gid])}")
LEAGUE = {"JL11", "JL12", "JAP1", "JAP2", "NL1", "L1", "AUS1"}   # J리그 스테이지제·J1·J2, 에레디비시, 분데스리가, A리그 정규시즌
SUPER = {"JASP", "USC"}   # 제록스 슈퍼컵·UEFA 슈퍼컵 = 국내컵 결승 비중
FIX_COMP = {"CL": "clg", "CLQ": "clq", "KLUB": "cwc", "DFB": "dc"}
CUP_CODE = {
    # 일왕배(4회전·16강까지 / 8강 / 4강 / 결승)
    "3135543": "dc", "3134126": "dc", "3134122": "dk", "3134120": "dsf", "3134119": "df",
    "1173945": "dc", "1173932": "dc", "1173925": "dk", "1173922": "dsf", "1173920": "df",
    "1169577": "dc", "1174388": "dk",
    # J리그컵 토너먼트(2001 2회전은 16강, 2007·2010 8강·4강)
    "1134420": "dk", "1134179": "dk", "1025075": "dk", "1053161": "dsf",
    # KNVB컵(4라운드·16강 / 8강 / 4강)
    "1154242": "dc", "1154245": "dk", "1154028": "dc", "1154035": "dsf", "1153724": "dc", "1153167": "dk", "1153169": "dsf",
    # UEFA컵: 1라운드 예선 비중, 2라운드 뒤 토너먼트, 2004-05 조별
    "953343": "elk", "953344": "elk", "1173391": "elk", "1173392": "elk", "1173401": "elk", "1173402": "elk", "990501": "elsf", "990504": "elf",
    "100": "elq", "148": "elq", "242": "elk", "986205": "elk", "27512": "elq", "27922": "elq",
    "30167": "elg", "30179": "elg", "30740": "elg", "30858": "elk", "30997": "elk", "38733": "elq",
    # AFC 챔피언스리그 토너먼트, A리그 파이널 시리즈
    "1018739": "aclk", "1018743": "aclk", "2455180": "aclk", "2455184": "aclk",
    "2309692": "mlpsf", "2312270": "mlpf", "2454141": "mlpsf", "2455733": "mlpf",
}
GROUP = {"2753422", "2835904"}   # J리그컵 조별 경기 가운데 골·도움이 있는 경기(리그식)
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    if cid in FIX_COMP: return FIX_COMP[cid]
    if cid in ("JAPC", "JEMP"): return "dc"   # J리그컵 조별·초반 라운드·플레이오프, 일왕배 16강까지
    if cid == "AFCL": return "acl"
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g) + " " + opp(g) + " " + g["gameDay"])
CUP_CHECK = [(gid, ldate(G[gid]), opp(G[gid]), comp_of(G[gid]), next(iter(v))) for gid, v in _OC.items() if comp_of(G[gid]) != next(iter(v))]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
MANUAL_TIE = {   # TM 경기 기록에 차전 정보가 없는 두 경기 합산 가운데 골·도움이 있는 경기(raw/tm_two_leg_ties_extra.csv): (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대))
    "2753873": (1, "2001-06-20", None),       # J리그컵 2001 2회전(16강) 감바 원정 1차전
    "2753864": (2, "2001-06-13", (3, 1)),     # 같은 대회 2차전 홈
    "953343": (1, "2001-12-06", None),        # UEFA컵 3라운드 프라이부르크 홈 1차전
    "1160225": (1, "2002-08-27", None),       # 챔스 예선 3라운드 페네르바흐체 홈 1차전
    "1160239": (2, "2002-08-13", (1, 0)),     # 같은 대회 원정 2차전
    "27512": (1, "2004-09-30", None),         # UEFA컵 1라운드 오드 원정 1차전
    "1092372": (2, "2011-06-05", (0, 1)),     # J리그컵 2011 1회전 고후 홈 2차전: 1차전 원정 0-1(영어 위키백과 2011 J리그컵)
}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "acl"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("JAPC", "AFCL"): return (1, 1)   # J리그컵(나카무라·오카자키 선례)·AFC 챔피언스리그: 원정 다득점·연장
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
    od, sc = other_leg(gid)
    ours, theirs = sc or (0, 0)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 우라와(1998~2001) → 페예노르트(2001.8~2006.1) → 우라와 복귀 → 보훔(2008.2~2009.12) → 시미즈(2010~2012.7) → 웨스턴 시드니(2012.10~2014.5) → 삿포로(2014.7~2019) → 류큐(2019.8~2020) → 삿포로 복귀(2021~2023)
CLUBS = [("uraon", "2001-08-01"), ("feyon", "2006-02-01"), ("uraon", "2008-01-15"), ("bocon", "2010-02-01"), ("shion", "2012-09-01"), ("wswon", "2014-06-15"),
         ("sapon", "2019-08-10"), ("ryuon", "2021-01-15"), ("sapon", None)]
TM_CLUB = {"828": "uraon", "234": "feyon", "80": "bocon", "1062": "shion", "36100": "wswon", "16032": "sapon", "23569": "ryuon"}
CAL = {"uraon", "shion", "sapon", "ryuon"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    # 일본 클럽은 달력 연도(1월 1일 일왕배 결승은 앞 해), 페예노르트·보훔·웨스턴 시드니는 8월 1일 기준
    if club_of(d) in CAL: return str(int(d[:4]) - (1 if d[5:7] == "01" else 0))
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX[g["gameId"]] if g["gameId"] in MIN_FIX else int(g["playedMinutes"])])
# Transfermarkt에 명단이 없는 우라와 일왕배 5경기(구단 공식 시즌 표에 경기별 출전 분·교체·골)
EXTRA_COMP = {"1998-12-20": "dc", "1998-12-23": "dk", "1999-12-12": "dc", "1999-12-19": "dc", "2000-12-10": "dc"}
EXTRA_M = [[r["date"], r["opponent"], EXTRA_COMP[r["date"]], int(r["minutes"])] for r in rd("urawa_emperors_cup_extra.csv")]
if len(EXTRA_M) != 5: sys.exit("추가 경기 수")
M += EXTRA_M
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

# 골 시각은 TM 기준. 고친 것 1개(다른 출처 셋이 같은 값):
# 골 시각은 TM 기준(같은 경기 다른 선수 자료와도 같음). 고친 것 없음 — 차이는 설명에 적음.
EV_MIN_FIX = {   # J리그 공식 기록 분(박지성·나카무라 선례), 2004.9.16은 UEFA·ESPN·위키백과 74분
    ("3011017", "65", ME): "64", ("3011113", "71", ME): "70", ("3011125", "21", ME): "20", ("3011149", "2", ME): "1",
    ("3011162", "18", ME): "17", ("3011183", "55", ME): "54", ("3011206", "12", ME): "11",
    ("1058533", "2", ME): "1", ("1058533", "29", ME): "28",
    ("27512", "76", ME): "74",
    # 2000년 J2리그 동료 골(오노 도움): J리그 공식 분(TM은 1분 늦음)
    ("3011007", "31", "250770"): "30", ("3011015", "64", "79371"): "63", ("3011214", "114", "250770"): "113",
}
PK_FIX = {("1018720", "10", ME): 1,   # 2007.5.9 페르식 원정: ESPN·RSSSF·영어 위키백과 PK, TM은 PK 표시 없음
          ("1174388", "23", ME): 1}   # 2011.12.24 일왕배 8강 세레소 원정: 일본축구협회 공식 기록 득점 경과 'PK 18 오른발', TM은 PK 표시 없음
GOAL_EXCL = {("1173920", "59"): "2011.1.1 일왕배 결승 가시마전 59분: 일본축구협회 공식 기록 득점자 18 욘센(경과 30 오노 → 16 크로스 → 18), 일본어·영어 위키백과·soccer-db 욘센"}
EXTRA_G = [("2000-12-10", 60, 1, 0)]   # 가와사키 원정(2-0 승) 둘째 골, 시각 추정(90분을 두 골로 고르게 나눔)
A_CHECK = {}   # 개별 판정(judgments.md): key "현지 날짜|분" -> (넣음 여부, 근거)
exec(open(os.path.join(HERE, "acheck_onoshinji.py"), encoding="utf-8").read())
# TM에 사발레타 도움 행이 없는 도움(출처 2곳 이상 + 경기 기사): (gameId, TM 골 시각) -> 근거
ADD_A = {
    # 1998~2001 우라와(TM에 도움 자료 없음): 당시 기사·칼럼에 오노의 도움으로 적힌 골. 대부분 단일 출처(사용자 결정으로 이 시기만 허용, raw/urawa_assist_research.csv)
    ("2919320", "20"): "세이오 준 칼럼(오노의 스루패스로 후쿠다 두 골), 오노 본인 Number·soccermama 인터뷰는 이 경기 1개만 말함",
    ("2919320", "25"): "세이오 준 칼럼(위와 같음)",
    ("3011007", "31"): "FOOTBALL ZONE 가와노 다다시(오노의 오른쪽 크로스를 아베 발리)",
    ("3011015", "64"): "Japan Times 2000.3.20(오노 코너킥, 우치다테 헤딩)",
    ("3011214", "114"): "Japan Times 2000.11.14(오노의 짧은 프리킥, 아베의 슈팅이 살짝 굴절)",
    ("2933703", "83"): "우라와 구단 공식 칼럼(오노의 스루패스)",
    ("2933798", "66"): "FOOTBALL ZONE 가와노 다다시(오노의 왼쪽 크로스)",
    ("2933798", "78"): "FOOTBALL ZONE 가와노 다다시(오노의 패스)",
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    s = SEC.get((G[gid]["date_local"], e["minute"].strip())) or {}
    if d >= GAP: sys.exit("2014.8 이후 도움 없음 — 판정 필요 " + k)
    src = "; ".join(x for x in [s.get("espn_keyevent", "") and "ESPN " + s["espn_keyevent"], s.get("second_sources", "")] if x)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src[:90] or "두 번째 출처 없음"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) or (gid, tm_min(e)) in ADD_A for e in EVS[gid]): continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        add_a = (gid, tm_min(e)) in ADD_A
        if add_a:
            if e["assist_id"] == ME: sys.exit("ADD_A인데 TM 도움 있음 " + gid)
            is_a = True
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            if add_a:
                A_STATUS.append((ldate(g), gid, tm_min(e), e["scorer"], "넣음(TM 밖): " + ADD_A[(gid, tm_min(e))])); why = None
            else:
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "sjo.js") or "src/data/" + b not in TRACKED: continue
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
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie"}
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
            ent = PTS.O["seasons"].get(hd.group(1)) if hd else None
            if vp is None and ent and "skip" not in ent and not ent.get("ongoing"):
                MAPNEED.append((hd.group(1), o, lv))
        if vp is not None: v = vp
    return v

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
MANV = {}   # 리그 모형 밖(라벨 해석 안 됨) 상대의 손 값
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_onoshinji.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    return [season_of(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SAME_BAD = set()
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(cid, d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = MANV[(k, s)] if (k, s) in MANV else lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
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
for d, mi, gf, ga in EXTRA_G:
    m = next(m for m in EXTRA_M if m[0] == d)
    elo, lv = opp_elo(m[1], d, "JEMP")
    E.append(["g", m[1], elo, m[2], mi, gf, ga, 1, 0, d, 0, 0, lv, 0])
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
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["minute_diff"]) for r in GC if r["minute_diff"]]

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
VRE = re.compile(r"Shinji Ono$|^Ono$|오노 신지")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(콜 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("콜 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 콜 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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

# ---------------------------------------------------------------- 클럽·시즌 점검
SEASON_OK = {"991934"}   # 클럽 월드컵 2007은 TM 시즌 표기가 07/08, 우라와는 달력 연도(2007)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if "/" in g["season"] and g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"uraon": "우라와 레즈", "feyon": "페예노르트", "bocon": "보훔", "shion": "시미즈 에스펄스", "wswon": "웨스턴 시드니 원더러스", "sapon": "콘사도레 삿포로", "ryuon": "류큐"}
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
exec(open(os.path.join(HERE, "note_onoshinji.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "EL", "CL", "C1", "SCC", "GB1", "L1", "CGB", "FAC", "GBCS", "DFB", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK",
            "uraon", "feyon", "bocon", "shion", "wswon", "sapon", "ryuon", "lg", "JAP1", "JAP2", "JAPC", "JEMP", "acl", "aclk", "mlp", "mlpsf", "mlpf", "EXTRA_M", "DATE_FIX", "ADD_A", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const SJO_E={J(E)};\nconst SJO_M={J(M)};\nconst SJO_NOTE={J(NOTE)};\n")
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
