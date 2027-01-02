#!/usr/bin/env python3
"""페르난지뉴 (Fernando Luiz Roza, Transfermarkt 26267, ESPN 178486): raw/ -> fernandinho.json + players/fernandinho/fnh.js (판정 근거는 judgments.md)

  python3 players/fernandinho/build_fernandinho.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/fernandinho/build_fernandinho.py --debug | --stat | --ties
  검토용(사용자 확인 항목의 다른 쪽 수치):
    --no-extra       Transfermarkt 밖 파라나엔시 2경기·1골(2004.4.18 코리치바, 2005.2.10 말루트롬) 빼기
    --no-fortaleza   2003.8.23 포르탈레자전 1분 골(RSSSF는 루시아누 산투스 골) 빼기
    --gremio-rsssf   2004.11.28 그레미우 원정 두 번째 골을 RSSSF 시각(59분, 골 전 2-0)으로
    --add-par04      2004.2 파라나 클루비전(3-0, 출전 서술만·날짜 2.7/2.8 불확실) 넣기(90분 추정, 2.8)
    --add-fin05      2005.4.17 파라나엔시 결승 2차전 코리치바전(검색 요약: 리마와 교체) 넣기(교체 분 미상 → 90분 추정)
    --sub90          2003 출전 분 없는 교체 18경기를 90분으로(기본은 교체 출전 평균 분)

질베르투 실바 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv, 날짜가 같은 행)의
코드를 쓰고, 없으면 TM 대회 id·경기별 지정(CUP_CODE·EURO_CODE). 골은 TM 경기 기록 + RSSSF·ESPN·영어 위키 경기 상자·경기 기사(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + ESPN keyEvent 또는 경기 기사.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "fnh.js")
OUT_JSON = os.path.join(HERE, "fernandinho.json")
ME = "26267"
ME_KO = "페르난지뉴"
GAP = "2014-08-01"
OPT = {k: (k in sys.argv) for k in ("--no-extra", "--no-fortaleza", "--gremio-rsssf", "--add-par04", "--add-fin05", "--sub90")}

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---------------------------------------------------------------- 범위
# TM performance-game 시니어 클럽 865경기 전부(대표팀·친선 제외).
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
for _k in EVS: EVS[_k].sort(key=lambda e: sum(map(int, e["score_home_away_after"].split("-"))))   # 2003.10.19 산투스전은 TM 경기 기록 순서가 거꾸로(모두 0분)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 2006-07 우크라이나 리그의 TM 중부유럽 자정 자리표시 경기는 중부유럽 날짜(= 우크라이나 날짜, RSSSF 머리글과 같음).
# 고친 날짜 3경기(judgments.md 2절)
DATE_FIX = {"989842": "2006-07-16",   # 2006 우크라이나 슈퍼컵 디나모전(오데사): TM 자리표시 7.17 → 영어 위키 2006 슈퍼컵 문서·위키 시즌 상자 7.16
            "909183": "2008-04-19",   # 메탈루르흐 자포리자 원정: TM 4.18 → 영어 위키 시즌 상자·RSSSF 4.19
            "909785": "2008-05-17"}   # 메탈루르흐 도네츠크전: TM 5.18 → 영어 위키 시즌 상자·RSSSF 5.17
# 데뷔 2003.4.6 파라나 원정(TM·RSSSF 2라운드 [Apr 6]) — pt.wiki·구단 80주년 페이지의 '4월 8일'은 따르지 않음(보고).
MIN_FIX = {"990041": 100}   # 2006.5.14 우크라이나 우승 결정전(골든 매치) 디나모전 2-1: RSSSF '[aet]' 100분 아가오와 골든골로 끝남, 선발·교체 없음 → 100분(TM 90)
# 2008.7.15 슈퍼컵 디나모전 1-1: UEFA.com '90분 뒤 바로 승부차기' → TM 90 그대로(영어 위키 본문 '연장 끝 1-1'은 따르지 않음).
# 2007.7.10 슈퍼컵 2-2 뒤 승부차기(TM 스코어 6-4는 승부차기 합산), 출전 분 TM 90.
ET_FORCE = {"990041"}       # 골든 매치 100분 도움은 연장 시간
EST = set()
_subs = [int(g["playedMinutes"]) for g in GAMES if g["isStarting"] == "0" and g["playedMinutes"] not in ("", "0")]
SUB_AVG = round(sum(_subs) / len(_subs))
for g in GAMES:   # 2003 세리에 A 교체 출전 18경기: TM 출전 분·교체 시각 없음 → 교체 출전 평균 분(또는 검토용 90분)으로 추정
    if g["playedMinutes"] in ("", "0"):
        if g["isStarting"] != "0" or g["date_local"][:4] != "2003": sys.exit("출전 분 없음 " + g["gameId"])
        MIN_FIX[g["gameId"]] = 90 if OPT["--sub90"] else SUB_AVG; EST.add(g["gameId"])
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "UKR1", "GB1", "UKRR"}   # UKRR = 2005-06 우크라이나 우승 결정전(단판, 리그 비중)
STATE = {"BRPR"}                           # 캄페오나투 파라나엔시: 단계와 관계없이 국내컵 비중(브라질 주 리그 선례)
SUPER = {"GBCS", "UKRS", "USC"}            # 커뮤니티 실드·우크라이나 슈퍼컵·UEFA 슈퍼컵 = 결승 비중
CUPS = {"FAC", "CGB", "UKRP", "BRC"}
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["fern_date"]: _OC[r["fern_gameId"]].add(r["other_comp"])
OC_OVERRIDE = set()
# 다른 선수 자료가 없는 컵 경기(TM 경기 순번·영어 위키 시즌 문서의 라운드별 경기 수로 라운드 확인)
CUP_CODE = {
    "3871347": "dc", "1062064": "dc",        # 우크라이나컵 2005-06 1/16 데스나·1/8 카르파티
    "1061944": "dc", "1061939": "dsf",       # 2006-07 1/8 세바스토폴, 준결승 1차전 타우리야
    "1061935": "df",                         # 2006-07 결승 디나모
    "988932": "dk", "988936": "dk",          # 2007-08 8강 보르스클라 두 경기
    "988942": "df",                          # 2007-08 결승 디나모
    "926932": "dc", "930018": "dsf", "946567": "df",   # 2008-09 1/16 마리우폴, 준결승 디나모, 결승 보르스클라
    "982753": "dsf",                         # 2009-10 준결승 메탈루르흐 도네츠크
    "1066181": "dsf",                        # 2010-11 준결승 드니프로
    "1192978": "dk", "2209874": "df",        # 2011-12 8강 메탈루르흐 자포리자, 결승 메탈루르흐 도네츠크(연장)
    "2263211": "dc", "2266367": "dc", "2312720": "dsf",   # 2012-13 1/16 디나모, 1/8 호베를라, 준결승 세바스토폴
    "4056219": "dc", "4060740": "dc",        # 코파 두 브라질 2023 3라운드 CRB 두 경기
    "4069895": "dc",                         # 2023 16강 보타포구
    "4341777": "dc", "4399297": "dc",        # 2024 3라운드 이피랑가, 16강 브라간치누 1차전
}
EURO_CODE = {
    "38257": "elq", "38726": "elq",          # UEFA컵 2005-06 1라운드 데브레첸(2009년 이전 UEFA컵 1라운드 = 유로파 예선 선례)
    "46143": "elg", "49254": "elg",          # 2005-06 조별 슈투트가르트·라피드
    "66471": "elk", "66526": "elk",          # 2006-07 32강 낭시
    "933660": "elk", "937701": "elk", "937709": "elk",   # 2008-09 32강 토트넘, 16강 CSKA
    "944073": "elsf", "944075": "elsf",      # 2008-09 준결승 디나모 키이우
    "975198": "elg", "979320": "elg", "979321": "elg", "979338": "elg",   # 유로파 2009-10 조별
    "966494": "elq", "971017": "elq",        # 유로파 2009-10 플레이오프 시바스스포르
    "923734": "clg", "923877": "clg", "923885": "clg", "923909": "clg",   # 챔스 2008-09 조별
    "3298098": "lib", "3298101": "lib", "3298103": "lib", "3298105": "lib",   # 리베르타도레스 2005 조별
    "3298218": "libk", "3298221": "libsf", "3298222": "libsf", "3298223": "libf", "3298224": "libf",   # 2005 8강 2차전 산투스, 준결승 과달라하라, 결승 상파울루
    "3865688": "libk", "3865689": "libk", "3909767": "libsf", "3909768": "libsf",   # 2022 8강 에스투디안테스, 준결승 팔메이라스
    "4049631": "lib", "4084595": "lib",      # 2023 조별 알리안사 리마
}
def comp_of(g):
    cid, gid = g["competitionId"], g["gameId"]
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in SUPER: return "df"
    oc = _OC.get(gid)
    if oc and len(oc) == 1 and gid not in OC_OVERRIDE: return next(iter(oc))
    if oc and len(oc) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {oc}")
    if cid in CUPS: return CUP_CODE[gid]
    if cid in ("CLQ",): return "clq"
    if cid == "CS": return "csa"            # 수다메리카나 2024 조별·녹아웃 플레이오프·16강
    if gid in EURO_CODE: return EURO_CODE[gid]
    sys.exit("모르는 대회 " + cid + " " + gid + " " + ldate(g))

LEG_X = set()
def is_leg(g):
    m = MI[g["gameId"]]
    if bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X: return True
    if g["competitionId"] in ("CLQ", "ELQ"): return True
    return g["competitionId"] in ("CL", "EL", "UEFA") and comp_of(g) in ("elq", "elk", "elsf", "cl16", "clk", "clsf") and bool(TIES_X.get(g["gameId"], {}).get("other_leg"))

def ko_of(g):
    if g["competitionId"] == "UKRR": return 1      # 우승 결정전 단판(골든골)
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "csa", "lib") or g["competitionId"] in STATE: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "ELQ", "UEFA"): return (1 if d < "2021-07-01" else 0, 1)
    if cid == "UKRP": return (1, 1)                     # 우크라이나컵 두 경기(셰브첸코·블라호 선례)
    if cid == "CGB": return (0, 1) if d >= "2018-07-01" else (1, 1)   # 리그컵 준결승: 2017-18까지 연장 뒤 원정 다득점
    if cid == "CLI": return (1, 0) if d < "2022-01-01" else (0, 0)   # 리베르타도레스: 2021까지 원정 다득점(연장 없이 승부차기)
    if cid in ("CS", "BRC", "BRPR"): return (0, 0)      # 2022년 뒤 남미·브라질 컵, 주 리그 결선: 원정 다득점·연장 없음
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    mi_ = MI[gid]; js = mi_["firstLegScore"] or mi_["secondLegScore"]
    if js:   # TM 경기 정보의 상대 차전(먼저 봄: 조별 맞대결이 섞이지 않음)
        o = json.loads(js); oid = str(o["gameId"])
        x = TIES_X.get(gid, {}).get("other_leg", "")
        m = re.search(oid + r" (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x)
        if m: return DATE_FIX.get(oid, m.group(1)), (int(m.group(2)), int(m.group(3)))
        sys.exit("상대 차전 날짜 없음 " + gid + " " + oid)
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

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 아틀레치쿠 파라나엔시(2003~2005.7) → 2005.8 샤흐타르 → 2013.7 맨체스터 시티 → 2022.7 아틀레치쿠 파라나엔시(같은 키)
CLUBS = [("capfnh", "2005-07-20"), ("shafnh", "2013-07-01"), ("mcifnh", "2022-07-01"), ("capfnh", None)]
TM_CLUB = {"679": "capfnh", "660": "shafnh", "281": "mcifnh"}
CAL = {"capfnh"}       # 브라질 클럽: 달력 연도(TM 시즌과 같음)
JUL1 = {"shafnh"}      # 샤흐타르: 7월 1일 기준(7월 초 슈퍼컵·리그 개막·챔스 예선이 새 시즌, TM과 같음; 더글라스 코스타 샤흐타르 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def j1(d):
    y = int(d[:4]); s_ = y if d[5:] >= "07-01" else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL1: return j1(d)
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    row = [ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"] or 0))]
    if g["gameId"] in EST: row.append(1)
    M.append(row)
# Transfermarkt에 없는 캄페오나투 파라나엔시 가운데 경기 단위 출전 근거(경기 기록표 라인업)가 있는 2경기(raw/paranaense_state_2004_2005.csv)
#  2004.4.18 결승 단계 코리치바전 3-3 — Gazeta do Povo 블로그 경기 기록표 선발, 교체 표시 없음 → 90분 추정
#  2005.2.10 1단계 말루트롬전 3-1 — Tribuna do Paraná 경기 기록표 선발(오른쪽 윙백)·교체 없음 → 90분 추정, 28분 골(골 전 0-0)
EXTRA_M = [["2004-04-18", "Coritiba Foot Ball Club", "dc", 90, 1], ["2005-02-10", "Malutrom", "dc", 90, 1]]
if not OPT["--no-extra"]: M += EXTRA_M
if OPT["--add-par04"]: M.append(["2004-02-08", "Paraná Clube", "dc", 90, 1])
if OPT["--add-fin05"]: M.append(["2005-04-17", "Coritiba Foot Ball Club", "dc", 90, 1])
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

# 골 시각: TM 그대로가 원칙(judgments.md 3절).
#  2006.5.14 골든 매치 아가오와 골(페르난지뉴 코너 도움): TM 90+10 → 100분(연장, RSSSF 100')
EV_MIN_FIX = {("990041", "90+10", "14925"): "100"}
# 골 시각·골 전 스코어를 함께 고치는 골: (gameId, TM 분) -> (분, 골 전 우리, 골 전 상대, 근거)
GOAL_FIX = {("3478107", "0"): (4, 0, 0, "2003.10.19 산투스 원정 2-3: TM 시각 빈칸(0분)·순서 맨 뒤 → RSSSF braz03 'Fernandinho 4'' 4분, 골 전 0-0")}
if OPT["--gremio-rsssf"]:
    GOAL_FIX[("3477614", "27")] = (59, 2, 0, "검토용: RSSSF 59분(데니스 마르케스 23분 뒤)")
PK_FIX = {("4314745", "41"): "2024.3.16 파라나엔시 준결승 1차전 오페라리우 원정: TM은 일반 골, 경기 기록표(Um Dois Esportes '44분 PK')·Correio Braziliense('에리크가 얻은 PK를 페르난지뉴가 차 넣어 동점') → PK 골"}
GOAL_DROP = set()
if OPT["--no-fortaleza"]: GOAL_DROP.add(("3477994", "1"))

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거). 유형 판정보다 먼저 봄
    "3961841|9": (True, "2014.8 이후 TM + 경기 기사 2곳(Band B·Bem Paraná: 페르난지뉴의 긴 패스·스루 패스를 받은 케우벤 골)"),
    "3961873|5": (True, "2014.8 이후 TM + 경기 기사 2곳(Tribuna do Paraná '페르난지뉴가 박스로 들어가 뒤로 내준 공을 카노비오가 마무리', Montevideo Portal '페르난지뉴와 2대1 패스')"),
    "4038108|11": (True, "2014.8 이후 TM + 경기 기사(Gazeta Esportiva '페르난지뉴가 내준 공을 비토르 부에누가 중거리 슛') — 한 곳"),
    "4240944|40": (True, "2014.8 이후 TM + 경기 기사 2곳(Gazeta Esportiva·Band B: 페르난지뉴 크로스를 파블루가 헤더)"),
    "4305047|81": (True, "2014.8 이후 TM + 경기 기사(Bem Paraná·Band·Um Dois Esportes: 페르난지뉴가 골키퍼 패스를 가로채 파블루에게 내줌)"),
}
A_STATUS = []
SEC = {(r["date_local"], r["tm_minute"]): r for r in rd("assists_second_sources.csv")}
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, tm_min(e))) or SEC.get((G[gid]["date_local"], tm_min(e))) or {}
    if d >= GAP:
        if "ESPN" not in s.get("second_source", ""): sys.exit("2014.8 이후 판정 없는 도움 " + k)
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이후 TM + ESPN: " + s["second_source"][:120])); return None
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:140] or "?") + " [" + s.get("flag", "") + "]"))
    return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_g and (gid, tm_min(e)) in GOAL_DROP:
            judg.append(("검토용: TM 골 뺌", ldate(g), opp(g), tm_min(e))); continue
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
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
            if (gid, tm_min(e)) in PK_FIX:
                pk = 1; judg.append(("PK 골로 고침", ldate(g), opp(g), tm_min(e), PK_FIX[(gid, tm_min(e))]))
            if (gid, tm_min(e)) in GOAL_FIX:
                mi, gf, ga, why = GOAL_FIX[(gid, tm_min(e))]; dm = 0
                judg.append(("골 시각·골 전 스코어 고침", ldate(g), opp(g), tm_min(e), why))
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    exp = int(g["goals"] or 0) - sum(1 for (a, b) in GOAL_DROP if a == gid)
    if cnt_[(gid, "g")] != exp: sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + sum(1 for (a, b) in PK_FIX if a == gid) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "fnh.js") or "src/data/" + b not in TRACKED: continue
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
    if " 순위 없음" in lv:   # 그 단계 기준점(브라질 '5부' = 주 리그 팀은 세리에 D 기준점) — tools/league_rank_apply.py와 같은 함수
        v = _LRA["norank_value"](lv)
        if v is None: sys.exit("순위 없음 라벨 값 없음 " + lv)
        return v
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
exec(open(os.path.join(HERE, "man_fernandinho.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("BRA1", "BRC", "BRPR", "CLI", "CS", "XBR"): return [d[:4]]   # 브라질·남미 대회 상대는 달력 연도 시즌
    if cid in ("UKR1", "UKRP", "UKRS", "UKRR"): return [j1(d), eu(d)]        # 우크라이나 상대: 7월 1일 기준 시즌
    if d[5:7] == "07": return [j1(d), eu(d), d[:4]]   # 7월 유럽 예선 상대는 새 시즌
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
    et = 1 if ((g["gameState"] in ("extra_time", "penalty_shootout") or gid in ET_FORCE) and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
# Transfermarkt 밖 골 1개: 1999.6.27 캄페오나투 미네이루 결승 1차전(3전 2선승) 아틀레치쿠 미네이루전 46분(RSSSF mig99 '8' Irênio, 46' Gilberto Silva; 12'(p) Lincoln' → 골 전 1-1, 2-1 승)
#  주 선수권 = 국내컵 낮은 비중, 3전 2선승 결승의 한 경기라 단판·합산이 아닌 리그식(무승부 1점)
if not OPT["--no-extra"]:   # 2005.2.10 파라나엔시 1단계 말루트롬전 28분 골(Tribuna do Paraná 경기 기록, 골 전 0-0), 조별이라 리그식
    elo, lv = opp_elo("Malutrom", "2005-02-10", "XBR")
    E.append(["g", "Malutrom", elo, "dc", 28, 0, 0, 0, 0, "2005-02-10", 0, 0, lv, 0])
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

# ---------------------------------------------------------------- 골 대조(ESPN·RSSSF)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if "Fernandinho" in r["espn_keyevent"])
GOAL_NO_ESPN = [(r["date_local"], r["opponent"], r["tm_minute"], r["second_sources"], r["grade"]) for r in GC if not r["grade"].startswith("A")]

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
VRE = re.compile(r"Fernandinho|페르난지뉴")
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
    s_ = season_of(ldate(g))
    if g["competitionId"] == "UKRR": continue   # TM 시즌 표기 '2006'(우승 결정전 단독 대회) — 날짜로 2005-06
    if club_of(ldate(g)) not in CAL and ldate(g)[:7] != "2020-08" and s_[2:4] + "/" + s_[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and s_ != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"capfnh": "아틀레치쿠 파라나엔시", "shafnh": "샤흐타르", "mcifnh": "맨체스터 시티"}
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
NEST = sum(1 for m in M if len(m) > 4)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "ESPN goals", ESPN_N, GOAL_NO_ESPN, "COMP_CHECK", COMP_CHECK)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_fernandinho.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "lib", "csa",
            "libk", "libsf", "csak", "GB1", "GR1", "POGR", "BRA1", "BRP7", "BRRS", "RS2f", "BRga", "BRCM", "GBCS", "CGB", "GRP", "FAC", "BRC", "CLI", "CMER", "CS", "EL", "CL", "CLQ", "XBR",
            "capfnh", "shafnh", "mcifnh", "UKR1", "UKRP", "UKRS", "UKRR", "USC", "BRPR", "ELQ", "elsf", "elf", "EST", "ET_FORCE"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const FNH_E={J(E)};\nconst FNH_M={J(M)};\nconst FNH_NOTE={J(NOTE)};\n")
    if not any(OPT.values()):
        keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
        json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
                   "cross_check": CROSS, "goals_without_espn": GOAL_NO_ESPN, "elo_sources": ELO_SRC,
                   "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
                   "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
                   "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
                  open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분(90분 추정 {NEST}) · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
