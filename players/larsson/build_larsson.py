#!/usr/bin/env python3
"""헨리크 라르손 (Henrik Larsson, Transfermarkt 3514): raw/ -> larsson.json + players/larsson/hlr.js (판정 근거는 judgments.md)

  python3 players/larsson/build_larsson.py [--out <data 폴더>]   # 파일 쓰기(기본 players/larsson/hlr.js; 스크래치 검증 때 --out <복사본>/src/data)
  python3 players/larsson/build_larsson.py --debug               # Elo 출처 로그
  python3 players/larsson/build_larsson.py --stat                # 요약·판정·동료 대조
  python3 players/larsson/build_larsson.py --ties                # 합산 행

람 build 스크립트(같은 수집 형식)를 바탕으로 함. FotMob 대신 ESPN 경기 기록(raw/espn_events.csv)을 둘째 출처로 씀(라르손 시기 ESPN에는 도움자 없음).
순위 라벨이 있는 행의 Elo는 tools/league_rank_apply.py 의 parse()/value()(승점 모형 포함)로 라벨에서 계산(직접 숫자를 넣지 않음).
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값(스크래치 복사본에서는 SOC_ROOT=<복사본>).
보조: assist_checks.py(도움 판정 근거), man_elo.py(순위표 밖 상대 라벨), note_larsson.py(설명).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "hlr.js")
OUT_JSON = os.path.join(HERE, "larsson.json")
ME = "3514"
ME_KO = "헨리크 라르손"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---------------------------------------------------------------- 경기 범위
# 2220112 1992.7.5 인터토토컵 브뢴뷔전(4-3, 라르손 4골): Transfermarkt 리포트에 골 순서만 있고 골 분이 모두 0(없음), 다른 경기 단위 출처도 못 찾음
#   → 사용자 결정(2026-12-02): 라울 선례(출전·득점·골 순서가 확인되면 시각을 추정해 넣음, 2012.8.10 알아라비전 30분 추정)에 따라 넣음.
#     골 7개(라르손 4골 뒤 브뢴뷔 3골)를 90분에 고르게 나눈 추정 시각 11·22·34·45·56·68·79분.
EXCLUDE_GAMES = {}
EST_MIN = {"2220112": [11, 22, 34, 45, 56, 68, 79]}
GAMES = [g for g in rd("tm_games.csv") if g["gameId"] not in EXCLUDE_GAMES]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
for gid, ms in EST_MIN.items():
    assert len(EVS[gid]) == len(ms)
    for e, m in zip(EVS[gid], ms): e["minute"] = str(m)
ESP = collections.defaultdict(list)
def emin(m):
    m = m.replace("'", "").strip()
    if not m: return -99, None
    if "+" in m:
        x, y = m.split("+"); return int(x) + int(y), int(x)
    return int(m), None
for r in rd("espn_events.csv"):
    r["sq_assist"] = r["lars_assister"]
    r["sq_scorer"] = "1" if (r["lars_scorer"] == "1" and r["own_goal"] != "1") else "0"
    r["m"], r["mbase"] = emin(r["minute"])
    ESP[r["tm_gameId"]].append(r)

# ---------------------------------------------------------------- 날짜
# Transfermarkt API 시각을 경기장 시간대로 바꾼 현지 날짜(date_local). 자정 자리표시(22~23시 UTC) 108경기는 Transfermarkt 표시 날짜와 같음.
DATE_FIX = {"55666": ("2007-01-21", "Transfermarkt API 2007.1.20은 오류: 아스널-맨유 프리미어리그는 2007.1.21(일) — 긱스·스콜스·호날두·루니 자료와 같음"),
            "55693": ("2007-02-04", "Transfermarkt API 2007.2.3은 오류: 토트넘-맨유 프리미어리그는 2007.2.4(일) — 긱스·박지성·스콜스·호날두·루니 자료와 같음"),
            "3828600": ("2002-02-09", "Transfermarkt 2002.6.8(시즌 끝난 뒤)은 오류: 영어 위키백과 2001-02 셀틱 시즌 문서·BBC 경기 기사(1808229) 2002.2.9 셀틱 5-0 던펌린, 라르손 12·32·43분")}
LD = {gid: DATE_FIX[gid][0] if gid in DATE_FIX else g["date_local"] for gid, g in G.items()}
def ldate(g): return LD[g["gameId"]]
def opp(g): return re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()

GAP = "2014-08-01"

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"NL1", "SC1", "SCPM", "ES1", "GB1", "SE1"}   # SCPM = 스코틀랜드 리그 스플릿 뒤 경기(리그)
CUPS = {"NLP", "SCP", "SFA", "CDR", "FAC", "SEC"}   # KNVB컵·스코틀랜드 리그컵(비두카 자료 같음)·스코틀랜드컵·코파 델 레이·FA컵·스벤스카컵
SUPER = {"NLSC", "SES", "SUC"}   # 요한 크라위프 스할·스웨덴 슈퍼컵·수페르코파 = 국내컵 결승 비중

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in ("ITC", "UEQ", "ELQ"): return "elq"   # 옛 인터토토컵 조별(엘베르·네드베드 선례)·UEFA컵 예선·유로파 예선
    if cid == "EPP":   # 컵위너스컵: 유로파 토너먼트(준결승·결승 가중) — 네드베드 선례
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"   # UEFA컵 1라운드(2009년 이전) = 유로파 예선 비중
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"   # 2라운드·3라운드·32강·16강·8강
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or (cid == "FAC" and r.startswith("sixth")): return "dk"
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def rnd_of(g): return g["round"]

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산
def tie_rule(cid, d, rnd):
    if cid in ("CL", "UEFA", "CLQ", "UEQ", "ELQ", "EPP"): return (1, 1)   # UEFA 대회: 원정 다득점·연장(모두 2021 전)
    if cid == "CDR": return (1, 1)   # 코파 델 레이 두 경기 라운드 2018-19까지 원정 다득점·연장
    if cid == "SUC": return (1, 1)   # 두 경기 수페르코파: 원정 다득점·연장(호날두 자료 선례)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

EXTRA_LEG = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    mm = re.match(r"^(\d+) \S+ [HA] (\d+)-(\d+) \(club-opp\)", r["other_leg"])
    if mm: EXTRA_LEG[r["gameId"]] = (int(mm.group(2)), int(mm.group(3)))
def other_leg(gid):
    m = MI[gid]; oid = m["other_leg_id"]; club = G[gid]["clubId"]
    if oid in MI:
        o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
        sys.exit("다른 차전 편 판정 실패 " + gid)
    if gid in EXTRA_LEG: return EXTRA_LEG[gid]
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

# ---------------------------------------------------------------- 추가 경기(Transfermarkt에 없는 경기, 경기 단위 출처 2곳)
# 1999.1.23 스코틀랜드컵 3라운드 셀틱 3-1 에어드리어니언스(셀틱 파크): 영어 위키백과 1998-99 셀틱 시즌 문서(라르손 3분) + thecelticwiki 경기 문서(Larsson 3, Stewart 49 o.g., O'Donnell 51).
#   Transfermarkt 선수 경기 목록에 이 경기가 없음(1999.1.3~1.31 사이 셀틱 경기 없음). 출전 분 자료 없음 → 90분 추정.
EXTRA_M = [["1999-01-23", "Airdrieonians FC", "dc", 90, 1]]
EXTRA_E = [("g", "1999-01-23", "Airdrieonians FC", "dc", 3, 0, 0, 1, 0, 0)]   # (type, date, opp, comp, min, gf, ga, ko, pk, note)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), int(g["playedMinutes"])])
M += EXTRA_M
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0

def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal"

A_CHECK = {}; ADD_A = []
def a_key(gid, minute): return f"{gid}|{minute}"
exec(open(os.path.join(HERE, "assist_checks.py"), encoding="utf-8").read())

def es_min_match(f, tm_min_str, tol=2):
    a = mins(tm_min_str)[0]
    if abs(a - f["m"]) <= tol: return True
    base = int(tm_min_str.split("+")[0]) if "+" in tm_min_str else None
    return base is not None and f["mbase"] is None and f["m"] == base
def es_assist(gid, e):
    return any(f["sq_assist"] == "1" and es_min_match(f, e["minute"]) for f in ESP.get(gid, []))

def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = a_key(gid, e["minute"])
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if t == "Shot on goal": return A_CHECK[k][1] if k in A_CHECK and not A_CHECK[k][0] else ("슈팅 리바운드('Shot on goal')" if k not in A_CHECK else None)
    if t == "Deflected": return "굴절"
    if d < GAP:
        if k in A_CHECK and not A_CHECK[k][0]: return A_CHECK[k][1]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 전 TM" + (" + 기사" if k in A_CHECK else " 단독") + (" (유형 빈칸)" if not t else "")))
        return None
    sys.exit("2014.8 이후 도움 없음이어야 함")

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
        if e["scorer_id"] == ME and e["assist_id"] == ME:
            judg.append(("도움 아님(본인 PK 골의 본인 도움 표기)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        if e["scorer_id"] == ME and is_og(e):
            judg.append(("라르손 자책골(골 아님)", ldate(g), opp(g), e["minute"])); continue
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if mi == 0: sys.exit("골 분 없음 " + gid)
        if is_a:
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["goal_desc"] == "Penalty" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))

ES_ONLY = []
for gid, fs in ESP.items():
    if gid not in G: continue
    for f in fs:
        if f["sq_scorer"] == "1":
            if not any(e["scorer_id"] == ME and es_min_match(f, e["minute"], 3) for e in EVS.get(gid, [])):
                ES_ONLY.append(("골", ldate(G[gid]), gid, f["minute"], f["scorer"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

SCORE_MISMATCH = []
for gid, evs in EVS.items():
    if gid not in G: continue
    h = sum(1 for e in evs if e["side"][0] == "h"); a = sum(1 for e in evs if e["side"][0] == "a")
    fh, fa = map(int, MI[gid]["final"].split("-"))
    if (h, a) != (fh, fa) and G[gid]["gameState"] != "penalty_shootout": SCORE_MISMATCH.append((gid, ldate(G[gid]), (h, a), (fh, fa)))

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
MANUAL_ALIAS = {}
def key(n):
    k = norm(n); k = MANUAL_ALIAS.get(k, k)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 내 자료만 쓴 팀×시즌은 건너뜀(다른 선수와 같이 쓴 행은 그대로, 오스카 선례)
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "hlr.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
for b in ("havertz/khv.js", "hasselbaink/jfh.js", "kuyt/dku.js", "grealish/jgr.js"):   # 같은 라운드 다른 심판 자료(아직 src/data에 없음): 대조만
    fn = os.path.join(os.path.dirname(HERE), b)
    if os.path.exists(fn) and "--no-peers" not in sys.argv:
        try:
            P, oe, om = load_js(fn); OTHERS["peer:" + b] = (oe, om)
        except Exception: pass
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    if b.startswith("peer:"): continue   # 동료 심판 자료는 값 출처로 쓰지 않음(대조만)
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "football", "united", "city", "real", "sporting", "athletic", "rangers", "town", "county", "albion", "rovers",
        "milan", "inter", "madrid", "cd", "ud", "rcd", "sv", "as", "ss", "fk", "vfl", "bv", "if", "ifk", "bk", "ff", "hotspur", "villa", "aston", "manchester", "dundee", "hapoel", "vitoria",
        "royal", "stade", "olympique", "borussia", "werder", "dinamo", "dynamo", "saint", "st", "hearts", "heart", "midlothian", "partick", "ross", "inverness", "caledonian", "thistle", "rapid",
        "psv", "sarajevo", "vienna", "wien", "barcelona", "espanyol", "sevilla", "betis", "deportivo", "atletico", "celta", "mallorca", "valencia", "zaragoza", "racing", "santander", "real", "sociedad",
        "gaib", "trans", "johnstone", "mirren", "kilmarnock", "aberdeen", "motherwell", "hibernian", "dunfermline", "livingston", "falkirk"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
def same_team(a, b): return key(a) == key(b) or bool(toks(a) & toks(b))
def same_match(o, d, cid):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)] or [(b, x) for b, x in BYDATE.get(d, []) if same_team(x[1], o)]
    return cand, {(x[2], x[12]) for b, x in cand}

# ---------------------------------------------------------------- 순위 라벨 → Elo (tools/league_rank_apply.py)
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools")); import league_points as PTS
def lv_value(lv, d, o=None):
    m_ = re.match(r"^(\S+(?: \S+)?) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
    if m_:
        cal = m_.group(4) is None; y = int(m_.group(3)) + (0 if cal else 1)
        return int(round(_LRA["base"](_LRA["KO"][m_.group(1)], int(m_.group(2)), y, cal)))
    p = _LRA["parse"](lv, d)
    if not p: sys.exit("라벨 해석 실패 " + lv)
    v = _LRA["value"](*p)
    if v is None: sys.exit("라벨 값 없음 " + lv)
    if o is not None:
        b_, sd_ = _LRA["base"](p[0], p[1], p[2], p[3]), _LRA["sd"](p[0], p[1])
        if p[1] == 1 and p[0] in _LRA["BIG"]:
            vp = PTS.value(lv, o, b_, sd_, _LRA["cv"])
        else:
            vp = PTS.value_other(lv, o, p[0], p[1], b_, sd_, _LRA["cv"])
        if vp is not None: v = vp
    return v
MAP_NEED = {}; MAP_EXIST = {}
def map_check(lv, o, existing=False):
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: return
    E_ = PTS.O["seasons"].get(mm.group(1))
    if not E_ or "skip" in E_ or E_.get("ongoing") or "tables" not in E_: return
    if PTS.other_score(lv, o) is not None: return
    rk = int(mm.group(2)); R = E_["tables"][0]["rows"]
    (MAP_EXIST if existing else MAP_NEED)[(mm.group(1), o)] = (R[rk - 1][0] if rk <= len(R) else "?", rk - 1)

RANKS = collections.defaultdict(dict)
with open(os.path.join(RAW, "ranks.txt"), encoding="utf-8") as f:
    for line in f:
        p = line.rstrip("\n").split("|")
        if len(p) < 5 or p[0] == "league" or p[0].startswith("#"): continue
        RANKS[(p[0], p[1].split(" ")[0])][key(p[4])] = (int(p[2]), int(p[3]), p[4], p[1])

EU_LG = {"NL1": "에레디비시", "ES1": "라리가", "GB1": "프리미어리그"}
def make_label(lg, season, v):
    r, n, nm, sraw = v
    if lg in EU_LG:
        pre = EU_LG[lg]; n0 = _LRA["ERA"]["teams"](pre, int(season[:4]) + 1)
        return f"{pre} {season} {r}위" + (f"/{n}팀" if n != n0 else "")
    if lg == "NL2": return f"에이르스터 디비시(네덜란드 2부) {season} {r}위/{n}팀 (Eerste Divisie)"
    if lg == "SC1": return f"스코틀랜드 1부 {season} {r}위/{n}팀 ({'Scottish Premier Division' if season <= '1997-98' else 'Scottish Premier League'})"
    if lg == "SC2": return f"스코틀랜드 2부 {season} {r}위/{n}팀 (Scottish First Division, 리그 수준 추정)"
    if lg == "SC3": return f"스코틀랜드 3부 {season} {r}위/{n}팀 (Scottish Second Division, 리그 수준 추정)"
    if lg == "SE1": return f"스웨덴 1부 {season} {r}위/{n}팀 (Allsvenskan)"
    if lg == "SE2": return f"스웨덴 2부 {season} {r}위/{n}팀 (Superettan)"
    if lg == "A1": return f"오스트리아 분데스리가 {season} {r}위/{n}팀 (Austrian Bundesliga)"
    if lg == "PO1": return f"포르투갈 1부 {season} {r}위"
    if lg == "RU1": return f"러시아 1부 {season} {r}위/{n}팀 (Russian Top Division)"
    if lg == "ISR1": return f"이스라엘 1부 {season} {r}위/{n}팀 (Ligat ha'Al)"
    if lg == "WAL1": return f"웨일스 1부 {season} {r}위/{n}팀 (League of Wales)"
    if lg == "FI1": return f"핀란드 1부 {season} {r}위/{n}팀 (Veikkausliiga)"
    if lg == "LI1": return f"리투아니아 1부 {season} {r}위/{n}팀 (A Lyga)"
    if lg == "UNG1": return f"헝가리 1부 {season} {r}위/{n}팀 (Nemzeti Bajnokság I)"
    if lg == "EST1": return f"에스토니아 1부 {season} {r}위/{n}팀 (Meistriliiga)"
    if lg == "IR1": return f"아일랜드 1부 {season} {r}위/{n}팀 (League of Ireland Premier Division)"
    if lg == "ARM1": return f"아르메니아 1부 {season} {r}위/{n}팀 (Armenian Premier League)"
    if lg == "BOS1": return f"보스니아 헤르체고비나 1부 {season} {r}위/{n}팀 (Premier League of Bosnia and Herzegovina)"
    if lg == "DK1": return f"덴마크 1부 {season} {r}위/{n}팀 (Superligaen)"
    return None

# 라르손 팀 시즌: 셀틱 7월 10일 기준(7월 하순 리그 개막·챔스 예선 = 새 시즌, 나카무라 셀틱 선례), 헬싱보리 달력 연도, 나머지 8월 1일.
def season_of(d, club_id):
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10])
    if club_id == "699": return str(y)
    if club_id == "371": s_ = y if (m > 7 or (m == 7 and dd >= 10)) else y - 1
    else: s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def eu_season(d):   # 유럽식(8월 1일) 시즌
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
CAL_LG = {"SE1", "SE2", "FI1", "LI1", "EST1", "IR1", "ARM1", "RU1"}
def seasons_for(cid, d, o, g):
    s = season_of(d, g["clubId"])
    if g["clubId"] == "699": return [s, eu_season(d)]   # 헬싱보리 유럽 대회 상대(유럽식 리그)는 그 날짜의 유럽식 시즌
    return [s, d[:4]]   # 달력 연도 리그 상대
def lg_cands(cid, d, o, g):
    out = []
    for s in seasons_for(cid, d, o, g):
        for lg in ("NL1", "NL2", "SC1", "SC2", "SC3", "ES1", "GB1", "SE1", "SE2", "A1", "PO1", "RU1", "ISR1", "WAL1", "FI1", "LI1", "UNG1", "EST1", "IR1", "ARM1", "BOS1", "DK1"):
            if (lg in CAL_LG) == bool(re.match(r"^\d{4}$", s)): out.append((lg, s))
    return out

# Transfermarkt 순위표 순서가 틀린 시즌이 있어(v1.157 경고; 예: 스코틀랜드 2001-02는 TM이 애버딘 3위·리빙스턴 4위로 적었지만 최종 순위는 리빙스턴 3위·애버딘 4위),
# 승점 표(elo/league_points_other.json, 위키백과·RSSSF 대조)가 있는 시즌은 그 표의 순위를 씀.
RANK_FIX = []
PT_ALIAS = {"psv eindhoven": "psv", "az alkmaar": "az", "vitoria guimaraes": "vitoria de guimaraes", "mika ashtarak": "mika", "fc wacker innsbruck": "tirol innsbruck"}
def _pn(n):
    n = norm(n); n = PT_ALIAS.get(n, n)
    return {t for t in n.split() if t not in ("fc", "sc", "if", "ff", "bk", "sk", "ifk", "afc", "cf", "athletic", "city")} or set(n.split())
def fix_rank(lg, s, v, o):
    r, n, nm, sraw = v
    lv0 = make_label(lg, s, v)
    if not lv0: return v
    head = re.sub(r" \d+위.*$", "", lv0.split(" (")[0])
    E_ = PTS.O["seasons"].get(head)
    if not E_ or "tables" not in E_: return v
    rows = E_["tables"][0]["rows"]
    on = _pn(o)
    hits = [i for i, row in enumerate(rows) if _pn(row[0]) == on] or [i for i, row in enumerate(rows) if _pn(row[0]) & on and len(_pn(row[0]) & on) == len(on)]
    if len(hits) != 1: return v
    if hits[0] + 1 != r: RANK_FIX.append((head, o, r, hits[0] + 1, rows[hits[0]][0]))
    return (hits[0] + 1, len(rows) if lg not in EU_LG else n, nm, sraw)

MAN = {}
def man(o, s, lv): MAN[(key(o), s)] = lv
FORCE = {}
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []

def opp_elo(o, d, cid, g):
    if g is not None and g["gameId"] in FORCE:
        lv = FORCE[g["gameId"]]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("force", e, lv); return e, lv
    cand, vals = same_match(o, d, cid)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    seasons = seasons_for(cid, d, o, g)
    for s in seasons:
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o, existing=True)
            return e, lv
    for s in seasons:
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    for lg, s in lg_cands(cid, d, o, g):
        t = RANKS.get((lg, s), {})
        if k in t:
            lv = make_label(lg, s, fix_rank(lg, s, t[k], o))
            if lv:
                e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["순위표 → 라벨"] += 1
                ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    MISS.append((o, d, cid, tuple(seasons))); return 0, "?"

exec(open(os.path.join(HERE, "man_elo.py"), encoding="utf-8").read())

E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, cid, g)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout", "golden_goal") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
FAKE_CELTIC = {"clubId": "371", "gameId": "x"}
for typ, d, o, comp, mi, gf, ga, ko, pk, note in EXTRA_E:
    elo, lv = opp_elo(o, d, "SFA", FAKE_CELTIC)
    E.append([typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, 0, lv, note])

E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

# Transfermarkt 덴마크 1991-92 표는 가을·봄을 합친 승점 순(브뢴뷔 4위)이라 공식 최종 순위와 다름:
# 영어 위키백과 1991–92 Danish Superliga 봄 결승 라운드 최종 순위 브뢴뷔 7위(10팀 중, 8위까지 결승 라운드).
LV_FIX = {"덴마크 1부 1991-92 4위/10팀 (Superligaen)": "덴마크 1부 1991-92 7위/10팀 (Superligaen, 봄 결승 라운드 뒤 최종 순위)"}
for r in E:
    if r[12] in LV_FIX: r[12] = LV_FIX[r[12]]
if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14])
    print([(r[9], r[1], r[4], r[10], r[11]) for r in E if r[4] > 90])
    sys.exit(0)

# ---------------------------------------------------------------- ESPN 골 대조
FM_CMP = []
for gid, evs in EVS.items():
    if gid not in G or gid not in ESP: continue
    tm = [e for e in evs if e["scorer_id"] == ME and not is_og(e)]
    fm = [r for r in ESP[gid] if r["sq_scorer"] == "1"]
    if len(tm) != len(fm):
        FM_CMP.append(("골 수 다름", gid, ldate(G[gid]), [x["minute"] for x in tm], [x["minute"] for x in fm])); continue
    for t, f in zip(sorted(tm, key=lambda x: mins(x["minute"])[0]), sorted(fm, key=lambda x: x["m"])):
        tp = t["goal_desc"] == "Penalty"; fp = f["penalty"] == "1"
        if tp != fp or not es_min_match(f, t["minute"], 1): FM_CMP.append(("다름", gid, ldate(G[gid]), t["minute"], t["goal_desc"], f["minute"], f["type"]))
FM_N = sum(1 for gid in EVS if gid in G and gid in ESP and any(e["scorer_id"] == ME and not is_og(e) for e in EVS[gid]))
FM_G = sum(1 for gid in EVS if gid in G and gid in ESP for e in EVS[gid] if e["scorer_id"] == ME and not is_og(e))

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
MDATES = {m[0] for m in M}
CROSS = []
JRE = re.compile(r"Henrik Larsson", re.I)
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "a" and JRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(라르손 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("라르손 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
    for r in E:
        for x in oe:
            if x[9] == r[9] and same_team(x[1], r[1]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회", "단판"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], dd))
                break
    for m in M:
        for mm in om:
            if mm[0] == m[0] and same_team(mm[1], m[1]) and mm[2] != m[2]:
                CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[1], mm[2], m[2]))
    for x in oe:   # 같은 날 같은 상대인데 다른 날짜로 적힌 경기(날짜 하루 차이) 찾기
        pass
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 라르손 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
# 동료 출전 행 날짜 대조(같은 상대·하루 차이)
import datetime as _dt
for b, (oe, om) in OTHERS.items():
    od = collections.defaultdict(list)
    for mm in om: od[mm[0]].append(mm)
    for m in M:
        dd = _dt.date.fromisoformat(m[0])
        for k_ in (-1, 1):
            d2 = (dd + _dt.timedelta(days=k_)).isoformat()
            for mm in od.get(d2, []):
                if key(mm[1]) == key(m[1]) and not any(key(x[1]) == key(m[1]) for x in od.get(m[0], [])):
                    CROSS.append(("같은 경기 날짜 하루 차이?", b, m[0], d2, m[1]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

# ---------------------------------------------------------------- 클럽·시즌
STINTS = [("헬싱보리", "1993-11-01"), ("페예노르트", "1997-07-25"), ("셀틱", "2004-07-01"), ("바르셀로나", "2006-07-01"), ("헬싱보리", "2007-01-01"), ("맨체스터 유나이티드", "2007-03-12"), ("헬싱보리", "9999")]
TM_CLUB = {"699": "헬싱보리", "234": "페예노르트", "371": "셀틱", "131": "바르셀로나", "985": "맨체스터 유나이티드"}
def stint(d):
    for n, u in STINTS:
        if d < u: return n
for g in GAMES:
    if stint(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + ldate(g))
ORDER = ["헬싱보리", "페예노르트", "셀틱", "바르셀로나", "맨체스터 유나이티드"]
ST = collections.OrderedDict((n, [0, 0, 0, 0]) for n in ORDER)
for m in M: ST[stint(m[0])][0] += 1; ST[stint(m[0])][3] += m[3]
for r in E: ST[stint(r[9])][1 if r[0] == "g" else 2] += 1
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
def c3(v): return f"{v[0]}·{v[1]}·{v[2]}"
EXJ = [j for j in judg if j[0] == "도움 제외"]
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for k, v in ST.items(): print(k, v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), TM_A)
    for j in judg: print(j)
    import collections as _c; print(_c.Counter(a[4] for a in A_STATUS))
    print("ESPN only", ES_ONLY)
    for c in CROSS: print(c)
    print("ESPN", FM_N, FM_G, FM_CMP)
    print("SCORE_MISMATCH", SCORE_MISMATCH)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    for x in sorted(set(RANK_FIX)): print("RANK_FIX", x)
    for k, v in sorted(MAP_EXIST.items()): print("MAP_EXIST(기존 팀-시즌, 요청 안 함)", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_larsson.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "csa", "lib", "elk", "elq", "cwc", "acl", "mlp", "lcg", "lck"]:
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
    gl = sorted([r for r in rs if r[0] == "g"], key=lambda r: r[4])
    for a, b in zip(gl, gl[1:]):
        if b[4] > a[4] and (b[5], b[6]) <= (a[5], a[6]) and b[5] <= a[5]: problems.append(("스코어 역순", d, a[4], b[4]))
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const HLR_E={J(E)};\nconst HLR_M={J(M)};\nconst HLR_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS, "espn_only": ES_ONLY,
               "cross_check": CROSS, "espn_goal_diffs": FM_CMP, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "date_fixes": DATE_FIX, "excluded_games": EXCLUDE_GAMES,
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
