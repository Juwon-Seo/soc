#!/usr/bin/env python3
"""페르난도 이에로 (Fernando Hierro, Transfermarkt 7513): raw/ -> hierro.json + players/hierro/fhi.js (판정 근거는 judgments.md)

  python3 players/hierro/build_hierro.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/hierro/build_hierro.py --debug | --stat | --ties

마케렐레 build 스크립트(같은 수집기 raw 형식)를 이에로에 맞춰 고친 것. FotMob 없음 — 골은 StatMuse(리그)·위키백과 시즌 경기 상자·ABC·QFA·
RSSSF·ESPN(2001-02부터)과 대조, 도움은 Transfermarkt 경기 기록(2014.8 이전 선례). 순위 라벨 행의 Elo는 tools/league_rank_apply.py로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "fhi.js")
OUT_JSON = os.path.join(HERE, "hierro.json")
ME = "7513"
ME_KO = "페르난도 이에로"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# TM 날짜 중 고친 것(judgments.md 2절). 나머지는 TM(StatMuse 대조 같음, 같은 경기 등록 선수 자료 3,653행 같음)
DATE_FIX = {"2348888": "1994-01-08",  # 바르셀로나 5-0 레알(호마리우 해트트릭): TM 1994.1.9(자정 자리값) → 1994.1.8 토요일(FC 바르셀로나 구단 기사·StatMuse 경기 기록 1-8-1994)
            "2347579": "1992-10-24",  # 레알 2-0 아틀레틱: TM 1992.10.23(자정 자리값, 금요일) → 1992.10.24(아틀레틱 구단 경기 목록 24/10/1992 20:00, 영어 위키백과 시즌 경기 상자)
            "1068049": "1992-04-01",  # UEFA컵 준결승 1차전 토리노전: TM 1992.3.31(화) → 1992.4.1(수) 21:00(영어 위키백과 대회 문서 경기 상자·UEFA 경기 보고서 링크, 시즌 경기 상자)
            # 1990~1992년 10월 리그 경기: TM 시각 13:00 UTC 자리값이 하루 이름. StatMuse 경기 기록이 있는 3경기(1991.10.6·10.27·1992.10.3) 모두 하루 뒤,
            # 영어 위키백과 시즌 경기 상자도 하루 뒤(다른 달에는 위키 상자가 TM보다 하루 이른데 10월만 거꾸로) → 위키 상자 날짜로 고침
            "2346783": "1990-10-07", "2346798": "1990-10-14", "2346821": "1990-10-28",
            "2347170": "1991-10-06", "2347196": "1991-10-27", "2347549": "1992-10-03",   # StatMuse 같은 날짜
            "2347180": "1991-10-19",  # 엘 클라시코 1-1(쿠만 PK): 위키 상자·검색된 경기 기록 1991.10.19 토요일
            "2347568": "1992-10-08", "2347570": "1992-10-18"}
MIN_FIX = {}    # 출전 분 고침 없음(퇴장 4경기·골든골 1경기는 TM = 경기 JSON)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "GB1"}
CUPS = {"CDR", "FAC", "CGB"}   # 코파 델 레이·FA컵·리그컵
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth"): return "dk"   # FA컵 6라운드 = 8강
        return "dc"
    if cid in ("SUC", "USC"): return "df"                    # 수페르코파(두 경기)·UEFA 슈퍼컵 = 국내컵 결승 비중
    if cid in ("WEPO", "KLUB"): return "cwc"                  # 인터콘티넨털컵·클럽 월드 챔피언십 2000(라울 선례)
    if cid == "EPL":                                          # 유러피언컵(1991년 이전 전부 토너먼트): 1라운드 = 챔스 예선 비중, 2라운드 = 16강(말디니 선례)
        if r.startswith("first round"): return "clq"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EPP":                                          # 컵위너스컵: 피구·바티스투타·칸나바로 선례(유로파 비중)
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CL":
        if r.startswith("group"): return "clg"                # 1999-2003 2차 조별 포함
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"          # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                          # 2·3라운드·16강·8강
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return 0
    if "leg" in r: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "UEFA", "EPL", "EPP"): return (1, 1)   # UEFA 대회: 원정 다득점(연장 포함)
    if cid in ("CDR", "SUC"): return (1, 1)           # 코파 델 레이·수페르코파(2018-19까지 원정 다득점·연장, 비야·이니에스타 선례)
    if cid == "CGB": return (1, 1)                    # 잉글랜드 리그컵 준결승(2017-18까지)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    t = TIES.get(gid)
    club = G[gid]["clubId"]
    if t:
        oid = t["other_leg_id"]
        if oid in MI:
            o = MI[oid]; fh, fa = map(int, re.match(r"(\d+)-(\d+)", o["final"]).groups())
            if o["home_id"] == club: return (fh, fa)
            if o["away_id"] == club: return (fa, fh)
    if t and re.fullmatch(r"(\d+)-\1", t["other_leg_score"].strip()):   # 다른 차전 JSON 없음, 무승부 스코어(방향 무관): 2003.1.14 테라사 1차전 3-3
        v = int(t["other_leg_score"].split("-")[0]); return (v, v)
    x = TIES_X.get(gid)
    if x:
        m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd: return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("vllfhi", "1989-07-01"), ("rmfhi", "2003-07-01"), ("rayfhi", "2004-07-01"), ("bolfhi", None)]
TM_CLUB = {"366": "vllfhi", "418": "rmfhi", "355": "bolfhi"}
CAL = set()
JUL10 = set()   # 모든 클럽 8월 1일 기준(7월 공식 경기 없음)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if club_of(d) in JUL10: s_ = y if d[5:] >= "07-10" else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d): return d[:4] if club_of(d) in CAL else eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# Transfermarkt에 없는 출전(judgments.md 1절). [날짜, 상대, 대회, 분, 추정 여부]
EXTRA_M = [
    # 바야돌리드 코파 델 레이: ABC 경기 기사 선발 명단(교체 시각 포함)에 'F. Hierro'/'Hierro'(1988-89 형 마놀로는 베티스 소속)
    ["1987-11-11", "CA Osasuna", "dc", 90, 0],          # 4라운드 1차전 홈 0-0, 풀타임
    ["1987-12-02", "CA Osasuna", "dc", 120, 0],         # 4라운드 2차전 원정 1-1 연장(승부차기 탈락), 풀타임
    ["1989-01-22", "Real Zaragoza", "dc", 90, 0],       # 32강 1차전 원정 1-0 승
    ["1989-02-15", "Athletic Bilbao", "dc", 90, 0],     # 16강 1차전 원정 1-1 (TM 4067603 '명단 제외'·날짜 2.16)
    ["1989-02-22", "Athletic Bilbao", "dc", 85, 0],     # 16강 2차전 홈 3-1, 85분 교체(알비스)
    ["1989-03-19", "Cádiz CF", "dk", 90, 0],            # 8강 1차전 홈 2-1
    ["1989-06-14", "Deportivo de La Coruña", "dsf", 120, 0],  # 준결승 2차전 홈 2-0 연장, 풀타임
    # 레알 마드리드 코파 이베로아메리카나 1994 1차전 홈 3-1 보카 주니어스: ABC 1994.5.20 선발 명단·35분 직접 프리킥 골
    ["1994-05-19", "CA Boca Juniors", "df", 90, 0],
    # 볼턴 2004.8.25 사우샘프턴 원정 2-1: ESPN 경기 기록·foot-direct 교체 기록 90분 투입(H. 페데르센 대신), 영어·스페인어 위키백과 리그 29경기
    ["2004-08-25", "Southampton FC", "lg", 1, 0],
    # 알라이얀 2003-04: 출전 명단 출처 없음 — 골 경기(QFA 공식 경기 기록·RSSSF 득점자)만, 90분 추정
    ["2003-11-07", "Al-Sailiya SC", "lg", 90, 1],
    ["2003-11-14", "Al-Arabi SC", "lg", 90, 1],
    ["2004-01-30", "Al-Shamal SC", "lg", 90, 1],
    ["2004-04-29", "Umm Salal SC", "dc", 90, 1],
    ["2004-05-10", "Al-Ahli SC", "dk", 90, 1],
    ["2004-05-29", "Qatar SC", "df", 90, 1],
]
for x in EXTRA_M:
    M.append(x if x[4] else x[:4])
M.sort(key=lambda m: m[0])
# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# 골 시각: Transfermarkt 기본. 2005.5.7 찰턴전 PK 리바운드 골은 TM 90분, ESPN·StatMuse 90+1분(영어 위키백과 90+2) → 두 출처가 같은 90+1분
# 2002.3.24 사라고사전 첫 골: TM 38분, ESPN·StatMuse·영어 위키백과 14분 — 같은 골의 지단 도움 행(zid.js 38분)과 맞추려고 TM 그대로(judgments.md 3절, 사용자 확인 항목)
EV_MIN_FIX = {}
G_DROP = {}   # TM 골 중 빼는 것 없음

ESPN_A = {(r["tm_gameId"], r["tm_minute"]) for r in rd("espn_hierro_check.csv") if r["role"] == "assist" and r["result"].startswith("ESPN assister = Hierro")}
A_CHECK = {}    # 규칙으로 걸러짐: PK 유도 1(2001.12.8 피구), 상대 자책골 유도 1(2004.10.27 레들리 킹), 상대 골 칸 1(2001.5.13 에스파뇰 PK)
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(e['minute'])[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if t == "Handball (opponent)": return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if (gid, e["minute"]) in ESPN_A:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 도움(유형 " + (t or "빈칸") + ")")); return None
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 단독(유형 " + (t or "빈칸") + ") 선례대로 넣음")); return None
    sys.exit("2014.8 이후 판정 없는 도움 " + k)

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, e["minute"], e["scorer_id"]), e["minute"]))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), e["minute"], e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            if f"{gid}|{mins(e['minute'])[0]}" in G_DROP:
                judg.append(("골 제외", ldate(g), opp(g), e["minute"], G_DROP[f"{gid}|{mins(e['minute'])[0]}"])); continue
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

EXTRA_A = []   # ESPN 단독 도움 없음(ESPN은 이에로 도움을 하나도 적지 않음)
for gid, mi_, sc, why in EXTRA_A:
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}; done = False
    for e in EVS[gid]:
        sd = e["side"][0]; before = (cnt["h"], cnt["a"]); cnt[sd] += 1
        if mins(e["minute"])[0] == mi_ and norm(e["scorer"]) == norm(sc):
            gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
            raw_rows.append(("a", gid, mi_, 0, gf, ga, 0, e["scorer"])); done = True
            A_STATUS.append((ldate(g), gid, e["minute"], e["scorer"], "넣음: " + why))
    if not done: sys.exit("ESPN 단독 도움 골 못 찾음 " + gid)

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
DROPPED = collections.Counter(k.split("|")[0] for k in G_DROP)
for gid, g in G.items():
    if cnt_[(gid, "g")] + DROPPED[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "fhi.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("koeman", "zanetti", "xabialonso", "vidic"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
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
    if key(a) in KNOWN and key(b) in KNOWN: return False   # 서로 다른 두 팀(예: RCD Espanyol Barcelona / FC Barcelona)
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
exec(open(os.path.join(HERE, "man_hierro.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("USMX", "CCL", "MLS1", "POUS", "CAMC"): return [d[:4], eu(d)]   # MLS·북중미 대회 상대: 달력 연도 리그 먼저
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
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    MISS.append((o, d, cid, eu(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout", "golden_goal") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
# Transfermarkt에 없는 골(judgments.md 3절): (날짜, 상대, 대회, 단판, 분, 골 전 우리, 상대, PK, 표시 분, 시즌 키, 합산)
EXTRA_E = [
    ("1994-05-19", "CA Boca Juniors", "df", 0, 35, 0, 0, 0, 0, "1993-94/Clausura", [1, 1, 0, 0, 1, 1]),  # ABC 'Goles: 1-0, m. 35: Hierro, de golpe franco'
    ("2003-11-07", "Al-Sailiya SC", "lg", 0, 22, 1, 1, 0, 0, "2003-04", None),   # RSSSF 22분, QFA 득점 순서 1-1 뒤 2-1 골(전반 3-2와 맞음)
    ("2003-11-14", "Al-Arabi SC", "lg", 0, 90, 0, 1, 0, 0, "2003-04", None),     # RSSSF 90분, QFA 0-1 뒤 1-1 동점골
    ("2004-01-30", "Al-Shamal SC", "lg", 0, 2, 0, 0, 0, 0, "2003-04", None),     # RSSSF 2분, QFA 0-1
    ("2004-01-30", "Al-Shamal SC", "lg", 0, 34, 1, 0, 0, 0, "2003-04", None),    # RSSSF 34분, QFA 0-2(공식 기록 순서: 상대 첫 골보다 앞)
    ("2004-04-29", "Umm Salal SC", "dc", 1, 39, 0, 0, 0, 0, "2003-04", None),    # 에미르컵 2라운드, RSSSF 39·65분, QFA 0-1·0-2
    ("2004-04-29", "Umm Salal SC", "dc", 1, 65, 1, 0, 0, 0, "2003-04", None),
    ("2004-05-10", "Al-Ahli SC", "dk", 1, 25, 1, 1, 0, 0, "2003-04", None),      # 에미르컵 3라운드(8강), RSSSF 25·78분, QFA 1-1 뒤 2-1
    ("2004-05-10", "Al-Ahli SC", "dk", 1, 78, 3, 3, 0, 0, "2003-04", None),
    ("2004-05-29", "Qatar SC", "df", 1, 47, 1, 2, 0, 0, "2003-04", None),        # 에미르컵 결승, RSSSF 47분(QFA 1-2 뒤), ABC/EFE 결승 골
]
for d, o, comp, ko, mi, gf, ga, pk, dm, skey, tie in EXTRA_E:
    if (key(o), skey) in TABLE and (key(o), skey) not in MAN:
        (elo, lv), _ = collections.Counter(TABLE[(key(o), skey)]).most_common(1)[0]; ELO_SRC["기존 팀×시즌 값"] += 1
        if lv_value(lv, d, o) != elo: TABLE_DIFF.append((o, skey, elo, lv, lv_value(lv, d, o)))
    elif (key(o), skey) in MAN:
        lv = MAN[(key(o), skey)]; elo = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1; NEW_TS[(o, skey)] = (elo, lv)
    else:
        MISS.append((o, d, comp, skey)); elo, lv = 0, "?"
    ELO_LOG[(o, d)] = ("extra", elo, lv)
    row = ["g", o, elo, comp, mi, gf, ga, ko, pk, d, 0, dm, lv, 0]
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

# ---------------------------------------------------------------- ESPN 골 대조
ECHK = rd("espn_hierro_check.csv")
ESPN_N = sum(1 for r in ECHK if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Hierro"))
ESPN_DIFF = [(r["date_utc"], r["tm_minute"], r["espn_minute"], r["result"]) for r in ECHK if r["role"] == "goal" and not r["result"].startswith("ESPN scorer = Hierro")]
ESPN_MIN = []
for r in ECHK:
    if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Hierro") and r["espn_minute"]:
        em = r["espn_minute"].replace("'", "").replace("’", "")
        a = mins(r["tm_minute"])[0]; b = sum(int(x) for x in em.split("+"))
        if abs(a - b) > 2: ESPN_MIN.append((r["date_utc"], r["tm_minute"], r["espn_minute"]))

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
VRE = re.compile(r"Hierro|이에로")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(이에로 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("이에로 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 이에로 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
# 같은 상대·하루 차이 날짜(날짜 표기 차이 점검)
DATE_DIFF = []
import datetime as _dt
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
# 같은 날·같은 상대 출전 행이 있는데 상대 이름으로 같은 팀 판정이 안 된 경우는 SHARED에서 빠짐(참고용)

# ---------------------------------------------------------------- 클럽·시즌 점검
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if club_of(ldate(g)) not in CAL and ldate(g)[5:7] != "07" and "/" in g["season"] and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"vllfhi": ("레알 바야돌리드", "1987~1989"), "rmfhi": ("레알 마드리드", "1989~2003"), "rayfhi": ("알라이얀", "2003~2004"),
           "bolfhi": ("볼턴 원더러스", "2004~2005")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
_order = []
for m in M:
    if club_of(m[0]) not in _order: _order.append(club_of(m[0]))
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_ in _order]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("ESPN", ESPN_N, ESPN_DIFF, "ESPN_MIN", ESPN_MIN)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_hierro.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "cwc", "clg", "cl16", "clq"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const FHI_E={J(E)};\nconst FHI_M={J(M)};\nconst FHI_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "espn_goal_diffs": ESPN_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
