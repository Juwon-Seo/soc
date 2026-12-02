#!/usr/bin/env python3
"""다니 올모 (Dani Olmo, Transfermarkt 293385): raw/ -> olmo.json + players/olmo/dol.js (판정 근거는 judgments.md)

  python3 players/olmo/build_olmo.py [--out <data 폴더>]   # 파일 쓰기(기본 players/olmo/dol.js; 스크래치 검증 때 --out <복사본>/src/data)
  python3 players/olmo/build_olmo.py --debug               # Elo 출처 로그
  python3 players/olmo/build_olmo.py --stat                # 요약·판정·동료 대조
  python3 players/olmo/build_olmo.py --ties                # 합산 행

크라마리치(players/kramaric/build_kramaric.py) build 스크립트를 바탕으로 함(같은 수집 형식). 둘째 출처는 ESPN 경기 기록(raw/espn_events.csv;
크로아티아 리그·컵 경기는 ESPN 자료 없음). 상대 Elo: 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에
있으면 그 값, 없으면 raw/ranks.txt(Transfermarkt 최종 순위표)로 순위 라벨을 만들고 값은 tools/league_rank_apply.py 규칙. 스크래치 복사본에서는 SOC_ROOT=<복사본>.
보조: assist_checks.py(도움 판정 근거), note_olmo.py(설명).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "dol.js")
OUT_JSON = os.path.join(HERE, "olmo.json")
ME = "293385"
ME_KO = "다니 올모"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

INCLUDE_EXTRA = False
EXTRA = []
EXTRA_IDS = set()
if INCLUDE_EXTRA:
    for x in EXTRA:
        EXTRA_IDS.add(x["gameId"])
        GAMES.append(dict(gameId=x["gameId"], date_local=x["date_local"], competitionId=x["competitionId"], round=x["round"], clubId=x["clubId"],
                          venue=x["venue"], opponent=x["opponent"], playedMinutes=str(x["minutes"]), goals=str(sum(1 for t in x["seq"] if t[2] == ME)),
                          penGoals="0", gameState="regularly_terminated", isStarting="1"))
        MI[x["gameId"]] = dict(gameId=x["gameId"], home_id=x["home_id"], away_id=x["away_id"], final=x["final"], other_leg_id="", round=x["round"])
        for sd, mn, who in x["seq"]:
            EVS[x["gameId"]].append(dict(gameId=x["gameId"], minute=mn, side="home" if sd == "h" else "away", scorer_id=who, assist_id="", own_goal="0",
                                          goal_desc="", assist_type="", penalty="0", scorer="Dani Olmo" if who == ME else "?"))
G = {g["gameId"]: g for g in GAMES}
ESP = collections.defaultdict(list)
for r in rd("espn_events.csv"):
    r["k_scorer"] = "1" if "Olmo" in r["scorer"] else "0"
    r["k_assister"] = "1" if "Olmo" in r["assister"] else "0"
    ESP[r["tm_gameId"]].append(r)

# ---------------------------------------------------------------- 날짜
# TM API 경기 시각(UTC)을 경기장 시간대로 바꾼 현지 날짜(date_local). 클럽 월드컵 2025(미국) 저녁 경기는 UTC보다 하루 앞.
def ldate(g): return g["date_local"]
OPP_NAME = {}
def opp(g): return OPP_NAME.get(g["gameId"]) or re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()

GAP = "2014-08-01"   # 이 전 도움은 TM 단일 출처 허용(정상 유형)

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"KR1", "L1", "ES1"}
CUPS = {"KRC", "DFB", "CDR"}   # 크로아티아 컵·DFB 포칼·코파 델 레이(16강까지 국내컵, 8강 이후 단계별)
SUPER = {"DFL", "SUC"}   # DFL 슈퍼컵(단판 결승)·수페르코파(4팀: 준결승 = 국내컵 준결승, 결승 = 국내컵 결승; 다른 라이프치히·바르셀로나 선수 자료 같은 경기)

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "dsf" if r.startswith("semi") else "df"
    if cid == "KLUB": return "cwc"
    if cid in CUPS:   # 16강까지 국내컵, 8강 이후 단계별(코파 델 레이 'intermediate stage' = 32강, 쿠프 드 프랑스 'Fifth/Sixth Round' = 64강·32강)
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"   # 유로파 예선·플레이오프('4th round'·'Qualifying Round' = 플레이오프)
    if cid == "EL":   # 2025-26 리그 페이즈 = 조별, 녹아웃 플레이오프('intermediate stage') = 토너먼트
        if r.startswith("group"): return "elg"
        if r.startswith("intermediate") or r.startswith("last 16") or r.startswith("quarter"): return "elk"
        if r.startswith("semi"): return "elsf"
    if cid == "CL":   # 2024-25부터 리그 페이즈 = 조별, 녹아웃 플레이오프('intermediate stage') = 16강 비중(뎀벨레·바르콜라 자료)
        if r.startswith("group"): return "clg"
        if r.startswith("last 16") or r.startswith("intermediate"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def rnd_of(g): return g["round"] or MI.get(g["gameId"], {}).get("round", "")

def ko_of(cid, rnd, d):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if cid == "KLUB" and r.startswith("group"): return 0   # 클럽 월드컵 2025 조별 = 리그식
    if r.startswith("group"): return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산
def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid == "CL": return (1, 1) if d < "2021-08-01" else (0, 1)   # UEFA 2020-21까지 원정 다득점(연장 포함)
    if cid == "KRC": return (1, 0)   # 크로아티아 컵 두 경기 라운드: 원정 다득점, 연장 없이 승부차기(만주키치·모드리치 자료와 같음; 2014.3.12 오시예크전도 합계 1-1 뒤 바로 승부차기)
    if cid == "ELQ": return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid == "CLQ": return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid == "EL": return (1, 1) if d < "2021-08-01" else (0, 1)
    if cid == "CDR": return (1, 1) if d < "2019-08-01" else (0, 1)   # 코파 델 레이 준결승 두 경기: 2019-20부터 원정 다득점 없음, 연장(아센시오·레반도프스키 자료와 같음)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

TIES2 = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIESX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
def other_leg(gid):
    """다른 차전 (우리, 상대) 골"""
    m = MI[gid]; club = G[gid]["clubId"]
    oid = m["other_leg_id"] or (TIES2[gid]["other_leg_id"] if gid in TIES2 else "") or (TIESX[gid]["other_leg"].split()[0] if gid in TIESX else "")
    if oid in MI:
        o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
        sys.exit("다른 차전 편 판정 실패 " + gid)
    if gid in TIESX:   # 올모가 뛰지 않은 다른 차전: 수집본의 '(club-opp)' 스코어(TM 경기 JSON)
        mm_ = re.search(r" (\d+)-(\d+) \(club-opp\)", TIESX[gid]["other_leg"])
        if mm_: return (int(mm_.group(1)), int(mm_.group(2)))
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
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), int(g["playedMinutes"])] + ([1] if g["gameId"] in EXTRA_IDS else []))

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
        if f["k_assister"] == "1" and es_min_match(f, e["minute"]): return True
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
    if e["side"][0] != side_of(gid)[0] and not is_og(e): return "상대 골의 관련 선수(핸드볼 PK 허용)"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if t.startswith("Handball"): return "PK 유도(핸드볼)"
    if t == "Shot on goal":
        if k in A_CHECK and A_CHECK[k][0]:   # 동료가 올모 슈팅의 방향만 바꾼 골(사용자 결정 2026.11.26 (a))
            A_STATUS.append((d, gid, e["minute"], e["scorer"], "넣음: " + A_CHECK[k][1])); return None
        return A_CHECK[k][1] if k in A_CHECK else "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if k in A_CHECK and not A_CHECK[k][0]:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: " + A_CHECK[k][1])); return A_CHECK[k][1]
    if d < GAP and k not in A_CHECK and t in ("Pass", "Cross", "Corner", "Free kick", "Header", ""):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM 단독(2014.8 전, 정상 유형)")); return None
    if es_assist(gid, e) and k not in A_CHECK:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 이벤트")); return None
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else "2014.8 이후 단일 출처(확인 못 함)"
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음"))
    return "2014.8 이후 단일 출처(판정 없음)"

MIN_FIX = {}
# 2014.10.2 유로파리그 리예카 2-2 세비야 53분 골: TM 골 유형 빈칸(PK 표시 없음), ESPN 'Penalty - Scored'·maxifoot '53e, pen.'·Público(콜로지에이차크 반칙·퇴장 뒤 PK) → PK
PK_FIX = set()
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
            judg.append(("골 아님(올모 자책골)", ldate(g), opp(g), e["minute"])); continue
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(MIN_FIX.get((gid, e["minute"]), e["minute"]))
        if is_a:
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split()), e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["goal_desc"] == "Penalty" or (gid, e["minute"]) in PK_FIX) else 0
            if e["penalty"] == "1" and not pk: sys.exit("PK 판정 확인 " + gid)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))

for gid, mi, gf, ga, pk, scorer, why in ADD_A:
    if gid not in G: continue
    raw_rows.append(("a", gid, mi, 0, gf, ga, 0, scorer, "added"))
    judg.append(("도움 추가(ESPN 단독 + 다른 출처 2곳)", ldate(G[gid]), opp(G[gid]), str(mi), scorer, why))

ES_ONLY = []
for gid, fs in ESP.items():
    if gid not in G: continue
    for f in fs:
        if f["k_assister"] == "1":
            if not any(e["assist_id"] == ME and es_min_match(f, e["minute"]) for e in EVS.get(gid, [])):
                ES_ONLY.append((ldate(G[gid]), gid, f["minute"], f["scorer"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + sum(1 for (x, _) in PK_FIX if x == gid) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

SCORE_MISMATCH = []
for gid, evs in EVS.items():
    if gid not in G: continue
    h = sum(1 for e in evs if e["side"][0] == "h"); a = sum(1 for e in evs if e["side"][0] == "a")
    fh, fa = map(int, MI[gid]["final"].split("-")) if MI[gid]["final"] else (h, a)
    if (h, a) != (fh, fa) and G[gid]["gameState"] != "penalty_shootout": SCORE_MISMATCH.append((gid, ldate(G[gid]), (h, a), (fh, fa)))

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
MANUAL_ALIAS = {"nk inker": "nk inter zapresic", "iberia 1999 tbilisi": "fc saburtalo"}   # TM 경기 기록의 'NK Inker'(후원사 이름) = 인테르 자프레시치, TM 현재 이름 'Iberia 1999 Tbilisi' = 경기 당시 이름 FC 사부르탈로(TM 2019 순위표 이름)
def key(n):
    k = norm(n); k = MANUAL_ALIAS.get(k, k)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 내 자료만 쓴 팀×시즌은 건너뜀(다른 선수와 같이 쓴 행은 그대로, 오스카 선례)
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())   # 다른 심판의 새 파일(추적 안 됨)은 비교에서 뺌
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "dol.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PEERS = ("gerardmoreno/gmr.js", "gabrieljesus/gjs.js", "pazzini/gpz.js", "grafite/grf.js")   # 같은 라운드 다른 심판 자료: 대조만(값을 가져오지 않음)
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
        "new", "york", "red", "bull", "bulls", "whitecaps", "vancouver", "toluca", "barcelona", "espanyol", "munich", "munchen", "bayern", "rayo", "celta", "vigo", "las", "palmas", "paris", "saint", "germain", "dortmund", "girondins", "losc", "ogc", "hoffenheim", "olympique", "lyonnais", "stade", "rennais", "brestois", "toulouse", "dinamo", "dynamo", "nk", "hnk", "gnk", "rnk", "tsg", "1899", "leicester", "spvgg", "vfb", "fsv"}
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
    if (mm.group(1), o) in NO_MAP: return
    rk = int(mm.group(2)); R = E_["tables"][0]["rows"]
    MAP_NEED[(mm.group(1), o)] = (R[rk - 1][0] if rk <= len(R) else "?", rk - 1)

RANKS = collections.defaultdict(dict)   # raw/ranks.txt(Transfermarkt 최종 순위표): (리그, 시즌) → {팀 키: (순위, 팀 수)}
RANKS_TXT = collections.defaultdict(dict)
for ln in open(os.path.join(RAW, "ranks.txt"), encoding="utf-8"):
    f_ = ln.rstrip("\n").split("|")
    if len(f_) == 5 and f_[2].isdigit():
        RANKS_TXT[(f_[0], f_[1])][f_[4]] = (int(f_[2]), int(f_[3])); RANKS[(f_[0], f_[1])][key(f_[4])] = (int(f_[2]), int(f_[3]))
LGNAME = {"KR1": ("크로아티아 1부", ""), "KR2": ("크로아티아 2부", " (Druga HNL, 리그 수준 추정)"), "NO1": ("노르웨이 1부", " (Eliteserien)"),
          "ALB1": ("알바니아 1부", " (Kategoria Superiore)"), "ISR1": ("이스라엘 1부", " (Israeli Premier League, 플레이오프·스플릿 뒤 최종 순위)"),
          "UNG1": ("헝가리 1부", " (Nemzeti Bajnokság I)"), "GE1N": ("조지아 1부", " (Erovnuli Liga)")}
def make_label(lg, season, v):
    if lg not in LGNAME: return None
    nm, sfx = LGNAME[lg]
    return f"{nm} {season.split(' ')[0]} {v[0]}위/{v[1]}팀{sfx}"

# 상대 시즌: 8월 1일 기준(2020년 7·8월 코로나 연장 시즌 경기는 2019-20). 크로아티아 리그·컵은 7월 중순에 새 시즌이 시작 → 7월 1일 기준.
CRO = {"KR1", "KRC"}
def season_of(d, cid):
    y, m = int(d[:4]), int(d[5:7])
    if cid in CRO: s_ = y if m >= 7 else y - 1
    elif d.startswith("2020-08"): s_ = 2019
    else: s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def seasons_for(cid, d, o, g):
    return [season_of(d, cid), d[:4]]   # 달력 연도 리그(노르웨이·조지아 등)는 그 해
def lg_cands(cid, d, o, g):
    s = season_of(d, cid)
    if cid in CRO: return [("KR1", s), ("KR2", s)]
    return [(lg, ss) for (lg, ss) in RANKS if lg not in ("KR1", "KR2") and ss in (s, d[:4] + " (calendar year)")]

MAN = {}
def man(o, s, lv): MAN[(key(o), s)] = lv
# 표에 없는 팀×시즌(출처는 judgments.md)
for _o, _s, _lv in [
    ("NK Ostrc Zlatar", "2015-16", "크로아티아 6부 2015-16 2위/12팀 (2. ŽNL Krapinsko-zagorska, 리그 수준 추정)"),   # RSSSF kroa2016 'Sixth Level (2nd county leagues)' 크라피나-자고레 주 2부 최종 표(2위, 승격)
    ("NK Veli Vrh", "2016-17", "크로아티아 5부 2016-17 11위/13팀 (1. ŽNL Istarska, 리그 수준 추정)"),   # RSSSF kroa2017 'Fifth Level (1st county leagues)' 이스트라 주 리그 최종 표(Veli vrh Pula 11위)
    ("NK Borac Imbriovec", "2017-18", "크로아티아 5부 2017-18 1위/14팀 (1. ŽNL Koprivničko-križevačka, 리그 수준 추정)"),   # RSSSF kroa2018 'Fifth Level' 코프리브니차-크리제브치 주 리그 최종 표(1위)
    ("Hapoel Beer Sheva", "2017-18", "이스라엘 1부 2017-18 1위/14팀 (Israeli Premier League, 플레이오프·스플릿 뒤 최종 순위)"),   # 2018.7 예선 = 막 끝난 2017-18 시즌(2018-19 리그는 8월 개막), 영어 위키백과 2017–18 Israeli Premier League 우승
]: man(_o, _s, _lv)
NO_MAP = set()
FORCE = {}
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []

def opp_elo(o, d, cid, g):
    if g["gameId"] in FORCE:
        lv = FORCE[g["gameId"]]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨"] += 1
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
            map_check(lv, o)
            return e, lv
    for s in seasons:
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    for lg, s in lg_cands(cid, d, o, g):
        t = RANKS.get((lg, s), {})
        if k in t:
            lv = make_label(lg, s, t[k])
            if lv:
                e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["순위표 → 라벨"] += 1
                ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, seasons[0])] = (e, lv); return e, lv
    MISS.append((o, d, cid, tuple(seasons))); return 0, "?"


E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd, d)
    elo, lv = opp_elo(opp(g), d, cid, g)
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
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14])
    print([(r[9], r[1], r[4], r[10], r[11]) for r in E if r[4] > 90])
    sys.exit(0)

# ---------------------------------------------------------------- ESPN 골 대조
ES_CMP = []
for gid, evs in EVS.items():
    if gid not in G: continue
    tm = [e for e in evs if e["scorer_id"] == ME and not is_og(e)]
    es = [r for r in ESP.get(gid, []) if r["k_scorer"] == "1" and "Own" not in r["type"]]
    if len(tm) != len(es):
        ES_CMP.append(("골 수 다름", gid, ldate(G[gid]), [x["minute"] for x in tm], [x["minute"] for x in es])); continue
    for t, f in zip(sorted(tm, key=lambda x: mins(x["minute"])[0]), sorted(es, key=es_min)):
        tp = t["goal_desc"] == "Penalty"; fp = f["type"].startswith("Penalty")
        if tp != fp or not es_min_match(f, t["minute"], 1): ES_CMP.append(("다름", gid, ldate(G[gid]), t["minute"], t["goal_desc"], f["minute"], f["type"]))
ES_N = sum(1 for gid in EVS if gid in G and any(e["scorer_id"] == ME and not is_og(e) for e in EVS[gid]))
ES_G = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["scorer_id"] == ME and not is_og(e))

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
G_BYDATE = {ldate(g): g["competitionId"] for g in GAMES}
CROSS = []
JRE = re.compile(r"Olmo|올모", re.I)
ALL_OTHERS = dict(OTHERS); ALL_OTHERS.update(PEER_D)
for b, (oe, om) in ALL_OTHERS.items():
    for x in oe:
        if x[0] == "a" and JRE.search(str(x[13] or "")) and x[9] in G_BYDATE:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(올모 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("올모 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 올모 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

# ---------------------------------------------------------------- 클럽·시즌
# 클럽 구분: Transfermarkt 이적일(디나모 자그레브 → 로코모티바 임대 2012.2.10, 디나모 복귀 2013.7.1, 리예카 2013.8.30, 레스터 2015.1.16, 호펜하임 임대 2016.1.20(2016.7.1 완전 이적))
# 클럽 구분: 영어 위키백과·구단 발표 이적일(라이프치히 2020.1.25, 바르셀로나 2024.8.9)
STINTS = [("디나모 자그레브", "2020-01-25"), ("라이프치히", "2024-08-09"), ("바르셀로나", "9999")]
TM_CLUB = {"419": "디나모 자그레브", "23826": "라이프치히", "131": "바르셀로나"}
def stint(d):
    for n, u in STINTS:
        if d < u: return n
for g in GAMES:
    if stint(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
ORDER = ["디나모 자그레브", "라이프치히", "바르셀로나"]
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
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for k, v in ST.items(): print(k, v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    print("ESPN only", ES_ONLY)
    for c in CROSS: print(c)
    print("ESPN goals", ES_N, ES_G, ES_CMP)
    print("SCORE_MISMATCH", SCORE_MISMATCH)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_olmo.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "csa", "lib", "elk", "elq", "cwc", "acl", "mlp", "lcg", "lck", "ccc"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const DOL_E={J(E)};\nconst DOL_M={J(M)};\nconst DOL_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS, "espn_only_assists": ES_ONLY,
               "cross_check": CROSS, "espn_goal_diffs": ES_CMP, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
