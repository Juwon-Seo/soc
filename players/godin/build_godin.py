#!/usr/bin/env python3
"""디에고 고딘 (Diego Godín, Transfermarkt 54928, ESPN 104564): raw/ -> godin.json + players/godin/god.js (판정 근거는 judgments.md)

  python3 players/godin/build_godin.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/godin/build_godin.py --debug | --stat | --ties

헤라르드 피케·로드리 build 스크립트(같은 수집기 raw 형식)를 고딘에 맞춰 고친 것. FotMob 새 조회 없음 —
골·도움은 Transfermarkt 경기 기록과 ESPN 경기 기록(득점자·도움자, 2008~11은 문자중계)·RSSSF(우루과이·리베르타도레스)로 대조.
세로 2003~06은 Transfermarkt에 8경기만 있어 RSSSF 경기 줄(득점자·분)로 골 있는 7경기를 더함(출전 90분 추정, 크레스포·알렉시스 산체스 선례).
아마추어 CR 포롱고스(2024, OFI) 1경기 1도움은 raw/tm_games_youth_reserve.csv에만 있고 제외.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "god.js")
OUT_JSON = os.path.join(HERE, "godin.json")
ME = "54928"
ME_KO = "디에고 고딘"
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
OL = {r["gameId"]: r for r in rd("tm_two_leg_ties_otherlegs.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 리베르타도레스 2007 조별 나시오날 3-1 인테르나시오나우: TM 2007.2.20(23:45 UTC) → 2.21(ESPN 2007-02-21T23:45Z = 20:45 현지, RSSSF copa07 'Feb 21')
DATE_FIX = {"1173753": "2007-02-21"}
MIN_FIX = {}   # 출전 분 고침 없음(raw/discrepancies.txt M5·M6·M12 — Transfermarkt대로)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return OPP_FIX.get(o, o)
# 상대 이름을 다른 선수 자료와 맞춤: 2018.1.3·1.10 코파 32강 레이다(TM 'Lleida CF' = 그리즈만·디에고 코스타·카라스코 등 자료와 승점 표 map의 'Club Lleida Esportiu')
OPP_FIX = {"Lleida CF": "Club Lleida Esportiu"}
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "IT1", "URU1", "URUC", "URPL", "BRA1", "AR1N"}   # 우루과이 리길랴(리베르타도레스 진출 리그)는 리그(수아레스·카바니 선례)
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in ("CDR", "CIT", "BRC", "ARCA"):   # 16강까지 국내컵, 8강 이후 단계별
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "BRCM": return "dc"                  # 캄페오나투 미네이루: 단계와 관계없이 국내컵(헐크 선례)
    if cid in ("SUC", "USC", "SCBR"): return "df"  # 수페르코파(두 경기 결승)·UEFA 슈퍼컵·수페르코파 두 브라질 = 결승 비중
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid in ("EL", "UEFA", "ELQ"):
        if cid == "ELQ" or r.startswith("first round"): return "elq"   # UEFA컵 1라운드 = 유로파 예선(알렉시스 산체스 선례)
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"   # 32강('Second Round'·'3rd round'·'intermediate stage')·16강·8강
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"   # 조별·16강
    if cid == "CS":
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE or cid == "BRCM": return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "UEFA", "ELQ"): return (int(d < "2021-07-01"), 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CDR": return (int(d < "2019-07-01"), 1)                         # 코파 델 레이: 2018-19까지 원정 다득점·연장
    if cid == "SUC": return (1, 1)                                             # 두 경기 수페르코파(2017년까지): 원정 다득점·연장
    if cid in ("CLI", "CS"): return (int(d < "2022-01-01"), 0)                 # 리베르타도레스·수다메리카나: 2021년까지 원정 다득점, 연장 없이 승부차기
    if cid == "BRC": return (0, 0)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

TX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
def other_leg(gid):
    t = TIES.get(gid)
    if not t and gid in TX:   # raw/tm_two_leg_ties_extra.csv: '다른차전id 날짜 H/A 우리-상대 (club-opp)'
        m = re.match(r"\d+ \S+ [HA] (\d+)-(\d+) \(club-opp\)", TX[gid]["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
    if not t: sys.exit("다른 차전 없음 " + gid)
    oid = t["other_leg_id"]; club_name = G[gid]["club"]
    o = TIES.get(oid) or OL.get(oid)
    if not o: sys.exit("다른 차전 자료 없음 " + gid)
    fh, fa = map(int, re.match(r"(\d+)-(\d+)", o["final"]).groups())
    if o["home"] == club_name: return (fh, fa)
    if o["away"] == club_name: return (fa, fh)
    sys.exit("다른 차전 편 판정 실패 " + gid)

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
# 세로(2003 데뷔) → 나시오날 2006.7 → 비야레알 2007.8 → 아틀레티코 2010.7 → 인테르 2019.7 → 칼리아리 2020.9 → 아틀레치쿠 미네이루 2022.1 → 벨레스 사르스필드 2022.6(2023.7 은퇴)
CLUBS = [("cergod", "2006-07-01"), ("nacgod", "2007-08-01"), ("vilgod", "2010-07-01"), ("atmgod", "2019-07-01"), ("intgod", "2020-09-01"),
         ("caggod", "2022-01-12"), ("camgod", "2022-06-15"), ("velgod", None)]
TM_CLUB = {"14806": "cergod", "866": "nacgod", "1050": "vilgod", "13": "atmgod", "46": "intgod", "1390": "caggod", "330": "camgod", "1029": "velgod"}
CAL = {"camgod", "velgod"}   # 브라질·아르헨티나 클럽은 달력 연도 시즌(헐크·카바니 보카 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# 세로: Transfermarkt에 없는 골 경기(RSSSF tablesu/uru05·uru06 경기 줄; 10.29·11.2·12.3·12.7은 ESPN uru.1 경기 기록에도 고딘 골) — 출전 90분 추정
#  (날짜, 상대, 홈1/원정0, 분, 골 전 우리, 골 전 상대, 라벨, 합산 tie, 출처)
LV_ANNUAL = "우루과이 1부 2005-06 연간 {}위/18팀"
X_CERRO = [
 ("2005-04-10", "Paysandú FC", 0, 45, 1, 2, "우루과이 1부 2005 14위/18팀 (Torneo Uruguay Especial 2005, 경기 날짜에 진행 중이던 단계 순위)", None, "RSSSF 단독"),
 ("2005-10-29", "Club Plaza Colonia", 1, 75, 1, 0, LV_ANNUAL.format(16), None, "RSSSF 75분·ESPN 76분"),
 ("2005-11-02", "Liverpool FC Montevideo", 0, 30, 0, 0, LV_ANNUAL.format(7), None, "RSSSF 30분·ESPN 35분"),
 ("2005-12-03", "CD Colonia (Juan Lacaze, CO)", 0, 81, 0, 0, LV_ANNUAL.format(13), None, "RSSSF 81분·ESPN 82분"),
 ("2005-12-07", "Defensor Sporting Club", 0, 65, 2, 2, LV_ANNUAL.format(2), None, "RSSSF 65분·ESPN 66분"),
 ("2005-12-14", "Club Plaza Colonia", 0, 60, 1, 2, LV_ANNUAL.format(16), [1, 0, 0, 0, 0, 0], "RSSSF 단독(강등 플레이오프 1차전)"),
 ("2005-12-18", "Club Plaza Colonia", 1, 16, 0, 0, LV_ANNUAL.format(16), [2, 1, 2, 2, 0, 0], "RSSSF 단독(강등 플레이오프 2차전)"),
]
for x in X_CERRO:
    if any(m[0] == x[0] for m in M): sys.exit("세로 추가 경기 날짜 겹침 " + x[0])
    M.append([x[0], x[1], "lg", 90, 1])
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

EV_MIN_FIX = {}   # 골 시각 고침 없음(ESPN과 3분 이상 다른 2골은 Transfermarkt 시각: 2007.4.12 벨레스 32분, 2012.9.23 바야돌리드 22분)
G_DROP = {}       # 빼는 골 없음
GAC = rd("godin_ga_check.csv")
ESPN_A = {(r["tm_gameId"], r["tm_minute"]) for r in GAC if r["event"] == "assist" and r["espn_keyevent"].startswith("ESPN assister = Godin")}
ESPN_COMM = {(r["tm_gameId"], r["tm_minute"]) for r in GAC if r["event"] == "assist" and r["espn_commentary_assister"].startswith("Diego God")}
A_CHECK = {     # 따로 판정한 Transfermarkt 도움(judgments.md 4절)
 "4426490|70": (True, "2006.10.1 프로그레소 원정 70분 디에고 알론소 헤더 골: TM 유형 Header, ESPN(우루과이 2006은 도움자·문자중계 없음)·RSSSF는 도움자를 적지 않음 — 반박 출처가 없어 2014.8 이전 선례대로 넣음"),
 "88430|101": (True, "2008.1.16 코파 16강 2차전 레크레아티보전 연장 101분 로시 골: TM 유형 Pass, ESPN 도움자 없음(그 시기 도움 자료 없음), 기사는 득점자만 — 반박 출처가 없어 2014.8 이전 선례대로 넣음"),
 "78982|62": (True, "2008.1.19 발렌시아전 62분 카프데빌라 골: TM 유형 Pass, soccer-spain.com 경기 기사 '고딘이 코너킥을 머리로 떨어뜨려 준 공을 카프데빌라가 가까이에서 밀어 넣음' → 헤더 연결 도움으로 넣음"),
}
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
    if (gid, e["minute"]) in ESPN_COMM:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 문자중계 도움(유형 " + (t or "빈칸") + ")")); return None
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
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
# ESPN·FotMob에만 있는 도움(넣지 않음): 2013.12.15 발렌시아전 59분 디에고 코스타 골
judg.append(("도움 제외", "2013-12-15", "Valencia CF", "59", "Diego Costa", "ESPN 키 이벤트·FotMob(다른 수집기 캐시)만 고딘 도움(같은 Opta 계열 자료 하나로 봄), Transfermarkt는 도움자 없음, LaLiga·Sports Mole 기사는 만든 선수를 적지 않음(Sports Mole: 코스타가 박스로 몰고 들어가 마무리) → 넣지 않음"))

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "god.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("rodri", "hummels", "thiagosilva", "cancelo"):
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
exec(open(os.path.join(HERE, "man_godin.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    y = d[:4]; s = eu(d)
    return [s, y, f"{y}/Apertura", f"{y}/Clausura", f"{s}/Apertura", f"{s}/Clausura"]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid, lv_force=None):
    if lv_force is None:
        cand, vals = same_match(o, d)
        if len(vals) == 1:
            e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
            ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
        if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    if lv_force is not None:
        e = lv_value(lv_force, d, o); ELO_SRC["직접 라벨(RSSSF 추가 경기)"] += 1
        ELO_LOG[(o, d)] = ("force", e, lv_force); NEW_TS[(o, d)] = (e, lv_force); return e, lv_force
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
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
for d, o, home, mi, gf, ga, lv, tie, srcs in X_CERRO:
    elo, lv2 = opp_elo(o, d, "URU1", lv)
    row = ["g", o, elo, "lg", mi, gf, ga, 0, 0, d, 0, 0, lv2, 0]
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
ESPN_N = sum(1 for r in GAC if r["event"] == "goal" and r["espn_keyevent"].startswith("ESPN scorer = Godin"))
ESPN_DIFF = [(r["date_local"], r["tm_minute"], r["espn_keyevent"]) for r in GAC if r["event"] == "goal" and not r["espn_keyevent"].startswith("ESPN scorer = Godin")]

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
VRE = re.compile(r"Diego God[ií]n|^God[ií]n$|고딘")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(고딘 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("고딘 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 고딘 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
    if club_of(ldate(g)) in CAL or "/" not in g["season"]: continue   # 달력 연도 대회(남미 대회 등)는 TM 시즌 표기가 연도
    if season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"cergod": ("세로", "2003~2006"), "nacgod": ("나시오날", "2006~2007"), "vilgod": ("비야레알", "2007~2010"), "atmgod": ("아틀레티코 마드리드", "2010~2019"),
           "intgod": ("인테르", "2019~2020"), "caggod": ("칼리아리", "2020~2022"), "camgod": ("아틀레치쿠 미네이루", "2022"), "velgod": ("벨레스 사르스필드", "2022~2023")}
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
    print("ESPN", ESPN_N, ESPN_DIFF)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_godin.py"), encoding="utf-8").read())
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GOD_E={J(E)};\nconst GOD_M={J(M)};\nconst GOD_NOTE={J(NOTE)};\n")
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
