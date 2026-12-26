#!/usr/bin/env python3
"""설기현 (Seol Ki-hyeon, Transfermarkt 9606, ESPN 10263): raw/ -> seolkihyeon.json + players/seolkihyeon/skh.js (판정 근거는 judgments.md)

  python3 players/seolkihyeon/build_seolkihyeon.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/seolkihyeon/build_seolkihyeon.py --debug | --stat | --ties

자카 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(같은 날 다른 경기 행은 상대 이름으로 거름, 여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 419경기 전부(앤트워프·안더레흐트·울버햄프턴·레딩·풀럼·알힐랄(임대)·포항·울산·인천). TM에 없는 경기 없음.
골은 TM 경기 기록 + statarea·anderlecht-online·UEFA·soccerbase·ESPN·K리그 공식 기록·위키백과 경기 상자·기사(raw/goals_check.csv, judgments.md 3절).
도움은 TM(2014.8 전 선례; 은퇴 2014.9라 전부 해당) − 규칙상 제외 − 경기 기사 장면이 도움 아닌 것 + K리그 공식 기록과 인천 구단 경기 기사가 함께 확인한 것 + 기사로 확인한 ESPN 단독.
쇼턴전 2000.11.5 골(38분)은 앤트워프 서포터 사이트 경기 기록(antwerpsupporter.be matchfiche matchid=243: '38' Ki-Hyeon Seol', 다 실바 패스, 78분 교체)·매일신문 2000.12.18(12.16 신트트라위던전 골이 FA컵 포함 시즌 4호골 — 그 전 컵 경기는 쇼턴전과 1-3 패배 신트트라위던전뿐)로 확인.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "skh.js")
OUT_JSON = os.path.join(HERE, "seolkihyeon.json")
ME = "9606"
ME_KO = "설기현"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

# 골 시각 수정(골 순서가 바뀌므로 골 뒤 스코어를 다시 셈): (gameId, 득점자 id, TM 분) -> 새 분
# 2002.11.4 리에르스(984967): TM 설기현 9분 선제골(골 뒤 1-0) ↔ anderlecht-online 경기 기사(2002.11.4 'Lierse beat RSCA in final minute')
# '22' Schaessens 0-1, 30' Seol 1-1, 90+1' Huysegems 1-2', statarea '21 Schaessens, 30 Seol, 90 Huysegems' → 30분, 골 전 0-1
# 골 시각 고침: 2002.11.4 리에르스 — 구단 팬 사이트 경기 기사 '22분 선제 0-1, 30분 설기현 1-1'(TM 9분은 오기, 골 뒤 스코어 다시 셈)
#  2012.4.7 강원 — K리그 공식 기록 '후반 0분'(46분, TM 48분), 2012.6.23 상주 — K리그 공식 기록 '후반 48분'(90+3, TM 90+1)
EV_FIX = {("984967", ME, "9"): "30", ("1188622", ME, "48"): "46", ("1188713", ME, "90"): ("90", "3")}
FIXED_GAMES = {k[0] for k in EV_FIX}
for _k in EVS:
    for e in EVS[_k]:
        nk = (_k, e["scorer_id"], e["minute"])
        if nk in EV_FIX:
            v = EV_FIX[nk]
            if isinstance(v, tuple): e["minute"], e["addedTime"] = v
            else: e["minute"] = v
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0) + int(e["addedTime"] or 0) / 100, sum(map(int, e["score_home_away_after"].split("-")))))
for _k in FIXED_GAMES:
    c = {"home": 0, "away": 0}
    for e in EVS[_k]:
        c[e["side"]] += 1; e["score_home_away_after"] = f"{c['home']}-{c['away']}"

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). CET 자정 자리표시 10경기(2005.8.23 체스터 리그컵 — soccerbase·영어 위키 8.23, 울산 2011 9경기 — K리그 공식 기록 날짜와 같음).
DATE_FIX = {}
# 출전 분: TM 그대로, 다만
#  2009.5.14 킹스컵 3·4위전 알하즘(4883020): TM 60분 투입 30분 — RSSSF sau09 'Hilal 0-0 Hazm [aet, 5-4 pen]'(연장) → 60분
#  2014.4.9 부산(2451960): TM 교체 기록 없이 90분 — K리그 공식 기록 '후반 30분 교체 아웃' → 75분
#  2013.3.3 경남(2297479): TM 81분 투입 9분 — K리그 공식 기록 '후반 24분 교체 투입'(인천 구단 경기 기록 페이지 match_view meet_year=2013 game_id=5도 '교체출장 후반24') → 21분.
#   인천 구단 경기 기사(feeds_view idx=3140) 명단 '디오고(후26 설기현)'(이 기사는 이석현 교체도 공식 후반36을 후38로 적어 2분 늦게 적는 편). TM 81분은 같은 경기 문상윤 투입(공식 후반36 = 81분)과 같은 시각이라 TM 착오로 봄
MIN_FIX = {"4883020": 60, "2451960": 75, "2297479": 21}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = _opp(g); d = ldate(g)
    # 기존 저장소 표기(같은 팀×시즌 다른 선수 라벨)에 맞춤
    if o == "Gimcheon Sangmu": return "Sangju Sangmu"          # 2011~2014 상주 상무(TM 현재 이름 김천)
    if o == "Seongnam FC" and d < "2014-01-01": return "Seongnam Ilhwa Chunma"
    if o == "Ulsan HD FC": return "Ulsan Hyundai"
    if o == "Daejeon Hana Citizen": return "Daejeon Citizen"
    if o == "Jeju SK": return "Jeju United"
    return o
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*[–-]\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["seol_gameId"])
    if not g or r["other_date"] != ldate(g): continue
    _OC[r["seol_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"BE1", "GB1", "GB2", "SA1", "RSK1", "RSKA", "RSKM"}   # K리그 스플릿 A·B 라운드도 리그
SUPER = {"BESC"}   # 벨기에 슈퍼컵 = 국내컵 결승 비중
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·RSSSF·영어 위키백과 시즌 문서.
CUP_CODE = {
    "2657042": "dc", "2656756": "dc",      # 벨기에컵 2000-01 6라운드 쇼턴·16강 STVV
    "1160456": "clq", "1160467": "clq",    # 챔스 2001-02 예선 3라운드 할름스타드
    "1023459": "clg",                      # 챔스 2001-02 조별 로코모티프 모스크바
    "983089": "elq", "983135": "elq",      # UEFA컵 2002-03 1라운드 스타베크(2009년 이전 1라운드 = 예선)
    "983219": "elq", "983240": "elq",      # UEFA컵 2002-03 2라운드 미트윌란(32강 전 = 예선 비중)
    "2651844": "dc",                       # 벨기에컵 2002-03 16강 턴하우트
    "2651385": "dk", "2651330": "dk",      # 벨기에컵 2002-03 8강 STVV(두 경기)
    "983286": "elk", "983293": "elk",      # UEFA컵 2002-03 4라운드(16강) 파나시나이코스
    "2816452": "dc", "2524659": "dc", "2524593": "dc", "929509": "dc",   # 리그컵 1·2라운드
    "2266090": "dc", "945502": "dc", "66769": "dc", "66817": "dc",       # FA컵 3·4라운드
    "4032084": "dc",                       # 사우디 왕세자컵 2008-09 16강 알와타니
    "2575975": "dsf",                      # 왕세자컵 준결승 알나스르
    "2575976": "df",                       # 왕세자컵 결승 알샤바브(연장)
    "1018834": "acl", "1018836": "acl", "1018838": "acl", "1018840": "acl", "1018841": "acl", "1018844": "acl",   # AFC 챔스 2009 조별
    "1018515": "aclk",                     # AFC 챔스 2009 16강 움살랄(단판)
    "2577805": "dk", "2577809": "dk",      # 킹스컵 2009 8강 알나스르(두 경기)
    "2577814": "dsf", "2577816": "dsf",    # 킹스컵 2009 준결승 알샤바브(두 경기)
    "4883020": "dsf",                      # 킹스컵 2009 3·4위전 알하즘(준결승 비중으로 둠)
    "1024942": "aclk", "1028768": "aclk",  # AFC 챔스 2010 8강 조브아한(두 경기)
    "3233542": "dc", "3233550": "dc", "3233556": "dc", "3233566": "dc",   # 리그컵 2011 조별
    "3233572": "dk", "3233574": "dsf", "3233575": "df",                   # 리그컵 2011 8강·준결승·결승
    "3213581": "dc", "3213550": "dc", "3213542": "dk", "3213540": "dsf",  # FA컵 2011 32강·16강·8강·준결승
    "1167468": "mlp", "1167860": "mlp", "1168635": "mlpsf",               # K리그 챔피언십 2011 6강·준PO·PO
    "3211708": "dc",                       # FA컵 2012 32강 김해시청
    "3171479": "dc", "3171465": "dc", "3166346": "dk",                    # FA컵 2013 32강·16강·8강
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
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만): gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
    "1160456": (1, "2001-08-22", (0, 0)),   # 챔스 예선 3라운드 할름스타드 원정 1차전 3-2(2차전 홈 1-1, raw/tm_two_leg_ties_extra.csv)
    "983219": (1, "2002-11-14", (0, 0)),    # UEFA컵 2라운드 미트윌란 홈 1차전 3-1
    "983240": (2, "2002-10-31", (3, 1)),    # 미트윌란 원정 2차전 3-0, 1차전 홈 3-1
    "983266": (1, "2002-12-12", (0, 0)),    # UEFA컵 3라운드 보르도 원정 1차전 2-0(2차전 홈 2-2)
    "982909": (2, "2003-07-30", (0, 0)),    # 챔스 예선 3라운드 라피드 부쿠레슈티 홈 2차전 3-2, 1차전 원정 0-0
    "964789": (1, "2009-08-06", (0, 0)),    # 유로파 예선 3라운드 베트라 원정 1차전 3-0(2차전 홈 3-0)
}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg", "acl"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1, 1)       # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CCB": return (1, 1)           # 벨기에컵 두 경기 라운드: 원정 다득점·연장(2003.2.5 STVV 2차전 연장 뒤 승부차기)
    if cid == "SAKC": return (1, 1)          # 사우디 킹스컵 2009 준결승 두 경기(합계 2-4로 결과 영향 없음)
    if cid == "KREL": return (0, 1)          # K리그 챔피언십 결승 두 경기: 이동국 ldg.js 같은 경기와 같게(원정 다득점 없음, 연장)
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
# 앤트워프(2000.8~2001.5) → 안더레흐트(2001.8~2004.8) → 울버햄프턴(2004.9~2006.4) → 레딩(2006.8~2007.8) → 풀럼(2007.9~2008.10)
# → 알힐랄 임대(2009.1~5) → 풀럼(2009.7~10) → 포항(2010) → 울산(2011) → 인천(2012~2014.9, 은퇴)
CLUBS = [("antskh", "2001-07-01"), ("andskh", "2004-09-01"), ("wolskh", "2006-07-01"), ("reaskh", "2007-09-01"), ("fulskh", "2009-01-01"),
         ("hilskh", "2009-07-01"), ("fulskh", "2010-01-01"), ("pohskh", "2011-01-01"), ("ulsskh", "2012-01-01"), ("incskh", None)]
TM_CLUB = {"1096": "antskh", "58": "andskh", "543": "wolskh", "1032": "reaskh", "931": "fulskh", "1114": "hilskh",
           "311": "pohskh", "3535": "ulsskh", "2996": "incskh"}
CAL = {"pohskh", "ulsskh", "incskh"}   # K리그 달력 연도(이동국·구자철 등 K리그 선례)
JUL1 = {"andskh"}    # 안더레흐트 7월 1일 기준(2003.7.30 챔스 예선 = 2003-04, 콤파니 andkp 선례·TM 시즌)
JUL10 = {"fulskh"}   # 풀럼 7월 10일 기준(2009.7.30 유로파 예선 = 2009-10, TM·영어 위키 시즌)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut="08-01"):
    y = int(d[:4]); s_ = y if d[5:] >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c in CAL: return d[:4]
    if c in JUL1: return eu(d, "07-01")
    if c in JUL10: return eu(d, "07-10")
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
EXTRA_M = []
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

# TM에 설기현 도움 표시가 없는 골에 도움을 더함: (gameId, TM 득점자 이름) -> 근거
A_ADD = {
    # 기사로 확인한 ESPN 단독 도움(ESPN 경기별 도움 수 + 경기 기사 장면)
    ("45005", "Carl Cort"): "2005.9.24 스토크 원정 42분 코트: ESPN 도움 2개(개수) + 런던 울브스 팬 사이트 경기 기사 모음(lwarchive.londonwolves.com 2005년 9월)의 신문 경기 기사 'Ki-Hyeon Seol's cross flashed across the box for Cort to stab home'",
    ("45066", "Ionel Ganea"): "2005.10.22 프레스턴 홈 59분 가네아: ESPN 도움 1개 + 같은 팬 사이트 기사 모음(2005년 10월) 'a cross from Seol … Vio … looped it over Carlo Nash', 'Seol went on a run and then passed a terrific ball on to the edge of the six yard box'",
    # K리그 공식 기록(데이터 포털 경기 기록부, 설명 칸 기호 ∼ 패스, ∩ 크로스) + 인천 유나이티드 공식 홈페이지 구단뉴스 경기 기사(incheonutd.com/fanzone/feeds_view.php?idx=N&tgbn=feeds_news)의 장면 묘사 — 출처 두 곳
    ("1188633", "Jong-hwan Choi"): "2012.4.11 광주 홈 17분 최종환: K리그 공식 기록 '설기현 MFR ∼ 최종환 GAR R-ST-G' + 인천 구단 경기 기사(idx=2809) '설기현이 빠르게 오른쪽 측면을 돌파한 뒤 페널티지역으로 내주자 … 최종환이 받아서 득점'",
    ("1188755", "Joon-jae Nam"): "2012.7.22 포항 원정 11분 남준재: K리그 공식 기록 '설기현 PAR EL ∼ 남준재 GAL 내 R-ST-G' + 인천 구단 경기 기사(idx=2929) '설기현이 오른쪽 측면에서 낮게 크로스했고, 문전으로 쇄도한 남준재가 오른발 슈팅으로 마무리'",
    ("1188810", "Joon-jae Nam"): "2012.8.23 전북 원정 78분 남준재: K리그 공식 기록 '설기현 PAR ∩ 남준재 GAL 내 H-ST-G' + 인천 구단 경기 기사(idx=2972) '후반 33분 설기현의 오른쪽 돌파에 의한 크로스를 남준재가 헤딩으로'",
    ("2297645", "Seok-hyun Lee"): "2013.5.25 부산 원정 53분 이석현: K리그 공식 기록 '설기현 PAL 내 ∼ 이석현 PK우측지점 R-ST-G' + 인천 구단 경기 기사(idx=3227) '설기현이 상대 수비수 볼을 빼앗아 … 페널티지역으로 패스했다. 볼을 받은 이석현이 … 골망'",
    ("2376372", "Kyo-won Han"): "2013.11.17 서울 원정 69분 한교원: K리그 공식 기록 '설기현 PAR ∩ 한교원 GA 정면 R-ST-G' + 인천 구단 경기 기사(idx=3363) '후반 24분 설기현의 크로스를 한교원이 논스톱 발리 슈팅으로'",
    ("2376382", "Joon-jae Nam"): "2013.12.1 수원 홈 20분 남준재: K리그 공식 기록 '설기현 PAR ∩ 남준재 GA 정면 L-ST-G' + 인천 구단 경기 기사(idx=3370) '설기현이 오른쪽 측면에서 낮고 빠르게 크로스를 올렸고 … 남준재 … 방향을 바꾸는 슈팅으로 선제골'",
    ("2376382", "Hyo-kyun Lee"): "2013.12.1 수원 홈 90+5분 이효균: K리그 공식 기록 '후반 48분 설기현 PAR ∩ 이효균 PA정면내 R-ST-G' + 인천 구단 경기 기사(idx=3370) '경기 종료 직전 설기현의 낮은 크로스를 이효균이 침착하게 성공'",
}
# 넣지 않음(출처 부족): 2011.9.17 울산-상주 29분 이진호 골(1136931) — K리그 공식 기록 '(득점:이진호, 도움:설기현)'만. Transfermarkt 도움 없음, 경기 기사 못 찾음.
#  울산 구단 프레스킷(2012.3.30 '[2012 K리그] 5R 상주전', uhdfc.com presskits no_seq=13028)은 '설기현, 강진욱, 고창현이 한 골씩 넣으며 3:1'로 득점자를 잘못 적어(셋은 공식 기록의 도움 선수) 장면 근거가 못 됨.

# Transfermarkt 도움이지만 경기 기사 장면이 도움이 아닌 것: (gameId, TM 득점자 이름) -> 근거
A_EXCL = {
    ("947038", "David Healy"): "상대 수비 헤딩 걷어냄 뒤 골(2007.9.26 리그컵 볼턴전 78분 힐리 — RTÉ·Irish Examiner 경기 기사(2007.9.26, 같은 통신 문장) 'Seol's cross from the left was headed out by Abdoulaye Meite but straight to Healy', ESPN 도움 0개)",
}
_A_ADD_HIT = set()
for _k in EVS:
    for e in EVS[_k]:
        if (_k, e["scorer"]) in A_ADD:
            if e["assist_id"]: sys.exit("A_ADD 대상에 다른 도움자 " + _k + e["scorer"])
            e["assist_id"] = ME; e["assist_type"] = "added"; _A_ADD_HIT.add((_k, e["scorer"]))
if _A_ADD_HIT != set(A_ADD): sys.exit("A_ADD 못 찾음 " + str(set(A_ADD) - _A_ADD_HIT))
_A_EXCL_HIT = {(k, e["scorer"]) for k in EVS for e in EVS[k] if (k, e["scorer"]) in A_EXCL and e["assist_id"] == ME}
if _A_EXCL_HIT != set(A_EXCL): sys.exit("A_EXCL 못 찾음 " + str(set(A_EXCL) - _A_EXCL_HIT))

A_CHECK = {}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if (gid, e["scorer"]) in A_EXCL: return A_EXCL[(gid, e["scorer"])]
    if t == "added":
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음(더함): " + A_ADD[(gid, e["scorer"])])); return None
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + d)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + ")")); return None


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

ADD_A = []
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "skh.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_seolkihyeon.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["second_minutes"]) for r in GC if r["second_minutes"] and r["agree_within_1"] != "1"]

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
VRE = re.compile(r"Ki-hyeon Seol|Seol Ki|K\. Seol|설기현")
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
SEASON_OK = set()
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if club_of(ldate(g)) in CAL:
        if season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
        continue
    if g["competitionId"] == "AFCL" and g["season"] == "2009": continue   # TM은 AFC 챔스를 달력 연도로 둠(알힐랄 리그 시즌 2008-09에 넣음)
    if g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"antskh": "앤트워프", "andskh": "안더레흐트", "wolskh": "울버햄프턴", "reaskh": "레딩", "fulskh": "풀럼", "hilskh": "알힐랄",
           "pohskh": "포항", "ulsskh": "울산", "incskh": "인천"}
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
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["assist_type"] != "added" and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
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
exec(open(os.path.join(HERE, "note_seolkihyeon.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "EL", "CL", "C1", "SCC", "GB1", "L1", "CGB", "FAC", "GBCS", "DFB", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK",
            "antskh", "andskh", "wolskh", "reaskh", "fulskh", "hilskh", "pohskh", "ulsskh", "incskh", "lg", "acl", "aclk", "mlp", "mlpsf", "mlpf", "A_ADD", "EV_FIX", "MIN_FIX", "EXTRA_M", "DATE_FIX", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const SKH_E={J(E)};\nconst SKH_M={J(M)};\nconst SKH_NOTE={J(NOTE)};\n")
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
