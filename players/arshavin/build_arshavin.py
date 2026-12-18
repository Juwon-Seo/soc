#!/usr/bin/env python3
"""안드레이 아르샤빈 (Andrey Arshavin, Transfermarkt 15378): raw/ -> arshavin.json + players/arshavin/arv.js (판정 근거는 judgments.md)

  python3 players/arshavin/build_arshavin.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/arshavin/build_arshavin.py --debug | --stat | --ties

미키타리안 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 TM 대회·라운드 규칙과 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 637경기(제니트·아스널·쿠반·카이라트). 제니트-2·아스널 예비팀·대표 경기 제외.
골: TM 경기 기록 + zenit-history.ru 골 목록·UEFA·ESPN·영어 위키 경기 상자(raw/goals_check.csv).
도움: 2014.8 전은 TM(선례)이되 zenit-history 경기 페이지와 sport-express 경기 기록이 모두 다른 선수(또는 도움 없음)로 적은 것은 뺌,
TM에 없지만 두 출처(zenit-history + UEFA 경기 기록 또는 스포르트-엑스프레스 신문 경기 기록·기사)가 아르샤빈 도움으로 적은 것은 넣음.
2014.8 뒤(카이라트)는 TM + vesti.kz 경기 프로토콜(득점자·도움자·분) 또는 UEFA 경기 기록. PK 유도·슈팅 리바운드·자책골 유도 제외.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "arv.js")
OUT_JSON = os.path.join(HERE, "arshavin.json")
ME = "15378"
ME_KO = "안드레이 아르샤빈"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
def _evk(e):
    return (int(e["minute"] or 0), int(e["addedTime"] or 0), sum(map(int, e["score_home_away_after"].split("-"))))
for _k in EVS: EVS[_k].sort(key=_evk)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local. 현지 기사로 고친 것(judgments.md 4절):
#  - 2002 러시아컵 준결승 사투르 원정: zenit-history 경기 페이지 '24.04.2002', sport-express 경기 기록 '24 апреля 2002', en.wiki 2002 제니트 시즌 상자 24일 → 24일
#  - 2005 리그 13라운드 루빈 원정: zenit-history·championat.com·sportbox.ru 26.06.2005, gazeta.ru 경기 기사(6월 26일 23:22 게재),
#    스포르트-엑스프레스 신문 2005-06-27호 경기 기록 '26 июня. Казань. Центральный стадион'(sport-express.net/newspaper/2005-06-27/3_6/) → 26일
#    (TM·sport-express 사이트 경기 페이지 제목·en.wiki 상자는 25일 — 같은 매체 신문 기록이 26일이라 26일로 확정)
#  - 2005 리그 28라운드 루빈 홈: zenit-history 29.10.2005, championat.com '29 октября 2005, суббота, 20:00', sport-express 경기 기사(10월 29일 21:57 게재) → 29일
DATE_FIX = {"3326914": "2002-04-24", "2569307": "2005-06-26", "2573311": "2005-10-29"}
MIN_FIX = {}   # 연장 5경기 출전 분은 TM 값이 교체·연장 기록과 맞음(raw/extra_time_check.csv)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# TM 'LASK Amateure OÖ'(2004·2005 UEFA컵 예선 상대) = 당시 1부 SV 파싱(뒤의 FC 파싱). 다른 선수 자료의 'FC Pasching'(2003-04)과 같은 팀으로 쓰고,
# 같은 TM 이름의 2018-19 LASK 2군(오스트리아 2부)과 섞이지 않게 함
OPP_RENAME = {"LASK Amateure OÖ": "FC Pasching"}
def opp(g):
    o = _opp(g)
    return OPP_RENAME.get(o, o)
def _opp(g):
    o = g["opponent"] if isinstance(g, dict) else g
    o = re.sub(r"\s*\(\s*-\s*\d{4}\s*\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set); _OCO = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["arshavin_gameId"])
    if g and r["other_date"] in (r["arshavin_date"], ldate(g)):
        (_OC if r["relation"].startswith("teammate") else _OCO)[r["arshavin_gameId"]].add(r["other_comp"])
# 상대 팀 선수 자료는 같은 팀 동료 자료가 없을 때만(같은 날 다른 'Arsenal'(아르헨티나 아르세날 데 사란디) 경기와 섞이는 것 방지)
for gid, v in _OCO.items():
    if gid not in _OC: _OC[gid] = v
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"RU1", "GB1", "KAS1", "KAZM"}   # KAZM = 카자흐스탄 리그 2016 챔피언십 라운드(리그 일부)
SUPER = {"RUSS", "KASC", "USC"}          # 러시아·카자흐스탄·UEFA 수퍼컵 = 국내컵 결승 비중(다른 선수 자료의 2008 UEFA 수퍼컵·2008 러시아 수퍼컵 df와 같음)
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·zenit-history 경기 페이지·RSSSF·en.wiki 시즌 문서.
CUP_CODE = {
    # 인터토토 2000(3라운드 브래드퍼드·준결승 셀타) = 유럽대회 예선 단계
    "2232847": "elq", "2232836": "elq", "2232837": "elq",
    # 러시아컵(경기 단계: zenit-history 공식 경기 목록 1/16·1/8·1/4·1/2·결승)
    "3369336": "dc",                    # 2000-01 1/16 메탈루르크 리페츠크
    "3367224": "dc", "3326946": "dc",   # 2001-02 1/16 로코모티프 칼루가, 1/8 쿠반
    "3326940": "dk",                    # 2001-02 1/4 2차전 크릴리야
    "3326914": "dsf",                   # 2001-02 1/2 사투르(단판, 골든골)
    "3326905": "df",                    # 2001-02 결승 CSKA
    "3363651": "dc",                    # 2003-04 1/16 2차전 카마즈
    "3325075": "dc", "3325076": "dc",   # 2003-04 1/8 크릴리야 2경기
    "3324293": "dc",                    # 2004-05 1/8 2차전 쿠반
    "3324158": "dk",                    # 2004-05 1/4 1차전 시니크
    "3324154": "dsf", "3324155": "dsf", # 2004-05 1/2 CSKA 2경기
    "3319884": "dk",                    # 2005-06 1/4 1차전 토르페도
    "3318446": "dsf", "3318427": "dsf", # 2005-06 1/2 CSKA 2경기
    "3315158": "dc",                    # 2006-07 1/16 치타
    "3315147": "dc", "3315157": "dc",   # 2006-07 1/8 사투르 2경기
    "3315141": "dk",                    # 2006-07 1/4 2차전 스파르타크
    "3313801": "dc",                    # 2007-08 1/16 디나모 브랸스크
    "3313317": "dc",                    # 2007-08 1/8 디나모 모스크바(단판 9-3)
    "1151952": "dk",                    # 2011-12 1/4 디나모 모스크바
    "2370139": "dc",                    # 2013-14 1/16 툐멘
    "2507221": "dc",                    # 2014-15 1/16 아르세날 툴라(연장)
    "2635619": "dc",                    # 2015-16 1/16 스파르타크(쿠반)
    # 카자흐스탄컵(en.wiki 2016·2017 Kazakhstan Cup)
    "4039665": "dc",                    # 2016 2라운드(16강) 샤흐테르
    "4039595": "dk",                    # 2016 8강 제티수
    "4039590": "dsf", "4039589": "dsf", # 2016 준결승 아티라우 2경기
    "4039587": "df",                    # 2016 결승 아스타나
    "4038173": "dc",                    # 2017 16강 타라즈
    "4038181": "dsf", "4038182": "dsf", # 2017 준결승 오르다바시 2경기
    "4038184": "df",                    # 2017 결승 아티라우
    # UEFA컵(~2008-09): 1·2 = 1라운드(두 경기, 본선 직전 단계) → 예선 비중, 3~6 = 조별, 8~13 = 32강·16강·8강, 14·15 = 준결승, 16 = 결승
    "3977156": "elq", "3977368": "elq", "983065": "elq", "983112": "elq",
    "986386": "elq", "986402": "elq", "27525": "elq", "27914": "elq", "985626": "elq", "985629": "elq",
    "38258": "elq", "38720": "elq", "84502": "elq", "84514": "elq",
    "30166": "elg", "30192": "elg", "30739": "elg", "30755": "elg", "46130": "elg", "46145": "elg", "49255": "elg", "49272": "elg",
    "85457": "elg", "85474": "elg", "87743": "elg", "88151": "elg",
    "49864": "elk", "49880": "elk", "52452": "elk", "52460": "elk", "52528": "elk", "52532": "elk",
    "88407": "elk", "88950": "elk", "89579": "elk", "89587": "elk", "90152": "elk", "90156": "elk",
    "90913": "elsf", "909763": "elf",
    # 챔스 2008-09 조별 BATE 2경기, 챔스 예선 2013-14 플레이오프 파수스 2경기
    "923871": "clg", "923895": "clg", "2360894": "clq", "2360904": "clq",
}
UEFA_CIDS = {"UI", "UEQ", "UEFA", "CL", "CLQ", "ELQ", "EL", "USC"}
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    if cid == "ELQ": return "elq"
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC and CUP_CODE[gid] != next(iter(_OC[gid]))]

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
_XL = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    mm = re.match(r"(\d+) (\d{4}-\d\d-\d\d) \S+ (home|away) (\d+)-(\d+) \(club-opp\)", r["other_leg"])
    if mm: _XL[r["gameId"]] = (mm.group(2), int(mm.group(4)), int(mm.group(5)))
# TM 경기 기록에 차전 표시가 없는 두 경기 합산 중 TM 일정(raw/tm_two_leg_ties_extra.csv)에도 다른 차전이 없는 것
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
    "3363651": (2, "2003-10-14", (2, 0)),   # 러시아컵 2003-04 1/16 카마즈 홈 2차전: 1차전 원정 2-0(zenit-history 경기 목록, 아르샤빈 결장)
}
GROUP_CODES = {"clg", "elg"}
def is_leg(g):
    if comp_of(g) in GROUP_CODES or comp_of(g) == "lg": return False
    gid = g["gameId"]
    return gid in MANUAL_TIE or bool(_legj(gid)) or gid in _XL

def ko_of(g):
    if comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in GROUP_CODES: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1, 1)   # UEFA 대회: 2020-21까지 원정 다득점(연장 포함)
    if cid == "RUP": return (1, 1)       # 러시아컵 두 경기 합산: 원정 다득점·연장
    if cid == "KAZP": return (1, 1)      # 카자흐스탄컵 준결승 두 경기: 원정 다득점·연장. 규정 원문은 못 찾음 — 원정 다득점은 en.wiki 2019 카자흐스탄컵 준결승(오르다바시-아티라우 합계 1-1, 원정 다득점 진출)과
                                         # kazpravda.kz 기사('이번 시즌부터 유럽처럼 원정 다득점 규칙 폐지')로 그 전 시즌 사용 확인, 연장은 미확인(2023 준결승 연장 기사 inbusiness.kz). 아르샤빈의 두 준결승(2016 합계 4-0, 2017 3-1)은 결과와 무관
    if cid == "CGB": return (1, 1)       # 잉글랜드 리그컵 준결승: 2017-18까지 원정 다득점·연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if gid in MANUAL_TIE:
        leg, od, (ours, theirs) = MANUAL_TIE[gid]
    elif _legj(gid):
        j = _legj(gid); club = g["clubId"]
        ours, theirs = (j["home"], j["away"]) if j["homeClubId"] == club else (j["away"], j["home"])
        leg = 2 if MI[gid]["firstLegScore"] else 1
    else:
        od, ours, theirs = _XL[gid]
        leg = 2 if od < ldate(g) else 1
    if leg == 2: return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 제니트(2000~2009.2) → 아스널(2009.2~2012.2) → 제니트 임대(2012.3~5) → 아스널(2012.8~2013.1) → 제니트(2013.7~2015.5) → 쿠반(2015.7~10) → 카이라트(2016~2018)
CLUBS = [("zenar", "2009-02-01"), ("arsar", "2012-03-01"), ("zenar", "2012-07-01"), ("arsar", "2013-07-01"), ("zenar", "2015-07-01"),
         ("kubar", "2016-03-01"), ("kaiar", None)]
TM_CLUB = {"964": "zenar", "11": "arsar", "2439": "kubar", "10482": "kaiar"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    y = int(d[:4])
    if c == "zenar":
        # 러시아 리그: 2010년까지 달력 연도, 2011.3~2012.5 한 시즌(2011-12), 2012-13부터 가을~봄(7월 개막·수퍼컵). CSKA 혼다 자료와 같은 방식
        if y <= 2010: return str(y)
        if d < "2012-07-01": return "2011-12"
        s_ = y if d[5:] >= "07-01" else y - 1; return f"{s_}-{str(s_ + 1)[2:]}"
    if c == "kubar":   # 러시아 2015-16(7월 개막)
        s_ = y if d[5:] >= "07-01" else y - 1; return f"{s_}-{str(s_ + 1)[2:]}"
    if c == "kaiar": return d[:4]   # 카자흐스탄 리그 = 달력 연도
    return eu(d, 8)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = str(s).strip()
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

# 골 시각: TM 기준. 1분 이내 차이는 TM 그대로. 고친 것(judgments.md 2절):
#  - 2007.9.20 UEFA컵 스탕다르 홈 2골: TM 32·68분 → UEFA 경기 기록·zenit-history 골 목록·경기 페이지 36·65분
#  - 2003.11.1 사투르 원정 셋째 골: TM 45분 → zenit-history 경기 페이지·sport-express 경기 기록 45+3분(전반 추가시간)
EV_MIN_FIX = {("84502", "32", ME): "36", ("84502", "68", ME): "65", ("2836376", "45", ME): "45+3"}
PK_FIX = {}
GOAL_EXCL = {}

SE = "sport-express.ru 경기 기록"
ZH = "zenit-history.ru 경기 페이지"
def vesti(d):
    return VESTI.get(d, "vesti.kz 경기 프로토콜")
VESTI = {}
with open(os.path.join(HERE, "vesti_ids.csv"), encoding="utf-8") as _f:   # 카이라트 경기 날짜 -> vesti.kz 경기 번호(수집 2026-12-18)
    for r in csv.DictReader(_f): VESTI[r["date"]] = f"vesti.kz/competition/{r['id']}/ 프로토콜"

# TM 도움 개별 판정: key "현지 날짜|분" -> (넣음 여부, 근거)
A_CHECK = {
    # TM과 두 번째 출처가 엇갈린 2014.8 전 도움(judgments.md 3절)
    "2001-04-18|63": (True, f"TM + {ZH}(바샤노비치 골, 아르샤빈 도움); {SE}(번호 3743)는 데멘코 도움 — TM·zenit-history 두 출처를 따름"),
    "2002-08-29|21": (False, f"TM만 — {ZH}는 필라토프 도움; 스포르트-엑스프레스 신문 2002-08-30호 경기 기록 'РАНДЖЕЛОВИЧ (Филатов, Аршавин, угловой), 22'(아르샤빈 코너킥 → 필라토프 → 란젤로비치, 마지막 패스는 필라토프; sport-express.net/newspaper/2002-08-30/4_1/)"),
    "2003-03-15|20": (False, f"TM만 — {ZH}·{SE}(번호 33) 모두 카툴스키 골 스피바크 도움(17분)"),
    "2003-06-23|51": (True, f"TM + {SE}(번호 140, 케르자코프 골 아르샤빈 도움); {ZH}는 마카로프 도움"),
    "2006-10-01|25": (False, f"TM만 — {ZH}·{SE}(번호 4577) 모두 리크센 골 도움 없음"),
    "2007-04-08|66": (False, f"TM만 — {ZH}·{SE}(번호 20989) 모두 지랴노프 골 도움 없음"),
    "2007-08-11|77": (False, f"TM만 — {ZH}·{SE}(번호 21116) 모두 지랴노프 골 도움 없음"),
    "2007-09-23|18": (False, f"TM만 — {ZH}·{SE}(번호 21150) 모두 포그레뱍 골 지랴노프 도움"),
    "2007-10-21|35": (True, f"TM + {SE}(번호 21174, 포그레뱍 골 아르샤빈 도움); {ZH}는 김동진 도움"),
    "2007-11-29|78": (True, f"TM + {ZH}(이오노프 골 아르샤빈 도움); UEFA 경기 기록은 지랴노프 도움"),
    "2008-03-12|39": (False, f"TM만 — UEFA 경기 기록·{ZH} 모두 포그레뱍 골 지랴노프 도움"),
    "2008-09-13|23": (False, f"TM만 — {ZH}·{SE}(번호 51705) 모두 크리자나치 골 도움 없음, sports.ru 경기별 기록 도움 0"),
}
# TM에 아르샤빈 도움이 없는 골에 넣는 도움: key "현지 날짜|TM 분" -> 근거
ADD_A = {
    "2006-02-23|55": f"{ZH}(케르자코프 골, 아르샤빈 도움) + UEFA 경기 기록 ASSIST 아르샤빈(56분); TM 도움 칸 빈칸",
    "2006-03-30|45": f"{ZH}(케르자코프 골, 아르샤빈 도움) + UEFA 경기 기록 ASSIST 아르샤빈(45+1분); TM 도움 칸 빈칸",
    "2008-02-13|64": f"{ZH}(포그레뱍 골, 아르샤빈 도움) + UEFA 경기 기록 ASSIST 아르샤빈(65분); TM 도움 칸 빈칸",
    # 2014.8 전 zenit-history만 있던 후보 중 스포르트-엑스프레스(SE) 신문 경기 기록·기사로 두 번째 출처를 찾은 것
    "2002-08-15|75": f"{ZH}(오시포프 골, 아르샤빈 도움) + SE 신문 2002-08-17호 경기 기록 'ОСИПОВ (Аршавин), 72'(sport-express.net/newspaper/2002-08-17/4_1/); TM 도움 칸 빈칸",
    "2004-09-16|32": f"{ZH}(고르시코프 골, 아르샤빈 도움) + SE 신문 2004-09-17호 경기 기록 'ГОРШКОВ (Аршавин, Спивак), 32'·기사(아르샤빈 왼쪽 크로스를 고르시코프 헤더; sport-express.net/newspaper/2004-09-17/2_1/); TM 도움 칸 빈칸",
    "2004-09-16|53": f"{ZH}(케르자코프 골, 아르샤빈 도움) + SE 신문 2004-09-17호 경기 기록 'КЕРЖАКОВ (Аршавин), 53'·기사(아르샤빈이 둘을 제치고 내준 공); TM 도움 칸 빈칸",
    "2005-08-11|15": f"{ZH}(케르자코프 골 16분, 아르샤빈 도움) + SE 신문 2005-08-12호 기사(케르자코프가 빈 공간으로 뛰자 아르샤빈 패스로 골; sport-express.net/newspaper/2005-08-12/1_1/); TM 도움 칸 빈칸",
    "2007-03-14|69": f"{ZH}(고르시코프 골, '아르샤빈, 코너킥') + SE 신문 2007-03-15호 기사(아르샤빈 코너킥이 문전 혼전으로, 골키퍼가 머뭇거린 사이 고르시코프가 밀어 넣음; sport-express.net/newspaper/2007-03-15/2_1/); TM 도움 칸 빈칸",
    "2018-08-26|73": "vesti.kz/competition/78622/ 프로토콜(에세올라 골, 아르샤빈 도움) + sports.ru 경기 기사(카이라트 발표 인용 '1분 뒤 도움, 추가시간에 또 하나'); TM 도움 칸 빈칸",
    "2018-08-26|92": "vesti.kz/competition/78622/ 프로토콜(에세올라 90+2분 골, 아르샤빈 도움) + sports.ru 경기 기사(같은 기사); TM 도움 칸 빈칸",
}
SEC = {}
for r in rd("assists_second_sources.csv"):
    if r["tm_minute"]: SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    s = SEC.get((d, tm_min(e)))
    if s is None: sys.exit("도움 두 번째 출처 행 없음 " + k)
    zh_ok = "Arshavin assist: 1" in s["zenit_history"]
    uefa_ok = s["uefa_api"].startswith("UEFA ASSIST Arshavin")
    espn_ok = "commentary 1" in s["espn"] or s["espn"].startswith("ESPN 도움")
    src = "; ".join(x for x in ["zenit-history 경기 페이지 도움자" if zh_ok else "", "UEFA 도움자" if uefa_ok else "", "ESPN 해설 도움자" if espn_ok else ""] if x)
    if d >= GAP:
        # 카이라트: vesti.kz 경기 프로토콜(득점자·도움자·분)로 모두 확인(judgments.md 3절)
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + "; ".join(x for x in [vesti(d), src] if x))); return None
    if not (zh_ok or uefa_ok or espn_ok) and G[gid]["clubId"] == "964":
        sys.exit("제니트 경기인데 두 번째 출처 없는 도움(판정 필요) " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src or "TM 단독"))); return None


raw_rows, judg = [], []
ADD_USED = set()
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    has_add = any(f"{ldate(g)}|{mins(tm_min(e))[0]}" in ADD_A for e in EVS[gid])
    if not has_add and not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue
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
        ak = f"{ldate(g)}|{mins(tm_min(e))[0]}"
        add = ak in ADD_A and e["scorer_id"] != ME and sd == side and not is_og(e)
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a or add): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if add:
            ADD_USED.add(ak)
            judg.append(("TM 밖 도움 추가", ldate(g), opp(g), tm_min(e), e["scorer"], ADD_A[ak]))
            A_STATUS.append((ldate(g), gid, tm_min(e), e["scorer"], "넣음(TM 밖): " + ADD_A[ak]))
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split()))); continue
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
if set(ADD_A) - ADD_USED: sys.exit("쓰이지 않은 도움 추가 " + str(set(ADD_A) - ADD_USED))
if set(A_CHECK) - {f"{a[0]}|{mins(a[2])[0]}" for a in A_STATUS}: sys.exit("쓰이지 않은 도움 판정 " + str(set(A_CHECK) - {f"{a[0]}|{mins(a[2])[0]}" for a in A_STATUS}))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "arv.js") or "src/data/" + b not in TRACKED: continue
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
        "moscow", "dynamo", "spartak", "lokomotiv", "torpedo", "krasnodar", "sporting"}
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

MAN = {}   # 직접 라벨: (key, 시즌) -> lv
MANV = {}
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_arshavin.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 6절)

# 자동 라벨: raw/opp_ranks.csv(elo/league_points_*.json 순위표 자동 대조) — 같은 경기 다른 선수 자료·직접 라벨·기존 팀×시즌 값이 없을 때만
_SUF = {"러시아 1부": "Russian Premier League", "카자흐스탄 1부": "Kazakhstan Premier League", "그리스 1부": "Super League Greece",
        "포르투갈 1부": "Primeira Liga", "스코틀랜드 1부": "Scottish Premier League", "세르비아 1부": "Serbian SuperLiga", "덴마크 1부": "Danish Superliga",
        "알바니아 1부": "Kategoria Superiore", "이스라엘 1부": "Israeli Premier League", "노르웨이 1부": "Tippeligaen", "에레디비시": "Eredivisie"}
BIG5 = ("프리미어리그", "라리가", "분데스리가", "리그1", "세리에A")
AUTO = {}
for r in rd("opp_ranks.csv"):
    mm = re.match(r"^(\d+)/(\d+)$", r["rank_final"])
    if not (r["table_key"] and mm): continue
    tk = r["table_key"]
    if tk.startswith(BIG5): lv = f"{tk} {mm.group(1)}위"
    else:
        hd = re.match(r"^(.*?) \d{4}", tk).group(1)
        suf = _SUF.get(hd)
        if hd == "러시아 1부" and r["league_season"] in ("2000", "2001"): suf = "Russian Top Division"
        lv = f"{tk} {mm.group(1)}위/{mm.group(2)}팀" + (f" ({suf})" if suf else "")
    AUTO[(key(opp(r["opponent"])), r["date_local"])] = lv
    AUTO.setdefault((key(opp(r["opponent"])), "S" + r["league_season"]), lv)

def seasons_for(cid, d):
    s = [season_of(d), d[:4]]
    for x in (eu(d, 8), eu(d, 7)):
        if x not in s: s.append(x)
    return s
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
    for s in seasons_for(cid, d):
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    lv = AUTO.get((k, d))
    if lv is None:
        for s in seasons_for(cid, d):
            lv = AUTO.get((k, "S" + s))
            if lv: break
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["순위표 자동 라벨"] += 1
        ELO_LOG[(o, d)] = ("auto", e, lv); NEW_TS[(o, season_of(d))] = (e, lv); return e, lv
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
VRE = re.compile(r"Arshavin|아르샤빈")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(이 선수 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("이 선수 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 이 선수 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
SEASON_BAD = []
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    sn = season_of(ldate(g)); tms = g["season"]
    ok = (tms == sn) if len(sn) == 4 else (sn[2:4] + "/" + sn[5:7] == tms)
    if not ok: SEASON_BAD.append((g["gameId"], ldate(g), g["competitionId"], tms, sn))
CLUB_KO = {"zenar": "제니트", "arsar": "아스널", "kubar": "쿠반", "kaiar": "카이라트"}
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
    print("COMP_CHECK", COMP_CHECK, "CUP_CHECK", CUP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SEASON_BAD", collections.Counter((x[2], x[3], x[4]) for x in SEASON_BAD))
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_arshavin.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf",
            "UI", "UEQ", "UEFA_CIDS", "ELQ", "CLQ", "RU1", "RUP", "RUSS", "KAS1", "KAZM", "KAZP", "KASC", "USC", "GB1", "FAC", "CGB", "CUP_CODE", "MANUAL_TIE", "PK_FIX",
            "zenar", "arsar", "kubar", "kaiar", "lg", "DATE_FIX", "ADD_A", "A_CHECK", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const ARV_E={J(E)};\nconst ARV_M={J(M)};\nconst ARV_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "season_vs_tm": SEASON_BAD,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
