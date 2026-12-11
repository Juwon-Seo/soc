#!/usr/bin/env python3
"""디르크 카위트 (Dirk Kuyt, Transfermarkt 4010): raw/ -> kuyt.json + players/kuyt/dku.js (판정 근거는 judgments.md)

  python3 players/kuyt/build_kuyt.py [--out <data 폴더>]   # 파일 쓰기(기본 players/kuyt/dku.js; 스크래치 검증 때 --out <복사본>/src/data)
  python3 players/kuyt/build_kuyt.py --debug               # Elo 출처 로그
  python3 players/kuyt/build_kuyt.py --stat                # 요약·판정·동료 대조
  python3 players/kuyt/build_kuyt.py --ties                # 합산 행

람(lahm)·알렉산더아놀드 build 스크립트를 바탕으로 함(같은 수집 형식). FotMob(2026-11-30부터 401) 대신 ESPN·lfchistory.net·위키백과 시즌 문서로 대조.
순위 라벨이 있는 행의 Elo는 tools/league_rank_apply.py 의 parse()/value()(승점 모형 포함)로 라벨에서 계산(직접 숫자를 넣지 않음).
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값(스크래치 복사본에서는 SOC_ROOT=<복사본>).
보조: kuyt_manual.py(도움 판정·추가 경기·순위표 밖 라벨), note_kuyt.py(설명).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "dku.js")
OUT_JSON = os.path.join(HERE, "kuyt.json")
ME = "4010"
ME_KO = "디르크 카위트"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIESX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
ESPN_EV = collections.defaultdict(list)
for r in rd("espn_events.csv"): ESPN_EV[r["tm_gameId"]].append(r)
SECOND = {(r["tm_gameId"], r["event"], r["tm_minute"]): r for r in rd("second_source_status.csv")}

GAP = "2014-08-01"

exec(open(os.path.join(HERE, "kuyt_manual.py"), encoding="utf-8").read())   # DATE_FIX, MIN_EST, SEASON_FIX, A_CHECK, ADD_GAMES

def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g): return re.sub(r"\s*\(\s*-\s*\d{4}\)", "", re.sub(r"\s*\(\d{4}-\d{4}\)", "", g["opponent"])).strip()

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"NL1", "GB1", "TR1", "PONL"}   # 에레디비시 유럽 대항전 플레이오프 = 리그 비중(훈텔라르·수아레스·스네이더르 선례)
CUPS = {"NLP", "FAC", "CGB", "TRP"}
SUPER = {"NLSC", "TRS"}   # 요한 크라위프 실드·튀르키예 슈퍼컵 = 국내컵 결승 비중

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or (cid == "FAC" and r.startswith("sixth")): return "dk"
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"
    if cid == "UEFA":   # UEFA컵: 1라운드 = 유로파 예선 비중, 조별(2004-05~) elg, 2라운드·32강·16강·8강 elk, 준결승 elsf
        if r.startswith("first round"): return "elq"
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16") or r.startswith("round of 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def rnd_of(g): return g["round"] or MI.get(g["gameId"], {}).get("round", "")

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group") or "matchday" in r or re.match(r"^\d+$", r): return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산
def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "ELQ", "UEFA"): return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid == "CGB": return (1, 1)   # 리그컵 준결승: 2017-18까지 원정 다득점·연장
    if cid == "TRP": return (1, 1)   # 튀르키예컵: 2020-21까지 원정 다득점·연장(v1.152 확인, 판페르시 선례)
    if cid == "PONL": return (1, 1)  # 에레디비시 플레이오프: 원정 다득점·연장(훈텔라르 선례)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    g = G[gid]; m = MI[gid]; oid = m["other_leg_id"]; club = g["clubId"]
    if oid in MI:
        o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
        sys.exit("다른 차전 편 판정 실패 " + gid)
    if gid in TIESX:
        mm = re.search(r" (\d+)-(\d+) \(club-opp\)", TIESX[gid]["other_leg"])
        if mm: return (int(mm.group(1)), int(mm.group(2)))
    if m["other_leg_score"]:
        oh, oa = map(int, m["other_leg_score"].split("-"))
        return (oa, oh) if side_of(gid) == "h" else (oh, oa)   # 다른 차전은 홈·원정이 바뀜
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

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    mn = g["playedMinutes"]
    if mn == "":
        if g["gameId"] not in MIN_EST: sys.exit("출전 분 없음 " + g["gameId"])
        M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_EST[g["gameId"]], 1])
    else:
        M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), int(mn)])
for a in ADD_GAMES:
    M.append([a["date"], a["opp"], a["comp"], 90, 1])
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0

def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal"
def a_key(gid, minute): return f"{gid}|{minute}"
def espn_assist(gid, e):
    mi = mins(e["minute"])[0]
    for r in ESPN_EV.get(gid, []):
        if r["kuyt_assister"] == "1":
            try: em = eval(r["minute"].replace("'", ""))
            except Exception: continue
            if abs(em - mi) <= 2: return True
    return False

A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; k = a_key(gid, e["minute"])
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 전 TM" + (" (유형 빈칸)" if not t else ""))); return None
    if espn_assist(gid, e):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음"))
    return "2014.8 이후 단일 출처(판정 없음)"

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"]); cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and e["assist_id"] == ME:
            judg.append(("도움 아님(본인 PK 골의 본인 도움 표기)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        if e["scorer_id"] == ME and is_og(e):
            judg.append(("카위트 자책골(골 아님)", ldate(g), opp(g), e["minute"])); continue
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if is_a:
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["goal_desc"] == "Penalty" else 0
            if e["penalty"] == "1" and not pk and e["goal_desc"] != "Penalty rebound": sys.exit("PK 판정 확인 " + gid)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

# ESPN에만 카위트 득점/도움이 있는지(TM에 없는 것)
ESPN_ONLY = []
for gid, evs in ESPN_EV.items():
    if gid not in G: continue
    for r in evs:
        try: em = eval(r["minute"].replace("'", ""))
        except Exception: continue
        if r["kuyt_scorer"] == "1" and not any(e["scorer_id"] == ME and abs(mins(e["minute"])[0] - em) <= 3 for e in EVS[gid]):
            ESPN_ONLY.append(("골", ldate(G[gid]), gid, r["minute"]))
        if r["kuyt_assister"] == "1" and not any(e["assist_id"] == ME and abs(mins(e["minute"])[0] - em) <= 3 for e in EVS[gid]):
            ESPN_ONLY.append(("도움", ldate(G[gid]), gid, r["minute"], r["scorer"]))

# ---------------------------------------------------------------- 이름·기존 자료
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
NAME_ALIAS_N = {norm(a): norm(b) for a, b in NAME_ALIAS.items()}
def key(n):
    k = norm(n); k = NAME_ALIAS_N.get(k, k); return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 내 자료만 쓴 팀×시즌은 건너뜀(오스카 선례)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "dku.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PEERS = ("havertz/khv.js", "larsson/hlr.js", "hasselbaink/jfh.js", "grealish/jgr.js")
for b in PEERS:   # 같은 라운드 다른 심판 자료(아직 src/data에 없음): 대조만
    fn = os.path.join(os.path.dirname(HERE), b)
    if os.path.exists(fn) and "--no-peers" not in sys.argv:
        try:
            P, oe, om = load_js(fn); OTHERS["peer:" + b] = (oe, om)
        except Exception: pass
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    if b.startswith("peer:"): continue
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "futebol", "clube", "the", "afc", "football", "united", "city", "real", "sporting",
        "esporte", "ec", "foot", "ball", "atletico", "associacao", "calcio", "sport", "sociedade", "esportiva", "olympique", "cd", "ud", "rcd", "sv", "as", "ss",
        "athletic", "wanderers", "rangers", "town", "county", "albion", "rovers", "milan", "inter", "madrid", "fk", "vfl", "bv", "vfb", "tsv", "fsv", "spvgg",
        "hotspur", "palace", "villa", "ham", "manchester", "sheffield", "bristol", "birmingham", "nottingham", "queens", "park", "west", "aston",
        "borussia", "werder", "bayer", "eintracht", "hertha", "al", "crystal", "norwich", "swansea", "southampton", "stoke", "hull",
        "frankfurt", "munich", "munchen", "berlin", "hamburg", "stuttgart", "kickers", "04", "05", "07", "09", "red", "bull", "brighton", "hove",
        "leicester", "newcastle", "wolverhampton", "tottenham", "rotterdam", "amsterdam", "eindhoven", "enschede", "arnhem", "rkc", "nac", "psv", "ado", "jk", "spor", "ankara"}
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
    m_ = re.match(r"^(\S+) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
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
MAP_NEED = {}
def map_check(lv, o):
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: return
    p_ = _LRA["parse"](lv, "2000-01-01")
    if p_ and p_[1] == 1 and p_[0] in _LRA["BIG"]: return   # 에레디비시 등 BIG 리그는 rank_apply가 다른 리그 승점표를 쓰지 않음
    E_ = PTS.O["seasons"].get(mm.group(1))
    if not E_ or "skip" in E_ or E_.get("ongoing") or "tables" not in E_: return
    if PTS.other_score(lv, o) is not None: return
    rk = int(mm.group(2)); R = E_["tables"][0]["rows"]
    MAP_NEED[(mm.group(1), o)] = (R[rk - 1][0] if rk <= len(R) else "?", rk - 1)

RANKS = collections.defaultdict(dict)
with open(os.path.join(RAW, "ranks.txt"), encoding="utf-8") as f:
    for line in f:
        p = line.rstrip("\n").split("|")
        if len(p) < 5 or p[0] == "league" or p[0].startswith("#"): continue
        RANKS[(p[0], p[1].split(" ")[0])][key(p[4])] = (int(p[2]), int(p[3]), p[4], p[1])

BIGLG = {"NL1": "에레디비시", "GB1": "프리미어리그"}
def make_label(lg, season, v):
    r, n, nm, sraw = v
    if lg in BIGLG:
        pre = BIGLG[lg]; n0 = _LRA["ERA"]["teams"](pre, int(season[:4]) + 1)
        return f"{pre} {season} {r}위" + (f"/{n}팀" if n != n0 else "")
    if lg == "TR1": return f"쉬페르리그 {season} {r}위/{n}팀"
    if lg == "NL2": return f"에이르스터 디비시(네덜란드 2부) {season} {r}위/{n}팀 (Eerste Divisie)"
    if lg == "GB2": return f"챔피언십 {season} {r}위/{n}팀"
    if lg == "A1": return f"오스트리아 분데스리가 {season} {r}위/{n}팀"
    if lg == "RU1": return f"러시아 1부 {season} {r}위/{n}팀 (Russian Premier League)"
    if lg == "TS1": return f"체코 1부 {season} {r}위/{n}팀 (Gambrinus liga)"
    if lg == "RO1": return f"루마니아 1부 {season} {r}위/{n}팀 (Liga I)"
    if lg == "SC1": return f"스코틀랜드 1부 {season} {r}위/{n}팀 (Scottish Premier League, 스플릿 뒤 최종 순위)"
    if lg == "PL1": return f"엑스트라클라사 {season} {r}위/{n}팀"
    return None

def season_of(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def seasons_for(cid, d, o):
    s = SEASON_FIX.get((key(o), d), season_of(d))
    return [s, d[:4]]   # 달력 연도 리그(노르웨이·벨라루스 등) 대비
MAN = {}
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_kuyt.py"), encoding="utf-8").read())   # 순위표 밖 상대 라벨(출처는 judgments.md)
LGS = ["NL1", "NL2", "GB1", "GB2", "TR1", "TR2", "A1", "RU1", "TS1", "RO1", "SC1", "PL1", "NO1", "WER1"]

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d, cid)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); map_check(lv, o); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o); seasons = seasons_for(cid, d, o)
    for s in seasons:
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    for s in seasons:
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o)
            return e, lv
    for lg in LGS:
        t = RANKS.get((lg, seasons[0]), {})
        if k in t:
            lv = make_label(lg, seasons[0], t[k])
            if lv:
                e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["순위표 → 라벨"] += 1
                ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, seasons[0])] = (e, lv); return e, lv
    MISS.append((o, d, cid, tuple(seasons))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
for a in ADD_GAMES:   # 위키백과(네덜란드어) KNVB 베이커 시즌 문서의 경기별 득점 기록으로 확인한 Transfermarkt 밖 경기
    for mi, gf, ga in a["goals"]:
        elo, lv = opp_elo(a["opp"], a["date"], "NLP")
        E.append(["g", a["opp"], elo, a["comp"], mi, gf, ga, a["ko"], 0, a["date"], 0, 0, lv, 0])

E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    seen = set()
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]):
        if (o, v[2]) in seen: continue
        seen.add((o, v[2])); print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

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
G_DATES = {m[0] for m in M}
CROSS = []
JRE = re.compile(r"Kuyt|Kuijt|카위트", re.I)
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "a" and JRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(카위트 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            hit.sort(key=lambda x: ((x[5], x[6]) != (r[5], r[6]), abs(x[4] - r[4])))
            if hit: CROSS.append(("카위트 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 카위트 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
# 동료(기존 선수) 골 중 TM이 카위트 도움으로 적었는데 다른 선수 골 행이 있는 것은 위에서 대조. 반대로 타인 자료에서 카위트 날짜에 같은 상대 골이 있는데 TM 득점자가 다른 경우는 생략.
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.defaultdict(set)
for b, (oe, om) in OTHERS.items():
    for m in M:
        for mm in om:
            if mm[0] == m[0] and same_team(mm[1], m[1]): SHARED[b].add(m[0]); break
# 이 선수 날짜가 다른 선수 자료에 하루 차이로 있는 경우(날짜 고침 대조)
DATE_CROSS = []
for gid, nd in DATE_FIX.items():
    od = G[gid]["date_local"]
    for b, (oe, om) in OTHERS.items():
        for mm in om:
            if mm[0] == od and same_team(mm[1], opp(G[gid])): DATE_CROSS.append((b, od, nd, mm[1]))

# ---------------------------------------------------------------- 클럽·시즌
STINTS = [("FC 위트레흐트", "2003-07-01"), ("페예노르트", "2006-08-18"), ("리버풀", "2012-07-01"), ("페네르바흐체", "2015-07-01"), ("페예노르트", "9999")]
TM_CLUB = {"200": "FC 위트레흐트", "234": "페예노르트", "31": "리버풀", "36": "페네르바흐체"}
def stint(d):
    for n, u in STINTS:
        if d < u: return n
for g in GAMES:
    if stint(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
def stint_key(d):
    for i, (n, u) in enumerate(STINTS):
        if d < u: return i
ST = collections.OrderedDict((i, [0, 0, 0, 0]) for i in range(len(STINTS)))
for m in M: ST[stint_key(m[0])][0] += 1; ST[stint_key(m[0])][3] += m[3]
for r in E: ST[stint_key(r[9])][1 if r[0] == "g" else 2] += 1
SNAME = ["FC 위트레흐트(1998~2003)", "페예노르트 1기(2003~2006)", "리버풀(2006~2012)", "페네르바흐체(2012~2015)", "페예노르트 2기(2015~2017)"]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
def c3(v): return f"{v[0]}·{v[1]}·{v[2]}"
EXJ = [j for j in judg if j[0] == "도움 제외"]
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for k, v in ST.items(): print(SNAME[k], v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), TM_A)
    for j in judg: print(j)
    for a in A_STATUS:
        if not a[4].startswith("2014.8 전"): print(a)
    print("A_STATUS", collections.Counter(a[4].split(":")[0] for a in A_STATUS))
    print("ESPN only", ESPN_ONLY)
    for c in CROSS: print(c)
    print("DATE_CROSS", DATE_CROSS)
    print("TABLE_DIFF", TABLE_DIFF)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    print("SHARED", {b: len(v) for b, v in sorted(SHARED.items(), key=lambda kv: -len(kv[1]))})
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_kuyt.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "csa", "lib", "elk", "elq", "elg", "cwc", "acl", "mlp", "lcg", "lck", "clg", "cl16", "clk", "clf", "clsf", "clq"]:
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
    gl = [r for r in rs if r[0] == "g"]
    for a, b in zip(gl, gl[1:]):
        if (b[5], b[6]) <= (a[5], a[6]): problems.append(("스코어 역순", d, a[4], b[4]))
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const DKU_E={J(E)};\nconst DKU_M={J(M)};\nconst DKU_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS, "espn_only": ESPN_ONLY,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "table_label_diffs": TABLE_DIFF,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "shared_games": {b: sorted(v) for b, v in SHARED.items()},
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", SNAME[k], v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
