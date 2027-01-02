#!/usr/bin/env python3
"""브라니슬라프 이바노비치 (Branislav Ivanović, Transfermarkt 36827, ESPN 83519): raw/ -> ivanovic.json + players/ivanovic/ivn.js (판정 근거는 judgments.md)

  python3 players/ivanovic/build_ivanovic.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/ivanovic/build_ivanovic.py --debug | --stat | --ties
  검토용: --no-ofkadd(RSSSF로 넣은 OFK 3경기·1골 빼기), --no-tmonly-goal(2004.9.22 즈베즈다전 Transfermarkt 단독 골 빼기),
          --no-tmonly-assist(2014.8 전 Transfermarkt 단독 도움 22개 빼기)

다비드 루이스 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 TM 대회 id·경기 순번(gameDay)·경기별 지정, 같은 경기 다른 선수 자료와 대조(다르면 멈춤).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·RSSSF(raw/goals_check.csv). 도움은 2014.8 전 TM(선례), 뒤는 TM + ESPN(도움자·문자 중계).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "ivn.js")
OUT_JSON = os.path.join(HERE, "ivanovic.json")
ME = "36827"
ME_KO = "브라니슬라프 이바노비치"
GAP = "2014-08-01"
NO_OFKADD = "--no-ofkadd" in sys.argv
NO_TMONLY_GOAL = "--no-tmonly-goal" in sys.argv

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
# 날짜: TM date_local(경기장 도시 시간대) 그대로(600경기 모두 킥오프 시각 있음, 러시아 동부 원정은 그 도시 시간대).
# 출전 분: TM 그대로(교체·퇴장 계산과 불일치 0, raw/tm_minutes_check.csv). 연장·승부차기 15경기는 raw/extra_time_check.csv로 확인 —
#  연장 없이 승부차기 2경기(2009 커뮤니티 실드 46분 아웃, 2020-09-22 리그컵 59분 아웃)는 연장 전에 나가 영향 없음.
MIN_FIX = {}
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"SER1", "RU1", "GB1"}
SUPER = {"GBCS", "USC", "RUSS"}   # 커뮤니티 실드·UEFA 슈퍼컵·러시아 슈퍼컵 = 결승 비중
# FA컵·리그컵·러시아컵: 경기별 지정(영어 위키 대회·클럽 시즌 문서 라운드, 같은 경기 다른 선수 자료와 대조)
CUP_CODE = {
    # 러시아컵 2005-06 8강 스파르타크 두 경기, 2006-07 32강 안지 두 경기·8강 디나모·준결승 스파르타크·결승 FC 모스크바(연장)
    "3319883": "dk", "3319888": "dk", "3315162": "dc", "3315179": "dc", "3315135": "dk", "3315140": "dk", "3315131": "dsf", "3315133": "dsf", "2957628": "df",
    # 러시아컵 2018-19 로스토프(16강 이하), 2019-20 8강 아흐마트(연장)·준결승 스파르타크·결승 힘키
    "3118265": "dc", "3283802": "dk", "3331415": "dsf", "3400379": "df",
    # 리그컵: 2008-09 3R 포츠머스·4R 번리, 2009-10 3R QPR·4R 볼턴·5R 블랙번, 2011-12 4R 에버턴, 2012-13 5R 리즈·준결승 스완지 두 경기,
    #  2014-15 5R 더비·준결승 리버풀 두 경기·결승 토트넘, 2015-16 3R 월솔, 2016-17 2R 브리스톨 로버스, WBA 2020-21 3R 브렌트퍼드
    "929545": "dc", "929562": "dc", "971266": "dc", "974565": "dc", "981627": "dk", "1158673": "dc", "2270925": "dk", "2284500": "dsf", "2284502": "dsf",
    "2508618": "dk", "2518463": "dsf", "2518465": "dsf", "2530978": "df", "2617976": "dc", "2746794": "dc", "3451683": "dc",
    # FA컵: 3~5라운드·재경기 dc, 6라운드(8강)·재경기 dk, 준결승 dsf, 결승 df
    "933443": "dc", "934684": "dc", "936632": "dc", "940165": "dsf", "988776": "dc", "1000675": "dk", "1007447": "df",
    "1072070": "dc", "1074690": "dc", "1076762": "dc", "1180731": "dc", "1185265": "dc", "1185950": "dc", "1192813": "dk", "2204974": "df",
    "2285338": "dc", "2287208": "dc", "2289522": "dc", "2291650": "dc", "2301614": "dk", "2305765": "dsf", "2421967": "dc", "2423908": "dc",
    "2652087": "dc", "2657403": "dc", "2660165": "dc", "2666788": "dk", "2809080": "dc", "2814297": "dc", "3491225": "dc"}
CUPS = {"CGB", "FAC", "RUP"}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in CUPS: return CUP_CODE[g["gameId"]]
    if cid == "KLUB": return "cwc"                          # 클럽 월드컵 2012 준결승·결승
    if cid in ("UI", "UEQ", "ELQ"): return "elq"            # 인터토토 2004(2·3라운드·준결승), UEFA컵 예선 2005, 유로파 예선·플레이오프 2017·2018
    if cid == "UEFA":                                       # UEFA컵 1라운드(2006-07 쥘터 바레험, 2007-08 미트윌란) = 유로파 예선, 2007-08 조별(순번 3~6)
        return "elg" if (s == "07/08" and gd >= 3) else "elq"
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"
    if cid == "EL":
        if s == "12/13":                                    # 챔스 조별 탈락(32강부터): 9~14 토너먼트, 15·16 준결승, 17 결승
            return {15: "elsf", 16: "elsf", 17: "elf"}.get(gd, "elk")
        return "elg" if gd <= 6 else "elk"                  # 2016-17 32강, 2017-18·2018-19 조별·32강·16강
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

# TM 경기 정보에 1·2차전 스코어가 없는 두 경기 라운드(raw/tm_two_leg_ties_extra.csv로 짝 확인): 인터토토 2004 다우가프필스·탐페레,
# UEFA컵 예선 2005 플로브디프, UEFA컵 1라운드 2006 쥘터 바레험·2007 미트윌란, 러시아컵 2006-07 32강 안지, 유로파 예선·플레이오프 2017 브네이 예후다·위트레흐트, 2018 디나모 민스크·몰데
LEG_X = {"2232516", "2232517", "2232471", "2232472", "3988815", "3988825", "66021", "66061", "84499", "84512", "3315162", "3315179",
         "2894097", "2894098", "2904774", "2905546", "3087309", "3087310", "3093523", "3093524"}
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "ELQ", "UEFA", "UEQ", "UI"): return (1, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CGB": return (1, 1)                         # 리그컵 준결승 2017-18까지 원정 다득점·연장(2015 리버풀)
    if cid == "RUP": return (1, 1)                         # 러시아컵 두 경기 라운드(2005-06·2006-07): 원정 다득점·연장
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
    if r["other_date"] == r["ivanovic_date"]: _OC[r["ivanovic_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# (스렘 2002~03은 경기 기록 없음) OFK 베오그라드 2004~2005 → 2006.1 로코모티프 모스크바 → 2008.1 첼시(첫 출전 2008.9) → 2017.2 제니트 → 2020.9 WBA
CLUBS = [("ofkivn", "2006-01-01"), ("lokivn", "2008-01-01"), ("cheivn", "2017-02-01"), ("zenivn", "2020-09-01"), ("wbaivn", None)]
TM_CLUB = {"53": "ofkivn", "932": "lokivn", "631": "cheivn", "964": "zenivn", "984": "wbaivn"}
CAL = {"lokivn"}            # 러시아 리그 2006·2007 = 달력 연도(TM 리그 시즌 2006·2007과 같음; 러시아컵·UEFA컵도 그 해)
JUL1 = {"ofkivn", "zenivn"}  # 7월 1일 기준: OFK 2004.7 인터토토 = 2004-05, 제니트 7월 개막 리그·유로파 예선·2019.7.6 슈퍼컵 = 새 시즌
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
        if c == "zenivn" and "2020-07-01" <= d < "2020-08-01": return "2019-20"   # 코로나로 늦게 끝난 2019-20 리그·러시아컵(아즈문 제니트 선례)
        y = int(d[:4]); s_ = y if d[5:] >= "07-01" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# Transfermarkt에 없는(또는 'not in squad'로 적힌) OFK 경기 중 경기 단위 출전 근거가 있는 3경기(raw/ofk_beograd_matches.csv) — 출전 분 90분 추정
#  2004-08-28 보이보디나(리그 4라운드, RSSSF 경기 상세 선발·교체 없음), 2004-09-11 제문 원정(5라운드, 같은 자료 선발·교체 없음),
#  2004-09-29 세르비아·몬테네그로 컵 1/16 믈라디 라드니크(RSSSF 득점자 Ivanovic 27분 — 골이 출전 근거). 날짜는 RSSSF(TM 미출전 행은 UTC 자리표시로 하루 앞)
ADD_M = [["2004-08-28", "FK Vojvodina Novi Sad", "lg", 90, 1], ["2004-09-11", "FK Zemun", "lg", 90, 1], ["2004-09-29", "Mladi Radnik Pozarevac", "dc", 90, 1]]
if not NO_OFKADD: M += ADD_M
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

# 골 시각: 출처가 셋 이상이고 TM이 소수일 때만 다수 출처 값(raw/goals_check.csv). 1:1로 갈리거나 TM이 다수면 TM 유지.
# 2012-08-22 레딩전 결승골: TM 90분(추가시간 표시 없음) vs ESPN 90+5·영어 위키 경기 상자 90+5 → 90+5(95분)
EV_MIN_FIX = {("2225459", "90", ME): "90+5"}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    # 2014.8 이후: TM + 두 번째 출처(ESPN keyEvent 도움자 또는 문자 중계 'Assisted by Branislav Ivanovic')
    "2478480|62": (True, "2014.8 이후 Transfermarkt + ESPN 문자 중계 'Assisted by Branislav Ivanovic'"),
    "2486667|87": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2486671|43": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2486686|79": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2486751|11": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2486731|47": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계(ESPN 48분)"),
    "2652087|13": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2578084|20": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2578111|23": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자"),
    "2919803|60": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계"),
    "2982093|61": (True, "2014.8 이후 Transfermarkt(유형 빈칸) + ESPN keyEvent 도움자·문자 중계"),
    "2921353|36": (False, "2014.8 이후 Transfermarkt 단독(유형 크로스) — ESPN 경기 기록은 폴로즈 득점만, 다른 출처 확인 못 함"),
    "3087310|78": (False, "2014.8 이후 Transfermarkt 단독(유형 크로스) — ESPN 경기 기록은 주바 득점만(75·78분), 다른 출처 확인 못 함"),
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
    n2 = s.get("independent_second_sources", "?")
    if "--no-tmonly-assist" in sys.argv and n2 == "0": return "검토용 제외: 2014.8 전 TM 단독"
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + ("두 번째 출처 ESPN 도움자·문자 중계" if n2 == "1" else "두 번째 출처 없음(TM 단독)" + (" — " + s["repo_teammate_record"] if s.get("repo_teammate_record") else "")))); return None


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

# 2004-09-22 즈베즈다 원정 88분 골: Transfermarkt 단독(RSSSF·위키는 결과·즈베즈다 득점자만) — 반박 자료가 없어 넣음(검토용 --no-tmonly-goal)
if NO_TMONLY_GOAL:
    raw_rows = [r for r in raw_rows if not (r[0] == "g" and r[1] == "3126439")]
    judg.append(("검토용 제외: TM 단독 골", "2004-09-22", "Red Star Belgrade", "88"))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0) and not (NO_TMONLY_GOAL and gid == "3126439"): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
NO_ALIAS = {"fc moscow"}   # 통합표 별칭이 FC 모스크바(2004~2010 해체)를 스파르타크 모스크바에 묶어 둠(다른 팀) — 이 선수 자료에서는 묶지 않음
@functools.lru_cache(maxsize=None)
def key(n):
    k = norm(n)
    return k if k in NO_ALIAS else ALIAS.get(k, k)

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "ivn.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_ivanovic.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    out = [season_of(d)]   # 러시아 리그 상대: 로코모티프 시기 달력 연도, 제니트 시기 7월 1일 기준 시즌
    for x in (eu(d), d[:4]):
        if x not in out: out.append(x)
    return out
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
# Transfermarkt에 없는 경기의 골: 2004-09-29 세르비아·몬테네그로 컵 1/16 믈라디 라드니크(홈 2-1). RSSSF 득점 'Kirovski 25, Ivanovic 27 - Stjepovic 81'
#  → 27분, 골 전 1-0, 단판. PK 표시 없음
ADD_E = [("g", "Mladi Radnik Pozarevac", "dc", 27, 1, 0, 1, 0, "2004-09-29", "SERC")]
if not NO_OFKADD:
    for typ, o, comp, mi, gf, ga, ko, pk, d, cid in ADD_E:
        elo, lv = opp_elo(o, d, cid)
        E.append([typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, 0, lv, 0])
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
WIKI_N = sum(1 for r in GC if r["enwiki_box_minute"].strip())
GC2_N = sum(1 for r in GC if r["espn_minute"].strip() or r["enwiki_box_minute"].strip())
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], "ESPN " + r["espn_minute"], "위키 " + r["enwiki_box_minute"]) for r in GC if r["flags"].strip() and "minute" in r["flags"]]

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
VRE = re.compile(r"Ivanovi|이바노비치")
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
    if club_of(ldate(g)) in CAL and g["competitionId"] == "RU1" and season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"ofkivn": "OFK 베오그라드", "lokivn": "로코모티프 모스크바", "cheivn": "첼시", "zenivn": "제니트", "wbaivn": "WBA"}
SPELLS = []   # (클럽 키, 시작, 끝)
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
    # 은퇴 선수: 마지막 클럽도 닫힌 기간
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
exec(open(os.path.join(HERE, "note_ivanovic.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "SER1", "RU1", "RUP", "RUSS", "UI", "UEQ", "SERC", "ofkivn", "lokivn", "cheivn", "zenivn", "wbaivn"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const IVN_E={J(E)};\nconst IVN_M={J(M)};\nconst IVN_NOTE={J(NOTE)};\n")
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
