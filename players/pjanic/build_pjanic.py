#!/usr/bin/env python3
"""미랄렘 퍄니치 (Miralem Pjanić, Transfermarkt 44162, ESPN 105813): raw/ -> pjanic.json + players/pjanic/pja.js (판정 근거는 judgments.md)

  python3 players/pjanic/build_pjanic.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/pjanic/build_pjanic.py --debug | --stat | --ties

베라티 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·UAE 프로리그 공식 경기 페이지·기사(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자, UAE 프로리그 공식 경기 페이지·기사, rfs.ru 공식 프로토콜, 경기 기사).
TM에 없는 경기 없음(TM 666경기 그대로).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "pja.js")
OUT_JSON = os.path.join(HERE, "pjanic.json")
ME = "44162"
ME_KO = "미랄렘 퍄니치"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). TM 킥오프 시각 미정(CET 자정 자리표시) 샤르자 2023-24 UAE 리그 6경기 가운데
# 3경기는 날짜 자체가 틀려 UAE 프로리그 공식 경기 페이지 날짜로 고침(raw/date_source_diffs.csv). 나머지 3경기는 공식 페이지 날짜와 같음.
DATE_FIX = {
    "4119310": "2023-09-23",   # 알나스르 원정 1-0: TM 2023-09-22 → 공식 2023-09-23
    "4119326": "2023-10-08",   # 에미레이츠 원정 3-1: TM 2023-10-06 → 공식 2023-10-08(Betfred 경기 기록도 10-08)
    "4119379": "2024-02-13",   # 알와흐다 원정 1-1: TM 2024-02-16 → 공식 2024-02-13
}
MIN_FIX = {}   # 연장·승부차기 17경기 모두 TM 값이 교체·연장 기록과 맞음(2025.5.14·6.1 러시아컵은 연장 없이 승부차기, 2022.2.10 튀르키예컵 괴즈테페전은 연장 120분)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 같은 팀을 다른 선수 자료와 같은 이름으로(통합표 팀 이름 맞춤): TM 'Athlétic Club Arlésien' = 같은 경기 리옹 동료 자료 'AC Arles-Avignon',
# TM 'Al-Faisaly SC'(사우디 하르마, AFC 챔스 2023-24 조별) = 캉테·다른 사우디 자료 'Al-Faisaly FC'(요르단 'Al-Faisaly SC'와 다른 팀)
OPP_RENAME = {"Athlétic Club Arlésien": "AC Arles-Avignon", "Al-Faisaly SC": "Al-Faisaly FC"}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["pjanic_date"]: _OC[r["pjanic_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"FR1", "IT1", "ES1", "TR1", "UAE1", "RU1"}
SUPER = {"FRCH", "SCI", "TRS", "UASC"}   # 트로페 데 샹피옹·수페르코파 이탈리아나·튀르키예 슈퍼컵·UAE 슈퍼컵 = 국내컵 결승 비중
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·UAE 프로리그 공식 페이지·rfs.ru 프로토콜·위키백과.
CUP_CODE = {
    "2437781": "dc",   # 쿠프 드 라 리그 2007-08 3라운드 보르도 원정
    "2850867": "dc",   # 쿠프 드 프랑스 2007-08 64강 브줄
    "2851064": "dc",   # 쿠프 드 프랑스 2007-08 16강 로리앙
    "3707167": "dc",   # 튀르키예컵 2021-22 5라운드(32강) 알타이
    "3730631": "dc",   # 튀르키예컵 2021-22 16강 괴즈테페(연장·승부차기)
    "4631505": "df",   # UAE 대통령컵 2021-22 결승 알와흐다 원정 1-0(2022.10.21)
    "3998911": "dc",   # UAE 대통령컵 2022-23 16강 알나스르
    "4053023": "dsf", "4053024": "dsf",   # UAE 대통령컵 2022-23 준결승 아지만 1·2차전
    "4066757": "df",   # UAE 대통령컵 2022-23 결승 알아인(승부차기)
    "4290065": "dk",   # UAE 대통령컵 2023-24 8강 알바타에
    "4339303": "dsf",  # UAE 대통령컵 2023-24 준결승(단판) 샤바브 알아흘리
    "3942960": "dc",   # ADIB컵(리그컵) 2022-23 플레이오프 2차전 바니야스
    "3976781": "dk", "3976784": "dk",     # ADIB컵 2022-23 8강 코르파칸 1·2차전
    "4077784": "dsf", "4077785": "dsf",   # ADIB컵 2022-23 준결승 알자지라 1·2차전
    "4081300": "df",   # ADIB컵 2022-23 결승 알아인
    "4230876": "dk",   # ADIB컵 2023-24 8강 2차전 칼바
    "4084021": "acl", "4165267": "acl",   # AFC 챔스 2023-24 예비 라운드·플레이오프(단판)
    "4166287": "acl", "4166289": "acl", "4166291": "acl", "4166295": "acl", "4166298": "acl",   # AFC 챔스 2023-24 조별
    "4364512": "dc", "4364519": "dc",     # 러시아컵 2024-25 RPL 경로 C조 5·6라운드(조별)
    "4481844": "dk", "4481848": "dk",     # RPL 경로 플레이오프 8강(1/4) 루빈 1·2차전
    "4501651": "dk", "4576006": "dk",     # RPL 경로 준결승(1/2) 디나모 1·2차전 — 대회 전체로는 8강급
    "4597363": "dsf", "4597388": "dsf",   # RPL 경로 결승 제니트 1·2차전 — 이긴 팀이 슈퍼파이널에 가므로 준결승 비중
    "4610788": "df",   # 러시아컵 슈퍼파이널 로스토프(승부차기)
    "3651081": "clg",  # 챔스 2021-22 조별 스포르팅
}
GROUP = {"4364512", "4364519", "4166287", "4166289", "4166291", "4166295", "4166298"}   # 리그식(무승부 1점)
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA", "UCOL", "USC"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM이 두 경기 합산으로 표시하지 않은 합산: ADIB컵 2022-23 플레이오프(2022.10.11 바니야스 원정 3-0 승, 퍄니치 벤치 → 2022.11.26 홈 2-3, 합계 5-3)
# 챔스 예선 플레이오프(2009 안데를레흐트·2011 루빈 카잔)도 TM 경기 기록에 차전 표시가 없어 손으로 넣음(같은 경기 다른 리옹 선수 자료와 같게).
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {"3942960": (2, "2022-10-11", (3, 0)),
              "966756": (1, "2009-08-25", (0, 0)), "970535": (2, "2009-08-19", (5, 1)),
              "1135757": (1, "2011-08-24", (0, 0)), "1135758": (2, "2011-08-16", (3, 1))}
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
    if cid == "CIT": return (1, 1)     # 코파 이탈리아 준결승(같은 시기 다른 선수 자료와 같음)
    if cid == "UAEP": return (0, 1)    # UAE 대통령컵 준결승: 2차전 연장(2023.4.14)
    if cid == "UALC": return (0, 0)    # UAE 리그컵: 원정 다득점·연장 없이 승부차기(페키르·아즈문 선례)
    if cid == "RUP": return (0, 0)     # 러시아컵 2024-25 플레이오프: 원정 다득점·연장 없이 승부차기(2025.5.14 rfs.ru)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

OTHER_LEG = {}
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
# 메스(2007-08) → 리옹(2008.7~2011.8) → 로마(2011.9~2016) → 유벤투스(2016.7~2020.8) → 바르셀로나(2020.9~2021) → 베식타시 임대(2021.9~2022)
# → 샤르자(2022.9~2024) → CSKA 모스크바(2024.9~2025.6), 2025.12.30 은퇴
CLUBS = [("metpj", "2008-07-01"), ("lyopj", "2011-09-01"), ("rompj", "2016-07-01"), ("juvpj", "2020-09-01"),
         ("barpj", "2021-09-01"), ("bespj", "2022-07-01"), ("shapj", "2024-07-01"), ("cskpj", None)]
TM_CLUB = {"347": "metpj", "1041": "lyopj", "12": "rompj", "506": "juvpj", "131": "barpj", "114": "bespj", "13613": "shapj", "2410": "cskpj"}
CAL = set()
JUL10 = set()
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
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

# 골 시각 고침(경기 기사 대조, judgments.md 3절): (gameId, TM 분, 득점자 id) -> 분
EV_MIN_FIX = {
    ("1137191", "30", ME): "25",   # 2011.11.20 레체전: TM 30분, ESPN 문자 중계·영어 위키 경기 상자·경기 기록 다수 25분(유로스포츠 26분)
    ("2359282", "61", ME): "71",   # 2013.10.18 나폴리전 PK: TM 61분, ESPN 경기 요약·Sports Mole·Sky Italia 71분(70분 칸나바로 퇴장 뒤 PK), 영어 위키 71분
}
# PK 여부 고침: 2023.1.31 대통령컵 알나스르전 — TM 유형 없음, Sharjah24 경기 기사 '세 골 모두 PK'(퍄니치 첫 킥 선방 뒤 다시 차기)
PK_FIX = {("3998911", "75", ME): 1}
GOAL_EXCL = {}

UAE_OFF = "UAE 프로리그 공식 경기 페이지(uaeproleague.ae) 도움자 표시"
UAE_ART = "UAE 프로리그 공식 경기 기사(uaeproleague.ae)"
A_CHECK = {      # 개별 판정(judgments.md 4절): key "현지 날짜|분" -> (넣음 여부, 근거). ESPN keyEvent 도움자가 퍄니치인 2014.8 이후 도움은 자동으로 넣음.
    "2018-05-09|56": (True, "2014.8 이후 TM(Corner) + 유벤투스 구단 경기 기사(퍄니치 코너킥 → 베나티아 헤더)·Football Italia 경기 기사. ESPN 경기 기록은 도움 없음"),
    "2021-09-11|7": (True, "2014.8 이후 TM + Milliyet 경기 기사('Pjanic'in şık ara pasında … Batshuayi')"),
    "2021-09-21|20": (True, "2014.8 이후 TM(Cross) + Cumhuriyet 경기 기사(퍄니치 크로스 → 몬테로 헤더 1-0)"),
    "2022-09-15|72": (True, "2014.8 이후 TM(Corner) + Gulf Today·Arab News 경기 기사(알카세르가 퍄니치의 코너킥 크로스를 헤더로 결승골)"),
    "2022-11-26|40": (True, "2014.8 이후 TM(Cross) + " + UAE_OFF + "(M. Diop 40분 Assist By Miralem Pjanic)"),
    "2022-12-20|21": (True, "2014.8 이후 TM(Cross) + " + UAE_ART + "(21분 퍄니치 프리킥 크로스 → 카마라 헤더)"),
    "2023-02-04|7": (True, "2014.8 이후 TM(Cross) + " + UAE_ART + "('Makhete Diop timed his run perfectly to head in Miralem Pjanic's cross')"),
    "2023-04-09|75": (True, "2014.8 이후 TM(Cross) + " + UAE_OFF + "(Salem Saleh 75분 Assist By Miralem Pjanic)"),
    "2023-08-15|48": (True, "2014.8 이후 TM(유형 빈칸) + Dhaka Tribune 경기 기사(전반 끝 직전 퍄니치가 루안 페레이라의 선제골을 연결)"),
    "2023-08-22|25": (True, "2014.8 이후 TM(Corner) + Tehran Times 경기 기사(25분 퍄니치의 정확한 크로스를 샤힌이 마무리)"),
    "2023-10-08|10": (True, "2014.8 이후 TM(Cross) + " + UAE_ART + "(퍄니치 크로스 → 탈리아부에 헤더 선제골)·Arab News(퍄니치의 크로스 두 개를 헤더로 넣음)"),
    "2023-10-08|53": (True, "2014.8 이후 TM(Corner) + " + UAE_ART + "·Arab News(같은 경기 탈리아부에 두 번째 헤더 골, 퍄니치 크로스)"),
    "2023-11-18|62": (True, "2014.8 이후 TM(Corner) + " + UAE_OFF + "(62분 Ousmane Camara 골 Assist By Miralem Pjanic)"),
    "2023-11-23|39": (True, "2014.8 이후 TM + " + UAE_OFF + "(39분 Mohammad Abdulbasit 골 Assist By Miralem Pjanic, 기사는 중거리 슛으로만 적음)"),
    "2024-04-08|64": (True, "2014.8 이후 TM(Corner) + " + UAE_OFF + "(64분 Assist By Miralem Pjanic)"),
    "2024-04-21|53": (True, "2014.8 이후 TM(Corner) + " + UAE_OFF + "(53분 Assist By Miralem Pjanic)"),
    "2024-05-10|51": (True, "2014.8 이후 TM(Corner) + " + UAE_ART + "('M. Marega … headed Miralem Pjanic's brilliant cross from a corner in the 51st minute')"),
    "2024-05-20|51": (True, "2014.8 이후 TM + " + UAE_ART + "(카마라가 퍄니치의 패스를 받아 두 번째 골)"),
    "2024-10-22|34": (True, "2014.8 이후 TM(Corner) + rfs.ru 공식 프로토콜 54119(34분 코이타 골, 도움 퍄니치)"),
    "2025-03-08|93": (True, "2014.8 이후 TM(Corner) + ESPN 선수 통계 도움 1·스포르트-엑스프레스 경기 기록(90+3 로샤, 패스 퍄니치)"),
    "2025-05-19|80": (True, "2014.8 이후 TM + ESPN 선수 통계 도움 1·M24 경기 기사(스로인 재개 뒤 퍄니치 패스 → 키슬랴크 2-2)"),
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
    s = SEC.get((d, tm_min(e))) or {}
    if d >= GAP:
        if s.get("espn", "").startswith("ESPN 도움 Pjanic"):
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + ESPN keyEvent 도움자 퍄니치")); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (s.get("espn", "")[:60] or "?"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
EV_ORDER = {}
for gid, fx in EV_ORDER.items():
    evs = EVS[gid]; head = []
    for nm, after in fx:
        e = next(x for x in evs if x["scorer"] == nm and x not in head); e = dict(e); e["score_home_away_after"] = after; head.append(e)
    EVS[gid] = head + [x for x in evs if x["scorer"] not in [h["scorer"] for h in head]]
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue   # 퍄니치 골·도움 칸 없는 경기는 건너뜀
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외(자책골 정정)", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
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

ADD_A = []   # TM에 퍄니치 도움 행이 없는 도움: 없음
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "pja.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_pjanic.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    return [eu(d), d[:4]]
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

# ---------------------------------------------------------------- 골 대조(ESPN·위키·RSSSF·maisfutebol)
GC = rd("goals_check.csv")
GC = [r for r in GC if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if r["espn"].startswith("ESPN 득점자 Pjanic"))
WIKI_N = sum(1 for r in GC if "Pjanic" in r["enwiki_box"])
UAE_N = sum(1 for r in GC if "uaeproleague" in r["extra"])
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [("2011-11-20", "TM 30", "ESPN·영어 위키·기사 25 → 25"), ("2013-10-18", "TM 61(PK)", "ESPN·영어 위키·기사 71 → 71"), ("2023-01-31", "TM 75(PK 표시 없음)", "알나스르 구단 기사 75분·Sharjah24 78분 PK → 75분 PK")]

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
VRE = re.compile(r"Pjani|퍄니치")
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
# TM 시즌 표기와 다른 경기: 2021-22 UAE 대통령컵 결승(2022.10.21, TM 21/22) — 경기 날짜 기준 2022-23(기본 규칙)
SEASON_OK = {"4631505", "3942960", "3976781", "3976784", "4077784", "4077785", "4081300"}   # 뒤 6개: TM이 ADIB컵 2022-23을 "2023"으로 표기(날짜 기준 2022-23과 같은 시즌)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if g["gameId"] not in SEASON_OK and ldate(g)[:7] != "2020-08" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"metpj": "메스", "lyopj": "리옹", "rompj": "로마", "juvpj": "유벤투스", "barpj": "바르셀로나", "bespj": "베식타시", "shapj": "샤르자", "cskpj": "CSKA 모스크바"}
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
    # 은퇴 — 마지막 클럽도 끝 연도까지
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
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_pjanic.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "metpj", "lyopj", "rompj", "juvpj", "barpj", "bespj", "shapj", "cskpj", "IT1", "ES1", "TR1", "UAE1", "RU1", "UAEP", "UALC", "UASC", "RUP", "TRP", "TRS", "ACLQ", "AFCL", "SCI", "SUC", "CDR", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "CIT", "FRC", "FRL", "acl", "aclk", "EXTRA_M", "EXTRA_E", "QSCP_GROUP", "lg", "ecg", "eck", "ELQ", "POCP", "KLUB", "elk", "elf", "elsf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const PJA_E={J(E)};\nconst PJA_M={J(M)};\nconst PJA_NOTE={J(NOTE)};\n")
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
