#!/usr/bin/env python3
"""에드가 다비즈 (Edgar Davids, Transfermarkt 5758): raw/ -> davids.json + players/davids/edv.js (판정 근거는 judgments.md)

  python3 players/davids/build_davids.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/davids/build_davids.py --debug | --stat | --ties

스탐 build(같은 수집기 raw 형식: TM·UEFA API·ESPN·Delpher·위키)를 다비즈에 맞춰 고친 것.
경기·출전 분은 TM performance-game. 바넷 2013-14(콘퍼런스 프리미어 = 잉글랜드 5부, 세미프로)는 프로 리그 규칙으로 뺌(바디 플리트우드 선례).
골은 TM 경기 기록 + 신문(Delpher) 스코어 줄·UEFA 경기 기록·영어 위키 상자로 대조, 도움은 모두 2014.8 전이라 TM 기준(Shot on goal·PK 유도·상대 자책골 유도 제외).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "edv.js")
OUT_JSON = os.path.join(HERE, "davids.json")
ME = "5758"
ME_KO = "에드가 다비즈"
GAP = "2014-08-01"

# 프로 리그 규칙(v1.159): 바넷 2013-14 콘퍼런스 프리미어(5부, 세미프로) 시즌의 리그·FA컵·FA 트로피 경기는 넣지 않음.
# True로 바꾸면 그 시즌 9경기(+ FA 트로피 1R 90분 추정 1경기)와 도움 2개가 들어감(사용자 확인 항목).
INCLUDE_NONPRO = "--with-nonpro" in sys.argv
NONPRO_FROM = "2013-07-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
NONPRO = [g for g in ALL_GAMES if g["clubId"] == "2804" and g["date_local"] >= NONPRO_FROM]
GAMES = ALL_GAMES if INCLUDE_NONPRO else [g for g in ALL_GAMES if g not in NONPRO]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 시간대). 아래는 신문(Delpher)·UEFA 경기 기록·영어 위키 상자로 고친 것(judgments.md 2절).
DATE_FIX = {
    "1160918": "1992-10-21",   # UEFA컵 2R 1차 기마랑이스 원정: TM 10-19(월) — UEFA API 10-21, Leeuwarder Courant 10-21 '오늘 저녁 19.15', Volkskrant 10-22 'gisteravond'
    "1160919": "1992-11-04",   # UEFA컵 2R 2차 기마랑이스 홈: TM 11-03 — UEFA API 11-04, Telegraaf 11-04(수) 예고, Nieuwenhuis 11-05 'gisteravon(d)', '14일 전'(10-21)
    "1094776": "1994-04-06",   # 에레디비시 NAC 홈 5-0: TM 04-04(자정 자리표시) — 결과 기사 8건 모두 1994-04-07(목)자, 04-05·04-06자 결과 기사 없음, 영어 위키 상자 04-06
    "1169659": "1995-11-28",   # 인터콘티넨털컵 그레미우(도쿄): TM 11-29 — UEFA API·영어 위키 상자 11-28, 신문 결과 기사 1995-11-29자 조간, 클라위베르트·오버르마르스 자료 11-28
    "1067634": "1996-03-06",   # 챔스 8강 1차 도르트문트 원정: TM 03-05(자정 자리표시) — UEFA API·영어 위키 상자 03-06, AD 03-06 '어제 저녁 마지막 훈련에서 부상, 오늘 밤 출전', 03-07 결과
}
MIN_FIX = {
    "1019784": 81,             # 1994-11-23 챔스 밀란 원정: TM 60 — UEFA 경기 기록 81분 교체 아웃, 신문 3건 '80. Overmars'
    "1095882": 88,             # 1993-05-02 빌럼 II 원정: TM playedMinutes 0(선발) — 신문 6건 'Rode kaart: 88. Davids'(직접 퇴장)
}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"NL1", "IT1", "ES1", "GB1", "GB2", "GB4", "CNAT", "PONL", "ITPO"}
# PONL = 에레디비시 유럽 대회 플레이오프(리그 비중 + 합산, 훈텔라르·스네이더르·스탐 선례), ITPO = 1998-99 세리에A UEFA컵 플레이오프(리그 비중 + 합산, 인자기 선례)
def comp_of(g):
    cid, r = g["competitionId"], g["round"].lower()
    if cid in LEAGUE: return "lg"
    if cid in ("NLP", "CIT", "CDR", "CGB", "FAC"):     # KNVB컵·코파 이탈리아·코파 델 레이·리그컵·FA컵
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"                                    # 1~3라운드·16강·재경기
    if cid in ("NLSC", "SCI", "USC"): return "df"      # 요한 크라위프 스할·수페르코파 이탈리아나·UEFA 슈퍼컵 = 국내컵 결승 비중
    if cid == "WEPO": return "cwc"                     # 인터콘티넨털컵
    if cid == "CLQ": return "clq"
    if cid == "UI": return "elq"                       # 인터토토컵(인자기·델 피에로 선례)
    if cid == "EPP":                                   # 컵위너스컵(인자기·호나우두·네드베드 선례)
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"   # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CL":
        if r.startswith("group"): return "clg"         # 2002-03 2차 조별(Group 4) 포함
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    sys.exit("모르는 대회 " + cid + " " + g["round"] + " " + g["gameId"])

def leg_of(g):
    r = g["round"].lower()
    if "leg" not in r: return 0
    return 1 if "1st" in r else 2

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if leg_of(g): return 0
    if g["round"].lower().startswith("group"): return 0
    return 1

def tie_rule(cid):
    """(원정 다득점, 연장)"""
    if cid == "ITPO": return (1, 0)                    # 1999 UEFA컵 플레이오프: 원정 다득점, 연장 없음(인자기 자료와 같음)
    if cid in ("UEFA", "CL", "CLQ", "EPP", "UI", "CIT", "CDR", "PONL", "USC"): return (1, 1)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    x = TIES_X.get(gid)
    m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"]) if x else None
    if not m: sys.exit("다른 차전 없음 " + gid)
    return (int(m.group(1)), int(m.group(2)))

def tie_of(gid):
    g = G[gid]; leg = leg_of(g)
    if not leg or g["competitionId"] not in ("ITPO", "UEFA", "CL", "CLQ", "EPP", "UI", "CIT", "CDR", "PONL", "USC"): return None
    s = side_of(gid); ag, et = tie_rule(g["competitionId"])
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 경기(경기 단위 근거, 90분 추정): 2013-11-30 FA 트로피 1R 헤이스 앤 이딩 원정(barnetfc.com 경기 결과 라인업, 교체 표시 없음) — 바넷 2013-14(5부) 시즌이라 기본으로는 뺌
MANUAL_M = [["2013-11-30", "Hayes & Yeading United", "dc", 90, 1]] if INCLUDE_NONPRO else []
M += MANUAL_M
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tm_min(e): return e["minute"] + (("+" + e["addedTime"]) if e["addedTime"] not in ("", "0") else "")
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# 골 시각 고침(judgments.md 3절): 신문 스코어 줄(Delpher, 여러 신문 같은 값)이 TM과 다르고 영어 위키 상자가 TM 편이 아닌 골. 골 전 스코어는 어느 쪽이든 같음.
GOAL_FIX = {
    ("1095693", "42"): (41, 0),          # 1993-01-27 비테서전: 신문 10건 '41. Davids 3-0'(영어 위키 상자 없음)
    ("1093844", "49"): (48, 0),          # 1995-08-20 위트레흐트전: 신문 4건 '48. Davids 1-0', 영어 위키 상자 48
    ("1093939", "36"): (37, 0),          # 1995-10-28 로다전: 신문 4건 '37. Davids 4-0', 영어 위키 상자 37
}

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["gameId"], r["tm_minute"])] = r
# 신문(Delpher)·UEFA 기사로 확인한 두 번째 출처(수집 표에 없던 것): gameId|분 -> 근거
DEL_A = {
    "1160919|62": "Telegraaf·Nieuwenhuis·Limburgs Dagblad 1992-11-05 '롭 알플런이 다비즈의 크로스를 헤더로 2-1'",
    "1019777|85": "AD 1994-11-03 '다비즈의 크로스 뒤 리트마넨 왼발 슛', [s.n.] '1-1 리트마넨 골의 패스를 준 다비즈'",
    "1093865|40": "Volkskrant 1995-09-11 '다비즈의 침투 패스 … 오버르마르스가 40분 3-0'",
    "985124|53": "uefa.com 경기 기사 'Nedved took Davids pass'(검색 요약)",
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = f"{gid}|{mins(mstr)[0]}"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if e["penalty"] == "1" or e["api_actionId"] == "204": return "PK 골(도움 유형 " + (t or "빈칸") + ") — PK 관련 칸이라 도움 아님"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((gid, e["minute"])) or {}
    src2 = DEL_A.get(k) or s.get("espn_second_source") or ""
    A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (src2[:90] if src2 else "없음(TM 단독)"))); return None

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
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        bh, ba = map(int, e["score_before_home_away"].split("-"))
        if (bh, ba) != before: sys.exit(f"골 전 스코어 불일치 {gid} {tm_min(e)} {before} {e['score_before_home_away']}")
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(tm_min(e))
        if is_a:
            if sd != side:
                judg.append(("상대 골 관련 선수 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            fx = GOAL_FIX.get((gid, tm_min(e)))
            if fx:
                judg.append(("골 시각 고침", ldate(g), opp(g), tm_min(e), fx)); mi, dm = fx
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
if len([1 for k in GOAL_FIX if any(r[1] == k[0] and r[0] == "g" for r in raw_rows)]) != len(GOAL_FIX): sys.exit("GOAL_FIX 미적용")
if len(DEL_A) != len([a for a in A_STATUS if f"{a[1]}|{mins(a[2])[0]}" in DEL_A]): sys.exit("DEL_A 미적용")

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
@functools.lru_cache(maxsize=None)
def key(n):
    k = norm(n)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "edv.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "madrid", "munich", "manchester",
        "dynamo", "town", "rovers", "wanderers", "sporting", "bk", "if"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False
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
exec(open(os.path.join(HERE, "man_davids.py"), encoding="utf-8").read())

def eu(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def lg_season(d):   # 상대 리그 시즌(7월 경기는 새 시즌)
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 7 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in (lg_season(d), d[:4]):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, lg_season(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g)
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d)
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

# ---------------------------------------------------------------- 두 번째 출처 골 대조
GA_EV = [r for r in rd("davids_goal_assist_events.csv") if r["event"] == "goal"]
DEL_N = sum(1 for r in GA_EV if r["delpher_scorelines"])
UEFA_N = sum(1 for r in GA_EV if "Edgar Davids" in r["uefa_api_goals"] and "GOAL" in r["uefa_api_goals"])
WIKI_N = sum(1 for r in GA_EV if r["enwiki_box"] and "Davids" in r["enwiki_box"])
ESPN_N = sum(1 for r in GA_EV if "Davids" in r["espn_goals"])
NO2 = [(r["date_local"], r["opponent"], r["minute"]) for r in GA_EV if not (r["delpher_scorelines"] or "Edgar Davids" in r["uefa_api_goals"] or "Davids" in r["enwiki_box"] or "Davids" in r["espn_goals"])]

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
VRE = re.compile(r"Davids|다비즈")
G_DATES = {m[0] for m in M}
for b, (oe, om) in OTHERS.items():
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(다비즈 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("다비즈 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 다비즈 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
DATE_DIFF = []
for b, (oe, om) in OTHERS.items():
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[2] == m[2] and same_team(mm[1], m[1]) and 0 < abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) <= 2:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("ajaed", "1996-07-01"), ("miled", "1997-12-10"), ("juved", "2004-01-10"), ("fcbed", "2004-07-01"), ("inted", "2005-08-01"),
         ("toted", "2007-01-31"), ("ajaed", "2008-07-01"), ("cped", "2011-07-01"), ("bared", None)]
TM_CLUB = {"610": "ajaed", "5": "miled", "506": "juved", "131": "fcbed", "46": "inted", "148": "toted", "873": "cped", "2804": "bared"}
JUL10 = {"juved"}   # 1999년 7월 인터토토컵 = 1999-00(인자기 juviz·델 피에로 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
    s = season_of(ldate(g))
    if "/" in g["season"] and s[2:4] + "/" + s[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
PERIODS = [("아약스", "1991~1996", "", "1996-07-01"), ("AC 밀란", "1996~1997", "1996-07-01", "1997-12-10"), ("유벤투스", "1997~2004", "1997-12-10", "2004-01-10"),
           ("바르셀로나(임대)", "2004", "2004-01-10", "2004-07-01"), ("인테르", "2004~2005", "2004-07-01", "2005-08-01"), ("토트넘", "2005~2007", "2005-08-01", "2007-01-31"),
           ("아약스", "2007~2008", "2007-01-31", "2008-07-01"), ("크리스털 팰리스", "2010", "2008-07-01", "2011-07-01"), ("바넷", "2012~2013" if not INCLUDE_NONPRO else "2012~2014", "2011-07-01", "9999")]
def per(a, b):
    inr = lambda d: a <= d < b
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per(a, b)) for n, y, a, b in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
NP = (len(NONPRO), sum(int(g["goals"] or 0) for g in NONPRO), sum(int(g["assists"] or 0) for g in NONPRO), sum(int(g["playedMinutes"] or 0) for g in NONPRO))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "DELPHER", DEL_N, "UEFA", UEFA_N, "WIKI", WIKI_N, "ESPN", ESPN_N, "NONPRO", NP)
    print("NO2", NO2)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common(25))
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_davids.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf", "PONL", "ITPO", "EPP", "WEPO"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const EDV_E={J(E)};\nconst EDV_M={J(M)};\nconst EDV_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "nonpro_excluded": NP,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
