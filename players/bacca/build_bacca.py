#!/usr/bin/env python3
"""카를로스 바카 (Carlos Bacca, Transfermarkt 119235): raw/ -> bacca.json + players/bacca/cbc.js (판정 근거는 judgments.md)

  python3 players/bacca/build_bacca.py [--out <data 폴더>]   # 파일 쓰기(기본 players/bacca/cbc.js; 스크래치 검증 때 --out <복사본>/src/data)
  python3 players/bacca/build_bacca.py --debug               # Elo 출처 로그
  python3 players/bacca/build_bacca.py --stat                # 요약·판정·동료 대조

헤라르드 모레노(players/gerardmoreno/build_gerardmoreno.py) 빌드를 바탕으로 함(같은 수집 형식, ESPN을 둘째 출처로 씀).
콜롬비아 리그 상대: 단계(아페르투라·피날리사시온) 1단계 순위표(Transfermarkt 표 → ranks_ids.txt, 2009년은 스페인어 위키백과 표)로 라벨을 만들고
기존 같은 팀·같은 단계 라벨이 있으면 그대로 씀. 값은 tools/league_rank_apply.py 규칙(+승점 표). 스크래치 복사본에서는 SOC_ROOT=<복사본>.
보조: assist_checks.py(도움 판정 근거), extra_games.py(Transfermarkt에 없는 경기), note_bacca.py(설명), ranks_ids.py(순위표 → ranks_ids.txt).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "cbc.js")
OUT_JSON = os.path.join(HERE, "bacca.json")
ME = "119235"
ME_KO = "카를로스 바카"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
ESP = collections.defaultdict(list)
for r in rd("espn_events.csv"): ESP[r["tm_gameId"]].append(r)

def ldate(g): return g["date_local"]
# 상대 이름: Transfermarkt 현재 이름 대신 당시 이름(클럽 id 기준; 순위표 제목·스페인어 위키백과 순위표로 확인)
def opp(g):
    oid, d = g["opponentId"], ldate(g)
    if oid == "17425" and d < "2025-01-01": return "CD La Equidad"          # 2025년 Internacional de Bogotá로 이름 바꿈
    if oid == "17467": return "Cortuluá"                                     # 2010 아페르투라 17위(es.wiki), TM 현재 이름 Internacional de Palmira
    if oid == "14583": return "Club Deportivo Atlético Huila"                # TM 현재 이름 Independiente Valle del Cauca(순위표 제목은 Atlético Huila)
    if oid == "4774": return "Jaguares de Chiapas"                           # 멕시코(TM 'Jaguares FC'); 콜롬비아 하과레스 데 코르도바와 구분
    return re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()

GAP = "2014-08-01"

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BE1", "EJPL", "ES1", "IT1", "COL1", "COLP"}
# Transfermarkt 라운드 이름이 빈 콜롬비아 결선 경기: 4팀 리그(쿠아드랑굴라르) = 리그, 2023-II 결승 두 경기만 결승
FINAL_BLANK = {"4240383": ("Final 1st Leg", "4240384"), "4240384": ("Final 2nd Leg", "4240383")}

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in ("COLF", "COLO"):   # 콜롬비아 리그 결선: 4팀 리그 = 리그(팔카오 선례), 녹아웃 = 플레이오프 비중(루이스 디아스 선례)
        if r == "" or r.startswith("group"): return "lg"
        if r.startswith("quarter"): return "mlp"
        if r.startswith("semi"): return "mlpsf"
        if r.startswith("final"): return "mlpf"
    if cid in ("USC", "SCI", "COSP"): return "df"   # UEFA 슈퍼컵·수페르코파·수페르리가 = 국내컵 결승 비중
    if cid in ("CDR", "CIT", "CCB", "COPO"):
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "ELQ": return "elq"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"                       # 예선·조별·16강
    if cid == "CS":
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def rnd_of(g):
    if g["gameId"] in FINAL_BLANK: return FINAL_BLANK[g["gameId"]][0]
    return g["round"] or MI.get(g["gameId"], {}).get("round", "")

def ko_of(cid, rnd, d):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r == "" and cid in ("COLF", "COLO"): return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("EL", "ELQ"): return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid in ("CDR", "CIT"): return (1, 1) if d < "2019-08-01" else (0, 1)
    if cid == "CLI": return (1, 0) if d < "2022-01-01" else (0, 0)   # 2021까지 원정 다득점·연장 없음, 2022부터 둘 다 없음(결승 제외)
    if cid in ("COLO", "COLF", "COSP", "COPO"): return (0, 0)         # 콜롬비아 결선·수페르리가·코파 콜롬비아: 합계 동률이면 바로 승부차기
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

TIES2 = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIESX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
def other_leg(gid):
    m = MI[gid]; club = G[gid]["clubId"]
    oid = (FINAL_BLANK.get(gid, (0, ""))[1]) or m["other_leg_id"] or (TIES2[gid]["other_leg_id"] if gid in TIES2 else "") or (TIESX[gid]["other_leg"].split()[0] if gid in TIESX else "")
    if oid in MI:
        o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
        sys.exit("다른 차전 편 판정 실패 " + gid)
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
# 2014.3.20 유로파리그 16강 2차전 베티스(연장·승부차기): TM API 90분이나 TM 경기 교체 기록 '90+15분 교체 아웃'(ESPN 105+1분) → 105분
# 2024.9.26 아틀레티코 나시오날: TM API 8분이나 TM 경기 교체 기록 46분 투입·교체 아웃 없음, ESPN 45분 투입 → 44분
MIN_OVR = {"2437606": 105, "4411139": 44}
M = []
for g in GAMES:
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_OVR.get(g["gameId"], int(g["playedMinutes"]))])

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

def es_min(f):
    c = f["minute"].replace("'", "")
    if "+" in c:
        x, y = c.split("+"); return int(x) + int(y)
    return int(c)
def es_min_match(f, tm_min_str, tol=2):
    return abs(mins(tm_min_str)[0] - es_min(f)) <= tol
def es_assist(gid, e):
    for f in ESP.get(gid, []):
        if f["bacca_assister"] == "1" and es_min_match(f, e["minute"]): return True
    return False

def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = a_key(gid, e["minute"])
    if e["side"][0] != side_of(gid)[0] and not is_og(e): return "상대 골의 관련 선수"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if t.startswith("Handball"): return "PK 유도(핸드볼)"
    if t == "Shot on goal": return A_CHECK[k][1] if k in A_CHECK else "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if k in A_CHECK and not A_CHECK[k][0]:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: " + A_CHECK[k][1])); return A_CHECK[k][1]
    if d < GAP and k not in A_CHECK and t in ("Pass", "Cross", "Corner", "Free kick", "Header", ""):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 이벤트" if es_assist(gid, e) else "TM 단독(2014.8 전, 정상 유형)")); return None
    if es_assist(gid, e) and k not in A_CHECK:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 이벤트")); return None
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else "2014.8 이후 단일 출처(확인 못 함)"
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음"))
    return "2014.8 이후 단일 출처(판정 없음)"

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
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if is_a:
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split()), e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["goal_desc"] == "Penalty" else 0
            if e["penalty"] == "1" and not pk: sys.exit("PK 판정 확인 " + gid)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))

for gid, mi, gf, ga, pk, scorer, why in ADD_A:
    raw_rows.append(("a", gid, mi, 0, gf, ga, 0, scorer, "added"))
    judg.append(("도움 추가(ESPN 단독 + 다른 출처 2곳)", ldate(G[gid]), opp(G[gid]), str(mi), scorer, why))

ES_ONLY = []
for gid, fs in ESP.items():
    if gid not in G: continue
    for f in fs:
        if f["bacca_assister"] == "1":
            if not any(e["assist_id"] == ME and es_min_match(f, e["minute"]) for e in EVS.get(gid, [])):
                ES_ONLY.append((ldate(G[gid]), gid, f["minute"], f["scorer"]))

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
MANUAL_ALIAS = {}
def key(n):
    k = norm(n); k = MANUAL_ALIAS.get(k, k)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list); TEAM_LV = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 내 자료만 쓴 팀×시즌은 건너뜀(오스카 선례)
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))
            TEAM_LV[key(nm)].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "cbc.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PEERS = ("kubo/tkb.js", "martial/amr.js", "nunez/dnz.js", "gakpo/cgk.js")   # 같은 라운드 다른 심판 자료: 대조만
PEER_D = {}
for b in PEERS:
    fn = os.path.join(os.path.dirname(HERE), b)
    if os.path.exists(fn) and "--no-peers" not in sys.argv:
        P, oe, om = load_js(fn); PEER_D["peer:" + b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "futebol", "clube", "the", "afc", "football", "united", "city", "real", "sporting",
        "esporte", "ec", "foot", "ball", "regatas", "atletico", "associacao", "calcio", "sport", "sociedade", "esportiva", "olympique", "cd", "ud", "rcd", "sv", "as", "ss",
        "athletic", "wanderers", "rangers", "town", "county", "albion", "rovers", "milan", "inter", "madrid", "moscow", "ca", "cs", "deportivo", "deportes", "universidad", "san", "santa", "fk", "vfl", "bv",
        "racing", "arsenal", "juniors", "plate", "river", "nacional", "union", "hotspur", "manchester", "borussia", "bayer", "stade", "royal", "kv", "al", "cruz", "azul", "la", "coruna",
        "new", "york", "red", "bull", "bulls", "independiente", "internacional", "brugge", "club", "junior", "cali", "america", "sk", "csd", "ldu", "csd"}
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
    E_ = PTS.O["seasons"].get(mm.group(1))
    if not E_ or "skip" in E_ or E_.get("ongoing") or "tables" not in E_: return
    if PTS.other_score(lv, o) is not None: return
    rk = int(mm.group(2)); R = E_["tables"][0]["rows"]
    MAP_NEED[(mm.group(1), o)] = (R[rk - 1][0] if rk <= len(R) else "?", rk - 1)

# 상대 시즌: 8월 1일 기준(유럽). 남미 대회·콜롬비아는 달력 연도.
def season_of(d):
    y, m = int(d[:4]), int(d[5:7])
    s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
SOUTH = {"COL1", "COLP", "COLF", "COLO", "COPO", "COSP", "CLI", "CS"}

# ---- 콜롬비아 1부 단계 순위(클럽 id → (순위, 팀 수))
RK = collections.defaultdict(dict)   # ("A"|"F", 연도) → {clubId: (rank, n)}
for ln in open(os.path.join(HERE, "ranks_ids.txt"), encoding="utf-8"):
    c, s, r, n, cid, nm = ln.rstrip("\n").split("|")
    if c in ("COLP", "COL1"): RK[("A" if c == "COLP" else "F", int(s))][cid] = (int(r), int(n))
# 2009 아페르투라·피날리사시온: Transfermarkt 표 없음/다름 → 스페인어 위키백과 1단계 최종 순위표(raw/ranks_wiki.txt, 승점 순서 확인)
WIKI_ID = {"Deportes Tolima": "10503", "Junior": "11854", "Cúcuta Deportivo": "13379", "Boyacá Chicó": "14649", "Deportivo Cali": "9961",
           "La Equidad": "17425", "Envigado F. C.": "7136", "Once Caldas": "6984", "Deportes Quindío": "2351", "Real Cartagena": "13046",
           "América de Cali": "2352", "Deportivo Pereira": "9811", "Atlético Huila": "14583", "Independiente Santa Fe": "11648",
           "Millonarios": "2350", "Deportivo Pasto": "10090", "Atlético Nacional": "8172", "Independiente Medellín": "10093"}
for ln in open(os.path.join(RAW, "ranks_wiki.txt"), encoding="utf-8"):
    f_ = ln.rstrip("\n").split("|")
    if len(f_) == 5 and f_[2].isdigit() and "2009" in f_[1]:
        st = "A" if "Apertura" in f_[1] else "F"
        RK[(st, 2009)][WIKI_ID[f_[4]]] = (int(f_[2]), int(f_[3]))
# 단계 기간(주니오르·칼리 리그 경기 날짜): 아페르투라 = COLP·COLF, 피날리사시온 = COL1·COLO
WIN = collections.defaultdict(lambda: ["9999", "0000"])
for g in GAMES:
    if g["competitionId"] in ("COLP", "COLF", "COL1", "COLO"):
        st = "A" if g["competitionId"] in ("COLP", "COLF") else "F"
        w = WIN[(st, int(ldate(g)[:4]))]; w[0] = min(w[0], ldate(g)); w[1] = max(w[1], ldate(g))
WIN[("A", 2009)] = ["2009-02-07", "2009-06-28"]   # ESPN 일정(Transfermarkt에 2009 아페르투라 없음)
def col_stage(d, cid):
    """콜롬비아 상대의 단계: 리그 경기는 대회대로, 다른 대회는 경기 날짜에 진행 중이던(또는 직전에 끝난) 단계"""
    y = int(d[:4])
    if cid in ("COLP", "COLF"): return ("A", y), ""
    if cid in ("COL1", "COLO"): return ("F", y), ""
    a, f = WIN[("A", y)], WIN[("F", y)]
    if d < a[0]: return ("F", y - 1), f"{y} 리그 개막 전 경기라 직전에 끝난 단계 순위"
    if d <= a[1]: return ("A", y), ""
    if d < f[0]: return ("A", y), "피날리사시온 개막 전 경기라 직전에 끝난 단계 순위"
    return ("F", y), ""
STAGE_KO = {"A": ("아페르투라", "Apertura"), "F": ("피날리사시온", "Finalización")}
COL_LOG = []
def col_label(oid, o, d, cid):
    (st, y), why = col_stage(d, cid)
    if oid not in RK[(st, y)]: return None
    r, n = RK[(st, y)][oid]
    if (st, y) == ("F", 2026):   # 2026 피날리사시온: 다른 선수 자료(하메스·콰드라도)와 같은 형식
        mine = f"콜롬비아 1부 2026 {r}위/{n}팀 (리그 수준 추정)"
    else:
        ko, es = STAGE_KO[st]
        mine = f"콜롬비아 1부 {y} {ko} {r}위/{n}팀 (Torneo {es} {y} 1단계, {why or '경기 날짜에 진행 중이던 단계 순위'})"
    head = mine.split(" (")[0]
    pre = re.sub(r" \d+위/\d+팀$", "", head)
    ex = [lv for e, lv in TEAM_LV.get(key(o), []) if lv.split(" (")[0].startswith(pre + " ") and re.match(r"^\d+위", lv.split(" (")[0][len(pre) + 1:])]
    if ex:
        lv = collections.Counter(ex).most_common(1)[0][0]
        if lv.split(" (")[0] != head: COL_LOG.append(("기존 라벨 순위 다름(기존 사용)", o, d, lv, mine))
        return lv
    return mine

MAN = {}
def man(o, s, lv): MAN[(key(o), s)] = lv
RANKS_TXT = collections.defaultdict(dict)
for ln in open(os.path.join(HERE, "ranks_ids.txt"), encoding="utf-8"):
    c, s, r, n, cid, nm = ln.rstrip("\n").split("|")
    RANKS_TXT[(c, s)][cid] = (int(r), int(n))
FORCE = {}; MAP_ADD = {}
exec(open(os.path.join(HERE, "man_labels.py"), encoding="utf-8").read())
# 승점 표 map 추가(정본 elo/league_points_other.json은 고치지 않고 메모리에서만 넣음 → 보고서 '승점 표 map 추가 필요')
for (h_, o_), pos_ in MAP_ADD.items():
    E_ = PTS.O["seasons"][h_]; R_ = E_["tables"][pos_[0]]["rows"]
    assert E_.get("map", {}).get(o_, list(pos_)) == list(pos_), (h_, o_)
    E_.setdefault("map", {})[o_] = list(pos_)
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []

def opp_elo(o, d, cid, oid=None, gid=None):
    if gid in FORCE:
        lv = FORCE[gid]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("force", e, lv); return e, lv
    cand, vals = same_match(o, d, cid)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    if cid in ("COL1", "COLP", "COLF", "COLO") or (cid in SOUTH and oid in COL_IDS):
        lv = col_label(oid, o, d, cid)
        if lv:
            e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["콜롬비아 단계 순위 라벨"] += 1
            ELO_LOG[(o, d)] = ("col", e, lv); NEW_TS[(o, lv.split(" (")[0])] = (e, lv); return e, lv
    seasons = [d[:4]] if cid in SOUTH else [season_of(d)]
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
    MISS.append((o, d, cid, tuple(seasons))); return 0, "?"

COL_IDS = set()
for st_ in RK.values(): COL_IDS |= set(st_)

E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd, d)
    elo, lv = opp_elo(opp(g), d, cid, g["opponentId"], gid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)

# Transfermarkt에 없는 경기(2009 아페르투라 ESPN 9경기, 코파 콜롬비아 2011 골 경기 3, 2018.1.4 코파 델 레이 레가네스 1)
EXTRA = []
exec(open(os.path.join(HERE, "extra_games.py"), encoding="utf-8").read())
for x in EXTRA:
    M.append([x["date"], x["opp"], x["comp"], x["min"]] + ([1] if x.get("est") else []))
    for (typ, mi, dm, gf, ga, pk, note) in x.get("ev", []):
        elo, lv = opp_elo(x["opp"], x["date"], x["cid"], x.get("oid"), "X" + x["date"])
        row = [typ, x["opp"], elo, x["comp"], mi, gf, ga, x["ko"], pk, x["date"], 0, dm, lv, note]
        if x.get("tie"): row.append(x["tie"])
        E.append(row)

M.sort(key=lambda m: m[0])
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    for c in COL_LOG: print(c)
    sys.exit(0)

# ---------------------------------------------------------------- ESPN 골 대조
ES_CMP = []
for gid, evs in EVS.items():
    if gid not in G: continue
    tm = [e for e in evs if e["scorer_id"] == ME and not is_og(e)]
    es = [r for r in ESP.get(gid, []) if r["bacca_scorer"] == "1" and r["type"] != "Own Goal"]
    if len(tm) != len(es):
        ES_CMP.append(("골 수 다름", gid, ldate(G[gid]), [x["minute"] for x in tm], [x["minute"] for x in es])); continue
    for t, f in zip(sorted(tm, key=lambda x: mins(x["minute"])[0]), sorted(es, key=es_min)):
        tp = t["goal_desc"] == "Penalty"; fp = f["type"].startswith("Penalty")
        if tp != fp or not es_min_match(f, t["minute"], 1): ES_CMP.append(("다름", gid, ldate(G[gid]), t["minute"], t["goal_desc"], f["minute"], f["type"]))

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
MY_DATES = {m[0] for m in M}
CROSS = []
JRE = re.compile(r"Bacca|바카", re.I)
ALL_OTHERS = dict(OTHERS); ALL_OTHERS.update(PEER_D)
for b, (oe, om) in ALL_OTHERS.items():
    for x in oe:
        if x[0] == "a" and JRE.search(str(x[13] or "")) and x[9] in MY_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(바카 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("바카 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
for b, (oe, om) in ALL_OTHERS.items():
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 바카 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

# ---------------------------------------------------------------- 클럽·시즌
STINTS = [("주니오르", "2012-01-01"), ("클뤼프 브뤼허", "2013-07-09"), ("세비야", "2015-07-03"), ("AC 밀란", "2017-08-16"),
          ("비야레알", "2021-07-13"), ("그라나다", "2022-07-12"), ("주니오르", "2026-07-31"), ("데포르티보 칼리", "9999")]
TM_CLUB = {"11854": "주니오르", "2282": "클뤼프 브뤼허", "368": "세비야", "5": "AC 밀란", "1050": "비야레알", "16795": "그라나다", "9961": "데포르티보 칼리"}
def stint(d):
    for n, u in STINTS:
        if d < u: return n
for g in GAMES:
    if stint(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
ORDER = ["주니오르", "클뤼프 브뤼허", "세비야", "AC 밀란", "비야레알", "그라나다", "데포르티보 칼리"]
ST = collections.OrderedDict((n, [0, 0, 0, 0]) for n in ORDER)
for m in M: ST[stint(m[0])][0] += 1; ST[stint(m[0])][3] += m[3]
for r in E: ST[stint(r[9])][1 if r[0] == "g" else 2] += 1
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
def c3(v): return f"{v[0]}·{v[1]}·{v[2]}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and (e["side"][0] == side_of(gid) or is_og(e)))
if "--stat" in sys.argv:
    for k, v in ST.items(): print(k, v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    print("ESPN only", ES_ONLY)
    for c in CROSS: print(c)
    print("ESPN goals diff", ES_CMP)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: str(kv[0][1])): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for c in COL_LOG: print(c)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_bacca.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "csa", "lib", "elk", "elq", "mlp", "mlpf", "mlpsf"]:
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
        if b[5] < a[5] + 1 and b[4] > a[4] and (b[5], b[6]) <= (a[5], a[6]): problems.append(("스코어 역순", d, a[4], b[4]))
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const CBC_E={J(E)};\nconst CBC_M={J(M)};\nconst CBC_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS, "espn_only_assists": ES_ONLY,
               "cross_check": CROSS, "espn_goal_diffs": ES_CMP, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "col_label_log": COL_LOG,
               "table_label_diffs": TABLE_DIFF, "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
