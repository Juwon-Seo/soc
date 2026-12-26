#!/usr/bin/env python3
"""랜던 도너번 (Landon Donovan, Transfermarkt 68, ESPN 19107): raw/ -> donovan.json + players/donovan/ldv.js (판정 근거는 judgments.md)

  python3 players/donovan/build_donovan.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/donovan/build_donovan.py --debug | --stat | --ties

브래들리 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 TM 대회 id·경기별 지정(_cup).
TM에 없는 경기(US 오픈컵·2007 오픈컵 MLS 예선·2002 CONCACAF 챔피언스컵)는 EXTRA_M·EXTRA_E(raw/open_cup_ccc_extra.csv, 경기 단위 근거 있는 것만).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·soccerstats·RSSSF(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent·해설·경기 도움 수, soccerstats 경기 도움 수).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "ldv.js")
OUT_JSON = os.path.join(HERE, "donovan.json")
ME = "68"
ME_KO = "랜던 도너번"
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
# 날짜: TM date_local(경기장 나라 시간대). TM 시각 미정(CET 자정 자리표시) 경기는 수집 단계에서 ESPN 현지 날짜로 맞춤(raw/tm_games.csv placeholder_note).
# 고친 날짜 4(raw/date_source_diffs.csv): TM 날짜가 실제 경기일보다 하루 이름.
DATE_FIX = {"2194533": "2003-04-19",   # 캔자스시티 원정: TM 2003-04-18 22:00Z(CET 자정 자리표시), soccerstats 2003-04-19 (ESPN 이벤트 없음)
            "2194865": "2003-08-08",   # 캔자스시티전: TM 2003-08-07 22:00Z 자리표시, soccerstats 2003-08-08
            "989335": "2007-08-05",    # 토론토 FC전: TM 2007-08-04 22:00Z 자리표시, 영어 위키 2007 LA 시즌 상자·soccerstats 2007-08-05
            "1123318": "2011-07-13"}   # US 오픈컵 8강 시애틀 원정: TM 2011-07-13 02:00Z → 07-12로 읽힘, 영어 위키 상자 7.13 + thecup.us 경기 기사 'Wednesday night'(2011-07-13 수요일) 스타파이어 경기장
# 연장 출전 분(raw/extra_time_check.csv): TM이 연장 없는 90으로 적은 경기
MIN_FIX = {"2266083": 117,   # 2003-11-15 MLS 서부 결승 캔자스시티전 3-2: 도너번 117분 골든골(TM 90+27로 기록), 선발·교체 없음 → 117
           "983160": 120,    # 2009-11-22 MLS컵 RSL전 1-1 연장 뒤 승부차기: 선발·교체 없음(TM·ESPN), ESPN 기간 3·4 있음 → 120
           "2378385": 120}   # 2013-11-07 MLS 서부 준결승 2차전 RSL 원정 연장 0-2: 교체 없음(TM·ESPN) → 120(로비 킨 자료와 같음)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["donovan_date"]: _OC[r["donovan_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"MLS1", "L1", "GB1", "MEX1"}
# MLS 플레이오프 2001·2002 8강·준결승은 3전 2선승 시리즈(TM은 1·2차전처럼 묶음): 경기마다 단판(벨라·스토이치코프 선례)
BO3 = {"2267427", "2267431", "2267436", "2267438", "2267440", "2267408", "2267413"}
POUS_ST = {"2001": {1: "mlp", 2: "mlp", 4: "mlpsf", 5: "mlpsf", 6: "mlpsf", 7: "mlpf"},   # 8강(3전 2선승)·준결승(3전 2선승)·MLS컵
           "2002": {1: "mlp", 2: "mlp"},
           "2003": {1: "mlp", 2: "mlp", 3: "mlpsf", 4: "mlpf"},   # 서부 준결승(합산)·서부 결승·MLS컵
           "2004": {1: "mlp", 2: "mlp"},
           "2005": {1: "mlp", 2: "mlp", 3: "mlpsf", 4: "mlpf"},
           "2009": {1: "mlp", 2: "mlp", 3: "mlpsf", 4: "mlpf"},
           "2010": {1: "mlp", 2: "mlp", 3: "mlpsf"},
           "2011": {2: "mlp", 3: "mlp", 4: "mlpsf", 5: "mlpf"},
           "2012": {1: "mlp", 2: "mlp", 3: "mlp", 4: "mlpsf", 6: "mlpf"},
           "2013": {2: "mlp", 3: "mlp"},
           "2014": {2: "mlp", 3: "mlp", 4: "mlpsf", 5: "mlpsf", 6: "mlpf"},
           "2016": {1: "mlp", 2: "mlp", 3: "mlp"}}
CCL_ID = {"4421839": "ccc", "4421847": "ccc",     # CONCACAF 챔피언스컵 2003 1라운드(16강) 무니시팔
          "4355308": "ccc",                       # 2004 1라운드(16강) 알라후엘렌세 1차전
          "4355281": "ccck", "4355283": "ccck",   # 2006 8강 사프리사
          "1025674": "ccc", "1025683": "ccc",     # 북중미 챔스 2010-11 예선 푸에르토리코 아일랜더스
          "2220640": "ccc", "2326315": "ccc",     # 2012-13·2013-14 조별
          "1165185": "ccck", "1165189": "ccck",   # 2011-12 8강 토론토
          "2301633": "cccsf", "2301635": "cccsf", # 2012-13 준결승 몬테레이
          "2378940": "ccck", "2378944": "ccck"}   # 2013-14 8강 티후아나
def _cup(g):
    cid, gd, y, gid = g["competitionId"], int(g["gameDay"] or 0), ldate(g)[:4], g["gameId"]
    if cid == "POUS": return POUS_ST[y][gd]
    if cid == "CCL":
        if gid in CCL_ID: return CCL_ID[gid]
        if y == "2011" and 3 <= gd <= 8: return "ccc"   # 2011-12 조별
        return None
    if cid == "MLSP":   # US 오픈컵: 2005·2006 결승 df, 2011 8강 dk, 2014 4라운드 dc
        return {"2254550": "df", "2254551": "df", "1123318": "dk", "2484854": "dc"}.get(gid)
    if cid == "SL": return "lcg" if gd <= 3 else "lck"     # 북중미 슈퍼리가 2007 조별 = 리그스컵(치차리토 선례), 준결승·결승 = 리그스컵 토너먼트(베컴 선례)
    if cid == "MXCC": return "dc"                          # 코파 MX 클라우수라 2018 조별·16강 = 국내컵
    if cid in ("DFB", "FAC"): return "dc"                  # DFB-포칼 3라운드(16강)·FA컵 3·4라운드
    if cid == "CL": return "cl16"
    if cid == "EL": return "elk"
    return None
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    c = _cup(g)
    if c: return c
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(g["gameId"], next(iter(_OC[g["gameId"]])), _cup(g)) for g in GAMES if g["gameId"] in _OC and g["competitionId"] not in LEAGUE and _cup(g) != next(iter(_OC[g["gameId"]]))]
UEFA_CIDS = {"CL", "EL"}

def is_leg(g):
    if g["gameId"] in BO3: return False
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"])

CCL_GROUP = {"2220640", "2326315"}   # 북중미 챔스 2012-13·2013-14 조별(2011-12 조별은 gameDay 3~8)
def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) == "lcg": return 0                                          # 슈퍼리가 조별 = 리그식
    if g["competitionId"] == "CCL" and (g["gameId"] in CCL_GROUP or (ldate(g)[:4] == "2011" and 3 <= int(g["gameDay"]) <= 8)): return 0   # 북중미 챔스 조별 = 리그식
    if g["gameId"] == "3133882": return 0                                     # 코파 MX 조별 = 리그식(에레라·발렌시아 선례)
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1, 1)                    # UEFA 대회 2020-21까지
    if cid == "POUS": return (0 if d < "2014-01-01" else 1, 1)   # MLS 플레이오프 두 경기: 2013까지 원정 다득점 없음, 2014부터 원정 다득점(베컴·킨 자료), 연장
    if cid == "CCL":
        if d < "2008-01-01": return (0, 1)                # CONCACAF 챔피언스컵 2002~2006: 2006 8강 2차전이 합계 동점(원정 2골 앞섬)에서 연장 → 원정 다득점 없음·연장
        return (1, 0)                                     # 북중미 챔스: 원정 다득점, 연장 없이 승부차기
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

OTHER_LEG = {"4421847": ("2003-03-16", (2, 4))}   # CCC 2003 1라운드 1차전 무니시팔 원정 2-4
def other_leg(gid):
    if gid in OTHER_LEG: return OTHER_LEG[gid]
    x = TIES_X.get(gid)
    if x and x["other_leg"]:
        m = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (ldate(G[m.group(1)]) if m.group(1) in G else m.group(2)), (int(m.group(3)), int(m.group(4)))
    m = MI[gid]
    for k in ("firstLegScore", "secondLegScore"):
        if m[k]:
            j = json.loads(m[k]); ours = j["home"] if j["homeClubId"] == G[gid]["clubId"] else j["away"]
            theirs = j["away"] if j["homeClubId"] == G[gid]["clubId"] else j["home"]
            return ("0000-00-00" if k == "firstLegScore" else "9999-99-99"), (ours, theirs)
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
# 산호세 어스퀘이크스(2001~2004 임대) → 2005.1 레버쿠젠 → 2005.3 LA 갤럭시 → 2009.1 바이에른(임대) → LA → 2010.1 에버턴(임대) → LA
# → 2012.1 에버턴(임대) → LA(~2014, 2016 복귀) → 2018.1 레온
CLUBS = [("sjeldv", "2005-01-01"), ("levldv", "2005-03-24"), ("lagldv", "2009-01-05"), ("bayldv", "2009-03-15"), ("lagldv", "2010-01-01"),
         ("eveldv", "2010-03-20"), ("lagldv", "2012-01-01"), ("eveldv", "2012-03-01"), ("lagldv", "2018-01-01"), ("leoldv", None)]
TM_CLUB = {"218": "sjeldv", "15": "levldv", "1061": "lagldv", "27": "bayldv", "29": "eveldv", "4941": "leoldv"}
CAL = {"sjeldv", "lagldv"}   # MLS 클럽은 달력 연도
JUL10 = set()
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 경기(raw/open_cup_ccc_extra.csv, judgments.md 1절): 경기 단위 출전 근거가 있는 것만. 다섯째 값 1 = 출전 분 추정.
# (날짜, 상대, 대회 코드, 분, [추정])
EXTRA_M = [
    ("2001-07-11", "Milwaukee Rampage", "dc", 120, 1),     # US 오픈컵 3라운드(16강) 밀워키 원정 0-0 연장, 승부차기 7-6: 영어 위키 대회 상자 승부차기 키커(성공) → 연장 끝까지 경기장, 분 모름 → 120 추정
    ("2002-03-16", "CD Olimpia", "ccc", 90, 1),            # CONCACAF 챔피언스컵 2002 1라운드 2차전(새크라멘토) 3-1: RSSSF 득점자 32분, 위키 통산표 2002 대륙 대회 2경기 1골 → 분 모름 90 추정
    ("2002-08-07", "Los Angeles Galaxy", "dk", 101, 1),    # US 오픈컵 8강 홈 0-1(101분 골든골): 구단 주간 소식(oursportscentral) 경기 서술에 도너번 → 분 모름, 경기 끝(101분)까지 추정
    ("2003-08-05", "Seattle Sounders", "dc", 22, 1),       # US 오픈컵 4라운드(16강) 시애틀 원정 0-1: 사운더스 구단 기사(검색 요약) '후반 교체 투입' → 투입 시각 모름, 후반 가운데(68분) 투입 22분 추정
    ("2004-07-14", "Portland Timbers", "dc", 45),          # US 오픈컵 4라운드(16강) 포틀랜드 원정 3-0: 기사 두 곳 '전반 뒤 데 로사리오와 교체' → 45
    ("2004-08-04", "Minnesota Thunder", "dk", 120, 1),     # US 오픈컵 8강 미네소타 원정 2-2 연장, 승부차기 5-4: 63분 골, 승부차기 → 연장 끝까지, 선발 여부 모름 → 120 추정
    ("2004-08-24", "Sporting Kansas City", "dsf", 90),     # US 오픈컵 준결승 캔자스시티 원정 0-1: ESPN 명단 선발·교체 없음 → 90
    ("2005-08-03", "CD Chivas USA", "dc", 45),             # US 오픈컵 4라운드(16강) 홈 5-2: MLS 기사 '후반 시작에 고메스 대신 투입' → 45
    ("2005-09-14", "Minnesota Thunder", "dsf", 90),        # US 오픈컵 준결승 홈 5-2: MLS 기사 선발 명단·교체 없음 → 90
    ("2006-08-23", "Colorado Rapids", "dk", 83),           # US 오픈컵 8강 홈 3-1 연장: ESPN 37분 투입 → 120-37 = 83
    ("2006-09-06", "Houston Dynamo FC", "dsf", 90),        # US 오픈컵 준결승 홈 3-1: ESPN 명단 선발·교체 없음 → 90
    ("2007-04-24", "Columbus Crew", "dc", 90),             # US 오픈컵 2007 MLS 예선 준결승 콜럼버스 원정 1-0: ESPN 명단 선발·교체 없음 → 90
    ("2007-05-08", "Red Bull New York", "dc", 56),         # US 오픈컵 2007 MLS 예선 결승 홈 3-1 연장: ESPN 64분 투입 → 56
    ("2007-07-10", "Richmond Kickers", "dc", 45),          # US 오픈컵 3라운드(32강) 리치먼드 원정 0-1: MLS 기사 명단 '버들(도너번 46)' → 45
]
for x in EXTRA_M: M.append(list(x))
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

# 2003-11-15 서부 결승 골든골: TM '90+27' = 연장 117분(정규시간 추가시간이 아님)
EV_MIN_FIX = {("2266083", "90+27", ME): "117"}
ET_FIX = {"2266083"}   # TM은 연장 표시 없음(addition none), 실제 골든골 연장
GOAL_EXCL = {}
# TM 경기 기록이 다른 경기 것: 2002-09-25 플레이오프 1차전(2267408)의 TM 골 기록은 9.28 2차전 것(가르시아 50, 그라치아니 58(도너번 도움), 맥브라이드 81)을 그대로 붙인 것.
# 영어 위키(산호세 2002 시즌·MLS 2002 시즌 상자)·soccerstats: 9.25 홈 1-2 = 버들 38, 도너번 54, 가르시아 81. → 이 경기 TM 골 기록은 쓰지 않고 도너번 골 54분(골 전 0-1)을 넣음.
SKIP_EV = {"2267408"}

A_CHECK = {}   # 개별 판정: key "현지 날짜|분" -> (넣음 여부, 근거)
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
    n2 = int(s.get("n_second") or 0)
    if d >= GAP:
        if n2 < 2: sys.exit("2014.8 이후 두 번째 출처 부족 " + k)
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + s["second_sources"][:160])); return None
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_sources", "")[:160] or "없음"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G or gid in SKIP_EV: continue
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
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

# TM 경기(골 기록 없음)의 골: 2002-09-25 플레이오프 콜럼버스전 54분(버들 38분 뒤, 골 전 0-1) — 위 SKIP_EV
ADD_G = [("2267408", 54, 0, 0, 1)]
for gid, mi, dm, gf, ga in ADD_G:
    raw_rows.append(("g", gid, mi, dm, gf, ga, 0, 0))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    exp = int(g["goals"] or 0) + sum(1 for x in ADD_G if x[0] == gid)
    if cnt_[(gid, "g")] + EXCL_G[gid] != exp: sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "ldv.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_donovan.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

# MLS 2001~2006(승점 표 없는 시즌): 영어 위키 시즌 순위표 통합 순위(raw/mls_tables_2001_2006.csv; 2001은 9·11 뒤 시즌 단축으로 경기 수가 달라 경기당 승점 순)
MLS_NAME = {"CD Chivas USA": "Chivas USA", "Chicago Fire FC": "Chicago Fire", "Houston Dynamo FC": "Houston Dynamo", "Real Salt Lake City": "Real Salt Lake",
            "Sporting Kansas City": "Kansas City Wizards"}
MLS_T = {}
for r in rd("mls_tables_2001_2006.csv"): MLS_T[(r["season"], r["team"])] = (int(r["rank"]), int(r["teams"]))
MLS_PTS_NAME = {"Real Salt Lake City": ["Real Salt Lake"], "Chicago Fire FC": ["Chicago Fire"], "Houston Dynamo FC": ["Houston Dynamo"],
                "CD Chivas USA": ["Chivas USA"], "Sporting Kansas City": ["Kansas City Wizards", "Sporting Kansas City"], "Red Bull New York": ["New York Red Bulls"]}
def mls_auto(o, y):
    if y <= "2006":
        cands = [MLS_NAME.get(o, o)]
        if o == "FC Dallas": cands = ["Dallas Burn", "FC Dallas"]
        if o == "Red Bull New York": cands = ["MetroStars", "New York Red Bulls"]
        for c in cands:
            if (y, c) in MLS_T:
                r, n = MLS_T[(y, c)]; return f"MLS {y} {r}위/{n}팀"
        return None
    # 2007~: 승점 표(elo/league_points_other.json 'MLS <연도>', 영어 위키 시즌 순위표 통합 순위) 행 순서
    ent = PTS.O["seasons"].get(f"MLS {y}")
    if not ent: return None
    rows = ent["tables"][0]["rows"]
    for c in MLS_PTS_NAME.get(o, [o]):
        for i, r in enumerate(rows):
            if r[0] == c: return f"MLS {y} {i + 1}위/{len(rows)}팀"
    return None

MEX = {"CF Pachuca", "Deportivo Guadalajara", "Club Atlético Morelia", "CF Monterrey", "Club Tijuana"}
def seasons_for(cid, d, o):
    if cid == "SL" and o in MEX: return ["2006-07/Apertura", "2006-07"]   # 슈퍼리가 2007(7~8월) 멕시코 상대 = 직전 끝난 2006-07 시즌(아페르투라 2006·클라우수라 2007 합산, 알렉시스·파투 자료 형식)
    if cid in ("MLS1", "POUS", "MLSP", "SL", "OC"): return [d[:4]]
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
    for s in seasons_for(cid, d, o):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    y = d[:4]
    if cid in ("MLS1", "POUS", "MLSP", "OC", "SL"):
        lv = mls_auto(o, y)
        if lv:
            e = lv_value(lv, d, o); ELO_SRC["MLS 순위표 라벨"] += 1
            ELO_LOG[(o, d)] = ("mls", e, lv); NEW_TS[(o, y)] = (e, lv); return e, lv
    MISS.append((o, d, cid, eu(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid = g["competitionId"]
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if ((g["gameState"] in ("extra_time", "penalty_shootout", "golden_goal") or gid in ET_FIX) and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
# TM에 없는 경기의 골·도움(raw/open_cup_ccc_extra.csv·goals_check.csv): (종류, 날짜, 상대, 대회 코드, 분, 표시 분, 골 전 득점, 골 전 실점, 단판, PK, 연장, 득점자, 합산, TM 대회 성격)
EXTRA_E = [
    # CCC 2002 1라운드 2차전 올림피아(새크라멘토, 산호세 홈) 3-1: RSSSF '[Landon Donovan 32, Ian Russell 40, Jeff Agoos 68; Denilson Costa 87]' → 골 전 0-0. 1차전(마이애미) 1-0 승. 합산(원정 다득점 없음·연장)
    ("g", "2002-03-16", "CD Olimpia", "ccc", 32, 0, 0, 0, 0, 0, 0, 0, [2, 1, 1, 0, 0, 1], "CCL"),
    # US 오픈컵 2004 8강 미네소타 원정 2-2(연장, 승부차기 승): 63분(영어 위키·RSSSF; MLS 기사 64분) 칭의 패스 → 키퍼 선방 뒤 리바운드 골, 골 전 1-1
    ("g", "2004-08-04", "Minnesota Thunder", "dk", 63, 0, 1, 1, 1, 0, 0, 0, None, "OC"),
    # US 오픈컵 2005 4라운드 치바스 USA 5-2: 89분 단독 골(3-2 → 4-2), 90+1분 올브라이트 골 도움(MLS 기사 득점 기록·RSSSF; 영어 위키 상자는 90분 나가무라)
    ("g", "2005-08-03", "CD Chivas USA", "dc", 89, 0, 3, 2, 1, 0, 0, 0, None, "OC"),
    ("a", "2005-08-03", "CD Chivas USA", "dc", 91, "90+1", 4, 2, 1, 0, 0, "Chris Albright", None, "OC"),
    # US 오픈컵 2005 준결승 미네소타 선더 5-2: 29분 골(코비 존스 도움, 0-0), 44분 고메스 골 도움(1-0) — MLS 기사 득점 기록·RSSSF·영어 위키
    ("g", "2005-09-14", "Minnesota Thunder", "dsf", 29, 0, 0, 0, 1, 0, 0, 0, None, "OC"),
    ("a", "2005-09-14", "Minnesota Thunder", "dsf", 44, 0, 1, 0, 1, 0, 0, "Herculez Gomez", None, "OC"),
    # US 오픈컵 2006 8강 콜로라도 3-1 연장: 매시스 3분(0-1), 커크 45분(1-1), 도너번 연장 93분(2-1)·115분(3-1) — ESPN keyEvent·영어 위키 상자·RSSSF
    ("g", "2006-08-23", "Colorado Rapids", "dk", 93, 0, 1, 1, 1, 0, 1, 0, None, "OC"),
    ("g", "2006-08-23", "Colorado Rapids", "dk", 115, 0, 2, 1, 1, 0, 1, 0, None, "OC"),
    # US 오픈컵 2006 준결승 휴스턴 3-1: 고든 6분(1-0), 데 로사리오 12분(1-1), 도너번 44분(2-1) — ESPN keyEvent·영어 위키 상자
    ("g", "2006-09-06", "Houston Dynamo FC", "dsf", 44, 0, 1, 1, 1, 0, 0, 0, None, "OC"),
    # US 오픈컵 2007 MLS 예선 결승 뉴욕 레드불스 3-1 연장: 연장 93분 PK(0-0) — ESPN keyEvent, 영어 위키 LA 2007 오픈컵 1골
    ("g", "2007-05-08", "Red Bull New York", "dc", 93, 0, 0, 0, 1, 1, 1, 0, None, "OC"),
]
for typ, d, o, comp, mi, dm, gf, ga, ko, pk, et, note, tie, cid in EXTRA_E:
    elo, lv = opp_elo(o, d, cid)
    row = [typ, o, elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    if tie: row.append(tie)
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
ESPN_N = sum(1 for r in GC if "ESPN" in r["second_sources"])
WIKI_N = sum(1 for r in GC if "wiki" in r["second_sources"])
GC2_N = sum(1 for r in GC if r["level"].startswith("A"))
GOAL_MIN_DIFF = []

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
VRE = re.compile(r"Donovan|도너번")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(도너번 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("도너번 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 도너번 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
    if g["competitionId"] in ("CCL", "SL"): continue   # TM 북중미 대회 시즌 표기(10/11 등) — 계산기는 LA·산호세 달력 연도
    if club_of(ldate(g)) not in CAL and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
for x in EXTRA_M:
    if club_of(x[0]) not in CAL: sys.exit("추가 경기 클럽 " + x[0])
CLUB_KO = {"sjeldv": "산호세 어스퀘이크스", "levldv": "바이어 레버쿠젠", "lagldv": "LA 갤럭시", "bayldv": "바이에른 뮌헨", "eveldv": "에버턴", "leoldv": "클럽 레온"}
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
# 클럽별 합(같은 클럽 여러 기간은 합침, 기간 표시는 기간마다)
_ORDER = []
for sp in SPELLS:
    if sp[0] not in _ORDER: _ORDER.append(sp[0])
ST = []
for k_ in _ORDER:
    sps = [sp for sp in SPELLS if sp[0] == k_ and per(sp)[0]]
    if not sps: continue
    tot = [sum(per(sp)[i] for sp in sps) for i in range(4)]
    ys = [yrs(sp) for sp in sps]
    a0, b0 = ys[0][:4], ys[-1][-4:]
    gaps = any(int(ys[i + 1][:4]) - int(ys[i][-4:]) > 1 for i in range(len(ys) - 1))
    ST.append((CLUB_KO[k_], "·".join(ys) if gaps else (a0 if a0 == b0 else a0 + "~" + b0), tot))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
N_EST = sum(1 for m in M if len(m) > 4 and m[4] == 1)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_donovan.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "UCOL", "GB1", "FAC", "CLQ", "USC", "sjeldv", "levldv", "lagldv", "bayldv", "eveldv", "leoldv", "MLS1", "L1", "MEX1", "MXCC", "CL", "EL",
            "CCL", "POUS", "MLSP", "SL", "mlp", "mlpsf", "mlpf", "ccc", "ccck", "cccsf", "cccf", "lcg", "lck", "lg", "EXTRA_M", "EXTRA_E", "BO3", "ADD_G", "SKIP_EV"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LDV_E={J(E)};\nconst LDV_M={J(M)};\nconst LDV_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
