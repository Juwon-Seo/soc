#!/usr/bin/env python3
"""은완코 카누 (Nwankwo Kanu, Transfermarkt 3133, soccerbase 4049, ESPN 8051): raw/ -> kanu.json + players/kanu/knu.js (판정 근거는 judgments.md)

  python3 players/kanu/build_kanu.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/kanu/build_kanu.py --debug | --stat | --ties

자카 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(같은 날 다른 경기 행은 상대 이름으로 거름, 여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 516경기(아약스·인테르·아스널·웨스트 브롬·포츠머스) + TM에 없는 2008.2.23 선덜랜드전(soccerbase·ESPN 64분 투입).
아약스 2군(KNVB 베이커 3경기)·나이지리아 리그(경기 단위 근거 없음)·1999.2.13 FA컵 셰필드 유나이티드 무효 경기 제외.
골은 TM 경기 기록 + soccerbase·ESPN·UEFA·위키 경기 상자·calcio-seriea·Delpher 신문·afc-ajax.info(raw/goals_check.csv).
도움은 전부 2014.8 전이라 TM(선례), 반박 자료(경기 기사)가 있으면 뺌.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "knu.js")
OUT_JSON = os.path.join(HERE, "kanu.json")
ME = "3133"
ME_KO = "은완코 카누"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
# 같은 분 골 순서: 골 뒤 스코어 합 순
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0), sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대, 중부유럽 자정 자리표시 100경기는 날짜만 있는 경기 — 그 날짜). 고친 것(raw/date_source_diffs.csv):
DATE_FIX = {
    "1094776": "1994-04-06",   # NAC 브레다 홈: TM 4.4 / Delpher 1994-04-07자 Leeuwarder Courant 등 9건 '어제 저녁' 경기 보도·en.wiki 시즌 상자·같은 경기 동료 자료(rij·edv·ovm) 4.6
    "1169659": "1995-11-28",   # 인터콘티넨털컵 그레미우(도쿄): TM 11.29(UTC 17:00을 다시 바꾼 오류) / UEFA·afc-ajax.info·en.wiki·동료 자료(edv·klu·ovm) 11.28
    "1067634": "1996-03-06",   # 챔스 8강 1차전 도르트문트 원정: TM 3.5 / UEFA·afc-ajax.info·en.wiki·Delpher(3.6자 경기 전 기사, 3.7자 라인업)·동료 자료(edv·klu) 3.6
    "990185": "2000-12-05",    # 챔스 2차 조별 바이에른 홈: TM 12.7 / UEFA·soccerbase·en.wiki·동료 자료(hen·lju·pir·pvi·ach·wil)·상대 선수 자료(elb·scl) 12.5
    "38104": "2006-05-01",     # 웨스트햄 홈: TM 4.29(원래 일정) / ESPN '연기(Postponed)', soccerbase·en.wiki 2005-06 WBA 시즌 결과표(BBC 인용) 5.1 경기
}
# 출전 분: TM 그대로. 연장·승부차기 9경기 모두 교체·연장 기록과 맞음(raw/extra_time_check.csv).
# 1995.11.28 그레미우(연장·승부차기): TM 67분 투입 → 53분(UEFA 68·Delpher 69·afc-ajax 출전 52분 — 같은 경기 오베르마르스 자료 67분 교체 아웃과 같아 TM)
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["kanu_gameId"])
    if not g or r["other_date"] != ldate(g): continue
    # 같은 날 다른 경기(동료 자료의 다른 상대, 상대 팀 선수 자료의 다른 'Arsenal')는 뺌
    _w = lambda n: set(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).split()) - {"manchester", "olympique", "fc", "sc", "fcs"}
    if r["relation"].startswith("teammate") and not (_w(r["other_opponent"]) & _w(r["opponent"])): continue
    if r["other_opponent"] == "Arsenal Tula": continue
    _OC[r["kanu_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"NL1", "IT1", "GB1", "GB2"}
SUPER = {"GBCS", "NLSC"}   # 커뮤니티 실드·요한 크라위프 스할 = 국내컵 결승 비중
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·영어 위키백과 클럽 시즌 문서.
CUP_CODE = {
    # 날짜를 고친 경기(같은 경기 다른 선수 자료 코드와 같음): 인터콘티넨털컵 그레미우(edv·klu·ovm cwc), 챔스 8강 1차전 도르트문트(edv·klu clk), 2차 조별 바이에른(hen 등 clg)
    "1169659": "cwc", "1067634": "clk", "990185": "clg",
    "2428251": "dc",                       # 코파 이탈리아 1997-98 16강 2차전 피아첸차(1차전 원정 3-0)
    "2524605": "dc", "2457877": "dc",      # 리그컵 2005-06 2라운드 브래드퍼드·3라운드 풀럼(연장)
    "945501": "dc",                        # FA컵 2005-06 3라운드 레딩
    "88461": "dc", "88972": "dc",          # FA컵 2007-08 3라운드 입스위치·5라운드(16강) 프레스턴
    "90042": "dsf",                        # FA컵 2007-08 준결승 웨스트 브롬(웸블리)
    "927343": "elg",                       # UEFA컵 2008-09 조별 헤이렌베인
    "934689": "dc",                        # FA컵 2008-09 4라운드 스완지
    "966736": "dc", "971274": "dc", "974568": "dc",   # 리그컵 2009-10 2라운드 헤리퍼드·3라운드 칼라일·4라운드(16강) 스토크
    "1050879": "dc", "1135741": "dc",      # 리그컵 2010-11 3라운드 레스터·2011-12 1라운드 바넷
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
UEFA_CIDS = {"CL", "UEFA", "USC"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만 필요): gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {   # TM 경기 기록에 차전 표시가 없는 두 경기 합산: gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
    "938649": (1, "1999-12-09", (0, 0)),    # UEFA컵 1999-00 3라운드 낭트 홈 1차전 3-0
    "938663": (2, "1999-11-25", (3, 0)),    # 같은 대진 원정 2차전 3-3(같은 경기 앙리 자료 합산 정보와 같음)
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
    if cid in UEFA_CIDS: return (1, 1)   # 챔스·UEFA컵·UEFA 슈퍼컵(1996 두 경기): 원정 다득점·연장
    if cid == "CGB": return (1, 1)       # 잉글랜드 리그컵 준결승: 2017-18까지 원정 다득점·연장
    if cid == "CIT": return (1, 1)       # 코파 이탈리아 두 경기 합산(1990년대): 원정 다득점·연장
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
# 아약스(1993.12 합류, 첫 경기 1994.2.20 ~ 1996.5) → 인테르(1996.7 ~ 1999.1, 1996-97 심장 수술로 결장) → 아스널(1999.2 ~ 2004.5) → 웨스트 브롬(2004.7 ~ 2006.5) → 포츠머스(2006.7 ~ 2011.10, 2012.7 은퇴)
CLUBS = [("ajxkn", "1996-07-01"), ("intkn", "1999-02-01"), ("arskn", "2004-07-01"), ("wbakn", "2006-07-01"), ("pomkn", None)]
TM_CLUB = {"610": "ajxkn", "46": "intkn", "11": "arskn", "984": "wbakn", "1020": "pomkn"}
CAL = set()
JUL10 = set()   # 7월 경기 없음 — 모든 클럽 8월 1일 기준
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 경기(경기 단위 출전 근거가 있는 것만): 2008.2.23 포츠머스–선덜랜드 1-0 — TM 'in squad'(출전 없음)이지만 soccerbase 경기 페이지 교체 64분,
# ESPN 경기 명단 subbedIn 64분(바로시 대신), en.wiki 경력 표 리그 25경기(TM 24). 출전 분 26(90−64, 다른 경기 TM 계산과 같은 방식)
EXTRA_M = [["2008-02-23", "Sunderland AFC", "lg", 26]]
M.extend(EXTRA_M)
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

# 골 시각: TM 기준. 고친 것 1개 — 1995.3.15 챔스 8강 2차전 하이두크 스플리트전 선제골 TM 34분 → 39분(en.wiki 경기 상자·Delpher 신문·afc-ajax.info 39, UEFA 38; 골 순서·스코어는 같음).
# 남긴 차이: 2010.3.9 버밍엄전 TM 90+2 / soccerbase 90(raw/goals_check.csv 등급 B).
EV_MIN_FIX = {("1019800", "34", "3133"): "39"}
PK_FIX = {}
GOAL_EXCL = {}

A_CHECK = {      # 개별 판정(judgments.md 도움 절): key "현지 날짜|분" -> (넣음 여부, 근거). 모두 2014.8 전이라 나머지는 TM(선례)
    "2011-02-05|90": (True, "TM 'Shot on goal'이지만 경기 기사 두 곳(Vital Football 포츠머스 경기 평 '롱볼을 카누가 누전트에게 받쳐 내줌', 팬 블로그 bbtandt2 경기 기록 '롱볼과 카누의 레이오프로 공이 누전트에게')이 패스 장면으로 묘사, ESPN 경기 기록도 카누 도움 1. Sky Sports 경기 보고는 '공이 페널티 지역 바로 밖의 누전트 앞으로 떨어짐'(패스자 언급 없음), BBC·Portsmouth News·Derby Telegraph 경기 기사는 찾지 못함, 더비 팬 사이트 경기 평(검색 요약으로만 확인, 원문 접속 불가)은 '바커가 카누보다 높이 떠 머리로 걷어낸 공이 누전트에게' — 반대 묘사가 원문으로 확인되지 않아 두 출처 규칙대로 넣음"),
    "2003-11-08|69": (False, "TM은 카누 도움(Pass)이지만 경기 기사 네 곳(arsenal.com 경기 회고 '팔러의 롱볼로 앙리가 오프사이드 함정을 깨고, 앙리 슈팅이 먼 쪽 포스트의 피레스에게', thfcdb 경기 보고 '켈러가 앙리 슈팅을 막고 흐른 공을 피레스가', Spurs Odyssey '켈러가 쳐낸 공', Irish Times 경기 기사 '켈러가 앙리의 골을 막았지만 피레스가 리바운드로 득점') 모두 카누가 관여하지 않은 장면, ESPN 도움 0"),
    "2003-11-08|78": (True, "TM + arsenal.com 경기 회고 '78분 카누가 왼쪽으로 올라가는 융베리를 찾아 줌' + Irish Times 경기 기사 '베르흐캄프와 카누가 융베리에게 공을 연결'(슈팅은 카의 발에 굴절됐지만 굴절은 득점자 슈팅 쪽이라 도움 유지)"),
    "1995-04-19|44": (True, "TM(Header) + 네덜란드 신문 세 곳(Volkskrant '오버르마르스 코너킥을 카누가 머리로 떨궈 주고 데 부르가 밀어 넣음', Trouw '카누가 머리로 이어 준 오버르마르스 코너킥', Amigoe '카누가 머리로 이어 주고 로날트 데 부르 득점')"),
    "1995-04-19|46": (True, "TM(Pass) + Volkskrant 경기 기사 '리트마넨이 카누의 패스를 받아 강하고 높은 슈팅'"),
    "1995-09-27|57": (False, "TM 'Shot on goal' + Algemeen Dagblad 경기 기사 '프랑크 데 부르의 슈팅을 골키퍼가 막고 카누가 리바운드로 크로스바를 맞힌 공을 리트마넨이 밀어 넣음' — 슈팅 리바운드"),
    "1996-03-20|75": (True, "TM + Algemeen Dagblad 경기 기사 '무삼파가 카누의 안쪽 짧은 패스로 득점'"),
    "1996-04-17|77": (True, "TM(Cross) + Algemeen Dagblad 경기 기사 '리트마넨이 카누의 크로스를 가슴으로 받아 차 넣음'"),
    "1999-10-19|44": (True, "TM(Cross) + Irish Times 경기 기사 '카누가 오른쪽에서 세르히를 따돌리고 뒤로 내준 공을 베르흐캄프가 낮게 차 넣음'"),
    "1999-12-09|31": (True, "TM(Pass) + Irish Times 경기 기사 '카누의 절묘한 칩 패스가 낭트 수비 뒤로 앙리를 내보냄'"),
    "2000-03-16|75": (False, "TM 도움(유형 빈칸)이지만 Irish Times 경기 기사가 '교체 투입된 카누의 빗맞은 슈팅을 융베리가 이어 넣음'으로 묘사 — 슈팅에서 나온 골이라 뺌"),
    "2000-03-23|8": (True, "TM(Pass) + Irish Times 경기 기사 '팔러가 오른쪽의 카누에게 주고 돌려받아 바깥발로 감아 찬 슈팅'"),
    "2000-03-23|70": (True, "TM(Pass) + Irish Times 경기 기사 '팔러가 카누의 패스로 골키퍼 로스트를 제치고 해트트릭'"),
    "2000-09-20|90": (True, "TM(Pass) + Irish Times 경기 기사 '키언이 카누의 크로스를 가까이서 넣음', FourFourTwo '카누의 개인기 뒤 키언의 슈팅'"),
    "2002-09-25|81": (True, "TM(Pass) + BBC 경기 보고 '교체 투입된 카누의 스루패스를 받아', Irish Times 경기 기사 '카누와 원투 패스 뒤'"),
    "2009-10-31|64": (True, "TM(Pass) + Irish Examiner 경기 기사 '딘다네가 먼 포스트에서 카누의 크로스를 밀어 넣음'"),
    "2002-08-24|88": (True, "TM + 경기 기사(Irish Examiner·웨스트햄 구단 경기 보고) '윌토르가 박스 안에서 카누와 원투 패스 뒤 14야드 슈팅'"),
    "2002-08-27|3": (True, "TM + 경기 기사(Dawn·BBC 경기 보고) '카누가 왼쪽으로 침투하는 콜에게 연결'"),
    "2002-08-27|21": (True, "TM + 경기 기사(BBC '로런이 오른쪽의 카누에게 주고 가까운 포스트로 달려가 카누의 낮은 크로스를 마무리', 다른 기사 '카누와 원투')"),
    "2001-08-25|77": (True, "TM(Pass). ESPN 경기 기록은 도움 0이지만 2001년 ESPN 자료는 도움자를 거의 적지 않음, Irish Times 경기 기사는 '앙리의 굴절된 슈팅'(패스한 선수는 적지 않음) — 반박 자료 아님, TM 선례"),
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
    if d >= GAP: sys.exit("2014.8 이후 도움 " + k)
    s = SEC.get((G[gid]["date_local"], tm_min(e))) or {}
    src = s.get("second_sources", "") if s.get("n_second_sources", "0") != "0" else ""
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src[:90] or "두 번째 출처 없음"))); return None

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

# TM에 카누 도움 행이 없는 도움: 1995.8.16 요한 크라위프 스할 페예노르트전 로날트 데 부르 선제골(TM은 도움자 없음, 시각 25분) — 네덜란드 신문 네 곳(Algemeen Dagblad '카누의 영리한 힐패스로 데 부르가 자유롭게 슈팅',
# Trouw '두 분 전 카누가 데 부르에게 공을 정확히 놓아 줌', 같은 날 다른 신문 TV 중계 해설 '카누 힐킥, 데 부르… 골', AD 두 번째 기사 '오버르마르스와 카누가 공을 건드리고 데 부르가 뛰어들어 득점')이 카누 패스로 묘사 → 넣음.
# 시각은 신문 기준 70분(AD '70분째', '끝나기 20분 전', 해설 '20분 남기고', Trouw '후반 중반, 2분 뒤 라르손 동점골') — TM 25분(라르손 27분)은 신문과 맞지 않음. 골 전 0-0.
ADD_A = [("1040675", 70, 0, 0, 0, "Ronald de Boer", "TM에 도움자 없음, 네덜란드 신문 네 곳(Algemeen Dagblad 두 기사·Trouw·TV 해설 기사)이 카누의 힐패스로 데 부르 득점으로 묘사, 시각은 신문 기준 70분(TM 25분)")]
for gid, mi, dm, gf, ga, sc, why in ADD_A:
    raw_rows.append(("a", gid, mi, dm, gf, ga, 0, sc)); A_STATUS.append((ldate(G[gid]), gid, str(mi), sc, "넣음: " + why))
# 그 밖에 넣지 않음: 2008.12.17 헤이렌베인 42분 크라우치 골(UEFA만 카누 도움 — UEFA·Irish Times 경기 보고는 카누 슈팅을 골키퍼가 막고 크라우치가 리바운드로 넣은 골), ESPN 도움 수만 더 많은 2006.11.18 왓퍼드(카누가 얻은 PK)·2007.8.18 볼턴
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "knu.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_kanu.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["minute_diffs"]) for r in GC if r["minute_diffs"]]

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
VRE = re.compile(r"Nwankwo Kanu|N\. Kanu|카누")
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
SEASON_OK = {"1169659"}   # 인터콘티넨털컵: TM 시즌 표기가 달력 연도(1995)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"ajxkn": "아약스", "intkn": "인테르", "arskn": "아스널", "wbakn": "웨스트 브롬", "pomkn": "포츠머스"}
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
exec(open(os.path.join(HERE, "note_kanu.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "EL", "CL", "C1", "SCC", "GB1", "L1", "CGB", "FAC", "GBCS", "DFB", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK",
            "ajxkn", "intkn", "arskn", "wbakn", "pomkn", "lg", "EXTRA_M", "DATE_FIX", "elsf", "elf", "NL1", "IT1", "GB2", "NLP", "CIT", "NLSC", "WEPO", "USC", "cwc", "clsf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const KNU_E={J(E)};\nconst KNU_M={J(M)};\nconst KNU_NOTE={J(NOTE)};\n")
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
