#!/usr/bin/env python3
"""주앙 무티뉴 (João Moutinho, Transfermarkt 29364, ESPN 50959): raw/ -> moutinho.json + jmo.js (판정 근거는 judgments.md)

  python3 players/moutinho/build_moutinho.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/moutinho/build_moutinho.py --debug | --stat | --ties

메디 베나티아 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(같은 날 다른 경기 행은 상대 이름으로 거름, 여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 987경기(스포르팅·포르투·모나코·울버햄프턴·브라가) + TM 명단 밖 스포르팅 타사 드 포르투갈 6경기(EXTRA_M, 경기 단위 근거).
골은 TM 경기 기록 + ESPN·UEFA·en.wiki 경기 상자·soccerbase·경기 기사(raw/goals_check.csv) + TM 밖 타사 2골(EXTRA_E).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·UEFA 경기 기록) 또는 경기 기사(acheck_moutinho.py).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "jmo.js")
OUT_JSON = os.path.join(HERE, "moutinho.json")
ME = "29364"
ME_KO = "주앙 무티뉴"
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
# 날짜: TM date_local(경기장 나라 시간대). 현지 날짜로 고친 8경기(raw/date_check_portugal_league.csv·date_source_diffs.csv + 경기 기사):
DATE_FIX = {
    "36795": "2006-01-28",   # 리그 2005-06 벤피카 원정: maisfutebol 생중계 '28 jan 2006 (토)'·RTP '28jan06'·Record 킥오프 19:45·RSSSF 1.28(TM 1.29)
    "36892": "2006-04-08",   # 리그 2005-06 포르투 홈: Record 경기 보고 'HORA: 20:45'(2006.4.8 기사)·RSSSF 4.8·저장소 나니·콰레스마·카푸 자료 4.8(TM 4.9)
    "59226": "2006-12-01",   # 리그 2006-07 12라운드 벤피카 홈: JN 예고 '12ª jornada arranca na sexta-feira, dia 1 de Dezembro ... Sporting-Benfica (20.30 horas)'·maisfutebol 결과 01/12/2006·ESPN 211638·RSSSF 12.1(TM 12.3 17:00 자리표시)
    "59234": "2006-12-09",   # 리그 13라운드 세투발 원정: Trivela 라운드 결과표 '사바두 9/12'·ESPN 211760(20:30)·RSSSF 12.9(TM 12.10 17:00 자리표시)
    "59242": "2006-12-16",   # 리그 14라운드 아카데미카 홈: ESPN 211853(21:15)·RSSSF 12.16(TM 12.17 17:00 자리표시)
    "66207": "2007-01-13",   # 리그 벨레넨세스 원정: ESPN 212409(21:15)·RSSSF 1.13(TM 1.14 17:00 자리표시)
    "59266": "2007-02-03",   # 리그 나시오날 홈 5-1: ESPN 213544(21:15)·RSSSF 2.3(TM 2.4 17:00 자리표시)
    "59282": "2007-02-23",   # 리그 아브스 홈 0-0: ESPN 214712(20:30, 금요일)·RSSSF 2.23(TM 2.25 17:00 자리표시)
}
# RSSSF만 다른 2005-06 세 경기(2005.9.19 나시오날·2006.3.12 보아비스타·2006.4.2 기마랑이스)는 TM 유지(저장소 나니 자료도 TM 날짜).
# 출전 분: TM 그대로(raw/tm_minutes_check.csv). 고친 것(연장 없이 바로 승부차기 → 90):
MIN_FIX = {
    "1003581": 90,   # 2007.9.26 타사 다 리가 3라운드 기마랑이스 원정 0-0 승부차기 7-6: 2007-08 대회는 무승부면 바로 승부차기(RSSSF 같은 대회 결승 'no extra time', 같은 라운드 다른 경기 모두 연장 표기 없음)
    "2544909": 90,   # 2008.3.22 타사 다 리가 결승 세투발 0-0 승부차기 2-3: RSSSF '[3-2 pen (no extra time)]', en.wiki 상자 연장 표기 없음
    "999127": 90,    # 2009.3.21 타사 다 리가 결승 벤피카 1-1 승부차기 2-3: en.wiki 결승 문서 '90분 뒤 동점이면 승부차기'(경기 규정), Soccerway 기사 '90분에 1-1, 승부차기로만 결정'
    "2806776": 90,   # 2017.1.10 쿠프 드 라 리그 16강 소쇼 원정 1-1 승부차기 4-3: ESPN 경기 상태 FT-Pens(전후반 다음 바로 승부차기), en.wiki 상자 연장 표기 없음
}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}   # 상대 Elo 통합표에 이미 있는 표기로 맞춤(필요할 때만)
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 클럽·시즌
# 스포르팅(2004-05 1군 데뷔 ~ 2010.7) → 포르투(2010.7~2013.5) → 모나코(2013.7~2018.6) → 울버햄프턴(2018.7~2023.6) → 브라가(2023.9~, 현역)
CLUBS = [("spojmo", "2010-07-01"), ("porjmo", "2013-07-01"), ("monjmo", "2018-07-01"), ("woljmo", "2023-07-01"), ("brajmo", None)]
TM_CLUB = {"336": "spojmo", "720": "porjmo", "162": "monjmo", "543": "woljmo", "1075": "brajmo"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu_md(d, md):
    y = int(d[:4]); s_ = y if d[5:] >= md else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    # 클럽별 시즌 구분(index.html seasonOf와 같게): 다섯 클럽 모두 7월 10일 기준(7월 하순 UEFA 예선이 새 시즌 — 2009.7.29 트벤테·2015.7.28 영 보이스·2019.7.25 크루세이더스·
    # 2024~2026 브라가 예선). 울버햄프턴은 2020년 7·8월 경기(코로나로 늦게 끝난 2019-20 리그·유로파)를 2019-20으로.
    c = club_of(d)
    if c == "woljmo" and "2020-07-01" <= d < "2020-09-01": return "2019-20"
    return eu_md(d, "07-10")

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["moutinho_gameId"])
    if not g or r["other_date"] != ldate(g): continue
    _w = lambda n: set(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).split()) - {"manchester", "olympique", "fc", "sc", "fcs", "ca", "club", "atletico", "cd"}
    _w6 = lambda n: {t[:6] for t in _w(n)}   # Ferencváros / Ferencvárosi TC 같은 어미 차이
    if r["relation"].startswith("teammate") and not (_w6(r["other_opponent"]) & _w6(r["opponent"])): continue
    if r["relation"].startswith("opponent") and not (_w6(r["other_opponent"]) & _w6(r["club"])): continue
    _OC[r["moutinho_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v} {ldate(G[gid])} {opp(G[gid])}")
LEAGUE = {"PO1", "FR1", "GB1"}
SUPER = {"POSU"}   # 수페르타사 = 국내컵 결승 비중
# 다른 선수 자료에 없는 컵·대륙 경기: 대회·시즌·TM 라운드(gameDay)로 정함(단계는 en.wiki 대회 문서·RSSSF, 다른 선수 자료의 같은 대회·라운드 코드와 같게).
def _season(g): return season_of(ldate(g))
def rule_code(g):
    cid, gd, s_ = g["competitionId"], int(g["gameDay"]), _season(g)
    if cid == "POPO":   # 타사 드 포르투갈: 2008-09까지 7라운드 8강·8 준결승·9 결승, 2009-10부터 6라운드 8강·7·8 준결승(두 경기)·9 결승
        if s_ <= "2008-09": return "dc" if gd <= 6 else {7: "dk", 8: "dsf", 9: "df"}[gd]
        return "dc" if gd <= 5 else {6: "dk", 7: "dsf", 8: "dsf", 9: "df"}[gd]
    if cid == "POCP":   # 타사 다 리가
        if s_ == "2007-08": return {3: "dc", 4: "dc", 5: "dc", 6: "dc", 7: "dc", 8: "dc", 9: "df"}[gd]   # 3라운드 단판·4라운드 두 경기·조별(6~8)·결승
        if s_ <= "2012-13": return "dc" if gd <= 8 else {9: "dsf", 10: "df"}[gd]                          # 조별(6~8)·준결승·결승
        if s_ == "2023-24": return "dc" if gd <= 5 else {6: "dsf", 7: "df"}[gd]                            # 3라운드 조별(4·5)·준결승·결승
        if s_ >= "2024-25": return {1: "dk", 2: "dsf", 3: "df"}[gd]                                        # 8강·준결승·결승(8팀 단판)
    if cid in ("FAC", "CGB", "FRL"): return "dc"                     # FA컵 3~5라운드, 리그컵 2라운드, 쿠프 드 라 리그 16강
    if cid == "UEFA":   # UEFA컵: 2005-06 1라운드(조별 전 두 경기) 예선 비중, 32강~8강 토너먼트, 준결승·결승
        if s_ == "2005-06" and gd <= 2: return "elq"
        return "elk" if gd <= 13 else {14: "elsf", 15: "elsf", 16: "elf"}[gd]
    if cid == "CLQ": return "clq"
    if cid == "CL": return "clg" if gd <= 6 else None
    if cid in ("ELQ",): return "elq"
    if cid == "ECLQ": return "ecq"
    if cid == "UCOL": return "ecg" if gd <= 6 else None              # 컨퍼런스 리그 단계(1~6차전)
    if cid == "EL":
        if s_ <= "2023-24": return "elg" if gd <= 6 else "elk"           # 조별 1~6, 32강·플레이오프 이후
        return "elg" if gd <= 8 else ("elk" if gd <= 14 else ("elsf" if gd <= 16 else "elf"))   # 2024-25부터 리그 단계 1~8, 플레이오프·16강·8강, 준결승
    return None
POCP_GROUP = {gid for gid, g in G.items() if g["competitionId"] == "POCP" and (
    (season_of(ldate(g)) <= "2012-13" and 6 <= int(g["gameDay"]) <= 8) or (season_of(ldate(g)) == "2023-24" and int(g["gameDay"]) in (4, 5)))}
CUP_CODE = {}
GROUP = POCP_GROUP   # 타사 다 리가 조별 = 리그식(저장소 헐크·제임스 로드리게스 자료와 같음)
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    rc = rule_code(g)
    if rc: return rc
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g) + " " + opp(g) + " " + g["gameDay"])
CUP_CHECK = [(gid, rule_code(g), next(iter(_OC[gid]))) for gid, g in G.items() if gid in _OC and g["competitionId"] not in LEAGUE | SUPER | {"USC"} and rule_code(g) not in (None, next(iter(_OC[gid])))]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA", "ECLQ", "UCOL"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
MANUAL_TIE = {   # raw/tm_two_leg_ties_extra.csv(TM 경기 기록에 차전 정보 없음) 가운데 골·도움이 있는 두 경기 합산
    "88416": (1, "2008-02-21", (0, 0)),     # UEFA컵 32강 바젤 홈 1차전 2-0(2차전 원정 3-0)
    "88956": (2, "2008-02-13", (2, 0)),     # 같은 대진 원정 2차전(1차전 홈 2-0)
    "970540": (2, "2009-08-18", (2, 2)),    # 챔스 플레이오프 피오렌티나 원정 2차전 1-1(1차전 홈 2-2)
    "2604366": (1, "2015-08-04", (0, 0)),   # 챔스 3차 예선 영 보이스 원정 1차전 3-1(2차전 홈 4-0)
    "2608179": (2, "2015-07-28", (3, 1)),   # 같은 대진 홈 2차전(1차전 원정 3-1)
    "3223034": (2, "2019-07-25", (2, 0)),   # 유로파 2차 예선 크루세이더스 원정 2차전 4-1(1차전 홈 2-0)
    "4692621": (2, "2025-08-07", (2, 1)),   # 유로파 3차 예선 CFR 클루지 홈 2차전 2-0(1차전 원정 2-1)
    "4705695": (1, "2025-08-28", (0, 0)),   # 유로파 플레이오프 링컨 레드 임프스 원정 1차전 4-0(2차전 홈 5-1)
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
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "POPO": return (1, 1)   # 타사 드 포르투갈 준결승 2010-11 두 경기: 원정 다득점·연장(저장소 팔카우·헐크 자료와 같음)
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

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM 선수 경기 목록에 없는 경기(TM은 명단 밖, 경기 JSON에 명단 없음; 경기 단위 근거 있음, raw/sporting_cup_missing.csv). 다섯째 값 1 = 출전 분 자료 없음(90분 추정)
EXTRA_M = [
    ["2005-01-04", "FC Pampilhosa", "dc", 19],               # 타사 5라운드 팜필료자 홈 4-1: A Bola(2025.1.4 '20년 전' 기사) '무티뉴가 우구 비아나 대신 마지막 19분' + Record 2005.1.5 경기 기사 '젊은 무티뉴의 1군 데뷔' → 19분(1군 공식 데뷔전)
    ["2006-01-11", "FC Vizela", "dc", 90],                   # 타사 5라운드 비젤라 홈 2-1: maisfutebol 생중계 선발 명단(교체 45·49·83분은 다른 선수) + Record 2006.1.12 경기 기사(무티뉴 플레이 서술)
    ["2006-02-08", "USC Paredes", "dc", 85],                 # 타사 6라운드(16강) 파레데스 홈 2-1: maisfutebol 생중계 '5분 교체: 부상 주앙 알베스 아웃, 주앙 무티뉴 인' + 90분 PK 결승골(maisfutebol·en.wiki·RSSSF)
    ["2007-01-21", "Rio Ave FC", "dc", 90],                  # 타사 5라운드 히우 아브 홈 2-1: maisfutebol 생중계 선발 명단(교체 58·67·75분은 다른 선수) + en.wiki 대회 문서 경기 상자(골)
    ["2007-02-28", "Académica Coimbra", "dk", 90],           # 타사 7라운드(8강) 아카데미카 홈 2-1: maisfutebol 생중계 선발 명단(교체 59·72·80분은 다른 선수, 54분 상대 퇴장 '무티뉴를 걷어찬 비토르 비냐')
    ["2008-01-19", "GD Lagoa", "dc", 90],                    # 타사 5라운드 라고아 홈 4-0: maisfutebol 생중계 선발(주장)·교체 46·60·73분은 다른 선수 + 선제골(maisfutebol·RSSSF·en.wiki)
]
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

# 골 시각은 TM 기준. 고친 것 2개(다른 출처 셋 이상이 같은 값):
EV_MIN_FIX = {
    ("3011975", "65", ME): "64",     # 2018.5.9 코파 이탈리아 결승 밀란전 둘째 골(3-0): ESPN·영어 위키백과 결승 문서·Sky Sports 64분(TM 65). 더글라스 코스타 61분 골 뒤
}
PK_FIX = {}
GOAL_EXCL = {}
A_CHECK = {}   # 개별 판정(judgments.md): key "현지 날짜|분" -> (넣음 여부, 근거)
exec(open(os.path.join(HERE, "acheck_moutinho.py"), encoding="utf-8").read())
# TM에 사발레타 도움 행이 없는 도움(출처 2곳 이상 + 경기 기사): (gameId, TM 골 시각) -> 근거
ADD_A = {}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["gameId"], r["tm_minute"])] = r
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
    if e["assist_type"].startswith("Deflect"): return "굴절"
    if t == "Deflected": return "굴절"
    s = SEC.get((gid, tm_min(e))) or {}
    if d >= GAP:
        if "/ João Moutinho" in s.get("espn_keyevent", "") or "ASSIST" in s.get("uefa_api", ""):
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + " + ".join(x for x in ["ESPN keyEvent 도움자 무티뉴" if "/ João Moutinho" in s.get("espn_keyevent", "") else "", "UEFA 경기 기록 도움" if "ASSIST" in s.get("uefa_api", "") else ""] if x))); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    src = "; ".join(x for x in [s.get("espn_keyevent", "") and "ESPN " + s["espn_keyevent"], s.get("espn_commentary", "") and "ESPN 해설 " + s["espn_commentary"][:60],
                                s.get("uefa_api", "") and "UEFA " + s["uefa_api"], s.get("repo_teammate", "") and "동료 자료 " + s["repo_teammate"]] if x)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "jmo.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_moutinho.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
# TM 밖 경기(EXTRA_M)의 골: (상대, 날짜, 대회, 분, 추가시간 표기, 골 전 우리-상대, PK, 근거)
EXTRA_E = [
    ("USC Paredes", "2006-02-08", "dc", 90, 0, (1, 1), 1, "PK 결승골: maisfutebol 생중계 헤더 'João Moutinho (p) - 90''·en.wiki 2005–06 타사 경기 상자 90분 PK·RSSSF 91분 PK(다수 90분). 골 전 1-1(5분 파레데스 PK, 17~18분 코케)"),
    ("GD Lagoa", "2008-01-19", "dc", 8, 0, (0, 0), 0, "선제골: maisfutebol 생중계 8분 '1-0 주앙 무티뉴(리에드손이 내준 공을 칩슛)'·en.wiki 2007–08 타사 경기 상자 7분·RSSSF 9분 → 세 값의 가운데 8분"),
]
for o_, d_x, c_, mi_, dm_, (gf_, ga_), pk_, why_ in EXTRA_E:
    elo, lv = opp_elo(o_, d_x, "POPO")
    E.append(["g", o_, elo, c_, mi_, gf_, ga_, 1, pk_, d_x, 0, dm_, lv, 0])
    judg.append(("TM 밖 경기 골", d_x, o_, mi_, why_))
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
GC = [r for r in GC if r["role"] == "goal"]
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["minute_differences"]) for r in GC if r["minute_differences"]]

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
VRE = re.compile(r"João Moutinho|Joao Moutinho|J\. Moutinho|Moutinho|무티뉴")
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
    if "/" in g["season"] and g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"spojmo": "스포르팅", "porjmo": "포르투", "monjmo": "모나코", "woljmo": "울버햄프턴", "brajmo": "브라가"}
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
exec(open(os.path.join(HERE, "note_moutinho.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "EL", "CL", "C1", "SCC", "GB1", "L1", "CGB", "FAC", "GBCS", "DFB", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK",
            "spojmo", "porjmo", "monjmo", "woljmo", "brajmo", "lg", "FR1", "FRC", "FRL", "PO1", "POPO", "POCP", "POSU", "FRSC", "CGB", "GBCS", "UCOL", "ECLQ", "USC", "ecg", "eck", "dk", "acl", "KLUB", "cwc", "eu_md", "EXTRA_M", "DATE_FIX", "ADD_A", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const JMO_E={J(E)};\nconst JMO_M={J(M)};\nconst JMO_NOTE={J(NOTE)};\n")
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
