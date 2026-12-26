#!/usr/bin/env python3
"""헨리크 미키타리안 (Henrikh Mkhitaryan, Transfermarkt 55735): raw/ -> mkhitaryan.json + players/mkhitaryan/mkh.js (판정 근거는 judgments.md)

  python3 players/mkhitaryan/build_mkhitaryan.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/mkhitaryan/build_mkhitaryan.py --debug | --stat | --ties

오코차 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 780경기(퓨니크·메탈루르흐 도네츠크·샤흐타르·도르트문트·맨유·아스널·로마·인테르)
+ TM에 없는 퓨니크 경기 중 RSSSF 득점 기록(그 경기 골)·결승 라인업이 있는 11경기(90분 추정, EXTRA).
골은 TM 경기 기록 + ESPN·UEFA·영어 위키 경기 상자·RSSSF(raw/goals_check.csv).
도움: 2014.8 전은 TM(선례), 뒤는 TM + ESPN keyEvent/해설 또는 UEFA 경기 기록 도움자. PK 유도·슈팅 리바운드·자책골 유도 제외.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "mkh.js")
OUT_JSON = os.path.join(HERE, "mkhitaryan.json")
ME = "55735"
ME_KO = "헨리크 미키타리안"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_SENIOR = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
GAMES = ALL_SENIOR
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
# 같은 분 골 순서: 골 뒤 스코어 합 순
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0), sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 고친 것 없음.
#  - 2012.7.10 우크라이나 수퍼컵(TM 중부유럽 자정 자리표시): en.wiki 2012-13 샤흐타르 시즌 문서 "10 July 2012"와 같아 그대로.
#  - 2012.9.23 우크라이나컵 디나모 키이우 원정: en.wiki 시즌 상자 22일, TM·같은 경기 동료 자료(fnh·wln) 23일 → 23일.
DATE_FIX = {}
MIN_FIX = {}   # 연장 17경기 모두 TM 값이 교체·연장 기록과 맞음(raw/extra_time_check.csv)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = g["opponent"] if isinstance(g, dict) else g
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*-\s*\d{4}\s*\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\)", "", o).strip()
    o = re.sub(r"\s*\(-\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["mkhitaryan_gameId"])
    if g and r["other_date"] in (r["mkhitaryan_date"], ldate(g)): _OC[r["mkhitaryan_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"ARM1", "UKR1", "L1", "GB1", "IT1"}
SUPER = {"ARSC", "UKRS"}   # 아르메니아·우크라이나 수퍼컵 = 국내컵 결승 비중(다른 선수 자료의 우크라이나 수퍼컵 2011 df와 같음)
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·RSSSF·위키백과.
CUP_CODE = {
    # 챔스 예선(퓨니크): 2007 1차 예선 데리 시티 2경기, 2차 예선 2차전 샤흐타르, 2008 1차 예선 아노르토시스 2경기
    "2538407": "clq", "2538448": "clq", "81090": "clq", "915275": "clq", "915419": "clq",
    # 아르메니아컵 2008: 16강 파타니 2경기, 8강 간자사르 2경기(2차전 승부차기), 준결승 아라라트 2경기(RSSSF armecup08)
    "3846246": "dc", "3846247": "dc", "3640190": "dk", "3640194": "dk", "3640188": "dsf", "3640186": "dsf",
    # 유로파 예선 2009-10(메탈루르흐): 2차 예선 파르티잔 민스크 2경기, 플레이오프 아우스트리아 빈 2경기
    "956589": "elq", "957048": "elq", "966516": "elq", "967136": "elq",
    # 우크라이나컵: 2009-10 결승 타브리야(연장), 2010-11 준결승 드니프로, 2011-12 8강 메탈루르흐 자포리자·결승 메탈루르흐 도네츠크(연장),
    # 2012-13 16강 호베를라·준결승 세바스토폴(TM 라운드 7 = 결승, 6 = 준결승, 5 = 8강, 4 = 16강 — 같은 컵 다른 경기의 다른 선수 자료 코드와 같은 규칙)
    "1005326": "df", "1066181": "dsf", "1192978": "dk", "2209874": "df", "2266367": "dc", "2312720": "dsf",
    # 유로파 2017-18 32강 2차전 외스테르순드(1차전은 다른 선수 자료 코드)
    "2982102": "elk",
    # 코파 이탈리아 2021-22 16강 레체
    "3730148": "dc",
}
GROUP = set()
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "ECLQ", "UCOL"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만 필요). 다른 차전 스코어는 TM 일정(raw/tm_two_leg_ties_extra.csv)·UEFA.
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
    "956589": (1, "2009-07-23", (0, 0)),    # 유로파 예선 파르티잔 민스크 홈 1차전(2차전 원정 2-1)
    "957048": (2, "2009-07-16", (3, 0)),    # 같은 대진 원정 2차전: 1차전 홈 3-0
    "964813": (2, "2009-07-30", (2, 0)),    # 인테르블록 원정 2차전: 1차전 홈 2-0
    "967136": (2, "2009-08-20", (2, 2)),    # 아우스트리아 빈 원정 2차전(연장): 1차전 홈 2-2
    "2602881": (1, "2015-08-06", (0, 0)),   # 볼프스베르거 원정 1차전
    "2602884": (2, "2015-07-30", (1, 0)),   # 볼프스베르거 홈 2차전: 1차전 원정 1-0
    "2613522": (1, "2015-08-27", (0, 0)),   # 오드 원정 1차전
    "2613523": (2, "2015-08-20", (4, 3)),   # 오드 홈 2차전: 1차전 원정 4-3
    "3645041": (1, "2021-08-26", (0, 0)),   # 컨퍼런스 예선 트라브존스포르 원정 1차전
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
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA 대회: 2020-21까지 원정 다득점(연장 포함)
    if cid == "ARPO": return (1, 1)      # 아르메니아컵 두 경기 합산: 원정 다득점·연장(2008 8강 0-0·0-0 승부차기)
    if cid == "CGB": return (1, 1)       # 잉글랜드 리그컵 준결승: 2017-18까지 원정 다득점·연장
    if cid == "CIT": return (0, 1) if d >= "2021-07-01" else (1, 1)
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
# 퓨니크(2006~2009.6) → 메탈루르흐 도네츠크(2009.7~2010.8) → 샤흐타르(2010.8~2013) → 도르트문트(2013~2016) → 맨유(2016~2018.1)
# → 아스널(2018.1~2019.9) → 로마(2019.9~2022, 첫 시즌 임대) → 인테르(2022.7~)
CLUBS = [("pyumk", "2009-07-01"), ("mdomk", "2010-09-01"), ("shamk", "2013-07-01"), ("bvbmk", "2016-07-01"), ("mnumk", "2018-01-20"),
         ("arsmk", "2019-09-02"), ("rommk", "2022-07-01"), ("intmk", None)]
TM_CLUB = {"10301": "pyumk", "2783": "mdomk", "660": "shamk", "16": "bvbmk", "985": "mnumk", "11": "arsmk", "12": "rommk", "46": "intmk"}
CAL = {"pyumk"}             # 아르메니아 리그 = 달력 연도 시즌(2006~2009)
JUL1 = {"mdomk", "shamk"}   # 우크라이나: 7월 초 리그 개막·수퍼컵(2010.7.9 마리우폴전, 2011.7.5 수퍼컵)이 새 시즌(다른 샤흐타르 선수 자료와 같음)
JUL10 = {"bvbmk"}           # 도르트문트: 2015.7.30 유로파 예선이 2015-16(다른 도르트문트 선수 자료와 같음)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c in CAL: return d[:4]
    if c in JUL1: s_ = int(d[:4]) if d[5:] >= "07-01" else int(d[:4]) - 1; return f"{s_}-{str(s_ + 1)[2:]}"
    if c in JUL10: s_ = int(d[:4]) if d[5:] >= "07-10" else int(d[:4]) - 1; return f"{s_}-{str(s_ + 1)[2:]}"
    if "2020-08-01" <= d < "2020-09-01": return "2019-20"
    return eu(d, 8)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 퓨니크 경기(raw/pyunik_domestic.csv addition_candidate, RSSSF arme06·arme07·armecup09):
# 그 경기 골(RSSSF 득점자) 또는 결승 라인업이 있는 경기만, 출전 분은 90분 추정. 골 전 스코어는 RSSSF 득점 순서.
# (날짜, 상대(TM 표기), 대회, [(분, 추가시간 표기, 골 전 우리, 골 전 상대)], 두 경기 합산, 단판, 근거)
EXTRA = [
    ("2006-09-19", "FC Shirak Gyumri", "lg", [(18, 0, 1, 0)], None, 0, "RSSSF arme06 3-1(나자리안 15, 미키타리안 18, 아베티샨 30; 날반단 75), uk.wiki '첫 선발, 18분 골'"),
    ("2007-06-14", "FC Urartu Yerevan", "lg", [(6, 0, 0, 0)], None, 0, "RSSSF arme07 5-1 바난츠(미키타리안 6, 나자리안 9; 멜리키안 11 …)"),
    ("2007-07-10", "FC Kilikia Yerevan", "lg", [(42, 0, 0, 0), (45, 0, 1, 0)], None, 0, "RSSSF arme07 2-0(미키타리안 42, 45)"),
    ("2007-09-01", "Gandzasar Kapan", "lg", [(61, 0, 0, 2)], None, 0, "RSSSF arme07 1-2(코차리안 26, 티빌라시빌리 37; 미키타리안 61)"),
    ("2007-09-18", "FC Kilikia Yerevan", "lg", [(84, 0, 1, 0)], None, 0, "RSSSF arme07 0-2 원정(페트로샨 59, 미키타리안 84)"),
    ("2007-09-23", "FC Shirak Gyumri", "lg", [(10, 0, 0, 0), (48, "45+3", 2, 1), (65, 0, 3, 1)], None, 0,
     "RSSSF arme07 1-5 원정(하차트리안 45; 미키타리안 10, 48+, 65, 예디가리안 44, 83) — '48+'는 전반 추가시간(같은 표기 '47+'를 TM은 45분 골로 적음)"),
    ("2007-10-30", "MIKA Ashtarak", "lg", [(7, 0, 0, 0)], None, 0, "RSSSF arme07 1-0(미키타리안 7)"),
    ("2007-11-04", "FC Kilikia Yerevan", "lg", [(33, 0, 0, 0), (56, 0, 1, 0)], None, 0, "RSSSF arme07 2-0(미키타리안 33, 56)"),
    ("2007-11-07", "FC Ararat Yerevan", "lg", [(74, 0, 3, 1)], None, 0, "RSSSF arme07 4-1(미나샨 17; 파차지안 21, 아베티샨 36, 므크르트치안 38, 미키타리안 74)"),
    ("2009-04-14", "FC Ulisses Yerevan (- 2016)", "dsf", [(33, 0, 1, 0)], [1, 0, 0, 0, 1, 1], 0, "RSSSF armecup09 준결승 1차전 원정 1-3(무라디안 60; 가자랸 3, 미키타리안 33, 호브세피안 50)"),
    ("2009-05-09", "FC Urartu Yerevan", "df", [(92, "90+2", 0, 0)], None, 1, "RSSSF armecup09 결승 1-0(미키타리안 90+2), 라인업 교체 표기 없음(풀타임)"),
]
for d, o, c, gl, t, k, why in EXTRA:
    if any(m[0] == d for m in M): sys.exit("추가 경기 날짜가 TM 경기와 겹침 " + d)
    M.append([d, opp(o), c, 90, 1])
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

# 골 시각은 TM 그대로(다른 출처와 차이는 judgments.md). 고친 것 없음.
EV_MIN_FIX = {}
PK_FIX = {}   # TM PK 3개 그대로. 2018.3.8 밀란전 15분 'Deflected shot'은 본인 골(TM·ESPN·UEFA 득점자 미키타리안)
GOAL_EXCL = {}

# 2014.8 이후 도움: TM + (ESPN keyEvent·해설 도움자 미키타리안 또는 UEFA 경기 기록 ASSIST 미키타리안)이면 넣음.
# 두 번째 출처가 없는 TM 단독 도움은 뺌(케디라 선례). 개별 판정: key "현지 날짜|분" -> (넣음 여부, 근거)
A_CHECK = {
    "2015-02-28|78": (True, "도르트문트 구단 경기 보고(훔멜스 롱볼을 미키타리안이 오바메양에게 찔러 줌) + FourFourTwo 경기 기사('tee up Aubameyang')"),
    "2015-10-31|9": (True, "AP 경기 기사(Reus used a good pass from Mkhitaryan) + Sports Mole·Bleacher Report(미키타리안의 낮은 크로스를 골키퍼 비트펠트가 걷어내지 못한 공을 로이스가 넣음)"),
    "2015-12-13|61": (False, "슈팅 리바운드 — 미키타리안 슈팅이 막힌 공을 후멜스가 넣음(Sports Mole·beIN 경기 기사)"),
    "2016-04-10|56": (False, "굴절 — 미키타리안 세트피스가 수비 맞고 크게 굴절돼 긴터 머리로(FourFourTwo), ESPN·UEFA 도움 없음"),
    "2024-08-30|56": (True, "Goal.com 이탈리아 경기 기사('su assist di Mkhitaryan') + Calciomercato 문자 중계(미키타리안 헤더를 튀랑이 받아 넣음) + Football Italia 도움 표기"),
}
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
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, tm_min(e)))
    if s is None: sys.exit("도움 두 번째 출처 행 없음 " + k)
    espn_ok = s["espn"].startswith("ESPN 도움 Mkhitaryan")
    uefa_ok = s["uefa_api"].startswith("UEFA ASSIST Mkhitaryan")
    src = "; ".join(x for x in ["ESPN 도움자" if espn_ok else "", "UEFA 도움자" if uefa_ok else ""] if x)
    if d >= GAP:
        if espn_ok or uefa_ok:
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + src)); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src or "TM 단독"))); return None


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
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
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

# UEFA 경기 기록에만 있는 도움 2개(2023.10.24 잘츠부르크 19분 산체스 골 — TM·ESPN은 프라테시 도움, 2025.1.29 모나코 67분 라우타로 골 — TM·ESPN 도움 없음)는 넣지 않음
cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + sum(1 for k in PK_FIX if k[0] == gid) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

EXTRA_ROWS = []   # (typ, 날짜, 상대, 대회, 분, 추가시간, 골 전 우리, 상대, pk, 단판, 합산)
for d, o, c, gl, t, k, why in EXTRA:
    for mi_, dm_, gf_, ga_ in gl:
        EXTRA_ROWS.append(("g", d, opp(o), c, mi_, dm_, gf_, ga_, 0, k, t))
    judg.append(("TM 밖 퓨니크 경기 추가(90분 추정)", d, opp(o), len(gl), why))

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "mkh.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_mkhitaryan.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
for typ, d, o, comp, mi, dm, gf, ga, pk, ko, t in EXTRA_ROWS:
    elo, lv = opp_elo(o, d, "ARM")
    row = [typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, dm, lv, 0]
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

# ---------------------------------------------------------------- 골 대조
GC = rd("goals_check.csv")
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["role"], r["tm_minute"], r["espn_commentary_minutes"], r["flag"]) for r in rd("espn_minute_check.csv") if r["flag"]]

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
VRE = re.compile(r"Mkhitaryan|미키타리안")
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
# TM 시즌 표기와 다른 경기: 퓨니크(달력 연도) 챔스 예선(TM 07/08·08/09 = 2007·2008년 경기), TM이 2009 아르메니아 리그를 '2010'으로 적음,
# 클럽 월드컵 2025(TM "2025", 날짜 기준 2024-25), 아르메니아 수퍼컵 2006(2007.5.27, TM 07/08)
SEASON_BAD = []
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    sn = season_of(ldate(g)); tms = g["season"]
    ok = (tms == sn) if len(sn) == 4 else (sn[2:4] + "/" + sn[5:7] == tms)
    if not ok: SEASON_BAD.append((g["gameId"], ldate(g), g["competitionId"], tms, sn))
_SB = collections.Counter((x[2], x[3], x[4]) for x in SEASON_BAD)
if set(_SB) - {("CLQ", "07/08", "2007"), ("CLQ", "08/09", "2008"), ("ARM1", "2010", "2009"), ("KLUB", "2025", "2024-25"), ("ARSC", "07/08", "2007")}: sys.exit("시즌 불일치 " + str(_SB))
CLUB_KO = {"pyumk": "퓨니크", "mdomk": "메탈루르흐 도네츠크", "shamk": "샤흐타르", "bvbmk": "도르트문트", "mnumk": "맨유", "arsmk": "아스널", "rommk": "로마", "intmk": "인테르"}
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
exec(open(os.path.join(HERE, "note_mkhitaryan.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "UCOL", "GB1", "GB2", "FR1", "L1", "TR1", "TRP", "TRS", "UI", "EPP", "CGB", "FAC", "FRC", "FRL", "CLQ", "SW93", "CUP_CODE", "MANUAL_TIE", "PK_FIX",
            "pyumk", "mdomk", "shamk", "bvbmk", "mnumk", "arsmk", "rommk", "intmk", "lg", "EXTRA", "ARM1", "ARPO", "ARSC", "UKR1", "UKRP", "UKRS", "IT1", "CIT", "SCI", "UCOL", "ECLQ", "KLUB", "eck", "ecsf", "ecf", "dfl", "usc", "uscf", "DATE_FIX", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const MKH_E={J(E)};\nconst MKH_M={J(M)};\nconst MKH_NOTE={J(NOTE)};\n")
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
