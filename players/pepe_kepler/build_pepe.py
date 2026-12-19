#!/usr/bin/env python3
"""페페 (Képler Laveran Lima Ferreira 'Pepe', Transfermarkt 14132, ESPN 52767): raw/ -> pepe.json + players/pepe_kepler/kpp.js (판정 근거는 judgments.md)
  (players/pepe/ 는 니콜라 페페 폴더 — 이 선수는 players/pepe_kepler/)

  python3 players/pepe_kepler/build_pepe.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/pepe_kepler/build_pepe.py --debug | --stat | --ties

히카르두 카르발류 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)·컵 경기별 지정으로 정하고
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드와 대조(다르면 멈춤).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·RSSSF·maisfutebol 실시간 해설(raw/goals_check.csv).
도움은 2014.8 전 TM(선례, 반박 기사가 있으면 뺌), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·문자 중계·경기 기사).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "kpp.js")
OUT_JSON = os.path.join(HERE, "pepe.json")
ME = "14132"
ME_KO = "페페"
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
# 날짜: TM date_local(경기장 나라 시간대). TM 시각 미정 5경기(마리티무 2001-02 리그 4경기 등, 중부유럽 자정 자리표시)는 TM 화면 날짜(중부유럽 날짜) — RSSSF 라운드 날짜와 같음.
# 고친 날짜 6경기(judgments.md 2절): 포르투 2005-06·2006-07 리그 5경기는 RSSSF·영어 위키 시즌 상자·maisfutebol 실시간 해설·경기 기사가 TM보다 이른 날
DATE_FIX = {"36813": "2006-02-11",     # 벨레넨세스 원정 0-2: RSSSF port06 [Feb 11]·위키 상자·maisfutebol 13446394(2006-02-11) — TM 02-12
            "36855": "2006-03-10",     # 비토리아 세투발 원정 0-2: RSSSF [Mar 10]·위키·maisfutebol 13446359(2006-03-10, 금요일) — TM 03-12
            "36892": "2006-04-08",     # 스포르팅 원정 0-1: RSSSF [Apr 8]·위키·maisfutebol 13446321(2006-04-08) — TM 04-09
            "59225": "2006-12-02",     # 보아비스타 홈 2-0: RSSSF·위키 12-02, ESPN 경기 페이지 'Dec 2, 2006'·Sky Sports 'Saturday 2nd December' — TM 12-03
            "59257": "2007-01-26",     # 레이리아 원정 0-1: RSSSF [Jan 26]·위키·fbref(금요일)·Eurosport 'on Friday' — TM 01-28
            "3000411": "2018-04-19"}   # 튀르키예컵 준결승 2차전 페네르바흐체 원정: 실제 경기 2018-04-19 0-0, 57분 중단(페페 30분 직접 퇴장).
                                       # TM은 공식 결과(2018-05-03 몰수 3-0) 날짜로 적음 → 실제로 뛴 날짜·분(30)으로 넣음(하프타임 뒤 중단·몰수 경기 선례: 실제 뛴 분만)
MIN_FIX = {"2421868": 17}   # 2014-01-28 코파 델 레이 8강 2차전 에스파뇰: 73분 코엔트랑 대신 투입(ESPN 명단·Sports Mole 문자 중계·La Prensa 73분/72분) → 17분(TM 81분 투입 9분;
                            # 81분은 이스코→모라타 교체 시각, 같은 경기 isc.js 81·amo.js 9)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"PO1", "ES1", "TR1"}
SUPER = {"POSU", "SUC", "USC", "TRS"}   # 수페르타사·수페르코파·UEFA 슈퍼컵·튀르키예 슈퍼컵 = 국내컵 결승 비중
# 타사 드 포르투갈·타사 다 리가·코파 델 레이·튀르키예컵: 경기별 지정(영어 위키 시즌 문서 라운드, 같은 경기 다른 선수 자료와 대조)
CUP_CODE = {
    # 마리티무 타사 2003-04 4라운드 페이렌스
    "4022651": "dc",
    # 포르투 타사 2004-05 4라운드 기마랑이스 / 2005-06 5라운드 나바우·8강 마리티무·준결승 스포르팅·결승 세투발
    "3976795": "dc", "3570350": "dc", "3570705": "dk", "3570709": "dsf", "3570711": "df",
    # 2018-19 8강 레이숑이스·준결승 1차전 브라가·결승 스포르팅 / 2019-20 16강 산타 클라라·결승 벤피카
    "3136770": "dk", "3147780": "dsf", "3174310": "df", "3286078": "dc", "3322781": "df",
    # 2020-21 16강 나시오날·8강 질 비센트·준결승 브라가 두 경기 / 2021-22 준결승 스포르팅 두 경기·결승 톤델라
    "3500048": "dc", "3510793": "dk", "3514067": "dsf", "3514069": "dsf", "3740922": "dsf", "3740924": "dsf", "3801242": "df",
    # 2022-23 16강 아로카·8강 비제우·준결승 파말리캉 두 경기·결승 브라가 / 2023-24 16강 이스토릴·8강 산타 클라라·준결승 기마랑이스 두 경기
    "3963013": "dc", "4014745": "dk", "4056878": "dsf", "4056880": "dsf", "4084343": "df",
    "4234872": "dc", "4263147": "dk", "4299940": "dsf", "4299941": "dsf",
    # 타사 다 리가: 2018-19 준결승 벤피카·결승 스포르팅, 2019-20 3라운드(조별) 산타 클라라, 2020-21 8강 파수스·준결승 스포르팅, 2022-23 준결승 비제우·결승 스포르팅
    "3140998": "dsf", "3150094": "df", "3255922": "dc", "3492168": "dk", "3498215": "dsf", "3991693": "dsf", "4014321": "df",
    # 튀르키예컵 2017-18: 16강 두 경기 앙카라스포르(오스만르스포르)·8강 2차전 겐칠레르비를리이·준결승 두 경기 페네르바흐체
    "2984668": "dc", "2986527": "dc", "2994087": "dk", "3000409": "dsf", "3000411": "dsf",
    # 코파 델 레이(레알): 2007-08 16강 마요르카 / 2009-10 32강 알코르콘 / 2010-11 32강 무르시아·16강 레반테 두 경기·결승 바르셀로나 /
    #  2011-12 32강 폰페라디나·16강 말라가 두 경기·8강 바르셀로나 두 경기 / 2012-13 16강 셀타·준결승 2차전 바르셀로나 /
    #  2013-14 32강 사티바·16강 오사수나 두 경기·8강 에스파뇰 두 경기·준결승 1차전 아틀레티코·결승 바르셀로나 / 2014-15 16강 아틀레티코 /
    #  2015-16 32강 카디스 / 2016-17 32강 쿨투랄 레오네사 두 경기
    "88425": "dc", "976431": "dc", "1055145": "dc", "1064193": "dc", "1064209": "dc", "1076632": "df",
    "1158644": "dc", "1176711": "dc", "1176719": "dc", "1178301": "dk", "1178297": "dk", "2282714": "dc", "2288676": "dsf",
    "2382262": "dc", "2388767": "dc", "2396429": "dc", "2421860": "dk", "2421868": "dk", "2423573": "dsf", "2425890": "df",
    "2518532": "dc", "2633810": "dc", "2767506": "dc", "2767522": "dc",
}
CUPS = {"POPO", "POCP", "CDR", "TRP"}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in CUPS: return CUP_CODE[g["gameId"]]
    if cid == "KLUB": return "cwc"                          # 클럽 월드컵 2014 준결승·결승
    if cid == "CLQ": return "clq"                           # 2019-20 예선 3라운드 크라스노다르
    if cid == "ELQ": return "elq"                           # 2018-19 예선 3라운드 LASK·플레이오프 파르티잔
    if cid == "EL": return "elg" if gd <= 6 else "elk"      # 조별 1~6, 그 뒤(32강·녹아웃 플레이오프·16강) 토너먼트
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                        # 2015-16 결승 아틀레티코(순번 13)
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

LEG_X = set()
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X or (g["competitionId"] in ("CLQ", "ELQ")) or \
        (g["competitionId"] == "CDR" and bool(TIES_X.get(g["gameId"], {}).get("other_leg"))) or \
        (g["competitionId"] == "EL" and int(g["gameDay"]) > 6 and bool(TIES_X.get(g["gameId"], {}).get("other_leg")))

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "ELQ"): return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("CDR", "SUC"): return (1, 1)                 # 코파 델 레이(2018-19까지)·수페르코파 두 경기: 원정 다득점·연장
    if cid == "TRP": return (1 if d < "2021-08-01" else 0, 1)   # 튀르키예컵 두 경기: 2020-21까지 원정 다득점·연장
    if cid == "POPO": return (1 if d < "2021-08-01" else 0, 1)  # 타사 드 포르투갈 준결승 두 경기: 2020-21까지 원정 다득점(같은 경기 타레미 자료와 같음), 연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

OTHER_LEG = {   # TM 두 경기 자료에 상대 차전이 없는 경기: (다른 차전 날짜, (우리, 상대))
    "3740922": ("2022-04-21", (1, 0)), "3740924": ("2022-03-02", (2, 1)),   # 타사 준결승 스포르팅 2022: 1차전 원정 2-1, 2차전 홈 1-0
    "3000409": ("2018-04-19", (0, 0)), "3000411": ("2018-03-01", (2, 2))}   # 튀르키예컵 준결승 페네르바흐체 2018(2차전 중단 0-0, 공식 몰수 0-3)
def other_leg(gid):
    if gid in OTHER_LEG: return OTHER_LEG[gid]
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
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["pepe_date"]: _OC[r["pepe_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 마리티무(2001-02 ~ 2003-04) → 2004.7 포르투 → 2007.7 레알 마드리드 → 2017.7 베식타스 → 2019.1 포르투(같은 키)
CLUBS = [("markpp", "2004-07-01"), ("porkpp", "2007-07-01"), ("rmakpp", "2017-07-01"), ("beskpp", "2019-01-01"), ("porkpp", None)]
TM_CLUB = {"1301": "markpp", "720": "porkpp", "418": "rmakpp", "114": "beskpp"}
CAL = set()
# 포르투: 7월 10일 기준(2022-07-30 수페르타사 톤델라전 = 2022-23, TM 22/23)이되 2020.7.1~8.31(코로나로 늦게 끝난 2019-20 리그 4경기·8.1 타사 결승)은 2019-20.
#  화면 seasonOf의 바이에른(bayt) 분기와 같은 규칙 — add_players.py로 못 넣어 그 분기 목록에 손으로 추가(judgments.md 8절)
JUL10 = {"porkpp"}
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
        if "2020-07-01" <= d < "2020-09-01": return "2019-20"
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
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

# 골 시각: TM 그대로가 원칙(같은 골을 도움으로 적은 다른 선수 자료와 맞춤). 다른 출처 둘이 같은 값으로 TM과 크게 다른 1골만 고침(raw/goals_check.csv, judgments.md 3절).
# 2006-03-05 나시오날전 TM 45(위키 상자 44·maisfutebol 44·RSSSF 43)는 1분 차이이고 같은 골 콰레스마 도움(qua.js) 45분이라 TM 유지.
EV_MIN_FIX = {("28917", "74", ME): "69"}    # 2004-09-18 에스토릴전: RSSSF 69·maisfutebol 실시간 해설 69'(GOLO DO F.C. PORTO 2-2, por Pepe) — TM 74. 골 전 1-2는 세 출처 같음

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    # 2014.8 이후: TM + 두 번째 출처(ESPN keyEvent 도움자·경기 기사)
    "2475246|89": (True, "Transfermarkt 유형 'Shot on goal'이지만 리바운드가 아님 — 경기 기사(Sports Mole 문자 중계 등) '크로스가 페페에게 갔고 페페의 슛이 호날두(팔꿈치)에 맞고 방향이 바뀌어 들어감', ESPN 'Assisted by Pepe'(Opta) — 페페 슛의 방향만 바꾼 골이라 도움으로 셈(사용자 확인 항목)"),
    "2495320|41": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "2475288|40": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "2594602|4": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "2718781|45": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "2884083|48": (False, "2014.8 이후 Transfermarkt 단독 — ESPN 튀르키예 리그 기록은 도움자 칸이 없고 경기 기사·Opta 노트도 패스한 선수를 적지 않음"),
    "3087353|90": (True, "2014.8 이후 Transfermarkt + Sky Sports 경기 기록 도움 페페·Daily Sabah·CNN Türk 기사(카네르 크로스를 페페가 골라인에서 발로 받아 네그레도에게)"),
    "3069759|40": (False, "Transfermarkt만 도움 — 경기 기사(aspor·CNN Türk 등) '페페가 걷어 낸 긴 공이 수비에 맞고 튄 것을 바벨이 잡아 30m 중거리 슛' → 굴절·걷어 내기라 도움 아님"),
    "3211341|20": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "3432225|19": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "3621374|63": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "3740924|82": (True, "2014.8 이후 Transfermarkt + 경기 기사(trivela '페페의 멋진 긴 패스', DN·Porto 구단 발표) — 하프라인 근처 페페의 긴 패스를 토니 마르티네스가 마무리"),
    "4109356|29": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Assisted by Pepe'"),
    "4234872|24": (True, "2014.8 이후 Transfermarkt + 경기 기사(A Bola 실시간 '어시스트는 페페', 경기 요약 '페페가 깊숙이 보낸 공을 에바닐송이 가슴으로 받아 돌아서며 슛')"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "kpp.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_pepe.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
# 같은 경기 다른 선수 자료의 라벨이 틀린 경우(따르지 않음, judgments.md 5절에 보고):
#  qua.js 2006-03-05 나시오날(마데이라, 포르투갈 1부 2005-06 5위)을 브라질 아마조나스 주 리그 나시오날 라벨(1141)로 적음 → 기존 팀×시즌 값(1670) 사용
SAME_BAD = {("CD Nacional", "2006-03-05")}
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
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

# ---------------------------------------------------------------- 골 대조(ESPN·위키·RSSSF·maisfutebol)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
def _has_espn(r): return bool(r["espn_keyevent"].strip()) and not r["espn_keyevent"].startswith("no ESPN")
ESPN_N = sum(1 for r in GC if _has_espn(r))
WIKI_N = sum(1 for r in GC if r["enwiki_box_minute"].strip())
RSSSF_N = sum(1 for r in GC if r["rsssf"].strip())
MF_N = sum(1 for r in GC if r["maisfutebol"].strip())
GC2_N = sum(1 for r in GC if _has_espn(r) or r["enwiki_box_minute"].strip() or r["rsssf"].strip() or r["maisfutebol"].strip())
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], r["other_evidence"][:80]) for r in GC if "분 차이" in r["other_evidence"]]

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
VRE = re.compile(r"(?<![A-Za-zÀ-ÿ])Pepe(?![A-Za-zÀ-ÿ])|^페페$")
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
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"markpp": "마리티무", "porkpp": "포르투", "rmakpp": "레알 마드리드", "beskpp": "베식타스"}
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
exec(open(os.path.join(HERE, "note_pepe.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "markpp", "porkpp", "rmakpp", "beskpp", "ES1", "CDR", "SUC", "TR1", "TRP", "TRS", "ELQ", "POCP", "KLUB", "elk", "elf", "elsf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const KPP_E={J(E)};\nconst KPP_M={J(M)};\nconst KPP_NOTE={J(NOTE)};\n")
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
