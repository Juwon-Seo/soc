#!/usr/bin/env python3
"""필리피 루이스 (Filipe Luís Kasmirski, Transfermarkt 21725, ESPN 52994): raw/ -> filipeluis.json + players/filipeluis/fls.js (판정 근거는 judgments.md)

  python3 players/filipeluis/build_filipeluis.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/filipeluis/build_filipeluis.py --debug | --stat | --ties

다비드 루이스 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)·경기별 지정으로 정하고
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드와 대조(다르면 멈춤). 브라질 대회 처리는 다비드 루이스·디에구·티아구 실바 선례.
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자(raw/goals_check.csv). 피게이렌시 2003~2004는 TM 단일.
도움은 2014.8 전 TM(선례, 반박 기사가 있으면 뺌), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·문자 중계 'Assisted by Filipe Luís').
레알 마드리드 카스티야(2군, 2005-06 세군다) 37경기는 2군 규칙으로 넣지 않음(알론소·카르바할·캄비아소 선례, RESERVE).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "fls.js")
OUT_JSON = os.path.join(HERE, "filipeluis.json")
ME = "21725"
ME_KO = "필리피 루이스"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

RESERVE = {"6767"}   # 레알 마드리드 카스티야(2군): 넣지 않음. 이 줄을 비우면 37경기(2,979분, 0골 0도움)가 들어감
ALL = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
GAMES = [g for g in ALL if g["clubId"] not in RESERVE]
RES = [sum(1 for g in ALL if g["clubId"] in RESERVE), sum(int(g["goals"] or 0) for g in ALL if g["clubId"] in RESERVE),
       sum(int(g["assists"] or 0) for g in ALL if g["clubId"] in RESERVE), sum(int(g["playedMinutes"] or 0) for g in ALL if g["clubId"] in RESERVE)]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 도시 시간대). 브라질 야간 경기 중 TM이 중부유럽 자정(23:00Z, 시각 미정 저장)으로 둔 4경기는 현지 기사 날짜로 고침
# (20:00 BRT = 23:00Z라 수집 단계에서 시각 있는 경기로 읽힘, judgments.md 2절):
DATE_FIX = {"3273307": "2019-11-10",   # 세리에 A 32R 플라멩구 3-1 바이아: 가제타 에스포르치바 경기 기록 '10/11/2019 일요일 18시', ESPN 11-10
            "3277808": "2019-12-01",   # 세리에 A 36R 파우메이라스 1-3 플라멩구: 파우메이라스 구단 기록 '1/12/2019, 16h', ESPN 12-01
            "3411144": "2020-08-12",   # 세리에 A 2R 아틀레치쿠 고이아니엔시 3-0 플라멩구: CBF 성인 경기 목록 '수요일 2020년 8월 12일 20:30', ESPN 08-12
            "3759775": "2022-02-23"}   # 타사 과나바라 8R 보타포구 1-3 플라멩구: ESPN 2022-02-23 18:00(현지 20:00)·플라멩구 구단 기사, 수요일
MIN_FIX = {}
# TM 출전 표시인데 출전 분이 빈칸: 2003-06-01 세리에 A 그레미우(TM 명단 '교체', 교체 시각 0 = 미상, 골·도움 없음) → 90분 추정(M 행 추정 표시, 디에구 선례)
MIN_EST = {"3477797": 90}
# TM에 없는 경기(경기 단위 근거 있음): 카타리넨시 2003 2차 턴 2라운드 피게이렌시-아바이(Correio Braziliense 블로그 라인업: 선발, 끝까지 뜀) → 90분 추정
ADD_M = [["2003-02-16", "Avaí FC", "dc", 90, 1]]
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "GB1", "BRA1"}
STATE = {"BRCG", "BRCR", "BRCF"}   # 캄페오나투 카리오카(타사 과나바라·타사 히우·결선): 단계와 관계없이 국내컵 낮은 비중(다비드 루이스·디에구 선례)
STATE_KO = {"3405256",   # 2020-02-12 타사 과나바라 준결승 플루미넨시(단판, 랑시·가제타 '결승 진출')
            "3392058"}   # 2020-07-08 타사 히우 결승 플루미넨시(단판, 1-1 뒤 승부차기)
SUPER = {"USC", "SUC", "SCBR", "RECO"}   # UEFA 슈퍼컵·수페르코파·수페르코파 두 브라지우·레코파 = 국내컵 결승 비중
# 코파 델 레이·리그컵·FA컵·코파 두 브라지우: 경기별 지정(영어 위키 시즌 문서 라운드, 같은 경기 다른 선수 자료와 대조)
CUP_CODE = {
    # 피게이렌시 코파 두 브라지우 2003: 1라운드 아메리카누, 2라운드(32강) 포르탈레자 두 경기 / 2004: 1라운드 상가브리에우 두 경기
    "4516187": "dc", "4513966": "dc", "4513301": "dc", "4507780": "dc", "4507121": "dc",
    # 데포르티보 코파 델 레이: 2006-07 32강 라싱 두 경기·16강 마요르카 두 경기·8강 바야돌리드 두 경기·준결승 2차전 세비야, 2007-08 32강 에스파뇰 두 경기,
    #  2008-09 32강 2차전 엘체·16강 2차전 세비야, 2009-10 16강 발렌시아 두 경기·8강 1차전 세비야
    "2283315": "dc", "2283299": "dc", "2283282": "dc", "2283276": "dc", "2283268": "dk", "2283264": "dk", "2283259": "dsf",
    "86917": "dc", "87624": "dc", "926979": "dc", "931765": "dc", "986478": "dc", "986486": "dc", "993221": "dk",
    # 아틀레티코 코파 델 레이: 2010-11 32강 우니베르시다드 라스팔마스 두 경기·16강 에스파뇰 두 경기·8강 레알 두 경기, 2011-12 32강 2차전 알바세테,
    #  2012-13 16강 1차전 헤타페·8강 베티스 두 경기·준결승 세비야 두 경기·결승 레알, 2013-14 32강 1차전 산트 안드레우·16강 발렌시아 두 경기·8강 아틀레틱 두 경기,
    #  2015-16 16강 2차전 라요·8강 셀타 두 경기, 2016-17 16강 1차전 라스팔마스·8강 1차전 에이바르·준결승 바르셀로나 두 경기
    "1055150": "dc", "1055166": "dc", "1064194": "dc", "1064210": "dc", "1072027": "dk", "1072031": "dk", "1158647": "dc",
    "2282713": "dc", "2286542": "dk", "2286547": "dk", "2288675": "dsf", "2288677": "dsf", "2299544": "df",
    "2382241": "dc", "2388760": "dc", "2396425": "dc", "2421863": "dk", "2421869": "dk",
    "2647660": "dc", "2656742": "dk", "2656746": "dk", "2810016": "dc", "2814840": "dk", "2818307": "dsf", "2818309": "dsf",
    # 첼시 리그컵 2014-15: 3R 볼턴·4R 슈루즈버리·8강 더비·준결승 리버풀 두 경기 / FA컵 3R 왓퍼드
    "2490238": "dc", "2500666": "dc", "2508618": "dk", "2518463": "dsf", "2518465": "dsf", "2517340": "dc",
    # 플라멩구 코파 두 브라지우: 2020 16강 아틀레치쿠-PR 두 경기, 2021 3라운드 1차전 코리치바·8강 1차전 그레미우·준결승 아틀레치쿠-PR 두 경기,
    #  2022 16강 아틀레치쿠-MG 두 경기·8강 아틀레치쿠-PR 두 경기·준결승 상파울루 두 경기·결승 코린치앙스 두 경기, 2023 준결승 그레미우 두 경기
    "3461329": "dc", "3461337": "dc", "3556946": "dc", "3650422": "dk", "3678736": "dsf", "3714315": "dsf",
    "3843744": "dc", "3862141": "dc", "3889210": "dk", "3889213": "dk", "3910068": "dsf", "3910070": "dsf", "3943566": "df", "3943567": "df",
    "4130213": "dsf", "4130215": "dsf"}
CUPS = {"CDR", "CGB", "FAC", "BRC"}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in SUPER: return "df"
    if cid in CUPS: return CUP_CODE[g["gameId"]]
    if cid == "KLUB": return "cwc"                          # 클럽 월드컵 2019 준결승 알힐랄·결승 리버풀
    if cid in ("UI", "UEQ", "ELQ"): return "elq"            # 인터토토 3라운드 브네이 사크닌, UEFA컵 예선 2라운드 하이두크, 유로파 예선 3라운드·플레이오프
    if cid == "UEFA":                                       # 2008-09: 1라운드 브란(1·2) 예선 취급(다른 선수 자료와 같음), 조별(3~7), 32강 올보르(8·9)
        return "elq" if gd <= 2 else ("elg" if gd <= 7 else "elk")
    if cid == "EL":
        if s == "11/12": return {15: "elsf", 16: "elsf", 17: "elf"}.get(gd, "elg" if gd <= 8 else "elk")   # 2011-12 우승: 조별(1~8)·32강·16강·8강·준결승·결승
        return "elg" if gd <= 6 else "elk"                  # 2010-11·2012-13 조별, 2012-13 32강 루빈, 2017-18 16강 로코모티프
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                        # 2013-14·2015-16 결승 레알
    if cid == "CLI":                                        # 리베르타도레스
        if s == "2019": return {15: "libk", 16: "libk", 17: "libsf", 18: "libsf", 19: "libf"}[gd]
        if s == "2021": return {15: "libk", 16: "libk", 17: "libsf", 18: "libsf", 19: "libf"}.get(gd, "lib")   # 조별(7~12)·16강(13·14)
        if s == "2022": return {15: "libk", 16: "libk", 17: "libsf", 18: "libsf", 19: "libf"}.get(gd, "lib")
        return "lib"                                        # 2020 조별·16강 라싱, 2023 조별·16강 올림피아
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

# 두 경기 합산: TM 1·2차전 스코어가 있는 경기 + 컵(코파 델 레이·코파 두 브라지우·리그컵·UEFA 예선·UEFA컵 1라운드·32강·주 선수권 결선)에서
# raw/tm_two_leg_ties_extra.csv가 상대 차전을 찾은 경기
LEG_CUPS = {"CDR", "BRC", "CGB", "UI", "UEQ", "ELQ", "BRCF"}
def is_leg(g):
    m = MI[g["gameId"]]
    if m["firstLegScore"] or m["secondLegScore"]: return True
    x = TIES_X.get(g["gameId"], {}).get("other_leg", "").strip()
    if not x: return False
    if g["competitionId"] in LEG_CUPS: return True
    if g["competitionId"] == "UEFA": return comp_of(g) in ("elq", "elk")
    return False

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    if g["competitionId"] in STATE: return 1 if g["gameId"] in STATE_KO else 0   # 주 선수권 리그 단계, 단판 준결승·결승만 단판
    if g["competitionId"] == "CLI" and comp_of(g) == "lib": return 0             # 리베르타도레스 조별(16강은 1·2차전)
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "UEFA", "UI", "UEQ", "ELQ"): return (1, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("CDR", "CGB", "SUC"): return (1, 1)          # 코파 델 레이·리그컵 준결승·수페르코파: 원정 다득점·연장
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)   # 코파 두 브라지우: 2017까지 원정 다득점, 연장 없음(디에구 선례)
    if cid == "CLI":
        if d >= "2022-01-01": return (0, 0)
        return (1, 0)                                       # 2005~2021 원정 다득점(결승 제외), 연장 없음
    if cid == "RECO": return (0, 1)
    if cid == "BRCF": return (0, 0)                         # 주 선수권 결선: 원정 다득점·연장 없음
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    x = TIES_X.get(gid)
    if x:
        m = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return DATE_FIX.get(m.group(1), m.group(2)), (int(m.group(3)), int(m.group(4)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if ldate(g) < od: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# 같은 경기 다른 선수 자료의 출전 행 대회 코드와 대조(raw/other_players_same_games.csv, 날짜가 같은 행만)
_OC = collections.defaultdict(set)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())
_CLUB_TOK = {"Figueirense": "figueirense", "Deportivo La Coruña": "deportivo", "Atlético Madrid": "madrid", "Chelsea": "chelsea", "Flamengo": "flamengo", "Real Madrid Castilla": "castilla"}
for r in rd("other_players_same_games.csv"):
    if r["other_date"] != r["fl_date"]: continue
    if r["relation"].startswith("opponent") and _CLUB_TOK[r["club"]] not in norm(r["other_opponent"]): continue   # 상대 선수 자료의 엉뚱한 짝(이름 비슷한 다른 경기) 제외
    _OC[r["fl_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 피게이렌시(2003~2004) → (아약스 2004-05 출전 0, 카스티야 2005-06 2군 제외) → 2006.8 데포르티보 → 2010.7 아틀레티코 → 2014.7 첼시 → 2015.7 아틀레티코 → 2019.7 플라멩구
CLUBS = [("figfls", "2006-07-01"), ("depfls", "2010-07-15"), ("atmfls", "2014-07-15"), ("chefls", "2015-07-15"), ("atmfls", "2019-07-20"), ("flafls", None)]
TM_CLUB = {"4064": "figfls", "897": "depfls", "13": "atmfls", "631": "chefls", "614": "flafls"}
CAL = {"figfls", "flafls"}   # 브라질 클럽: 달력 연도(TM 시즌 2003·2004·2019~2023과 같음; 클럽 월드컵 2019.12는 TM 19/20 표기, 2019로 둠)
JUL10 = {"depfls", "atmfls"}   # 7월 10일 기준: 2008-07-19·26 인터토토 브네이 사크닌(TM 08/09), 2011-07-28 유로파 예선 스트룀스고세(TM 11/12) — 8월 1일 기준이면 앞 시즌으로 떨어짐
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    gid = g["gameId"]
    row = [ldate(g), opp(g), comp_of(g), MIN_EST.get(gid, MIN_FIX.get(gid, int(g["playedMinutes"] or 0)))]
    if gid in MIN_EST: row.append(1)
    M.append(row)
M += [list(r) for r in ADD_M]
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

# 골 시각: TM 그대로(2018-10-27 레알 소시에다드 TM·ESPN 60 vs 영어 위키 상자 88 → TM). 수정 0.
EV_MIN_FIX = {}

E_ = "ESPN 문자 중계 'Assisted by Filipe Luís'"
A_CHECK = {      # 개별 판정(judgments.md 4절): key "날짜|분" -> (넣음 여부, 근거)
    # 2014.8 이전 쟁점
    "2010-09-26|21": (True, "2014.8 전 Transfermarkt + 영어 위키 본문 '공식 데뷔전에서 디에구 코스타의 유일한 골을 만들어 줌'"),
    # 2014.8 이후: TM + 두 번째 출처
    "2015-10-25|32": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2016-02-27|53": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2016-03-12|18": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2016-04-23|62": (True, "Transfermarkt(유형 빈칸) + ESPN keyEvent 도움자·" + E_),
    "2016-09-17|5": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_ + "(가메이루 5분 골)"),
    "2017-01-07|54": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-01-22|3": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-03-05|48": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-04-15|30": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-04-18|26": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-04-29|91": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2017-09-23|69": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2018-02-28|56": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2018-03-15|47": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2018-11-06|33": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2018-11-10|61": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2019-02-24|31": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2020-02-03|73": (False, "득점자 출처 갈림·수비 맞고 굴절 — TM·랑시 경기 기록·투피 라디오 기사는 페드루 골(투피: '필리피 루이스가 왼쪽에서 좋은 플레이 뒤 페드루에게 패스, 페드루 슈팅이 헤젠지 수비수 헤젠지(Rezende)에 맞고 들어감'), ESPN keyEvent·가제타 에스포르치바 경기 기록은 헤젠지 자책골('Resende (contra)') → 상대 자책골 유도·굴절 성격이라 뺌"),
    "2020-07-08|78": (True, "Transfermarkt(유형 크로스) + " + E_ + "(타사 히우 결승 페드루 동점 헤더)"),
    "2020-10-18|32": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2020-12-20|82": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2021-05-22|47": (True, "Transfermarkt(유형 빈칸) + ESPN keyEvent 도움자·" + E_ + "(45+2분 가비골 골)"),
    "2021-07-25|72": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2021-08-22|52": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
    "2023-01-21|67": (True, "Transfermarkt(유형 빈칸) + " + E_ + "(ESPN 70분 가브리에우 바르보자 헤더 4-0)"),
    "2023-11-05|45": (True, "Transfermarkt + ESPN keyEvent 도움자·" + E_),
}

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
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
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:160] or "?"))); return None


raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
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
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

# Transfermarkt에 도움 행이 없는 도움: 없음
ADD_A = []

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "fls.js") or "src/data/" + b not in TRACKED: continue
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
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_filipeluis.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid == "BRA1" and "2021-01-01" <= d < "2021-03-01": return ["2020"]   # 세리에 A 2020(코로나로 2021.2까지) 상대는 2020 순위
    if cid in ("BRA1", "BRC", "BRCG", "BRCF", "BRCR", "SCBR", "CLI", "RECO"): return [d[:4]]   # 브라질·남미 대회 상대는 달력 연도 시즌
    return [eu(d), d[:4]]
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
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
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

# ---------------------------------------------------------------- 골 대조(ESPN·soccerbase·위키)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
_espn_min = lambda r: (re.match(r"\s*(\d+'(?:\+\d+')?)", r["espn"]) or [None, ""])[1]
_wiki_min = lambda r: (re.search(r"\{\{goal\|(\d+)", r["enwiki_box"]) or [None, ""])[1]
ESPN_N = sum(1 for r in GC if _espn_min(r))
WIKI_N = sum(1 for r in GC if _wiki_min(r))
GC2_N = sum(1 for r in GC if _espn_min(r) or _wiki_min(r))
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], "ESPN " + _espn_min(r), "위키 " + _wiki_min(r)) for r in GC
                 if (_wiki_min(r) and _wiki_min(r) != r["tm_minute"]) or (_espn_min(r) and _espn_min(r).split("'")[0] != r["tm_minute"])]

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
VRE = re.compile(r"Filipe Lu[ií]s|필리피 루이스")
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
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if club_of(ldate(g)) not in CAL and ldate(g)[:7] != "2020-08" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"] and not (g["competitionId"] == "KLUB" and season_of(ldate(g)) == "2019") and not (g["competitionId"] == "BRA1" and g["season"] == "2020" and ldate(g) < "2021-03-01"): sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"figfls": "피게이렌시", "depfls": "데포르티보", "atmfls": "아틀레티코 마드리드", "chefls": "첼시", "flafls": "플라멩구"}
SPELLS = []   # (클럽 키, 시작, 끝) — 첼시는 두 번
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
    pass   # 은퇴: 마지막 클럽도 기간을 닫음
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
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_filipeluis.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "figfls", "depfls", "atmfls", "chefls", "flafls", "UI", "UEQ", "BRCR", "SUC", "KLUB", "ES1", "EL", "CL"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const FLS_E={J(E)};\nconst FLS_M={J(M)};\nconst FLS_NOTE={J(NOTE)};\n")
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
