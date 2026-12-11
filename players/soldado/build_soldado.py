#!/usr/bin/env python3
"""로베르토 솔다도 (Roberto Soldado, Transfermarkt 34870): raw/ -> soldado.json + players/soldado/rso.js (판정 근거는 judgments.md)

  python3 players/soldado/build_soldado.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/soldado/build_soldado.py --debug | --stat | --ties

헤라르드 모레노·베르흐캄프 build 스크립트(같은 수집기 raw 형식)를 솔다도에 맞춰 고친 것. FotMob 없음 — 둘째 출처는 ESPN 경기 기록
(keyEvent·Opta 문자 중계, raw/espn_events.csv·sol_goals_check.csv·sol_assists_check.csv)과 웹 기사(raw/web_checks.csv, assist_checks.py).
상대 Elo: 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값,
없으면 man_soldado.py의 순위 라벨(값은 tools/league_rank_apply.py + tools/league_points.py로 라벨에서 계산).
레알 마드리드 카스티야(2군) 132경기 69골은 제외.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "rso.js")
OUT_JSON = os.path.join(HERE, "soldado.json")
ME = "34870"
ME_KO = "로베르토 솔다도"
CUTOFF = "2026-12-03"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")             # 1군 601경기(카스티야는 tm_games_youth_reserve.csv에 따로)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
ESP = collections.defaultdict(list)
for r in rd("espn_events.csv"): ESP[r["tm_gameId"]].append(r)

# ---------------------------------------------------------------- 날짜·상대 이름
# 2018 튀르키예컵 준결승 2차전 페네르바흐체-베식타시: 2018.4.19 0-0에서 57분 중단(쉐놀 귀네슈 감독 부상), 5.3 재개 경기에 베식타시가 나오지 않아 몰수(3-0).
# Transfermarkt는 5.3로 적으나 실제 뛴 날은 4.19(NTV·posta·aspor 기사, 발부에나 자료도 4.19) → 4.19
DATE_FIX = {"3000411": "2018-04-19", "2423123": "2005-01-13", "2423093": "2006-01-12"}  # 몰수 경기 원래 날짜, 바야돌리드 1차전(목요일, 신문·아두리스 자료), 아틀레틱 2차전(목요일 저녁, 1.13자 신문·아틀레틱 선수 자료)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"Asteras Aktor": "Asteras Tripolis", "Ankaraspor": "Osmanlispor FK", "UE Costa Brava": "UE Llagostera"}   # TM 현재 이름 → 당시 이름(다른 선수 자료 표기)
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return OPP_NAME.get(o, o)
def rnd_of(g): return g["round"] or MI.get(g["gameId"], {}).get("round", "")

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "ES2", "GB1", "TR1", "ES1P"}   # ES1P: 세군다 승격 플레이오프 = 리그 비중(카소를라·가가와·요렌테 선례)
CUPS = {"CDR", "FAC", "CGB", "TRP"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth"): return "dk"
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"   # 2라운드(32강)·intermediate stage·16강·8강
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d):
    if cid in ("CL", "CLQ", "EL", "ELQ", "UEFA"): return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid == "CDR": return (1, 1) if d < "2019-08-01" else (0, 1)   # docs 3절: 코파 델 레이 2018-19까지 원정 다득점
    if cid == "CGB": return (1, 1) if d < "2018-08-01" else (0, 0)
    if cid == "TRP": return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "ES1P": return (0, 1)   # 세군다 승격 플레이오프: 원정 다득점 없음, 연장(카소를라·가가와 선례)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

# 수집한 JSON에 다른 차전이 없는 합산: 2018-19 튀르키예컵 5라운드 1차전 페네르바흐체 1-0 기레순스포르(2018.12.6 홈, 슬리마니 80분 — t24·birgün 기사)
OTHER_FIX = {"3128607": (1, 0)}
def other_leg(gid):
    if gid in OTHER_FIX: return OTHER_FIX[gid]
    m = MI[gid]; club = G[gid]["clubId"]
    oid = m["other_leg_id"]
    if oid not in MI:   # TM 차전 링크가 없는 라운드: 같은 대회·같은 두 팀·홈/원정이 바뀐 경기(수집한 JSON)를 날짜로 짝지음
        cand = [r for r in MI.values() if r["gameId"] != gid and r["comp"] == m["comp"] and r["home_id"] == m["away_id"] and r["away_id"] == m["home_id"]
                and abs(int(r["date_utc"][:4]) * 366 + int(r["date_utc"][5:7]) * 31 + int(r["date_utc"][8:10]) - (int(m["date_utc"][:4]) * 366 + int(m["date_utc"][5:7]) * 31 + int(m["date_utc"][8:10]))) < 60]
        if len(cand) != 1: sys.exit("다른 차전 없음 " + gid + " " + str(len(cand)))
        oid = cand[0]["gameId"]
    o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
    if o["home_id"] == club: return (fh, fa)
    if o["away_id"] == club: return (fa, fh)
    sys.exit("다른 차전 편 판정 실패 " + gid)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd: return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전
# 2019.12.17 코파 델 레이 로스피탈레트 원정(연장): 31분 교체 투입(ESPN 32분), 교체 아웃 기록 없음(TM·ESPN) → 120분까지 89분(TM 59분은 정규 90분까지만 셈)
MIN_OVR = {"3286255": 89}
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_OVR.get(g["gameId"], int(g["playedMinutes"]))])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def mkey(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return (int(a), int(b))
    return (int(s), 0)
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"

# 골 순서 고침: 2021.12.14 코파 델 레이 알코야노전 TM이 다니 고메스 동점골(3-3)을 0분으로 적음 → ESPN 68분(호세 루이스 모랄레스 도움)
EV_FIX = {("3707325", "Dani Gómez", "0"): "68"}
# 솔다도 골 시각이 TM과 ESPN(keyEvent·Opta 문자 중계)에서 3분 이상 다른 것은 ESPN 값(v1.294 '분이 다르면 둘째 출처 값' 선례; 1050122은 UEFA·Sky·Eurosport도 71분)
GOAL_MIN_FIX = {("957258", "44"): "45+3", ("1050122", "63"): "71", ("1036362", "70"): "66", ("2262183", "69"): "73",
                ("2243013", "55"): "58", ("2282710", "90"): "90+4", ("2243121", "80"): "84", ("2243150", "45"): "45+3", ("2242968", "56"): "59"}
for gid, evs in EVS.items():
    for e in evs:
        k = (gid, e["scorer"], e["minute"])
        if k in EV_FIX: e["minute"] = EV_FIX[k]
        if e["scorer_id"] == ME and (gid, e["minute"]) in GOAL_MIN_FIX:
            e["tm_minute"] = e["minute"]; e["minute"] = GOAL_MIN_FIX[(gid, e["minute"])]
    evs.sort(key=lambda e: mkey(e["minute"]))

exec(open(os.path.join(HERE, "assist_checks.py"), encoding="utf-8").read())   # A_CHECK·ADD_A(도움 판정 근거)

def es_assist(gid, e):
    m0 = mins(e.get("tm_minute", e["minute"]))[0]
    for f in ESP.get(gid, []):
        if f["sol_assister"] == "1":
            c = f["minute"].replace("'", ""); x = sum(int(t) for t in c.split("+"))
            if abs(x - m0) <= 2: return True
    return False
COMM = {}
for r in rd("sol_assists_check.csv"):
    if r["tm_minute"]: COMM[(r["tm_gameId"], r["tm_minute"])] = r

A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; k = f"{gid}|{e['minute']}"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if t.startswith("Handball"): return "PK 유도(핸드볼)"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    c = COMM.get((gid, e["minute"]), {})
    if es_assist(gid, e):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 경기 기록")); return None
    if "commentary assister = Soldado" in c.get("espn_commentary", ""):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 문자 중계(Opta)")); return None
    if d < GAP and t in ("Pass", "Cross", "Corner", "Free kick", "Header", ""):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM 단독(2014.8 전, 정상 유형 " + (t or "빈칸") + ")")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음"))
    sys.exit("판정 없는 도움 " + k)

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
        mi, dm = mins(e["minute"])
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸", ldate(g), opp(g), e["minute"], e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["goal_desc"] != "Penalty rebound" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    # 최종 스코어 점검(승부차기 제외)
    h = sum(1 for e in EVS[gid] if e["side"][0] == "h"); a = sum(1 for e in EVS[gid] if e["side"][0] == "a")
    if MI[gid]["final"] and (h, a) != tuple(map(int, MI[gid]["final"].split("-"))) and g["gameState"] != "penalty_shootout":
        judg.append(("TM 골 목록 합계와 최종 스코어 다름", ldate(g), opp(g), (h, a), MI[gid]["final"]))

for gid, mi, dm, gf, ga, scorer, why in ADD_A:
    raw_rows.append(("a", gid, mi, dm, gf, ga, 0, scorer))
    judg.append(("도움 추가(ESPN 단독 + 다른 출처 2곳)", ldate(G[gid]), opp(G[gid]), str(mi), scorer, why))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

# ESPN 골 점수 대조(골 뒤 스코어)
ES_SCORE = []
for r in raw_rows:
    if r[0] != "g": continue
    gid = r[1]; side = side_of(gid)
    for f in ESP.get(gid, []):
        if f["sol_scorer"] == "1" and f["own_goal"] != "1":
            c = f["minute"].replace("'", ""); x = sum(int(t) for t in c.split("+"))
            if abs(x - r[2]) <= 2:
                hh, aa = map(int, f["score_after_home_away"].split("-"))
                es = (hh - 1, aa) if side == "h" else (aa - 1, hh)
                if es != (r[4], r[5]): ES_SCORE.append((ldate(G[gid]), gid, r[2], (r[4], r[5]), es))

# ---------------------------------------------------------------- 이름·기존 자료
@functools.lru_cache(None)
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
MANUAL_ALIAS = {}
@functools.lru_cache(None)
def key(n):
    k = norm(n); k = MANUAL_ALIAS.get(k, k)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 이 선수만 쓴 팀×시즌만 건너뜀(오스카 선례)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "rso.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PEER_D = {}   # 이번 회차 병렬 판정(대조만)
for slug in ("thuram", "mctominay", "solskjaer", "richarlison"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PEER_D["peer:" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd",
        "real", "borussia", "bayer", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "madrid", "deportivo", "racing", "sporting",
        "manchester", "hotspur", "club", "ca", "rc", "cd", "fk", "kf", "jk", "spor", "sevilla", "betis", "balompie", "espanyol", "barcelona", "vigo", "celta"}
@functools.lru_cache(None)
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
@functools.lru_cache(None)
def same_team(a, b, d):
    if key(a) == key(b): return True
    s_ = eu(d)
    if (key(a), s_) in TABLE and (key(b), s_) in TABLE: return False
    return bool(toks(a)) and toks(a) == toks(b)
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand: cand = [(b, x) for b, x in BYDATE.get(d, []) if same_team(x[1], o, d)]
    return cand, {(x[2], x[12]) for b, x in cand}

# ---------------------------------------------------------------- 순위 라벨 → Elo
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools"))
import league_points as PTS
MAP_NEED = {}
MAP_NO = []   # 표는 있으나 그 조가 없는 리그·시즌(순위 곡선)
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
        b_, sd_ = _LRA["base"](p[0], p[1], p[2], p[3]), _LRA["sd"](p[0], p[1])
        if p[1] == 1 and p[0] in _LRA["BIG"]:
            vp = PTS.value(lv, o, b_, sd_, _LRA["cv"])
        else:
            vp = PTS.value_other(lv, o, p[0], p[1], b_, sd_, _LRA["cv"])
        if vp is not None: v = vp
    return v
def map_check(lv, o):
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: return
    E_ = PTS.O["seasons"].get(mm.group(1))
    if not E_ or "skip" in E_ or E_.get("ongoing") or "tables" not in E_: return
    if PTS.other_score(lv, o) is not None: return
    rk = int(mm.group(2)); hit = None
    for ti, tb in enumerate(E_["tables"]):   # 여러 조 표: 그 순위 행 이름이 상대 이름과 겹치는 조
        R = tb["rows"]
        if rk <= len(R) and (norm(R[rk - 1][0]) in norm(o) or set(norm(R[rk - 1][0]).split()) & set(norm(o).split()) - {"cf", "fc", "cd", "ud", "sd", "fk", "ce", "ue", "cda"}):
            hit = (ti, R[rk - 1][0]); break
    if hit: MAP_NEED[(mm.group(1), o)] = (hit[1], [hit[0], rk - 1])
    else: MAP_NO.append((mm.group(1), o))

def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def seasons_for(d): return [eu(d), d[:4]]   # 달력 연도 리그(노르웨이·스웨덴·조지아·벨라루스) 상대는 그 해

MAN = {}
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_soldado.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md)
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(d):
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o)
            return e, lv
    for s in seasons_for(d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨(새 팀×시즌)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    MISS.append((o, d, eu(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

# 골·도움 없는 경기 상대도 Elo 확인(통합표 일관성용, 값은 쓰지 않음)
if "--allopp" in sys.argv:
    for m in M:
        opp_elo(m[1], m[0])

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    seen = set()
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]):
        k_ = (o, v[1], v[2])
        if k_ in seen: continue
        seen.add(k_); print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    for k_, v in sorted(MAP_NEED.items()): print("MAP_NEED", k_, v)
    print("MAP_NO", sorted(set(MAP_NO)))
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
CROSS = []
VRE = re.compile(r"Soldado|솔다도")
G_DATES = {m[0] for m in M}
ALL_OTHERS = dict(OTHERS); ALL_OTHERS.update(PEER_D)
M_BY = {m[0]: m for m in M}
for b, (oe, om) in ALL_OTHERS.items():
    oe_d = collections.defaultdict(list)
    for x in oe: oe_d[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(솔다도 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        if x[0] == "g" and x[9] in G_DATES:
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 솔다도 도움을 뺀 타인 골", b, x[9], x[4], x[1], j[5]))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe_d.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1], r[9])]
            if hit: CROSS.append(("솔다도 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
    for r in E:
        for x in oe_d.get(r[9], []):
            if same_team(x[1], r[1], r[9]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회", "단판"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], x[1], dd))
                break
    for mm in om:
        for dd_ in (0, -1, 1):
            dk_ = (datetime.date.fromisoformat(mm[0]) + datetime.timedelta(days=dd_)).isoformat()
            m = M_BY.get(dk_)
            if not m or not same_team(mm[1], m[1], m[0]): continue
            if dd_ == 0 and mm[2] != m[2]: CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[1], mm[2], m[2]))
            if dd_ != 0 and mm[2] == m[2] and mm[0] not in M_BY: CROSS.append(("하루 차이 같은 상대·대회(날짜 확인)", b, m[0], mm[0], m[1], m[2]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in ALL_OTHERS.items():
    for mm in om:
        m = M_BY.get(mm[0])
        if m and same_team(mm[1], m[1], m[0]): SHARED[b] += 1

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("rmarso", "2006-07-01"), ("osarso", "2007-07-01"), ("rmarso", "2008-07-01"), ("getrso", "2010-07-01"), ("valrso", "2013-08-01"),
         ("totrso", "2015-08-01"), ("vilrso", "2017-08-01"), ("fenrso", "2019-08-01"), ("grarso", "2021-07-01"), ("levrso", None)]
TM_CLUB = {"418": "rmarso", "331": "osarso", "3709": "getrso", "1049": "valrso", "148": "totrso", "1050": "vilrso", "36": "fenrso", "16795": "grarso", "3368": "levrso"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
    s_ = eu(ldate(g))
    if s_[2:4] + "/" + s_[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"])
CLUB_KO = {"rmarso": "레알 마드리드", "osarso": "오사수나(임대)", "getrso": "헤타페", "valrso": "발렌시아", "totrso": "토트넘",
           "vilrso": "비야레알", "fenrso": "페네르바흐체", "grarso": "그라나다", "levrso": "레반테"}
ST = collections.OrderedDict()
for m in M:
    k_ = club_of(m[0]); ST.setdefault(k_, [0, 0, 0, 0]); ST[k_][0] += 1; ST[k_][3] += m[3]
for r in E: ST[club_of(r[9])][1 if r[0] == "g" else 2] += 1
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
def c3(v): return f"{v[0]}·{v[1]}·{v[2]}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for k_, v in ST.items(): print(CLUB_KO[k_], v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("ES_SCORE", ES_SCORE)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k_, v in sorted(MAP_NEED.items()): print("MAP_NEED", k_, v)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_soldado.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "clq", "clg", "cl16", "elg"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []
seen = set()
for r in E:
    k_ = (r[0], r[9], r[4], r[5], r[6], r[13])
    if k_ in seen: problems.append(("중복", r))
    seen.add(k_)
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
    if r[9] > CUTOFF: problems.append(("기준일 뒤", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const RSO_E={J(E)};\nconst RSO_M={J(M)};\nconst RSO_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "espn_score_diffs": ES_SCORE, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "points_map_needed": [f"{k_[0]} | {k_[1]} | {v[0]} | {v[1]}" for k_, v in sorted(MAP_NEED.items())],
               "table_label_diffs": TABLE_DIFF, "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k_, v in ST.items(): print(" ", CLUB_KO[k_], v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
