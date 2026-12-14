#!/usr/bin/env python3
"""다비드 루이스 (David Luiz Moreira Marinho, Transfermarkt 46741, ESPN 98398, soccerbase 48228): raw/ -> davidluiz.json + players/davidluiz/dlz.js (판정 근거는 judgments.md)

  python3 players/davidluiz/build_davidluiz.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/davidluiz/build_davidluiz.py --debug | --stat | --ties

콤파니 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)·경기별 지정으로 정하고
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드와 대조(다르면 멈춤). 브라질 대회 처리는 티아구 실바·데쿠·그라피치 선례.
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·키프로스 축구협회 경기 상세(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·문자 중계 'Assisted by David Luiz').
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "dlz.js")
OUT_JSON = os.path.join(HERE, "davidluiz.json")
ME = "46741"
ME_KO = "다비드 루이스"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 도시 시간대) 그대로(749경기 모두 킥오프 시각 있음). ESPN·soccerbase가 하루 뒤로 적은 브라질 야간 경기
# (2022-02-22 보타포구 20:00, 2022-09-10 고이아스 19:00 등)는 UTC·영국 날짜라 차이 아님(judgments.md 2절).
# 출전 분(judgments.md 2절):
MIN_FIX = {"1150067": 120,   # 2011-09-21 리그컵 풀럼: 실제 연장(ESPN period 3·4, en.wiki aet, 램퍼드 카드 120분), ESPN 선발·교체 없음 → 120(TM 90은 연장 잘림)
           "3758298": 90}    # 2022-02-20 수페르코파 두 브라질 아틀레치쿠-MG: 연장 없이 바로 승부차기(ESPN period 1·2·5, en.wiki 경기 상자 aet 없음) → 90(TM 120)
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"PO1", "GB1", "FR1", "BRA1", "ZYP1"}
STATE = {"BRCG", "BRCF", "BRCE", "BRNE"}   # 캄페오나투 카리오카(조별·결선)·세아렌스·코파 두 노르데스치: 단계와 관계없이 국내컵 낮은 비중(데쿠·티아구 실바·그라피치 선례)
SUPER = {"POSU", "GBCS", "FRCH", "USC", "SCBR", "RECO", "CYSC"}   # 슈퍼컵류·레코파 = 국내컵 결승 비중
# FA컵·리그컵·쿠프 드 프랑스·쿠프 드 라 리그·포르투갈 컵·코파 두 브라지우·키프로스컵: TM 경기 순번이 시즌마다 달라 경기별로 지정
# (영어 위키 클럽 시즌 문서 라운드, 같은 경기 다른 선수 자료와 대조)
CUP_CODE = {
    # 비토리아 코파 두 브라지우 2006: 1라운드 산타크루스, 2라운드 크루제이루 두 경기
    "4476292": "dc", "4476249": "dc", "4476294": "dc",
    # 벤피카 타사 드 포르투갈: 2007-08 5라운드 파수스, 2008-09 4라운드 아베스·5라운드 레이송이스, 2009-10 3·4라운드, 2010-11 4·5라운드·8강 히우 아브
    "3561772": "dc", "993972": "dc", "993957": "dc", "977644": "dc", "980801": "dc", "1068948": "dc", "1068947": "dc", "1072966": "dk",
    # 벤피카 타사 다 리가: 2008-09 조별·준결승 기마랑이스·결승 스포르팅, 2009-10 조별·준결승 스포르팅·결승 포르투, 2010-11 조별
    "999543": "dc", "999363": "dc", "999126": "dsf", "999127": "df",
    "995087": "dc", "995094": "dc", "995100": "dc", "995096": "dsf", "998890": "df", "1065533": "dc", "1069932": "dc",
    # 첼시 리그컵: 2011-12 3R 풀럼·4R 에버턴·5R 리버풀, 2012-13 4R 맨유·5R 리즈·준결승 스완지 두 경기, 2013-14 3R 스윈던·4R 아스널·5R 선덜랜드,
    #  2016-17 3R 레스터·4R 웨스트햄, 2018-19 3R 리버풀·4R 더비·5R 본머스·준결승 2차전 토트넘·결승 맨시티 / 아스널 2020-21 3R 레스터
    "1150067": "dc", "1158673": "dc", "1161161": "dk", "2267266": "dc", "2270925": "dk", "2284500": "dsf", "2284502": "dsf",
    "2366880": "dc", "2370513": "dc", "2379856": "dk", "2753650": "dc", "2762879": "dc",
    "3098074": "dc", "3112898": "dc", "3122933": "dk", "3136578": "dsf", "3151073": "df", "3451692": "dc",
    # FA컵: 2011-12 3R 포츠머스·4R QPR·5R 버밍엄(재경기)·6R 레스터·준결승 토트넘, 2012-13 3R 사우샘프턴·4R 브렌트퍼드(재경기)·5R 미들즈브러·6R 맨유(재경기)·준결승 맨시티,
    #  2013-14 3R 더비·4R 스토크·5R 맨시티, 2016-17 6R 맨유·준결승 토트넘·결승 아스널, 2017-18 3R 노리치(재경기), 2018-19 3R 노팅엄·5R 맨유,
    #  아스널 2019-20 3R 리즈·5R 포츠머스·6R 셰필드 유나이티드·준결승 맨시티·결승 첼시, 2020-21 3R 뉴캐슬
    "1174202": "dc", "1180731": "dc", "1185265": "dc", "1185950": "dc", "1192813": "dk", "2193693": "dsf",
    "2285338": "dc", "2289522": "dc", "2291650": "dc", "2300141": "dk", "2301614": "dk", "2305765": "dsf",
    "2387457": "dc", "2421967": "dc", "2423908": "dc", "2827655": "dk", "2839903": "dsf", "2849627": "df",
    "2984225": "dc", "2988380": "dc", "3136608": "dc", "3156271": "dc",
    "3300784": "dc", "3322353": "dc", "3388675": "dk", "3392430": "dsf", "3401687": "df", "3491221": "dc",
    # PSG 쿠프 드 라 리그: 2014-15 16강 아작시오·8강 생테티엔·준결승 릴, 2015-16 8강 리옹·준결승 툴루즈·결승 릴
    "2511744": "dc", "2518998": "dk", "2528142": "dsf", "2647288": "dk", "2656683": "dsf", "2660427": "df",
    # PSG 쿠프 드 프랑스: 2014-15 64강 몽펠리에·16강 낭트·8강 모나코·결승 오세르, 2015-16 64강 툴루즈·32강 리옹·8강 생테티엔·결승 마르세유
    "2518988": "dc", "2529698": "dc", "2542732": "dk", "2551807": "df", "2654385": "dc", "2658417": "dc", "2664511": "dk", "2684535": "df",
    # 플라멩구 코파 두 브라지우: 2022 3라운드 알투스·16강 2차전 아틀레치쿠-MG·8강 1차전 아틀레치쿠-PR·준결승 상파울루 두 경기·결승 코린치앙스 두 경기,
    #  2023 3라운드 마링가 두 경기·16강 2차전 플루미넨시·8강 아틀레치쿠-PR 두 경기, 2024 16강 2차전 팔메이라스·8강 1차전 바이아·결승 2차전 아틀레치쿠-MG
    "3801270": "dc", "3862141": "dc", "3889210": "dk", "3910068": "dsf", "3910070": "dsf", "3943566": "df", "3943567": "df",
    "4056225": "dc", "4060734": "dc", "4069904": "dc", "4084602": "dk", "4084606": "dk",
    "4399303": "dc", "4442270": "dk", "4482122": "df",
    # 포르탈레자 코파 두 브라지우 2025 3라운드 헤트루 두 경기
    "4601887": "dc", "4611209": "dc",
    # 파포스 키프로스컵 2025-26: 16강 아크리타스·준결승 AEL 두 경기·결승 아폴론
    "4775063": "dc", "4849909": "dsf", "4849911": "dsf", "4889602": "df"}
CUPS = {"POPO", "POCP", "CGB", "FAC", "FRC", "FRL", "BRC", "CPO1"}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in SUPER: return "df"
    if cid in CUPS: return CUP_CODE[g["gameId"]]
    if cid == "KLUB": return "cwc"                          # 클럽 월드컵 2012 준결승·결승, 2022(2023.2) 준결승·3위 결정전
    if cid == "CLQ": return "clq"                           # 2007-08 챔스 예선 3라운드 코펜하겐
    if cid == "ELQ": return "elq"                           # 2009-10 유로파 플레이오프 보르스클라, 2026-27 유로파 예선 3라운드 하이두크·플레이오프 잘츠부르크
    if cid == "ECLQ": return "ecq"                          # 2026-27 컨퍼런스 플레이오프 디나모 시티
    if cid == "UCOL": return "ecg"                          # 2026-27 컨퍼런스 리그 페이즈
    if cid == "CL":
        if s == "25/26": return "clg"                       # 2025-26 리그 페이즈(1~8)
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                        # 2011-12 결승 바이에른
    if cid == "UEFA":                                       # 2006-07 32강·16강(10~13), 2007-08 32강(8), 2008-09 5팀 조별(3~7)
        if s == "08/09": return "elg"
        return "elk"
    if cid == "EL":
        if s in ("12/13", "18/19"):                         # 챔스 조별 탈락·직행(32강부터): 순번 7~14 토너먼트, 15·16(12-13)/13·14(18-19) 준결승, 결승
            return {"12/13": {15: "elsf", 16: "elsf", 17: "elf"}, "18/19": {13: "elsf", 14: "elsf", 15: "elf"}}[s].get(gd, "elk")
        return "elg" if gd <= 6 else "elk"                  # 2009-10·2019-20·2020-21 조별·32강·16강·8강
    if cid == "CLI":                                        # 리베르타도레스
        if s == "2021": return {17: "libsf", 18: "libsf", 19: "libf"}[gd]
        if s == "2022": return {15: "libk", 16: "libk", 17: "libsf", 18: "libsf", 19: "libf"}.get(gd, "lib")   # 조별(7~12)·16강(13·14)
        if s == "2024": return "libk" if gd >= 15 else "lib"     # 조별·16강·8강 2차전 페냐롤
        return "lib"                                        # 2023 조별·16강, 2025 조별(포르탈레자)
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

# TM 경기 정보에 1·2차전 스코어가 없는 두 경기 라운드(raw/tm_two_leg_ties_extra.csv로 짝 확인): 코파 두 브라지우 2006 1라운드·2022 3라운드 알투스·2023 3라운드 마링가·2025 3라운드 헤트루,
# 챔스 예선 2007 코펜하겐, UEFA컵 32강 2008 뉘른베르크, 유로파 플레이오프 2009 보르스클라, 2026-27 유로파 예선 하이두크·잘츠부르크, 컨퍼런스 플레이오프 디나모 시티
LEG_X = {"4476292", "81160", "89326", "966503", "971082", "3801270", "4056225", "4060734", "4601887", "4611209",
         "4897947", "4897956", "5008631", "5008630", "5013822", "5013846"}
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg") or g["competitionId"] in STATE: return 0   # 리그·조별 단계, 주 선수권 조별 단계
    if g["competitionId"] == "CLI" and comp_of(g) == "lib" and not is_leg(g): return 0   # 리베르타도레스 조별
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "ELQ", "UEFA", "ECLQ", "UCOL"): return (1, 1) if d < "2021-07-01" else (0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CGB": return (1, 1)                         # 리그컵 준결승 2017-18까지 원정 다득점·연장(2012-13 스완지)
    if cid == "CLI": return (0, 0) if d >= "2022-01-01" else (1, 0)   # 2022~: 원정 다득점·연장 없이 승부차기(비달·디에구 선례)
    if cid == "RECO": return (0, 1)                        # 레코파 2023: 원정 다득점 없음, 2차전 연장(실제 연장 뒤 승부차기)
    if cid in ("BRC", "BRCF", "BRCE"): return (0, 0)        # 코파 두 브라지우·주 선수권 결선: 원정 다득점·연장 없음
    if cid == "CPO1": return (0, 1)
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
        if m: return m.group(2), (int(m.group(3)), int(m.group(4)))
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
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["luiz_date"]: _OC[r["luiz_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 비토리아(2006 1군) → 2007.1 벤피카 → 2011.1.31 첼시 → 2014.8 PSG → 2016.8.31 첼시 → 2019.8.8 아스널 → 2021.9 플라멩구 → 2025.2 포르탈레자 → 2025.8 파포스
CLUBS = [("vitdlz", "2007-01-31"), ("bendlz", "2011-02-01"), ("chedlz", "2014-07-01"), ("psgdlz", "2016-09-01"), ("chedlz", "2019-08-08"),
         ("arsdlz", "2021-09-01"), ("fladlz", "2025-01-01"), ("fordlz", "2025-08-15"), ("pafdlz", None)]
TM_CLUB = {"2125": "vitdlz", "294": "bendlz", "631": "chedlz", "583": "psgdlz", "11": "arsdlz", "614": "fladlz", "10870": "fordlz", "45457": "pafdlz"}
CAL = {"vitdlz", "fladlz", "fordlz"}   # 브라질 클럽: 달력 연도(TM 시즌 2006·2021~2025와 같음; 플라멩구 클럽 월드컵 2023.2는 2023)
JUL1 = {"pafdlz"}   # 7월 1일 기준: 2026.7.23·30 유로파 예선 하이두크를 2026-27로(TM 시즌 26/27과 같음; 8월 1일 기준이면 2025-26으로 떨어짐)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL1:
        y = int(d[:4]); s_ = y if d[5:] >= "07-01" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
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

# 골 시각: 출처가 셋 이상이고 TM이 소수일 때만 다수 출처 값(raw/goals_check.csv). 1:1로 갈리거나 TM이 다수면 TM 유지 → 수정 0.
EV_MIN_FIX = {}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    # 2014.8 이전 쟁점
    "1131408|25": (True, "2014.8 전 Transfermarkt 단독(유형 빈칸) — ESPN 2011-12 경기 기록은 도움자를 적지 않음, 경기 기사(astamfordbridgetoofar)는 스터리지의 가장자리 슈팅이 골키퍼 맞고 들어갔다고만 적고 도움자를 적지 않음(반박 아님), 선례대로 넣음(사용자 확인 항목)"),
    "2305765|66": (False, "상대 걷어내기 실패 뒤 골 — westlondonsport·CNN: 루이스가 앞으로 길게 찬 공을 콤파니가 토레스와 경합하며 완전히 걷어내지 못했고 바가 발리슛, ESPN 도움자 없음(아센시오·바렐라·코레아 선례: 상대가 걷어낸 공은 도움 아님, 사용자 확인 항목)"),
    "2366616|94": (True, "2014.8 전 Transfermarkt(유형 패스) + westlondonsport 경기 기사 '루이스가 수비 둘을 끌고 나와 아자르에게 연결'(연장 93분)"),
    # 2014.8 이후: TM + 두 번째 출처
    "2529698|19": (False, "2014.8 이후 Transfermarkt 단독(유형 프리킥) — ESPN 경기 기록 카바니 골 도움자 없음, 다른 출처 확인 못 함"),
    "2605838|11": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자(오리에 헤더 골의 두 번째 참가자 루이스)"),
    "2609679|73": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz following a corner'·keyEvent 도움자"),
    "2609786|15": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz with a through ball'·keyEvent 도움자"),
    "3050349|51": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz with a through ball'·keyEvent 도움자"),
    "3050370|9": (True, "2014.8 이후 Transfermarkt(유형 빈칸) + ESPN 문자 중계 'Assisted by David Luiz with a through ball'·keyEvent 도움자"),
    "3219183|33": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz with a through ball'·keyEvent 도움자"),
    "3825370|47": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz with a headed pass'·keyEvent 도움자"),
    "4061521|23": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by David Luiz with a headed pass'·keyEvent 도움자"),
    "4672191|22": (False, "2014.8 이후 Transfermarkt 단독 — ESPN 경기 기록(키프로스 리그는 득점자만), 키프로스 축구협회 경기 상세(도움 칸 없음)·영어 위키 경기 상자 모두 도움자 없음 → 다른 출처 확인 못 함(사용자 확인 항목)"),
    "4676254|85": (False, "2014.8 이후 Transfermarkt 단독 — ESPN·키프로스 축구협회 경기 상세·영어 위키 모두 도움자 없음 → 다른 출처 확인 못 함(사용자 확인 항목)"),
    "4676257|20": (False, "2014.8 이후 Transfermarkt 단독 — ESPN·키프로스 축구협회 경기 상세·영어 위키 모두 도움자 없음 → 다른 출처 확인 못 함(사용자 확인 항목)"),
    "4676257|47": (False, "2014.8 이후 Transfermarkt 단독 — ESPN·키프로스 축구협회 경기 상세·영어 위키 모두 도움자 없음 → 다른 출처 확인 못 함(사용자 확인 항목)"),
    "5013846|116": (True, "2014.8 이후 Transfermarkt(유형 빈칸) + ESPN 문자 중계 'Assisted by David Luiz following a corner'·keyEvent 도움자"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(tm_min(e))[0]}"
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
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source_text", "")[:160] or "?"))); return None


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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "dlz.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_davidluiz.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("BRA1", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "CLI", "RECO"): return [d[:4]]   # 브라질·남미 대회 상대는 달력 연도 시즌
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
ESPN_N = sum(1 for r in GC if r["espn_minute"].strip())
WIKI_N = sum(1 for r in GC if r["enwiki_minute"].strip())
GC2_N = sum(1 for r in GC if r["espn_minute"].strip() or r["enwiki_minute"].strip())
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], "ESPN " + r["espn_minute"], "위키 " + r["enwiki_minute"]) for r in GC if r["flags"].strip() and "minute" in r["flags"]]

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
VRE = re.compile(r"David Luiz|다비드 루이스")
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
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"] and not (g["competitionId"] == "KLUB" and season_of(ldate(g)) == "2023"): sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"vitdlz": "비토리아", "bendlz": "벤피카", "chedlz": "첼시", "psgdlz": "PSG", "arsdlz": "아스널", "fladlz": "플라멩구", "fordlz": "포르탈레자", "pafdlz": "파포스"}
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
    if sp[2] == "9999": return a_ + "~"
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
exec(open(os.path.join(HERE, "note_davidluiz.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "vitdlz", "bendlz", "chedlz", "psgdlz", "arsdlz", "fladlz", "fordlz", "pafdlz"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const DLZ_E={J(E)};\nconst DLZ_M={J(M)};\nconst DLZ_NOTE={J(NOTE)};\n")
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
