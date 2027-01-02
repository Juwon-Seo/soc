#!/usr/bin/env python3
"""질베르투 실바 (Gilberto Aparecido da Silva, Transfermarkt 3194, ESPN 20131): raw/ -> gilbertosilva.json + players/gilbertosilva/gsv.js (판정 근거는 judgments.md)

  python3 players/gilbertosilva/build_gilbertosilva.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/gilbertosilva/build_gilbertosilva.py --debug | --stat | --ties
  검토용(사용자 확인 항목의 다른 쪽 수치): --no-extra(Transfermarkt 밖 4경기·1골 빼기), --no-vitoria99(1999.3.10 비토리아전 빼기),
    --no-tmsolo(두 번째 출처 없는 골 2개: 1998.10.11 스포르트·2013.5.5 톰벤시 빼기), --no-sot(2004.2.10 사우샘프턴 앙리 도움 빼기),
    --leeds1(2004.4.16 리즈 도움 2개 중 50분 1개만), --espn-liv(2007.1.6 리버풀 FA컵 앙리 84분 도움 넣기)

마이콘 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)과
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드로 정하고, 다른 선수 자료가 없는 컵 경기만 경기별로 지정.
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·RSSSF(raw/goals_check.csv).
도움은 2014.8 전 TM(선례, 반박 기사가 있으면 뺌) — 이 선수는 모든 도움이 2014.8 전.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "gsv.js")
OUT_JSON = os.path.join(HERE, "gilbertosilva.json")
ME = "3194"
ME_KO = "질베르투 실바"
GAP = "2014-08-01"
OPT = {k: (k in sys.argv) for k in ("--no-extra", "--no-vitoria99", "--no-tmsolo", "--no-sot", "--leeds1", "--espn-liv")}

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---------------------------------------------------------------- 범위
# TM performance-game 시니어 클럽 534경기 전부(대표팀·친선 제외). 1999.3.10 코파 두 브라질 비토리아전은 TM 선발 명단(출전 분 0) — 출전 분 자료 없어 90분 추정(사용자 확인 항목).
VITORIA99 = "4781379"
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior" and not (g["gameId"] == VITORIA99 and OPT["--no-vitoria99"])]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라·도시 시간대). 브라질 시각 미정 경기는 12:00/13:00 UTC 자리표시라 날짜 밀림 없음.
#  TM 중부유럽 자정 자리표시 8경기(아스널 FA컵 4·파나티나이코스 2010-11 플레이오프 4)는 중부유럽 날짜(영국·그리스 현지 날짜와 같음).
# 고친 날짜 2경기(judgments.md 2절): TM이 원래 일정 날짜로 적은 경기
DATE_FIX = {"28619": "2005-04-25",   # 토트넘 원정 2-1: 4.23 예정 → 4.25 월요일 경기(ESPN 실제 경기 180412, 영어 위키 상자, 아스널 동료 파일 ach·dbk·fab·pir·pvi·rey·van 모두 4.25)
            "55646": "2007-01-02"}   # 찰턴 원정 4-0: ESPN·영어 위키 상자(BBC 2007.1.2), 동료 파일 hen·fab·ros·van 1.2
# 2000.7.3 코파 두 브라질 준결승 2차전 상파울루전: TM 7.3, RSSSF 7.1, 영어 위키 상파울루 2000 시즌 문서 7.2로 셋이 다르고 현지 기사를 찾지 못해 TM 유지(보고).
# 2008.12.14 판세라이코스전: TM·ESPN 12.14(14:45 UTC) vs 영어 위키 상자 12.13 → TM·ESPN.
# 출전 분: TM 그대로. TM이 교체 아웃 분을 0으로 적은 2001.8.12 과라니전·2001.11.4 인테르나시오나우 원정은 playedMinutes 90 그대로(마이콘 선례).
MIN_FIX = {}
EST = set()
if VITORIA99 in G: MIN_FIX[VITORIA99] = 90; EST.add(VITORIA99)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"GB1", "GR1", "POGR", "BRA1", "BRP7"}   # POGR = 그리스 슈퍼리그 플레이오프(시세·고부 선례), BRP7 = 세리에 A 2001 결선(카푸·루이스 파비아누 선례)
STATE = {"BRRS", "RS2f", "BRga", "BRCM"}         # 캄페오나투 가우슈(1·2단계·결선)·미네이루: 단계와 관계없이 국내컵 낮은 비중(헐크·호비뉴·디에구 코스타·포를란 선례)
SUPER = {"GBCS"}                                  # 커뮤니티 실드 = 국내컵 결승 비중
CUPS = {"FAC", "CGB", "GRP", "BRC"}
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["gilberto_date"]: _OC[r["gilberto_gameId"]].add(r["other_comp"])
# 같은 경기 다른 선수 자료와 다르게 정한 것: 2013 미네이루 결승 두 경기(크루제이루) — 호나우지뉴 자료는 결승 비중, 다수 선례(헐크·호비뉴·네이마르·디에구)는 주 선수권 단계와 관계없이 국내컵 → 다수 선례(보고)
OC_OVERRIDE = {"4454654", "4454655"}
# 다른 선수 자료가 없는 컵 경기(RSSSF 대회 표·영어 위키 시즌 문서로 라운드 확인)
CUP_CODE = {
    "4548700": "dc", "4545350": "dc",       # 코파 두 브라질 2000 3라운드(16강) 포르투게자
    "4545281": "dk", "4542797": "dk",       # 2000 8강 플루미넨시
    "4542752": "dsf", "4542749": "dsf",     # 2000 준결승 상파울루
    "4511889": "dc", "4510878": "dc", "4510485": "dc",   # 2002 1라운드 주벤투스-MT·2라운드 스포르트·3라운드(16강) 인테르나시오나우
    "4509017": "dsf", "4509011": "dsf",     # 2002 준결승 브라질리엔시
    "2816365": "dsf",                       # 리그컵 2003-04 준결승 1차전 미들즈브러
    "88440": "dc",                          # FA컵 2007-08 3라운드 번리
    "935354": "dk", "935358": "dk",         # 그리스컵 2008-09 8강 판세라이코스(영어 위키 시즌 문서)
    "3828303": "dc", "3828339": "dc", "3828364": "dc", "3828393": "dc",   # 코파 두 브라질 2012 1라운드 리베르 두 경기·2라운드 이파칭가·16강 포르탈레자
    "3828401": "dk", "3828405": "dk",       # 2012 8강 바이아
    "3828406": "dsf", "3828409": "dsf",     # 2012 준결승 팔메이라스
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
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if s == "02/03": return "clg"                   # 2002-03은 조별 두 단계(1~6·7~12 모두 조별, 동료 파일과 같음)
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                    # 2005-06 결승 바르셀로나(순번 13)
    if cid == "EL": return "elg" if gd <= 6 else "elk"  # 2009-10 조별 1~6, 32강 로마·16강 스탕다르
    if cid == "CLI":                                    # 리베르타도레스 2000: 조별·16강 아틀레치쿠-PR(순번 9~11) lib, 8강 코린치안스(12·13) libk
        if s == "2000": return "lib" if gd <= 11 else "libk"
        return "lib" if gd <= 10 else ("libk" if gd <= 12 else "libsf")   # 2013: 조별·16강 상파울루 lib, 8강 티후아나 libk, 준결승 뉴웰스 libsf(호나우지뉴 자료와 같음)
    if cid == "CMER": return "csa"                      # 코파 메르코수르 2000 조별(수다메리카나 비중, 주니뉴·포를란 선례)
    if cid == "CS": return "csa" if gd <= 4 else "csak" # 수다메리카나 2012 2라운드 코리치바 csa, 8강 미요나리오스 csak
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

LEG_X = set()
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg") or g["competitionId"] in STATE: return 0
    if g["competitionId"] in ("CLI", "CMER") and comp_of(g) == "lib": return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL"): return (1, 1)
    if cid == "CGB": return (0, 1)                      # 리그컵 준결승 두 경기: 원정 다득점 없음(2018-19 전까지 연장 뒤 원정 다득점 — 이 선수 도움·골 행 없음)
    if cid == "GRP": return (1, 1)                      # 그리스컵 두 경기: 원정 다득점·연장(시세 선례)
    if cid == "CLI": return (1, 0)
    if cid in ("BRC", "CS"): return (1, 0)              # 코파 두 브라질·수다메리카나: 원정 다득점, 연장 없이 승부차기(마이콘 선례)
    if cid in STATE: return (0, 0)                      # 주 선수권 결선 두 경기: 원정 다득점·연장 없음(호비뉴·헐크 선례)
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
    mi_ = MI[gid]; js = mi_["firstLegScore"] or mi_["secondLegScore"]
    if js:   # TM 경기 정보의 상대 차전(이 선수도 뛴 경기면 그 날짜)
        o = json.loads(js); og = G.get(o["gameId"])
        if og:
            cl = G[gid]["clubId"]
            ours, theirs = (o["home"], o["away"]) if o["homeClubId"] == cl else (o["away"], o["home"])
            return ldate(og), (ours, theirs)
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
    if gid in _OC and gid not in OC_OVERRIDE:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 아메리카 미네이루(1997~1999) → 2000 아틀레치쿠 미네이루 → 2002.8 아스널 → 2008.7 파나티나이코스 → 2011.7 그레미우 → 2013 아틀레치쿠 미네이루(같은 키)
CLUBS = [("amegsv", "2000-01-01"), ("atmgsv", "2002-07-01"), ("arsgsv", "2008-07-01"), ("paogsv", "2011-07-01"), ("gregsv", "2013-01-01"), ("atmgsv", None)]
TM_CLUB = {"2863": "amegsv", "330": "atmgsv", "11": "arsgsv", "265": "paogsv", "210": "gregsv"}
CAL = {"amegsv", "atmgsv", "gregsv"}   # 브라질 클럽: 달력 연도(TM 시즌과 같음)
JUL10 = {"paogsv"}                      # 7월 10일 기준: 2009.7.28 챔스 3차 예선 스파르타 프라하 원정을 2009-10으로(TM 09/10; 8월 1일 기준이면 2008-09)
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
    row = [ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"] or 0))]
    if g["gameId"] in EST: row.append(1)
    M.append(row)
# Transfermarkt에 없는 아메리카 미네이루 경기 가운데 경기 단위 출전 근거(RSSSF 라인업)가 있는 4경기(raw/brazil_extra_candidates.csv)
#  1997.12.7 세리에 B 최종 4팀 리그 비아 노바전 1-0 승 — RSSSF 'Rinaldo (Gilberto Silva)' 교체 투입, 분 미상 → 이 선수의 교체 투입 경기 평균 출전 분으로 추정
#  1999.6.27·7.1·7.4 캄페오나투 미네이루 결승(3전 2선승) 아틀레치쿠 미네이루 세 경기 — RSSSF 선발 명단(교체 표시 없음) → 90분 추정. 6.27 1차전 46분 골(골 전 1-1)
_subs = [int(g["playedMinutes"]) for g in GAMES if g["isStarting"] == "0" and g["playedMinutes"] not in ("", "0")]
SUB_AVG = round(sum(_subs) / len(_subs))
EXTRA_M = [["1997-12-07", "Vila Nova Futebol Clube", "lg", SUB_AVG, 1],
           ["1999-06-27", "Clube Atlético Mineiro", "dc", 90, 1], ["1999-07-01", "Clube Atlético Mineiro", "dc", 90, 1],
           ["1999-07-04", "Clube Atlético Mineiro", "dc", 90, 1]]
if not OPT["--no-extra"]: M += EXTRA_M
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

# 골 시각: TM 그대로가 원칙. 같은 골을 도움으로 적은 동료 자료와 다른 1골만 맞춤(judgments.md 3절)
#  2006.2.11 볼턴전 동점골: TM 90분 vs ESPN 90+3·파브레가스 자료(fab.js, 이 골의 도움) 90+3 → 90+3(93분)
EV_MIN_FIX = {("37986", "90", ME): "90+3"}
TMSOLO = {"4406371", "4454645"}   # 두 번째 출처 없는 골(1998.10.11 스포르트 원정 69분, 2013.5.5 톰벤시전 12분) — 2014.8 전 TM 골 선례대로 넣음

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거). 유형 판정보다 먼저 봄
    "5119|92": (False, "Sky Sports '피레스가 질베르투에게 먼저 내줬으나 헛발, 이어 앙리'·AP '피레스의 크로스를 받아 앙리가 넣음' — 공을 건넨 선수는 피레스라 도움 아님"),
    "998202|56": (False, "Transfermarkt 유형 'Shot on goal' + UEFA.com 경기 기사 '엔켈만 골키퍼가 질베르투의 슛을 잡지 못했고 륭베리가 달려들어 넣음' — 슈팅 리바운드라 도움 아님"),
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
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or SEC.get((G[gid]["date_local"], tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + ((s.get("second_source", "") or s.get("other", ""))[:140] or "?") + " [" + s.get("flag", "") + "]"))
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
        if is_g and gid in TMSOLO and OPT["--no-tmsolo"]: continue
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if not why and OPT["--no-sot"] and gid == "5119" and mi == 92: why = "검토용 빌드"
            if not why and OPT["--leeds1"] and ldate(g) == "2004-04-16" and mi == 27: why = "검토용 빌드"
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))
# ESPN 단일 도움 후보(검토용 빌드만): 2007.1.6 FA컵 3라운드 리버풀 원정 84분 앙리(골 전 2-1) — TM 도움자 없음, ESPN 경기 통계만 도움 1, ESPN 문자 중계는 앙리 단독 돌파
if OPT["--espn-liv"]: raw_rows.append(("a", "66774", 84, 0, 2, 1, 0, "Thierry Henry"))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    exp = int(g["goals"] or 0) - (int(g["goals"] or 0) if gid in TMSOLO and OPT["--no-tmsolo"] else 0)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "gsv.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_gilbertosilva.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("BRA1", "BRP7", "BRC", "BRRS", "RS2f", "BRga", "BRCM", "CLI", "CMER", "CS", "XBR"): return [d[:4]]   # 브라질·남미 대회 상대는 달력 연도 시즌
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
# Transfermarkt 밖 골 1개: 1999.6.27 캄페오나투 미네이루 결승 1차전(3전 2선승) 아틀레치쿠 미네이루전 46분(RSSSF mig99 '8' Irênio, 46' Gilberto Silva; 12'(p) Lincoln' → 골 전 1-1, 2-1 승)
#  주 선수권 = 국내컵 낮은 비중, 3전 2선승 결승의 한 경기라 단판·합산이 아닌 리그식(무승부 1점)
if not OPT["--no-extra"]:
    elo, lv = opp_elo("Clube Atlético Mineiro", "1999-06-27", "XBR")
    E.append(["g", "Clube Atlético Mineiro", elo, "dc", 46, 1, 1, 0, 0, "1999-06-27", 0, 0, lv, 0])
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
ESPN_N = sum(1 for r in GC if "Gilberto" in r["espn_keyevent"])
GOAL_NO_ESPN = [(r["date_local"], r["opponent"], r["tm_minute"], r["second_sources"]) for r in GC if "Gilberto" not in r["espn_keyevent"]]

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
VRE = re.compile(r"Gilberto|질베르투")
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
CLUB_KO = {"amegsv": "아메리카 미네이루", "atmgsv": "아틀레치쿠 미네이루", "arsgsv": "아스널", "paogsv": "파나티나이코스", "gregsv": "그레미우"}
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
exec(open(os.path.join(HERE, "note_gilbertosilva.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "lib", "csa",
            "libk", "libsf", "csak", "GB1", "GR1", "POGR", "BRA1", "BRP7", "BRRS", "RS2f", "BRga", "BRCM", "GBCS", "CGB", "GRP", "FAC", "BRC", "CLI", "CMER", "CS", "EL", "CL", "CLQ", "XBR",
            "amegsv", "atmgsv", "arsgsv", "paogsv", "gregsv", "TMSOLO", "EST"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GSV_E={J(E)};\nconst GSV_M={J(M)};\nconst GSV_NOTE={J(NOTE)};\n")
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
