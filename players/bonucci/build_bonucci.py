#!/usr/bin/env python3
"""레오나르도 보누치 (Leonardo Bonucci, Transfermarkt 39983): raw/ -> bonucci.json + players/bonucci/lbo.js (판정 근거는 judgments.md)

  python3 players/bonucci/build_bonucci.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/bonucci/build_bonucci.py --debug | --stat | --ties

보누치 build(같은 수집기 raw 형식)를 보누치에 맞춰 고친 것. TM 자료에 라운드 이름이 없어 대회 코드는 경기별 표(CIT·TRP)와
대회·gameDay로 정하고 같은 경기 다른 선수 자료의 출전 행 코드와 대조. 골은 TM 경기 기록, ESPN·FotMob(다른 선수 저장 파일)·
이탈리아어·영어 위키백과 시즌 경기 상자와 대조. 도움: 2014.8 전 TM, 뒤는 TM+ESPN 일치 또는 다른 출처 2곳.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lbo.js")
OUT_JSON = os.path.join(HERE, "bonucci.json")
ME = "39983"
ME_KO = "레오나르도 보누치"
GAP = "2014-08-01"
RESERVE = set()   # 2군 경기 없음(인테르 프리마베라는 수집 단계에서 이미 뺌)

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
GAMES = [g for g in ALL_GAMES if g["clubId"] not in RESERVE]
RES_GAMES = [g for g in ALL_GAMES if g["clubId"] in RESERVE]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM 경기 시각(UTC)을 경기장 시간대로 바꾼 현지 날짜(date_local). 영어 위키백과 경기 상자 날짜와 모두 같음(raw/tm_vs_enwiki_box_dates.csv).
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# ---------------------------------------------------------------- 대회 코드
# TM 자료에 라운드 이름이 없어 대회·경기 순번(gameDay)·시즌으로 정함. 코파 이탈리아·튀르키예컵은 경기별 표.
# 같은 경기 다른 선수 자료(키엘리니·델 피에로·디발라·이과인·호날두 등)의 출전 행 코드와 대조(교차 점검 CROSS).
LEAGUE = {"IT1", "IT2", "TR1", "L1"}
CIT = {   # 코파 이탈리아: 16강까지 dc, 8강 dk, 준결승(두 경기) dsf, 결승 df
    "2372448": "dc",                                        # 2006-07 16강 1차전 메시나(인테르)
    "2366252": "dk", "2366249": "dsf",                      # 2006-07 8강 1차전 엠폴리, 준결승 1차전 삼프도리아
    "927187": "dc", "923481": "dc", "967182": "dc",         # 트레비소 2007·2008 1라운드, 바리 2009 2라운드
    "1067568": "dc", "1074590": "dk",                       # 2010-11 16강 카타니아, 8강 로마
    "1168797": "dc", "1178284": "dk", "1182655": "dsf", "1182657": "dsf", "2193280": "df",   # 2011-12
    "2283359": "dc", "2284285": "dk", "2287213": "dsf", "2287212": "dsf",                   # 2012-13
    "2398369": "dk",                                        # 2013-14 8강 로마
    "2515986": "dc", "2532969": "dsf", "2532971": "dsf", "2551386": "df",                   # 2014-15
    "2642625": "dc", "2647469": "dk", "2657264": "dsf", "2657265": "dsf",                   # 2015-16
    "2800305": "dc", "2814763": "dk", "2820739": "dsf", "2820740": "dsf", "2845364": "df",   # 2016-17
    "2977053": "dc", "2982752": "dk", "2986442": "dsf", "2986443": "dsf", "3011975": "df",   # 2017-18(밀란)
    "3132934": "dc",                                        # 2018-19 16강 볼로냐
    "3305855": "dk", "3312132": "dsf", "3312134": "dsf", "3384650": "df",                   # 2019-20
    "3490476": "dc", "3520038": "df",                       # 2020-21 16강 제노아, 결승 아탈란타
    "3734723": "dk", "3749760": "dsf", "3800178": "df",     # 2021-22 8강 사수올로, 준결승 2차전 피오렌티나, 결승 인테르
    "4019303": "dsf",                                       # 2022-23 준결승 2차전 인테르
}
TRP = {"4238956": "dc", "4271582": "dc", "4286324": "dk"}   # 튀르키예컵 2023-24: 5라운드 아다나스포르, 16강 가지안테프, 8강 앙카라귀쥐(타디치 같은 경기)
ELSF = {"2452875", "2452877", "4061718"}                   # 유로파 준결승(2014 벤피카, 2023 세비야)
TWO_LEG_X = {g["gameId"] for g in GAMES if g["competitionId"] == "ELQ"}   # 유로파 예선(TM 합산 표시 없음, 두 경기 모두 출전)

def season_of(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"

def comp_of(g):
    cid, gd = g["competitionId"], int(g["gameDay"])
    if cid in LEAGUE: return "lg"
    if cid == "CIT": return CIT[g["gameId"]]
    if cid == "TRP": return TRP[g["gameId"]]
    if cid == "SCI": return "df"                              # 수페르코파 이탈리아나(이 시기 모두 단판 결승)
    if cid == "ELQ": return "elq"
    if cid == "UCOL": return "eck"                            # 컨퍼런스리그 8강(올림피아코스)
    if cid == "EL":
        if g["gameId"] in ELSF: return "elsf"
        return "elg" if gd <= 6 else "elk"                    # 조별 1~6, 32강·녹아웃 PO·16강·8강
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"
    sys.exit("모르는 대회 " + cid)

def is_leg(gid): return gid in TIES or gid in TWO_LEG_X

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if comp_of(g) in ("clg", "elg"): return 0
    if is_leg(g["gameId"]): return 0
    return 1

NO_ET = {"3312134"}   # 2019-20 코파 이탈리아 준결승 2차전(2020.6.12 밀란전): 연장 없이 승부차기(Lega 결정)
def tie_rule(cid, d, gid):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "ELQ"): return (1, 1) if d < "2021-08-01" else (0, 1)   # UEFA 2020-21까지 원정 다득점(연장 포함)
    if cid == "UCOL": return (0, 1)
    if cid == "CIT": return (1 if d < "2022-07-01" else 0, 0 if gid in NO_ET else 1)   # 코파 이탈리아 2021-22까지 원정 다득점
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def leg_no(gid):
    t = TIES.get(gid)
    if t: return 2 if t["firstLegScore"] else 1
    x = TIES_X[gid]; od = x["other_leg"].split()[1]
    return 1 if ldate(G[gid]) < od else 2

def other_leg(gid):
    t = TIES.get(gid); club = G[gid]["clubId"]
    if t and t["firstLegScore"]:
        j = json.loads(t["firstLegScore"])
        if j["homeClubId"] == club: return (j["home"], j["away"])
        if j["awayClubId"] == club: return (j["away"], j["home"])
    x = TIES_X.get(gid)
    if x:
        m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    if not is_leg(gid): return None
    g = G[gid]; s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), gid)
    if leg_no(gid) == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), int(g["playedMinutes"])])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tm_min(e): return e["minute"] + (("+" + e["addedTime"]) if e["addedTime"] not in ("", "0") else "")
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["gameId"], r["tm_minute"])] = r
# 골 제외(judgments.md 3절): TM만 보누치 골, ESPN keyEvent·FotMob(다른 선수 저장 파일)·이탈리아어·영어 위키백과 시즌 경기 상자는 모두 상대 자책골
G_DROP = {
    "1047347|18": "2010.9.19 우디네세 원정 18분(0-0에서 0-1): ESPN·FotMob·이탈리아어·영어 위키백과 경기 상자 모두 코다 자책골(TM만 보누치 '탭인') — 상대 자책골이라 뺌",
    "1047367|57": "2010.9.26 칼리아리전 57분(2-1에서 3-1): ESPN(56분)·FotMob·이탈리아어·영어 위키백과 경기 상자 모두 나잉골란 자책골(TM만 보누치 '탭인') — 상대 자책골이라 뺌",
}
# 골 시각 고침: 2017.5.17 코파 이탈리아 결승 라치오전 보누치 골 TM 25분 → 24분(ESPN·FotMob·이탈리아어 위키백과 시즌 경기 상자 모두 24분 — 다른 출처 3곳 일치)
EV_MIN_FIX = {("2845364", "25", ME): "24"}
# 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
A_CHECK = {
    "2604162|17": (True, "TM+ESPN 경기 기록 도움자+FotMob(다른 선수 저장 파일)"),
    "2919819|53": (True, "TM(패스)+ESPN 경기 기록 도움자(코너킥 뒤 연결). FourFourTwo·SI 기사는 보누치가 떨어진 공을 '의도치 않게' 골문 앞으로 흘려 무사키오가 넣었다고 적음 — 상대 몸에 맞은 굴절이 아니라 보누치 본인의 터치라 도움으로 둠(사용자 확인 항목)"),
    "3097993|5": (True, "TM+ESPN 경기 기록 도움자+FotMob"),
    "3098026|65": (True, "TM+ESPN 경기 기록 도움자+FotMob"),
    "4129650|95": (True, "TM(프리킥) 단독, ESPN 도움자 없음·FotMob 자료 없음 → 다른 출처 2곳: posta.com.tr 경기 기사('보누치의 긴 패스를 바추아이가'), Sporting Life 문자 중계('Leonardo Bonucci (Asst)')"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = f"{gid}|{mins(mstr)[0]}"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, mstr, e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((gid, mstr)) or {}
    A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처 " + (s.get("second_source_summary") or "?"))); return None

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
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 관련 선수 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            if f"{gid}|{mi}" in G_DROP:
                judg.append(("골 제외", ldate(g), opp(g), tm_min(e), G_DROP[f"{gid}|{mi}"])); continue
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "lbo.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "madrid", "munich", "manchester"}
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
exec(open(os.path.join(HERE, "man_bonucci.py"), encoding="utf-8").read())

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in (season_of(d), d[:4]):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, season_of(d))); return 0, "?"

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

# ---------------------------------------------------------------- ESPN 골 대조
GA_EV = rd("bonucci_goal_assist_events.csv")
ESPN_N = sum(1 for r in GA_EV if r["role"] == "goal" and "Leonardo Bonucci" in r["espn_keyevent"].split("|")[0])
WIKI_N = sum(1 for r in GA_EV if r["role"] == "goal" and ("Bonucci" in r["itwiki_matchbox"] or "Bonucci" in r["enwiki_matchbox"]))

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
VRE = re.compile(r"Bonucci|보누치")
G_DATES = {m[0] for m in M}
for b, (oe, om) in OTHERS.items():
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(보누치 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("보누치 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 보누치 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("intlb", "2007-07-01"), ("trvlb", "2009-01-25"), ("pislb", "2009-07-01"), ("barlb", "2010-07-01"),
         ("juvlb", "2017-07-14"), ("acmlb", "2018-08-02"), ("juvlb", "2023-09-01"), ("unilb", "2024-01-12"), ("fenlb", None)]
TM_CLUB = {"46": "intlb", "2251": "trvlb", "4172": "pislb", "332": "barlb", "506": "juvlb", "5": "acmlb", "89": "unilb", "36": "fenlb"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
# 클럽별 줄은 시기별(유벤투스 두 시기 따로)
PERIODS = [("인테르", "2006~2007", None, "2007-07-01"), ("트레비소(임대)", "2007~2009", "2007-07-01", "2009-01-25"), ("피사(임대)", "2009", "2009-01-25", "2009-07-01"),
           ("바리", "2009~2010", "2009-07-01", "2010-07-01"), ("유벤투스", "2010~2017", "2010-07-01", "2017-07-14"), ("밀란", "2017~2018", "2017-07-14", "2018-08-02"),
           ("유벤투스", "2018~2023", "2018-08-02", "2023-09-01"), ("우니온 베를린", "2023", "2023-09-01", "2024-01-12"), ("페네르바체", "2024", "2024-01-12", None)]
def per_p(lo, hi):
    inr = lambda d: (lo is None or d >= lo) and (hi is None or d < hi)
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per_p(lo, hi)) for n, y, lo, hi in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "ESPN", ESPN_N, "WIKI", WIKI_N)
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
exec(open(os.path.join(HERE, "note_bonucci.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LBO_E={J(E)};\nconst LBO_M={J(M)};\nconst LBO_NOTE={J(NOTE)};\n")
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
