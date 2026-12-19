#!/usr/bin/env python3
"""슈테판 리히트슈타이너 (Stephan Lichtsteiner, Transfermarkt 2865): raw/ -> lichtsteiner.json + players/lichtsteiner/lst.js (판정 근거는 judgments.md)

  python3 players/lichtsteiner/build_lichtsteiner.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/lichtsteiner/build_lichtsteiner.py --debug | --stat | --ties

잠브로타 build(같은 수집기 raw 형식, 라운드 이름 없음 → 대회·경기 순번으로 단계 판정)를 리히트슈타이너에 맞춰 고친 것.
골은 Transfermarkt 경기 기록을 RSSSF(스위스 리그)·ESPN·위키백과·경기 기사와 대조. 도움은 2014.8 전 Transfermarkt 기준(선례, 기사와 어긋나면 뺌),
뒤는 Transfermarkt + ESPN 경기 기록/구단·언론 기사.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lst.js")
OUT_JSON = os.path.join(HERE, "lichtsteiner.json")
ME = "2865"
ME_KO = "슈테판 리히트슈타이너"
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
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv") if r["other_leg"]}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM 경기 시각(UTC)을 경기장 나라 시간대로 바꾼 현지 날짜(date_local). 출전 분: TM playedMinutes 그대로(연장 경기 raw/extra_time_check.csv 대조, 모두 TM과 같거나 1분 차).
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# ---------------------------------------------------------------- 대회 코드
# TM 자료에 라운드 이름이 없어 대회·경기 순번(gameDay)·시즌으로 정하고, 국내컵은 경기별(위키백과 대회 문서 라운드)로 둠. 같은 경기 다른 선수 자료의 출전 행 코드와 대조.
LEAGUE = {"C1", "FR1", "IT1", "GB1", "L1"}
CUP = {  # 스위스컵·쿠프 드 프랑스·쿠프 드 라 리그·코파 이탈리아·리그컵·FA컵: 16강까지 dc, 8강 dk, 준결승 dsf, 결승 df
    "2263670": "dc", "2263679": "dsf",                                   # 스위스컵 2002-03 6라운드(16강) 루가노, 준결승 크사막스
    "1160023": "dc", "1160080": "dc", "1160089": "dc", "1160091": "dk", "1160096": "dsf", "1160098": "df",   # 스위스컵 2003-04 1~3라운드·8강·준결승·결승
    "1159216": "dc",                                                     # 스위스컵 2004-05 2라운드 벨린초나
    "2683585": "dc", "2683593": "dc", "2445426": "dc", "2445444": "dc", "2437776": "dc",   # 쿠프 드 라 리그 32강·16강
    "2855514": "dc", "2855558": "dk",                                    # 쿠프 드 프랑스 2005-06 64강, 8강 PSG
    "2852022": "dc", "2852272": "dc", "2852291": "dc",                   # 2006-07 64강·32강·16강
    "2850918": "dc", "2851052": "dc", "2851066": "dc",                   # 2007-08 64강·32강·16강
    "923516": "dc", "926476": "dc", "934068": "dk", "936107": "dsf", "938007": "dsf", "944774": "df",   # 코파 이탈리아 2008-09
    "988820": "dc", "992175": "dk", "1073448": "dc",                     # 2009-10 16강·8강, 2010-11 16강
    "1178284": "dk", "1182657": "dsf", "2193280": "df",                  # 2011-12
    "2284285": "dk", "2383734": "dc",                                    # 2012-13 8강, 2013-14 16강
    "2515986": "dc", "2528964": "dk", "2551386": "df",                   # 2014-15
    "2642625": "dc", "2647469": "dk", "2657265": "dsf", "2670079": "df", # 2015-16
    "2800305": "dc", "2820739": "dsf",                                   # 2016-17
    "2977436": "dc", "2985407": "dk", "2987295": "dsf",                  # 2017-18
    "3098068": "dc", "3112895": "dc", "3136614": "dc",                   # 리그컵 3·4라운드, FA컵 3라운드
}
TWO_LEG_X = {"983112", "983252", "982927", "982932", "78", "126", "63086", "63788", "966521", "970414", "936107", "938007"}   # TM 합산 표시가 없는 두 경기 라운드

def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in ("SCC", "FRC", "FRL", "CIT", "CGB", "FAC"): return CUP[g["gameId"]]
    if cid == "SCI": return "df"                              # 수페르코파 이탈리아나(국내컵 결승 비중)
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"                             # 유로파 플레이오프 라운드(2009-10 엘프스보리)
    if cid == "UEFA":                                         # UEFA컵: 1라운드 예선 비중(2002-03 제니트·2003-04 하이두크), 2라운드부터 토너먼트(2002-03 PAOK, 2005-06 32강·16강)
        return "elq" if gd <= 2 else "elk"
    if cid == "EL":
        if gd <= 6: return "elg"
        if gd <= 14: return "elk"
        return "elsf" if gd <= 16 else "elf"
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

def tie_rule(cid, d):
    """(원정 다득점, 연장) — UEFA 대회 2020-21까지·코파 이탈리아 2021-22까지 원정 다득점·연장"""
    if cid in ("CL", "CLQ", "UEFA", "EL", "ELQ", "CIT"): return (1, 1)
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
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if leg_no(gid) == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 그라스호퍼(2001~2005) → 릴(2005.7) → 라치오(2008.7) → 유벤투스(2011.7) → 아스널(2018.7) → 아우크스부르크(2019.8.19 입단)
CLUBS = [("gcls", "2005-07-01"), ("lills", "2008-07-01"), ("lazls", "2011-07-01"), ("juvls", "2018-07-01"), ("arsls", "2019-07-01"), ("fcals", None)]
TM_CLUB = {"504": "gcls", "1082": "lills", "398": "lazls", "506": "juvls", "11": "arsls", "167": "fcals"}
JUL10 = {"gcls", "lills"}   # 스위스 리그 7월 개막(2002.7.27·2003.7.16·19), 리그1 2005.7.30 개막전 → 새 시즌(바젤 basl·릴 lil 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    if club_of(d) in JUL10 and m == 7 and int(d[8:10]) >= 10: s_ = y
    return f"{s_}-{str(s_ + 1)[2:]}"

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
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# 골 판정(judgments.md 3절)
G_DROP = {("39204", "39"): "2005.7.30 렌전 39분: Transfermarkt만 리히트슈타이너 골(같은 Transfermarkt 교체 기록은 83분 투입). maxifoot 경기 기사(2005.7.31) '마쿤이 37분 아부셰루안의 프리킥 뒤 헤더', ESPN 득점자 마쿤 38분·리히트슈타이너 81분 투입, 영어 위키백과 2005-06 리그 1골"}
EV_MIN_FIX = {("6827", "39", ME): "34"}   # 2004.5.8 툰전: TM 39(툰 라마 39분 골과 같은 분) / RSSSF·Sporting Life 34분(골 순서 27·32 툰, 34 리히트슈타이너, 39 라마)

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"], r["tm_scorer"])] = r
A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    "57896|52": (False, "maxifoot 경기 기사: 오른쪽 스로인 뒤 리옹 크리스·툴라랑이 엉킨 틈에 오델이 넣음(도움 표기 없음) — 상대 실수로 난 골"),
    "931912|72": (False, "ESPN 문자 중계 '코너킥 뒤 사라테의 크로스를 디아키테가 헤더'(ESPN 선수 통계 도움 0) — Transfermarkt 도움과 어긋남"),
    "2359342|91": (True, "Transfermarkt 'Shot on goal'이나 골키퍼·골대 리바운드가 아니라 리히트슈타이너의 빗나가는 슈팅(Sky Sports는 크로스)을 요렌테가 머리로 방향을 바꿔 넣은 것. ESPN 경기 기록 도움자도 리히트슈타이너(워커 2016.2.28 선례)"),
    "2515986|21": (False, "2014.8 이후 Transfermarkt 단독(유벤투스 구단·SI 경기 기사에 도움 언급 없음)"),
    "2515986|46": (True, "2014.8 이후 Transfermarkt + 유벤투스 구단 기사('지오빈코가 리히트슈타이너의 컷백을 밀어 넣음')·SI 경기 기사"),
    "2645818|6": (False, "슈팅 리바운드 — ESPN 문자 중계 '리히트슈타이너의 왼발 슈팅이 막힌 뒤 포그바 골'(ESPN 도움 0)"),
    "2725496|27": (False, "피야니치 헤더가 크로스바를 맞고 나온 것을 피야니치가 다시 넣은 골 — ESPN 문자 중계는 헤더 시도의 도움만 리히트슈타이너로 적고 골에는 도움이 없으며 ESPN 선수 통계 도움 0"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = f"{gid}|{mins(mstr)[0]}"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if e["penalty"] == "1" or e["api_actionId"] == "204": return "PK 골(도움 유형 " + (t or "빈칸") + ") — PK 관련 칸이라 도움 아님"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, mstr, e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, mstr, e["scorer"])) or {}
    if d >= GAP:
        if s.get("espn_commentary_assisted_by_lichtsteiner") == "1" and s.get("espn_roster_goalAssists") not in ("0", ""):
            A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이후 TM+ESPN 경기 기록 도움자(유형 " + (t or "빈칸") + ")")); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, mstr, e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처 " + (s.get("independent_second_sources") or "?") + " " + (s.get("other_source") or "")[:60])); return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid)
    for e in EVS[gid]:
        sd = e["side"][0]
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        before = (ah - (sd == "h"), aa - (sd == "a"))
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
            if (gid, e["minute"]) in G_DROP:
                judg.append(("골 제외", ldate(g), opp(g), tm_min(e), G_DROP[(gid, e["minute"])])); continue
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + sum(1 for k in G_DROP if k[0] == gid) != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "lst.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_lichtsteiner.py"), encoding="utf-8").read())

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

# ---------------------------------------------------------------- 골 대조(ESPN·RSSSF)
GA_EV = [r for r in rd("lichtsteiner_goal_assist_events.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GA_EV if "espn_keyevent=1" in r["flags"])
RSSSF_N = sum(1 for r in GA_EV if "rsssf=1" in r["flags"])
GB_CHECK = []
for r in GA_EV:
    hit = [x for x in raw_rows if x[0] == "g" and x[1] == r["gameId"] and str(x[2] if not x[3] else x[3]) == r["tm_minute"]]
    if not hit: GB_CHECK.append(("골 없음(제외·분 고침)", r["date_local"], r["tm_minute"])); continue
    if f"{hit[0][4]}-{hit[0][5]}" != r["score_before_club_opp"]: GB_CHECK.append(("골 전 스코어 다름", r["date_local"], r["tm_minute"], hit[0][4:6], r["score_before_club_opp"]))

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
VRE = re.compile(r"Lichtsteiner|리히트슈타이너")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(리히트슈타이너 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("리히트슈타이너 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 리히트슈타이너 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
DATE_DIFF = []
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
    if season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"gcls": ("그라스호퍼", "2001~2005"), "lills": ("릴", "2005~2008"), "lazls": ("라치오", "2008~2011"), "juvls": ("유벤투스", "2011~2018"),
           "arsls": ("아스널", "2018~2019"), "fcals": ("아우크스부르크", "2019~2020")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_, _ in CLUBS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "ESPN", ESPN_N, "RSSSF", RSSSF_N)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("GB_CHECK", GB_CHECK)
    print("SHARED", SHARED.most_common(25))
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_lichtsteiner.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf", "elsf", "SCC", "FRC", "FRL", "CIT", "CGB", "FAC", "SCI", "CLQ", "ELQ"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LST_E={J(E)};\nconst LST_M={J(M)};\nconst LST_NOTE={J(NOTE)};\n")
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
