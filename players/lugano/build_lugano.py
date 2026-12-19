#!/usr/bin/env python3
"""디에고 루가노 (Diego Lugano, Transfermarkt 13829): raw/ -> lugano.json + players/lugano/lgn.js (판정 근거는 judgments.md)

  python3 players/lugano/build_lugano.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/lugano/build_lugano.py --debug | --stat | --ties

퍄니치 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv, 날짜·상대가 같은 행)의
코드를 쓰고(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
TM 성인 450경기(헤켄 U21 1경기·2004-02-29 벤치 1경기 제외) + TM에 없는 경기 11개(플라사 콜로니아 2002 5경기, 세로 포르테뇨 2015 6경기: EXTRA_M·EXTRA_E).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·TFF 공식 경기 페이지. 도움은 2014.8 전 TM(선례), 뒤는 TM + ESPN keyEvent(1개).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lgn.js")
OUT_JSON = os.path.join(HERE, "lugano.json")
ME = "13829"
ME_KO = "디에고 루가노"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 성인 경기만(헤켄 U21 예비팀 2015-03-31 1경기 제외).
# 2004-02-29 파울리스타 리우 브랑쿠 원정(5056113): TM 선수 성적은 출전 분 빈칸이지만 TM 경기 기록 교체 행에 '루가노 투입(호드리구 대신), 분 0(=분 미상)',
# 포르투갈어 위키 2004 파울리스타 6경기(TM 6경기와 같음) → 교체 출전으로 넣고 출전 분은 TM 교체 투입 경기 평균으로 추정(SUB_AVG, 다섯째 값 1)
_ALL = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
SUB_UNK = {"5056113"}
BENCH = [g for g in _ALL if g["playedMinutes"] in ("", "0") and g["gameId"] not in SUB_UNK]
GAMES = [g for g in _ALL if g["playedMinutes"] not in ("", "0") or g["gameId"] in SUB_UNK]
_SUBS = [int(g["playedMinutes"]) for g in _ALL if g["isStarting"] == "0" and g["playedMinutes"] not in ("", "0")]
SUB_AVG = round(sum(_SUBS) / len(_SUBS))
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 출처가 맞서는 경기는 현지 기록으로 고침(raw/date_source_diffs.csv).
DATE_FIX = {
    "4892495": "2005-01-20",   # 파울리스타 1라운드 이투아누: TM 01-19(킥오프 미정), 영어 위키 경기 상자 1.20 20:30·UOL 경기 기사 1.20
    "4893131": "2005-01-23",   # 2라운드 아메리카(SP): TM 01-22, 위키·UOL 1.23(일요일)
    "4896621": "2005-01-27",   # 3라운드 인테르나시오나우 지 리메이라: TM 01-26, 위키·UOL 1.27
    "4896630": "2005-01-30",   # 4라운드 우니앙 상주앙: TM 01-29, 위키·UOL 1.30(일요일)
    "4897702": "2005-02-05",   # 5라운드 우니앙 바르바렌시: TM 02-04, 위키·UOL 2.5
    "995248": "2010-02-04",    # 튀르키예컵 8강 부르사스포르: TM 02-03, TFF 공식 경기 페이지 4.02.2010 20:00·영어 위키 2.4
    "2713381": "2016-08-04",   # 브라질 리그 아틀레치쿠-MG: TM 08-03(UTC 22:30 = 현지 19:30인데 실제 경기는 8.4 목요일), ESPN·위키·globoesporte 8.4, 같은 경기 다른 선수 자료 8.4
    "4227680": "2016-09-22",   # 코파 두 브라질 16강 1차전 주벤투지: TM 09-23, ESPN·Terra 경기 기사·위키 9.22
}
MIN_FIX = {}   # 연장·승부차기 6경기 모두 TM 값이 교체·연장 기록과 맞음(2003.12.3·2004.9.22 수다메리카나는 연장 없이 승부차기)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {"Buca Gelistirme Spor": "Bucaspor"}   # 같은 경기 니앙 자료·통합표 이름
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return OPP_RENAME.get(o, o)

@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# ---------------------------------------------------------------- 대회 코드
OC_SKIP = {("5064925", "kak.js")}   # 2004.3.14 CA 주벤투스(SP)전 ↔ 카카 자료 밀란-유벤투스(다른 경기)
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] != r["lugano_date"]: continue
    if (r["lugano_gameId"], r["other_file"]) in OC_SKIP: continue
    if r["relation"].startswith("teammate") and norm(r["other_opponent"]) != norm(r["opponent"]) and not (set(norm(r["other_opponent"]).split()) & set(norm(r["opponent"]).split()) - {"fc", "sc", "club", "de", "cf", "ca", "ac"}): continue   # 상대가 다른 행(다른 경기) 제외
    _OC[r["lugano_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"BRA1", "TR1", "FR1", "ES1", "GB1", "SE1"}
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·영어 위키 시즌 문서·같은 대회 다른 선수 자료.
CUP_CODE = {
    "3297532": "lib",                       # 리베르타도레스 2003 조별 오리엔테 페트롤레로(나시오날)
    "3298928": "csa", "3298989": "csa",     # 수다메리카나 2003 브라질 예선(그레미우)·2단계 2차전(플루미넨시, 1차전 9.17 같은 경기 다른 선수 자료 csa)
    "3299003": "csak",                      # 수다메리카나 2003 8강 2차전 더 스트롱기스트
    "3299144": "csa", "3299145": "csa",     # 수다메리카나 2005 브라질 예선 인테르나시오나우 1·2차전
    "3298130": "lib",                       # 리베르타도레스 2005 조별 우니베르시다드 데 칠레 원정
    "3298214": "libk",                      # 리베르타도레스 2005 8강 2차전 티그레스
    "3298219": "libsf", "3298220": "libsf", # 2005 준결승 리버 플레이트 1·2차전
    "3298223": "libf", "3298224": "libf",   # 2005 결승 아틀레치쿠-PR 1·2차전
    "3298240": "lib", "3298242": "lib", "3298244": "lib", "3298246": "lib", "3298247": "lib",   # 리베르타도레스 2006 조별
    "3298337": "lib", "3298338": "lib",     # 2006 16강 팔메이라스 1·2차전
    "3298351": "libk",                      # 2006 8강 1차전 에스투디안테스 원정
    "3298357": "libsf", "3298358": "libsf", # 2006 준결승 과달라하라 1·2차전
    "3298361": "libf", "3298362": "libf",   # 2006 결승 인테르나시오나우 1·2차전
    "2670026": "lib",                       # 리베르타도레스 2016 조별 트루히야노스 원정
    "66044": "elq", "66084": "elq",         # UEFA컵 2006-07 1라운드 란데르스(같은 날 다른 선수 자료 elq)
    "66425": "elg", "66454": "elg", "66462": "elg",   # UEFA컵 2006-07 조별
    "66529": "elk",                         # UEFA컵 2006-07 32강 2차전 AZ(같은 날 다른 선수 자료 elk)
    "972886": "elq",                        # 유로파 2009-10 플레이오프 2차전 시옹
    "975259": "elg", "975276": "elg",       # 유로파 2009-10 조별 FCSB
    "1067273": "dc", "1067275": "dc",       # 튀르키예컵 2006-07 조별(가지안테프·이네괼)
    "1067278": "dsf",                       # 튀르키예컵 2006-07 준결승 2차전 겐칠레르빌리이
    "1067279": "df", "1067280": "df",       # 튀르키예컵 2006-07 결승 베식타시 1·2차전(2차전 연장)
    "929456": "dc",                         # 튀르키예컵 2008-09 조별 토카트스포르
    "988896": "dc", "988901": "dc", "989648": "dc", "989680": "dc",   # 튀르키예컵 2009-10 조별
    "995248": "dk",                         # 튀르키예컵 2009-10 8강 1차전 부르사스포르
    "999010": "dsf", "1007064": "dsf",      # 튀르키예컵 2009-10 준결승 마니사스포르 1·2차전
    "1019566": "df",                        # 튀르키예컵 2009-10 결승 트라브존스포르
    "1064698": "dc",                        # 튀르키예컵 2010-11 조별 부자스포르
    "2360822": "dc",                        # 리그컵 2013-14 2라운드 뉴포트
    "2387434": "dc",                        # FA컵 2013-14 3라운드 크리스털 팰리스
    "4227680": "dc",                        # 코파 두 브라질 2016 16강 1차전 주벤투지
    "4247400": "dc",                        # 코파 두 브라질 2017 4라운드 ABC
}
# 파울리스타(BCP1)는 1단계 리그 경기 = 국내컵(낮은 비중), 같은 경기 다른 선수 자료와 같게. 결승 단계(BCPF)는 같은 경기 다른 선수 자료
GROUP = {"3297532", "3298124", "3298130", "3298240", "3298242", "3298244", "3298246", "3298247", "2670026", "2665223",
         "1067273", "1067275", "929456", "988896", "988901", "989648", "989680", "1064698", "1072689"}   # 리그식(무승부 1점): 리베르타도레스 조별·튀르키예컵 조별
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid == "BCP1": return "dc"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM이 두 경기 합산으로 표시하지 않은 합산: 수다메리카나 2003 2단계 플루미넨시(1차전 2003.9.17 홈 1-0, 루가노 미출전) → 2차전
MANUAL_TIE = {"3298989": (2, "2003-09-17", (1, 0))}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if g["competitionId"] == "BCP1": return 0   # 파울리스타 1단계(리그식)
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d, comp):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1, 1)
    if cid == "TRP": return (1, 1)     # 튀르키예컵 두 경기 합산(같은 시기 다른 선수 자료와 같음)
    if cid == "CS": return (0, 0)      # 수다메리카나 2003: 원정 다득점·연장 없이 승부차기(같은 대회 다른 선수 자료와 같음)
    if cid == "CLI":
        if comp == "libf": return (0, 0)   # 리베르타도레스 결승(2006): 원정 다득점·연장 없이 승부차기
        return (1, 0) if d >= "2005-01-01" else (0, 0)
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
    ag, et = tie_rule(g["competitionId"], ldate(g), comp_of(g))
    od, (ours, theirs) = other_leg(gid)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 나시오날(1999~2001, 경기 단위 근거 없음) → 플라사 콜로니아 임대(2001~2002) → 나시오날(2003 초) → 상파울루(2003.5~2006.7) → 페네르바체(2006.8~2011.6)
# → PSG(2011.8~2012) → 말라가 임대(2012-13) → WBA(2013-14) → 헤켄(2015 봄) → 세로 포르테뇨(2015.7~12) → 상파울루(2016~2017.12, 은퇴)
CLUBS = [("naclgn", "2001-07-01"), ("plalgn", "2003-01-01"), ("naclgn", "2003-05-01"), ("saolgn", "2006-08-20"), ("fenlgn", "2011-08-01"),
         ("psglgn", "2012-08-01"), ("mallgn", "2013-08-01"), ("wbalgn", "2015-01-01"), ("haclgn", "2015-07-01"), ("cerlgn", "2016-01-01"), ("saolgn", None)]
TM_CLUB = {"866": "naclgn", "585": "saolgn", "36": "fenlgn", "583": "psglgn", "1084": "mallgn", "984": "wbalgn", "1109": "haclgn"}
CAL = {"naclgn", "plalgn", "saolgn", "haclgn", "cerlgn"}   # 달력 연도 시즌
JUL1 = {"fenlgn"}   # 7월 1일 기준(2008.7.30 챔스 예선 MTK전이 2008-09 시즌)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c in CAL: return d[:4]
    if c in JUL1:
        s_ = int(d[:4]) if d[5:] >= "07-01" else int(d[:4]) - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    if g["gameId"] in SUB_UNK: M.append([ldate(g), opp(g), comp_of(g), SUB_AVG, 1]); continue
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 경기(경기 단위 출전 근거가 있는 것만). 다섯째 값 1 = 출전 분 추정(90분).
EXTRA_M = [
    # 플라사 콜로니아 2002 우루과이 1부: RSSSF uru02 득점자(루가노 골 4·자책골 1)가 유일한 경기 단위 근거
    ["2002-03-09", "Montevideo Wanderers FC", "lg", 90, 1],   # 클라시피카토리오 7라운드 홈 1-1, 82분 골
    ["2002-04-07", "Juventud de Las Piedras", "lg", 90, 1],   # 클라시피카토리오 원정 2-0, 55분 골
    ["2002-10-05", "Club Deportivo Maldonado", "lg", 90, 1],  # 클라우수라 2라운드 원정 2-0, 16분 골
    ["2002-10-20", "Central Español FC", "lg", 90, 1],        # 클라우수라 4라운드 홈 2-1, 62분 본인 자책골(골 아님)
    ["2002-11-24", "Montevideo Wanderers FC", "lg", 90, 1],   # 클라우수라 8라운드 홈 2-2, 69분 골
    # 세로 포르테뇨 2015 파라과이 1부 클라우수라(TM은 21경기 모두 명단 밖 — 자료 누락)
    ["2015-08-02", "Club General Díaz de Luque", "lg", 90, 1],   # 데뷔·선제골(DPA/marca.com·en.wiki)
    ["2015-09-13", "Club Sol de América", "lg", 90, 1],          # 2골(180.com.uy·en.wiki)
    ["2015-09-20", "CD Santaní", "lg", 90, 1],                    # 19분 골(en.wiki, Soccerway 인용)
    ["2015-11-01", "Club Olimpia", "lg", 90, 1],                  # La Nación 문자 중계 경고 받은 선수에 루가노
    ["2015-11-07", "Club Libertad Asunción", "lg", 90, 1],        # PK 골(El País·en.wiki)
    ["2015-12-09", "Club Olimpia", "lg", 90],                     # 클라우수라 우승 결정전: La Nación 선발 명단·교체 명단에 없음 → 선발 90분, 61분 본인 자책골
]
M += [list(x) for x in EXTRA_M]
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"

def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m

# 골 시각 고침(judgments.md 2절): (gameId, TM 분, 득점자 id) -> 분
EV_MIN_FIX = {
    ("963559", "90+4", ME): "89",   # 2009.12.5 에스키셰히르스포르 원정: TM 90+4, TFF 공식 경기 페이지 89분·영어 위키 경기 상자 89분·ESPN 90분(추가시간 표시 없음)
}
PK_FIX = {}
GOAL_EXCL = {}

ESPN_EV = collections.defaultdict(list)
for r in csv.reader(open(os.path.join(RAW, "espn_lugano_events.csv"), encoding="utf-8")):
    if len(r) > 8: ESPN_EV[r[0]].append(r)
A_CHECK = {      # 개별 판정(judgments.md 3절): key "현지 날짜|분" -> (넣음 여부, 근거)
    "2016-03-10|17": (True, "2014.8 이후 TM(Header) + ESPN keyEvent 'Ganso / Diego Lugano' 도움(문자 중계 'Assisted by Diego Lugano with a headed pass')"),
    "2006-08-16|50": (True, "2014.8 이전 TM 단일(ESPN 경기 기록은 도움 0이나 이 시기 ESPN 리베르타도레스 도움 기록이 빈약, 반박 자료 없음) — 선례대로 넣음"),
}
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
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    esp = [r for r in ESPN_EV.get(gid, []) if "assist" in r[8]]
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + ")" + (", ESPN keyEvent 도움 같음" if esp else ""))); return None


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
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "lgn.js") or "src/data/" + b not in TRACKED: continue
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
        "esporte", "clube", "futebol", "football", "sociedade", "esportiva", "associacao", "atletica", "sport", "spor", "sporting"}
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

MAN = {}
MANV = {}
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_lugano.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 4절)

def seasons_for(cid, d):
    if cid in ("BRA1", "BCP1", "BCPF", "BRC", "CLI", "CS", "KLUB", "SE1", "URU1", "PAR1"): return [d[:4], eu(d)]
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    if (o, d) in MAN_D:
        lv = MAN_D[(o, d)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, d[:4] + "/Clausura")] = (e, lv); return e, lv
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
    MISS.append((o, d, cid, eu(d))); return 0, "?"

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
# TM에 없는 경기의 골(judgments.md 1절). 골 전 스코어는 (우리, 상대).
EXTRA_E = [
    # 플라사 콜로니아 2002(RSSSF uru02 득점자·분)
    ("2002-03-09", "Montevideo Wanderers FC", 82, 0, 0, 1, 0),   # 'Diego Lugano 82; Andrés Aparicio 13' → 0-1에서 동점골
    ("2002-04-07", "Juventud de Las Piedras", 55, 0, 0, 0, 0),   # 'Diego Lugano 55, Gastón Linares 68' → 0-0
    ("2002-10-05", "Club Deportivo Maldonado", 16, 0, 0, 0, 0),  # 'Diego Lugano 16, Daniel Baldi 64' → 0-0
    ("2002-11-24", "Montevideo Wanderers FC", 69, 0, 1, 1, 0),   # RSSSF 23 다도모·60 토를라코프 뒤 69 루가노 → 1-1
    # 세로 포르테뇨 2015
    ("2015-08-02", "Club General Díaz de Luque", 23, 0, 0, 0, 0),   # 전반 선제 헤더(DPA·en.wiki), 분 없음 → 전반 가운데 23분 추정
    ("2015-09-13", "Club Sol de América", 69, 0, 1, 0, 0),          # en.wiki(Soccerway) 69분 헤더, 180.com.uy '24분에 2-0'(후반 24분) → 1-0
    ("2015-09-13", "Club Sol de América", 75, 0, 2, 0, 0),          # en.wiki 75분, 180.com.uy '30분 세 번째 골(리바운드)' → 2-0
    ("2015-09-20", "CD Santaní", 19, 0, 0, 0, 0),                   # en.wiki(Soccerway) 전반 19분, 골 전 스코어 미확인 → 0-0(가능성 큰 쪽)
    ("2015-11-07", "Club Libertad Asunción", 98, "90+8", 0, 3, 1),  # El País 'de tiro penal ... puso el descuento'(1-3 패), en.wiki 90+8분 PK → 0-3
]
for d, o, mi, dm, gf, ga, pk in EXTRA_E:
    cid = "URU1" if d < "2003" else "PAR1"
    elo, lv = opp_elo(o, d, cid)
    E.append(["g", o, elo, "lg", mi, gf, ga, 0, pk, d, 0, dm, lv, 0])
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

# ---------------------------------------------------------------- 골 대조(ESPN·위키·TFF)
GA = [r for r in rd("lugano_goal_assist_events.csv") if r["role"] == "goal" and r["source"] == "TM"]
ESPN_N = sum(1 for r in GA if "scorer Diego Lugano" in r["espn"])
WIKI_N = sum(1 for r in GA if "Lugano {{goal" in r["enwiki_box"] or "Lugano <br" in r["enwiki_box"] or "}} Lugano" in r["enwiki_box"])
TFF_G = {r["tm_date_local"]: r for r in rd("tff_vs_tm.csv") if r["tff_goals"]}
TFF_N = sum(1 for r in GA if r["date_local"] in TFF_G)
GOAL_MIN_DIFF = [("2009-12-05", "TM 90+4", "TFF·영어 위키 89, ESPN 90 → 89")]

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
VRE = re.compile(r"Lugano|루가노")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(루가노 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("루가노 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 루가노 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
MIN_DIFF = []
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        for mm in OMD.get(m[0], []):
            if same_team(mm[1], m[1]) and m[3] >= 90 and mm[3] > 90 and m[3] != mm[3]: MIN_DIFF.append((b, m[0], m[1], m[3], mm[3]))

# ---------------------------------------------------------------- 클럽·시즌 점검
SEASON_OK = {"1023410", "1023414"}   # 2005 클럽 월드챔피언십: TM 시즌 표기 05/06, 상파울루 달력 연도 시즌으로 2005
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"] + " " + ldate(g))
    s = season_of(ldate(g))
    tm_s = g["season"]
    ok = (s == tm_s) if len(s) == 4 else (s[2:4] + "/" + s[5:7] == tm_s)
    if not ok and g["gameId"] not in SEASON_OK: sys.exit("시즌 불일치 " + g["gameId"] + " " + tm_s + " " + ldate(g))
CLUB_KO = {"naclgn": "나시오날", "plalgn": "플라사 콜로니아", "saolgn": "상파울루", "fenlgn": "페네르바체", "psglgn": "PSG", "mallgn": "말라가",
           "wbalgn": "WBA", "haclgn": "헤켄", "cerlgn": "세로 포르테뇨"}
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
NEST = sum(1 for m in M if len(m) > 4 and m[4])
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
TM_G = sum(int(g["goals"] or 0) for g in GAMES)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "TM_G", TM_G, "EST", NEST, "BENCH", [b_["gameId"] for b_ in BENCH])
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("GOAL ESPN", ESPN_N, "WIKI", WIKI_N, "TFF", TFF_N, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("MIN_DIFF", MIN_DIFF)
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_lugano.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "lib", "libk", "libsf", "libf", "csa", "csak", "csasf",
            "BRA1", "BCP1", "BCPF", "BRC", "CLI", "CS", "KLUB", "TR1", "TRP", "CL", "CLQ", "EL", "ELQ", "FR1", "FRC", "FRL", "ES1", "GB1", "CGB", "FAC", "SE1",
            "naclgn", "plalgn", "saolgn", "fenlgn", "psglgn", "mallgn", "wbalgn", "haclgn", "cerlgn", "CUP_CODE", "MANUAL_TIE", "EXTRA_M", "EXTRA_E", "lg", "DATE_FIX"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LGN_E={J(E)};\nconst LGN_M={J(M)};\nconst LGN_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "goal_minute_diffs": GOAL_MIN_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF, "min_diffs": MIN_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
