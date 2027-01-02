#!/usr/bin/env python3
"""제이제이 오코차 (Jay-Jay Okocha, Transfermarkt 3708): raw/ -> okocha.json + players/okocha/oko.js (판정 근거는 judgments.md)

  python3 players/okocha/build_okocha.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/okocha/build_okocha.py --debug | --stat | --ties

퍄니치 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 시니어 클럽 경기 중 프로 리그 시즌(프랑크푸르트·페네르바체·PSG·볼턴·헐). 노인키르헨(1990~92 오버리가 쥐트베스트,
당시 아마추어 3부)은 프로 리그 규칙으로 제외, 카타르 SC(2006-07)는 경기 단위 자료가 없어 제외.
골은 TM 경기 기록 + DFB 데이터센터·UEFA·soccerbase·ESPN·영어 위키 경기 상자·RSSSF(raw/goals_check.csv).
도움은 모두 2014.8 전이라 TM(선례), PK 유도·슈팅 리바운드·자책골 유도 제외.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "oko.js")
OUT_JSON = os.path.join(HERE, "okocha.json")
ME = "3708"
ME_KO = "제이제이 오코차"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_SENIOR = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
# 노인키르헨(TM 클럽 328, 오버리가 쥐트베스트 = 1990-92 독일 아마추어 3부): 프로 리그 규칙으로 리그 경기 전부 제외(24경기 6골)
EXCL_CLUB = {"328"}
NEUN = [g for g in ALL_SENIOR if g["clubId"] in EXCL_CLUB]
GAMES = [g for g in ALL_SENIOR if g["clubId"] not in EXCL_CLUB]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
# 같은 분 골 순서: 골 뒤 스코어 합 순(2002.11.2 버밍엄전 72분 사비지 2-0 → 오코차 2-1)
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0) + int(e["addedTime"] or 0) * 0, sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 다른 출처 여럿이 TM과 다른 경기는 고침(raw/date_source_diffs.csv, judgments.md 2절).
DATE_FIX = {
    "1168093": "1993-12-07",   # UEFA컵 3라운드 2차전 데포르티보 원정: TM 12-08, UEFA API(1993-12-07 20:00Z)·DFB·eintracht-archiv(Termin 07.12.1993)
    "2313958": "1994-09-15",   # UEFA컵 1라운드 1차전 올림피야 원정: TM·DFB 09-13, UEFA API(09-15 18:20Z)·en.wiki 시즌 문서·eintracht-archiv(15.09.1994)
    "1169741": "1994-10-19",   # UEFA컵 2라운드 1차전 라피드 부쿠레슈티 원정: TM·DFB 10-18, UEFA API·en.wiki·eintracht-archiv(19.10.1994 수요일 저녁)
    "1169742": "1994-11-01",   # UEFA컵 2라운드 2차전 라피드 홈: TM·DFB 11-02, UEFA API(11-01 19:20Z)·en.wiki·eintracht-archiv(01.11.1994)
    "2536544": "1995-07-22",   # 인터토토 조별 슈타이어 홈: TM 07-23, UEFA API·en.wiki·eintracht-archiv(22.07.1995)
    "2997469": "2000-03-05",   # 쿠프 드 프랑스 16강 스트라스부르 원정: TM 자정 자리표시 03-06, fr.wiki 경기 상자(일요일 2000.3.5 17:00)·en.wiki 시즌 문서
    "6767": "2004-04-12",      # 울버햄프턴 원정: TM 04-11, en.wiki 볼턴 2003-04 시즌 문서(BBC 리포트)·soccerbase 04-12(부활절 월요일)
    "28545": "2005-02-27",     # 뉴캐슬 원정: TM 02-26, en.wiki 볼턴 2004-05 시즌 문서·soccerbase 02-27(다른 선수 자료 fhi·shr은 02-26)
    "38103": "2006-04-30",     # 토트넘 원정: TM 04-29, en.wiki 볼턴 2005-06 시즌 문서·soccerbase·토트넘 선수 자료 5명(jdf·len·lyp·mck·rkn) 04-30
}
MIN_FIX = {}   # 연장·승부차기 11경기 모두 TM 값이 교체·연장 기록과 맞음. 1998.2.11 트라브존스포르 컵 원정은 74분 중단(몰수)이라 TM 74분 그대로
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 같은 팀을 다른 선수 자료와 같은 이름으로(통합표 팀 이름 맞춤)
OPP_RENAME = {"FC Rapid 1923": "Rapid Bucharest"}   # TM 'FC Rapid 1923' = 라피드 부쿠레슈티(아넬카 자료 표기)
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*-\s*\d{4}\s*\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_file"] == "riq.js": continue   # 2001.3.7 같은 날 리켈메 자료의 '데포르티보 칼리'(리베르타도레스)는 다른 경기
    g = G.get(r["okocha_gameId"])
    if g and r["other_date"] in (r["okocha_date"], ldate(g)): _OC[r["okocha_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"L1", "TR1", "FR1", "GB1", "GB2"}
SUPER = {"TRS"}   # 튀르키예 대통령컵(슈퍼컵) = 국내컵 결승 비중
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·DFB 경기 페이지 제목·RSSSF·위키백과.
CUP_CODE = {
    # DFB-포칼: 1992-93 3라운드(32강)·16강, 8강 카를스루에(승부차기), 1993-94 2·3라운드, 1994-95 1·2라운드, 1995-96 2라운드
    "1105150": "dc", "1105154": "dc", "1105157": "dk", "994649": "dc", "982233": "dc", "1090236": "dc", "1090252": "dc", "1080479": "dc",
    # UEFA컵: 1라운드 = elq, 2라운드 이후 = elk(같은 시기 다른 선수 자료와 같은 규칙)
    "2289230": "elq",                      # 1992-93 1라운드 2차전 비드제프
    "2289177": "elk", "2289162": "elk",    # 1992-93 2라운드 갈라타사라이
    "1168010": "elq",                      # 1993-94 1라운드 1차전 디나모 모스크바
    "1168062": "elk",                      # 1993-94 2라운드 1차전 드니프로
    "1168085": "elk", "1168093": "elk",    # 1993-94 3라운드 데포르티보
    "2313958": "elq", "2313959": "elq",    # 1994-95 1라운드 올림피야
    "1169741": "elk", "1169742": "elk",    # 1994-95 2라운드 라피드 부쿠레슈티
    "2267005": "elq", "2267006": "elq",    # 1997-98 1라운드 스테아우아
    "1173194": "elq", "1173195": "elq",    # 2001-02 1라운드 라피드 부쿠레슈티(아넬카 자료 elq)
    "38288": "elq", "38756": "elq",        # 2005-06 1라운드 로코모티프 플로브디프
    "46145": "elg", "49256": "elg",        # 2005-06 조별
    # 인터토토: 1995 조별(리그식)·2001 녹아웃(두 경기 합산) 모두 elq(다른 선수 자료와 같음)
    "2536540": "elq", "2536542": "elq", "2536544": "elq",
    "2232788": "elq", "2232765": "elq", "2232766": "elq",
    # 챔스: 1996 예선, 1996-97 조별
    "3084234": "clq", "3084236": "clq", "990507": "clg", "990515": "clg",
    # 컵위너스컵 1998-99 1라운드(32강, 예선 다음) = UEFA컵 2라운드 이후와 같은 elk(솔샤르 몰데 1995 1라운드 PSG전 선례)
    "990304": "elk", "990320": "elk",
    # 튀르키예컵: 1996-97 6라운드(16강) 마르마리스, 8강 베식타시 1·2차전, 1997-98 6라운드(16강, 두 경기) 안탈리아, 8강 트라브존 1·2차전
    "3331251": "dc", "3331265": "dk", "3331261": "dk", "3392550": "dc", "3391711": "dk", "3391706": "dk",
    # 쿠프 드 라 리그: 1998-99 32강 생테티엔·8강 몽펠리에, 1999-2000 8강 낭시·준결승 바스티아·결승 괴뇽
    "2690921": "dc", "2690945": "dk", "2690883": "dk", "2690884": "dsf", "2690886": "df",
    # 쿠프 드 프랑스: 1999-2000 16강 스트라스부르, 2000-01 64강 투아르(연장), 2001-02 32강 뤼송
    "2997469": "dc", "2997451": "dc", "2994134": "dc",
    # FA컵: 2002-03 3라운드 선덜랜드, 2005-06 3라운드 왓퍼드·5라운드 웨스트햄(재경기 포함)
    "2839208": "dc", "945500": "dc", "945538": "dc", "945546": "dc",
    # 리그컵: 2003-04 2·3라운드, 5라운드(8강) 사우샘프턴, 준결승 1차전 애스턴 빌라, 결승 미들즈브러; 2005-06 4라운드 레스터
    "2815843": "dc", "2816298": "dc", "2816361": "dk", "2816366": "dsf", "2816369": "df", "2365809": "dc",
}
GROUP = {"2536540", "2536542", "2536544"}   # 인터토토 1995 조별(리그식, 무승부 1점)
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "UEFA", "UI", "EPP"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만 필요). 다른 차전 스코어는 TM 일정(raw/tm_two_leg_ties_extra.csv)·RSSSF·UEFA.
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
    "2289230": (2, "1992-09-16", (2, 2)),   # UEFA컵 1라운드 비드제프: 1차전 원정 2-2(오코차 명단 제외)
    "1168010": (1, "1993-09-29", (0, 0)),   # UEFA컵 1라운드 디나모 모스크바 원정 1차전(2차전 홈 1-2)
    "1168062": (1, "1993-11-03", (0, 0)),   # UEFA컵 2라운드 드니프로 홈 1차전(2차전 원정 0-1)
    "1169742": (2, "1994-10-19", (1, 2)),   # UEFA컵 2라운드 라피드 부쿠레슈티: 1차전 원정 1-2
    "3084236": (2, "1996-08-07", (1, 0)),   # 챔스 예선 마카비 텔아비브: 1차전 원정 1-0
    "2267006": (2, "1997-09-16", (0, 0)),   # UEFA컵 1라운드 스테아우아: 1차전 원정 0-0
    "3392550": (2, "1997-12-02", (3, 1)),   # 튀르키예컵 6라운드 안탈리아스포르: 1차전 원정 3-1(RSSSF 'Antalyaspor 1-3 0-1 Fenerbahçe')
    "990320": (2, "1998-09-17", (1, 1)),    # 컵위너스컵 1라운드 마카비 하이파: 1차전 홈 1-1
    "2232788": (2, "2001-07-01", (3, 0)),   # 인터토토 2라운드 야즈 포리: 1차전 홈 3-0(오코차 명단 제외)
    "2232766": (2, "2001-07-15", (1, 0)),   # 인터토토 3라운드 타브리야: 1차전 원정 1-0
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
    if cid == "TRP": return (1, 1)       # 튀르키예컵 두 경기 합산: 2020-21까지 원정 다득점·연장
    if cid == "CGB": return (1, 1)       # 잉글랜드 리그컵 준결승: 2017-18까지 원정 다득점·연장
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
# (노인키르헨 1990~92 제외) 프랑크푸르트(1992.1~1996) → 페네르바체(1996.7~1998) → PSG(1998.7~2002) → 볼턴(2002.7~2006)
# → (카타르 SC 2006-07, 경기 자료 없음) → 헐 시티(2007.7~2008.6, 은퇴)
CLUBS = [("ffmok", "1996-07-01"), ("fenok", "1998-07-01"), ("psgok", "2002-07-01"), ("bolok", "2007-07-01"), ("hulok", None)]
TM_CLUB = {"24": "ffmok", "36": "fenok", "583": "psgok", "355": "bolok", "3008": "hulok"}
CAL = set()
JUL10 = set()
JUL1 = {"ffmok", "psgok"}   # 1995.7.8 인터토토(1995-96)·2001.7.8 인터토토(2001-02)·2000.7.28 리그1 개막(2000-01)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    return eu(d, 7 if club_of(d) in JUL1 else 8)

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

# 골 시각은 TM 그대로(다른 출처와 1~5분 차이는 judgments.md 3절 표). 고친 것 없음.
EV_MIN_FIX = {}
PK_FIX = {}   # 2006.3.26 미들즈브러전 58분 'Penalty rebound'는 TM도 PK 아님(막힌 PK 리바운드) — 일반 골
GOAL_EXCL = {}

A_CHECK = {}      # 2014.8 이후 도움 없음(모두 TM 선례)
SEC = {}
for r in rd("assists_second_sources.csv"):
    if r["tm_minute"]: SEC[(r["gameId"], r["tm_minute"])] = r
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
    s = SEC.get((gid, tm_min(e))) or {}
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    src = "; ".join(x for x in [s.get("assist_second_source", ""), s.get("uefa_assist_name", "") and "UEFA 도움 " + s["uefa_assist_name"],
                                 s.get("espn_roster", "")] if x)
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

ADD_A = []   # TM에 오코차 도움 행이 없는 도움: 없음(ESPN에만 있는 도움 4개는 넣지 않음, judgments.md 4절)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "oko.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_okocha.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
GC = [r for r in GC if r["club"] != "Neunkirchen"]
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
VRE = re.compile(r"Okocha|오코차")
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
# TM 시즌 표기와 다른 경기: 1997.3.12 튀르키예 대통령컵(TM 95/96, 1996년 대회를 1997년 3월에 치름) — 경기 날짜 기준 1996-97
SEASON_OK = {"3074631"}
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"ffmok": "프랑크푸르트", "fenok": "페네르바체", "psgok": "PSG", "bolok": "볼턴", "hulok": "헐 시티"}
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
NEUN_N = (len(NEUN), sum(int(g["goals"] or 0) for g in NEUN), sum(int(g["assists"] or 0) for g in NEUN), sum(int(g["playedMinutes"] or 0) for g in NEUN))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "NEUN", NEUN_N)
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
exec(open(os.path.join(HERE, "note_okocha.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "UCOL", "GB1", "GB2", "FR1", "L1", "TR1", "TRP", "TRS", "UI", "EPP", "CGB", "FAC", "FRC", "FRL", "DFB", "CLQ", "SW93", "CUP_CODE", "MANUAL_TIE", "PK_FIX",
            "ffmok", "fenok", "psgok", "bolok", "hulok", "lg", "EXTRA_M", "DATE_FIX", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const OKO_E={J(E)};\nconst OKO_M={J(M)};\nconst OKO_NOTE={J(NOTE)};\n")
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
