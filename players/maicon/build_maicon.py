#!/usr/bin/env python3
"""마이콘 (Maicon Douglas Sisenando, Transfermarkt 18301, ESPN 38650): raw/ -> maicon.json + players/maicon/mcn.js (판정 근거는 judgments.md)

  python3 players/maicon/build_maicon.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/maicon/build_maicon.py --debug | --stat | --ties
  검토용(사용자 확인 항목의 다른 쪽 수치): --with-sona(소나 세리에 D 17경기 넣기), --no-trepenne(트레 펜네 콘퍼런스리그 예선 2경기 빼기),
    --no-extra2(Transfermarkt 밖 크루제이루 2경기 빼기), --no-bandeirante(2002.2.6 반데이란치 골 빼기), --rsssf-goal(2004.2.10 콘셉시온전 20분 골을 마이콘 골로)

다비드 루이스 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)과
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드로 정하고, 다른 선수 자료가 없는 컵 경기만 경기별로 지정.
골은 TM 경기 기록 + ESPN keyEvent·RSSSF(raw/maicon_goal_assist_events.csv·date_source_diffs.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·문자 중계 'Assisted by Maicon').
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "mcn.js")
OUT_JSON = os.path.join(HERE, "maicon.json")
ME = "18301"
ME_KO = "마이콘"
GAP = "2014-08-01"
OPT = {k: (k in sys.argv) for k in ("--with-sona", "--no-trepenne", "--no-extra2", "--no-bandeirante", "--rsssf-goal")}

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---------------------------------------------------------------- 범위
# 프로 리그 규칙: 소나 2020-21(이탈리아 세리에 D 지로네 B, 아마추어 연맹 LND 주최 4부)은 리그 경기를 모두 뺌(키에보 베로나 2025-26 세리에 D 선례).
# 빌라 노바 2020 브라질 세리에 D(CBF 전국 4부)는 넣음(루시우 가마 2018~2019 세리에 D 선례). 트레 펜네(산마리노) 콘퍼런스리그 예선(UEFA 공식 대회)은 넣음(사용자 확인 항목).
SONA, TREP = "63520", "10747"
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"
         and (g["clubId"] != SONA or OPT["--with-sona"]) and (g["clubId"] != TREP or not OPT["--no-trepenne"])]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
# TM 골 시각이 모두 0이고 순서도 뒤바뀐 경기: RSSSF Brazil 2003(tablesb/braz03) 'Cris 45'og, Marcão 88'; Aristizábal 13', Mota 41''로 시각·순서를 고침
#  (2003.8.2 플루미넨시 원정 2-2: 크루제이루 2-0 → 2-2. 마이콘 도움 모타 골은 41분, 골 전 0-1(크루제이루 1-0))
EV_TIME = {"3477933": {"Víctor Aristizábal": 13, "Mota": 41, "Cris": 45, "Marcão": 88}}
for gid_, tmap in EV_TIME.items():
    evs = sorted(EVS[gid_], key=lambda e: tmap[e["scorer"]])
    h = a = 0
    for e in evs:
        e["minute"] = str(tmap[e["scorer"]])
        if e["side"] == "home": h += 1
        else: a += 1
        e["score_home_away_after"] = f"{h}-{a}"
    EVS[gid_] = evs

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라·도시 시간대). 시각 미정 61경기는 12:00/13:00 UTC 자리표시라 날짜 밀림 없음.
#  2004.5.5·5.13 리베르타도레스 16강 칼리전: RSSSF 'May 6 and 12'와 다르나 현지 기사(La Jornada 2004.5.6 '5 de mayo', El País 칼리 'la noche del 13 de mayo')가 TM 날짜를 지지 → TM.
# 출전 분: TM 그대로(수정 0). 2008.1.30 코파 이탈리아 8강 유벤투스 원정 교체 아웃 TM 66분·ESPN 87분 → 규칙대로 TM.
#  TM이 교체 아웃 분을 0으로 적은 브라질 리그 5경기(2001.9.19·2001.12.2·2004.4.21·2004.5.8·2004.5.30)는 TM playedMinutes 90 그대로.
MIN_FIX = {}
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"FR1", "IT1", "GB1", "BRA1", "BRA2", "BRA4", "IT4B"}   # 브라질 세리에 D는 조별·결선 모두 리그(루시우 선례)
STATE = {"BRSC"}                   # 캄페오나투 카타리넨세: 단계와 관계없이 국내컵 낮은 비중(파예·쿠티뉴·데쿠 선례)
SUPER = {"SCI", "USC"}             # 수페르코파 이탈리아나·UEFA 슈퍼컵 = 국내컵 결승 비중
CUPS = {"CIT", "FRL", "FRC", "FAC", "BRC"}
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["maicon_date"]: _OC[r["maicon_gameId"]].add(r["other_comp"])
# 다른 선수 자료가 없는 컵 경기(RSSSF 대회 표·TM 경기 순번으로 라운드 확인)
CUP_CODE = {
    "2683577": "dc",                                   # 쿠프 드 라 리그 2005-06 32강 디종
    "4512304": "dc",                                   # 코파 두 브라질 2002 1라운드 반데이란치 원정(원정 2골 차 이상 승리로 2차전 없음 → 단판)
    "4511055": "dc", "4510883": "dc",                  # 2002 2라운드 론드리나 두 경기
    "4510631": "dc", "4510491": "dc",                  # 2002 3라운드(16강) 코린치안스 두 경기
    "4512854": "dk", "4512841": "dsf",                 # 2003 8강 2차전 바스쿠, 준결승 1차전 고이아스(TM 순번 8·9)
    "4230337": "dc", "4229926": "dc", "4229857": "dc", # 2019 2라운드 오자스쿠(단판), 3라운드 샤페코엔시 두 경기
}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in SUPER: return "df"
    if cid in CUPS:
        oc = _OC.get(g["gameId"])
        if oc and len(oc) == 1: return next(iter(oc))   # 같은 경기 다른 선수 자료의 대회 코드
        return CUP_CODE[g["gameId"]]
    if cid == "KLUB": return "cwc"                      # 클럽 월드컵 2010 결승 마젬베
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"                       # 2012-13 유로파 플레이오프 바슬루이
    if cid == "ECLQ": return "ecq"                      # 2021-22 콘퍼런스리그 1차 예선 디나모 바투미
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                    # 2009-10 결승 바이에른
    if cid == "UEFA":                                   # 2005-06 1라운드 빌럼 II(1·2), 조별 바이킹(3), 32강 바젤(8·9)
        return "elq" if gd <= 2 else ("elg" if gd <= 7 else "elk")
    if cid == "CLI": return "lib"                       # 리베르타도레스 2001 조별, 2004 조별·16강
    if cid in ("CMER", "CS"): return "csa"              # 코파 메르코수르 2001 조별(수다메리카나 비중, 주니뉴·포를란 선례), 수다메리카나 2003 브라질 예선
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

# TM 경기 정보에 1·2차전 스코어가 없는 두 경기 라운드: UEFA컵 2005-06 1라운드 빌럼 II, 코파 두 브라질 2002 론드리나·2019 샤페코엔시, 수다메리카나 2003
LEG_X = {"38283", "38751", "4511055", "4510883", "4229926", "4229857", "3298932", "3298933", "3583495", "3583538"}
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg") or g["competitionId"] in STATE: return 0
    if g["competitionId"] in ("CLI", "CMER"): return 0   # 리베르타도레스·메르코수르 조별
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "ELQ", "UEFA", "ECLQ"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CIT": return (1, 1)                     # 코파 이탈리아 2007 결승 두 경기(같은 경기 다른 선수 자료와 같음)
    if cid == "CLI": return (1, 0)
    if cid in ("BRC", "CS"): return (1, 0)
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

COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 크루제이루(2001~2004.6) → 2004.7 모나코 → 2006.7 인테르 → 2012.8.31 맨시티 → 2013.7 로마 → 2017 아바이 → 2019 크리시우마 → 2020 빌라 노바
#  → (2020.12 소나, 프로 리그 규칙으로 뺌) → 2021.7 트레 펜네
CLUBS = [("crumcn", "2004-07-01"), ("monmcn", "2006-07-01"), ("intmcn", "2012-08-31"), ("mcimcn", "2013-07-01"), ("rommcn", "2016-07-01"),
         ("avamcn", "2018-01-01"), ("crimcn", "2020-01-01"), ("vnomcn", "2020-12-01")]
if OPT["--with-sona"]: CLUBS.append(("sonmcn", "2021-07-01"))
CLUBS.append(("trpmcn", None))
TM_CLUB = {"609": "crumcn", "162": "monmcn", "46": "intmcn", "281": "mcimcn", "12": "rommcn", "2035": "avamcn", "7178": "crimcn", "5215": "vnomcn",
           "63520": "sonmcn", "10747": "trpmcn"}
CAL = {"crumcn", "avamcn", "crimcn", "vnomcn"}   # 브라질 클럽: 달력 연도(TM 시즌 2001~2004·2017·2019·2020과 같음)
JUL1 = {"trpmcn"}   # 7월 1일 기준: 2021.7.8·15 콘퍼런스리그 예선을 2021-22로(TM 21/22; 8월 1일 기준이면 2020-21)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
JUL10 = {"monmcn"}   # 7월 10일 기준: 2005.7.30 리그1 2005-06 개막전 낭시전을 2005-06으로(TM 05/06)
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    if club_of(d) in JUL1:
        y = int(d[:4]); s_ = y if d[5:] >= "07-01" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
# Transfermarkt가 교체 투입 시각을 0으로만 적고 출전 분이 빈 크루제이루 2003 리그 4경기(8.9 상카에타누 원정·8.20 코리치바전·8.30 과라니전·10.22 인테르나시오나우 원정):
#  출전은 확인(교체 투입), 분은 이 선수의 교체 투입 경기 평균 출전 분으로 추정(루시우 1999.11.4 파라나전 선례)
SUB_IN_EST = {"3477958", "3477984", "3478008", "3478118"}
_subs = [int(g["playedMinutes"]) for g in GAMES if g["isStarting"] == "0" and g["playedMinutes"] and g["gameId"] not in SUB_IN_EST]
SUB_AVG = round(sum(_subs) / len(_subs))
for gid in SUB_IN_EST: MIN_FIX[gid] = SUB_AVG
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"] or 0))])
# Transfermarkt에 없는 크루제이루 경기 가운데 경기 단위 출전 근거(선발 명단 기사)가 있는 2경기, 출전 분 자료 없어 90분 추정(raw/cruzeiro_missing_comps.csv)
#  2002.5.5 코파 술-미나스 결승 1차전 아틀레치쿠-PR 원정 1-2 승(Diário do Grande ABC 선발 명단) — 지역 대회라 국내컵 낮은 비중(코파 두 노르데스치 선례)
#  2002.8.4 코파 두스 캄페앙스 결승 2차전 파이산두전 3-4 패(포르탈레자, Diário do Pará 선발·교체 아웃 분 미기재) — 결승 비중(같은 대회 루이스 파비아누 선례)
EXTRA = [["2002-05-05", "Club Athletico Paranaense", "dc", 90, 1], ["2002-08-04", "Paysandu SC", "df", 90, 1]]
if not OPT["--no-extra2"]: M += EXTRA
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

EV_MIN_FIX = {}
GA = {(r["gameId"], r["tm_minute"], r["role"]): r for r in rd("maicon_goal_assist_events.csv")}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거). 유형 판정보다 먼저 봄
    "931179|24": (True, "Transfermarkt 유형 'Shot on goal'이나 ESPN 문자 중계(Opta) '24' Goal! ... Muntari right footed shot from the centre of the box. Assisted by Maicon with a cross' — 크로스 도움이라 슈팅 리바운드가 아님(v1.312 전수 재검토와 같은 방식)"),
    "3297623|20": (False, "Transfermarkt는 에두 드라세나 굴절 골('Deflected shot on goal') + 마이콘 'Shot on goal', RSSSF는 마이콘 골('Maicon 20'), 장면을 적은 경기 기사 없음 — 리바운드·굴절 여부 확인 못 해 도움 제외, 골도 Transfermarkt 기준으로 넣지 않음(사용자 확인 항목)"),
    # 2014.8 이후: TM + 두 번째 출처
    "2478731|40": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계 'Assisted by Maicon'"),
    "2604031|68": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계 'Assisted by Maicon'"),
    "2604070|4": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계 'Assisted by Maicon'"),
    "3454470|58": (True, "2014.8 이후 Transfermarkt 단독(소나 세리에 D, 다른 출처 없음) — 소나를 넣을 때만 쓰임"),
    "3454512|22": (True, "2014.8 이후 Transfermarkt 단독(소나 세리에 D, 다른 출처 없음) — 소나를 넣을 때만 쓰임"),
}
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
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = GA.get((gid, tm_min(e), "assist")) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), ESPN: " + (s.get("espn_keyevent", "")[:80] or "경기 없음")))
    return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue   # 마이콘이 관여하지 않은 경기(2004.5.16 팔메이라스전처럼 TM 시각 0·순서 뒤바뀜 포함)는 건너뜀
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
        if gid == "3297623" and mi == 20 and OPT["--rsssf-goal"]:   # RSSSF 기준이면 이 골은 마이콘 골
            raw_rows.append(("g", gid, mi, dm, gf, ga, 0, 0)); continue
        if gid == "4512304" and e["scorer_id"] == ME and OPT["--no-bandeirante"]: continue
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
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    exp = int(g["goals"] or 0) + (1 if gid == "3297623" and OPT["--rsssf-goal"] else 0) - (1 if gid == "4512304" and OPT["--no-bandeirante"] else 0)
    if cnt_[(gid, "g")] != exp: sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "mcn.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_maicon.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("BRA1", "BRA2", "BRA4", "BRC", "BRSC", "CLI", "CMER", "CS"): return [d[:4]]   # 브라질·남미 대회 상대는 달력 연도 시즌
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

# ---------------------------------------------------------------- 골 대조(ESPN·RSSSF)
GC = [r for r in rd("maicon_goal_assist_events.csv") if r["role"] == "goal" and r["gameId"] in G]
ESPN_N = sum(1 for r in GC if "Maicon" in r["espn_keyevent"])
GOAL_NO_ESPN = [(r["date_local"], r["opponent"], r["tm_minute"]) for r in GC if "Maicon" not in r["espn_keyevent"]]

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
VRE = re.compile(r"Maicon|마이콘")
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
    if club_of(ldate(g)) not in CAL and ldate(g)[:7] != "2020-08" and s_[2:4] + "/" + s_[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and s_ != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"crumcn": "크루제이루", "monmcn": "모나코", "intmcn": "인테르", "mcimcn": "맨체스터 시티", "rommcn": "로마", "avamcn": "아바이",
           "crimcn": "크리시우마", "vnomcn": "빌라 노바", "sonmcn": "소나", "trpmcn": "트레 펜네"}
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
exec(open(os.path.join(HERE, "note_maicon.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "lib", "csa",
            "ELQ", "ECLQ", "IT1", "FR1", "GB1", "BRA1", "BRA2", "BRA4", "IT4B", "BRSC", "CIT", "FAC", "FRC", "FRL", "BRC", "CLI", "CMER", "CS", "SCI", "USC", "KLUB", "CLQ", "UEFA컵 코드",
            "crumcn", "monmcn", "intmcn", "mcimcn", "rommcn", "avamcn", "crimcn", "vnomcn", "sonmcn", "trpmcn"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const MCN_E={J(E)};\nconst MCN_M={J(M)};\nconst MCN_NOTE={J(NOTE)};\n")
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
