#!/usr/bin/env python3
"""엑토르 에레라 (Héctor Herrera, Transfermarkt 122043, ESPN 146866): raw/ -> hherrera.json + players/hherrera/hhr.js (판정 근거는 judgments.md)

  python3 players/hherrera/build_hherrera.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/hherrera/build_hherrera.py --debug | --stat | --ties

브래들리 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 TM 대회 id·라운드(gameDay) 규칙(_cup).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·해설, 경기 기사).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "hhr.js")
OUT_JSON = os.path.join(HERE, "hherrera.json")
ME = "122043"
ME_KO = "엑토르 에레라"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 1군 공식 경기만(포르투 B 세군다 리가 8경기·파추카 U19 19경기 제외 — 2군·유소년 선례)
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 도시 시간대). 다른 선수 자료 같은 경기와 날짜 차이 0(raw/other_players_same_games.csv).
# 2015-12-13 나시오날 홈(안개로 84분께 중단, 12-14 재개): 공식 경기일 12-13(TM·en.wiki·abk.js 같은 경기) 그대로.
DATE_FIX = {}
MIN_FIX = {"2426579": 90,    # 2014-04-27 타사 다 리가 준결승 벤피카 0-0 승부차기 3-4: 대회 규정상 연장 없이 승부차기(en.wiki 시즌·대회 상자 aet 없음, als.js 같은 경기 90분) → 90(TM 120)
           "2670208": 120}   # 2016-05-22 타사 드 포르투갈 결승 브라가 2-2 연장 뒤 승부차기 2-4: en.wiki 상자 aet, 에레라 풀타임(교체 기록 없음) → 120(TM 90)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"CF União da Madeira": "CF União Madeira"}   # 같은 팀 다른 선수 자료(abk.js 2016-03-12 같은 경기)의 표기
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return OPP_NAME.get(o.strip(), o.strip())

# TM에 없는 출전 1경기: 2025-04-16 리가MX 클라우수라 J16 산루이스 원정 1-0(TM performance-game 'in squad', TM 경기 명단 교체 선수 목록에는 있음).
# ESPN 경기 명단 subbedIn·keyEvent "77' Substitution, Toluca. Héctor Herrera replaces Franco Romero.", en.wiki 통산표 2024-25 리그 17경기(TM 16 + 이 경기).
# 경기 단위 출전 근거(ESPN 교체 기록) + 위키 시즌 합계 일치 → 넣음. 출전 분은 77분 투입 → 13분(TM 방식, 추정 표시).
EXTRA_M = [["2025-04-16", "Atlético de San Luis", "lg", 13, 1]]

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["herrera_date"]: _OC[r["herrera_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"MEX1", "MEXA", "PO1", "ES1", "MLS1"}   # 리가MX 클라우수라·아페르투라 정규리그, 프리메이라리가, 라리가, MLS
def _cup(g):
    cid, gd, y = g["competitionId"], int(g["gameDay"] or 0), ldate(g)[:4]
    if cid in ("POMX", "POME"):   # 리가MX 리길라: 8강 mlp, 준결승 mlpsf, 결승 mlpf(MLS 플레이오프 비중, 지냑·발렌시아·로사노 선례). 2021~ 플레이인 뒤라 8강 = 3·4
        st = ({1: "mlp", 2: "mlp", 3: "mlpsf", 4: "mlpsf", 5: "mlpf", 6: "mlpf"} if y < "2020" else
              {3: "mlp", 4: "mlp", 5: "mlpsf", 6: "mlpsf", 7: "mlpf", 8: "mlpf"})
        return st[gd]
    if cid in ("MXCA", "MXCC"): return "dc"    # 코파 MX 2012-13(조별·16강): 16강까지 국내컵
    if cid in ("MXSC", "POSU"): return "df"    # 캄페온 데 캄페오네스·수페르타사(단판 결승)
    if cid == "SL": return "lcg"               # 북중미 슈퍼리가 2010 조별 = 리그스컵 조별 비중(v1.156 선례)
    if cid == "USMX":                          # 리그스컵: 조별 lcg, 32강부터 lck(2023 조별 2경기·2024 조별 2경기·2025 1단계 3경기)
        return "lcg" if (y in ("2023", "2024") and gd <= 2) or (y == "2025" and gd <= 3) else "lck"
    if cid == "MLSP":                          # US 오픈컵: 라운드별(2023 3라운드·32강·16강·8강·준결승·결승 = 3~8, 2024 32강 = 4, 2026 32강·16강·8강 = 3·4·5)
        st = {"2023": {3: "dc", 4: "dc", 5: "dc", 6: "dk", 7: "dsf", 8: "df"}, "2024": {4: "dc"}, "2026": {3: "dc", 4: "dc", 5: "dk"}}
        return st[y][gd]
    if cid == "POUS":                          # MLS 플레이오프: 1라운드(3판 2선승)·컨퍼런스 준결승 mlp, 컨퍼런스 결승 mlpsf
        return "mlpsf" if (y == "2023" and gd == 6) else "mlp"
    if cid == "POPO":                          # 타사 드 포르투갈: 16강(5라운드)까지 국내컵, 8강 dk, 준결승(두 경기) dsf, 결승 df
        return {3: "dc", 4: "dc", 5: "dc", 6: "dk", 7: "dsf", 8: "dsf", 9: "df"}[gd]
    if cid == "POCP":                          # 타사 다 리가: 조별 국내컵, 준결승 dsf·결승 df(2013-14는 라운드 11 = 준결승)
        if ldate(g) < "2014-07-01": return "dsf" if gd >= 11 else "dc"
        return {6: "dsf", 7: "df"}.get(gd, "dc")
    if cid == "CDR": return "dc"               # 코파 델 레이 32강·16강
    if cid == "SUC": return "df" if gd == 2 else "dsf"   # 수페르코파 준결승·결승
    if cid == "CLQ": return "clq"
    if cid == "CL": return "clg" if gd <= 6 else ("cl16" if gd <= 8 else "clk")
    if cid == "EL": return "elk"               # 유로파 32강·16강·8강(2013-14·2015-16)
    return None
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    c = _cup(g)
    if c: return c
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(g["gameId"], ldate(g), g["competitionId"], next(iter(_OC[g["gameId"]])), _cup(g)) for g in GAMES if g["gameId"] in _OC and g["competitionId"] not in LEAGUE and _cup(g) != next(iter(_OC[g["gameId"]]))]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA", "UCOL", "USC"}

def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or (g["competitionId"] in ("CLQ", "ELQ"))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg"): return 0
    if g["competitionId"] == "SL": return 0                                   # 슈퍼리가 2010 조별: 무승부 1점 리그식
    if g["competitionId"] in ("MXCA", "MXCC"): return 0                       # 코파 MX 조별 = 리그식(로사노·발렌시아 선례)
    if g["competitionId"] == "POCP" and comp_of(g) == "dc": return 0          # 타사 다 리가 조별 = 리그식(같은 대회 다른 선수 자료)
    return 1   # 리그스컵(조별 포함, 승부차기 단판 — 메시 선례)·MLS 플레이오프 경기마다 단판

def tie_rule(cid, d, g):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("POMX", "POME"): return (0, 1) if comp_of(g) == "mlpf" else (0, 0)   # 리길라 8강·준결승: 원정 다득점·연장 없음(동률이면 상위 시드), 결승만 연장(로사노 선례)
    if cid == "POPO": return (1, 1)   # 타사 드 포르투갈 준결승: 원정 다득점·연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    g, m = G[gid], MI[gid]
    for fld in ("firstLegScore", "secondLegScore"):
        if m[fld]:
            o = json.loads(m[fld])
            if o["homeClubId"] == g["clubId"]: return (o["gameId"], (o["home"], o["away"]), fld)
            if o["awayClubId"] == g["clubId"]: return (o["gameId"], (o["away"], o["home"]), fld)
    x = TIES_X.get(gid)
    if x:
        mm = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if mm: return (mm.group(1), (int(mm.group(3)), int(mm.group(4))), "firstLegScore" if mm.group(2) < ldate(g) else "secondLegScore")
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), g)
    oid, (ours, theirs), fld = other_leg(gid)
    if fld == "secondLegScore": return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 파추카(2010.7 슈퍼리가 데뷔) → 2013.7 포르투 → 2019.7 아틀레티코 마드리드 → 2022.7 휴스턴 다이너모 → 2025.1 톨루카 → 2026.1.14 휴스턴 다이너모(재입단, 같은 키 — 로사노 PSV 선례)
CLUBS = [("pachhr", "2013-07-01"), ("porhhr", "2019-07-01"), ("atmhhr", "2022-07-01"), ("houhhr", "2025-01-01"), ("tolhhr", "2026-01-14"), ("houhhr", None)]
TM_CLUB = {"4035": "pachhr", "720": "porhhr", "13": "atmhhr", "9168": "houhhr", "1804": "tolhhr"}
CAL = {"houhhr"}                 # 휴스턴(MLS) 달력 연도
JUL1 = {"pachhr", "tolhhr"}      # 파추카·톨루카: 7월 1일 기준(리가MX 아페르투라 7월 개막, pachlo·pacenv 선례)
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
    if club_of(d) in JUL1 or club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= ("07-01" if club_of(d) in JUL1 else "07-10") else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
M += EXTRA_M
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
GOAL_EXCL = {}

exec(open(os.path.join(HERE, "assist_checks_hherrera.py"), encoding="utf-8").read())   # A_CHECK: 2014.8 이후 TM 단일 도움 개별 판정(기사 대조, judgments.md 4절)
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
    s = SEC.get((d, tm_min(e))) or {}
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if d >= GAP:
        if s.get("grade", "").startswith("A"):
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + ESPN keyEvent 도움자(" + s["second_source"][:60] + ")")); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:160] or "?"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
# TM 골 순서 정정: 2015-08-08 캔자스시티전 22분 — TM은 브래들리 골(1-0)을 페일하버 PK(22분) 뒤에 적고 골 뒤 스코어가 어긋남.
# ESPN 해설 "Goal! Toronto FC 1, Sporting Kansas City 1. Michael Bradley ..."·경기 기사: 페일하버 PK(0-1) 뒤 브래들리 동점골 → 골 전 0-1.
EV_ORDER = {}
for gid, fx in EV_ORDER.items():
    evs = EVS[gid]; head = []
    for nm, after in fx:
        e = next(x for x in evs if x["scorer"] == nm and x not in head); e = dict(e); e["score_home_away_after"] = after; head.append(e)
    EVS[gid] = head + [x for x in evs if x["scorer"] not in [h["scorer"] for h in head]]
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue   # 브래들리 골·도움 칸 없는 경기(같은 분 골 순서가 뒤바뀐 TM 기록 2020-07-16 몬트리올전 등)는 건너뜀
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
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

# Transfermarkt에 브래들리 도움 행이 없는 도움(judgments.md 4절): (TM 경기 id, 분, 표시 분, 골 전 득점, 골 전 실점, 득점자)
# 2013-02-24 아탈란타 원정 71분 토로시디스 헤더 골(2-2 → 2-3): TM은 도움 페로타(Cross)로 적지만 ESPN keyEvent·해설('Assisted by Michael Bradley'),
#   calciopro.com 평점 기사('serve a Torosidis la palla del definitivo 3-2'), calcioblog.it 하이라이트 기사('sull'assist pregevole di Bradley') — ESPN 외 두 곳 확인 → 넣음.
# 2009-02-21 하노버 43분 마린 골은 넣지 않음(TM 'Solo run'·도움 없음, SPOX 'nach einem schönen Solo', DFB 데이터센터 도움 없음 — ESPN 단일).
ADD_A = []   # TM에 에레라 도움 행이 없는 도움(ESPN 단독 후보 3개는 judgments.md 4절 — 다른 출처 2곳 확인 못 해 넣지 않음)
for gid, mi, dm, gf, ga, scorer in ADD_A:
    raw_rows.append(("a", gid, mi, dm, gf, ga, 0, scorer))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "hhr.js") or "src/data/" + b not in TRACKED: continue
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
MAND = {}  # 경기 날짜별 직접 라벨(리가MX = 경기 날짜에 진행 중이던 단계의 정규리그 순위): (key, 날짜) -> lv
def mand(o, d, lv): MAND[(key(o), d)] = lv
exec(open(os.path.join(HERE, "man_hherrera.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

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
    if (k, d) in MAND:
        lv = MAND[(k, d)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(경기 날짜 단계)"] += 1
        ELO_LOG[(o, d)] = ("mand", e, lv); NEW_TS[(o, d)] = (e, lv)
        for s in seasons_for(cid, d):
            if (k, s) in TABLE:
                vals = {x for x in TABLE[(k, s)] if x[1].split(" (")[0].split("위")[0] == lv.split(" (")[0].split("위")[0] and x[1] != lv}
                if vals: TABLE_DIFF.append(("같은 팀×시즌 다른 라벨", o, s, lv, sorted(vals)))
        return e, lv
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
GC = rd("goals_check.csv")
ESPN_N = sum(1 for r in GC if "ESPN" in r["second_sources"])
WIKI_N = sum(1 for r in GC if "wiki" in r["second_sources"])
RSSSF_N = sum(1 for r in GC if "RSSSF" in r["second_sources"])
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], r["second_sources"][:80]) for r in GC if "분 1 차이" in r["grade"]]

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
VRE = re.compile(r"Herrera|에레라")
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
    if g["gameId"] in ("5050361", "4699930"): continue   # 톨루카 2025.7.20 캄페온 데 캄페오네스(TM 24/25)·2025.8.20 리그스컵(TM 2025): 계산기는 7월 1일 기준 2025-26
    if club_of(ldate(g)) not in CAL and ldate(g)[:7] != "2020-08" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"pachhr": "파추카", "porhhr": "포르투", "atmhhr": "아틀레티코 마드리드", "houhhr": "휴스턴 다이너모", "tolhhr": "톨루카"}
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
exec(open(os.path.join(HERE, "note_hherrera.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "pachhr", "porhhr", "atmhhr", "houhhr", "tolhhr", "MLS1", "MEX1", "MEXA", "POMX", "POME", "MXCA", "MXCC", "MXSC", "USMX", "MLSP", "SUC", "CDR", "ES1", "PO1", "POUS", "lcg", "lck", "SL", "mlp", "mlpsf", "mlpf", "ccc", "ccck", "cccsf", "cccf", "lg", "ecg", "eck", "ELQ", "POCP", "KLUB", "elk", "elf", "elsf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const HHR_E={J(E)};\nconst HHR_M={J(M)};\nconst HHR_NOTE={J(NOTE)};\n")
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
