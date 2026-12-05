#!/usr/bin/env python3
"""마이클 에시앙 (Michael Essien, Transfermarkt 5588): raw/ -> essien.json + players/essien/ess.js (판정 근거는 judgments.md)

  python3 players/essien/build_essien.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/essien/build_essien.py --debug | --stat | --ties

테리 build 스크립트(같은 수집기 raw 형식)를 에시앙에 맞춰 고친 것. FotMob 없음 — 골·도움은 ESPN(2001-02부터, 도움자는 2012년부터)·
friardale 첼시 경기 기사(PA)·soccerbase·영어 위키백과 시즌 경기 상자·웹 기사와 대조. 순위 라벨 행의 Elo는 tools/league_rank_apply.py parse()/value()
(+ tools/league_points.py 승점 모형)로 라벨에서 계산. 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이
elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 man_essien.py의 직접 라벨(순위는 raw/ranks.txt).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "ess.js")
OUT_JSON = os.path.join(HERE, "essien.json")
ME = "5588"
ME_KO = "마이클 에시앙"
CUTOFF = "2026-12-04"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 첼시 U21(TM 9250) 1경기는 team_level youth/reserve → 제외. 피알라 프레시덴(INPP, 2018.1.16 스리위자야전 70분)은 시즌 전 초청 대회 → 제외
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior" and g["competitionId"] != "INPP"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 2006 웨스트햄 홈 4-1: TM 4.8 → 4.9(soccerbase·영어 위키백과·경기 기사, 다른 첼시 선수 자료(드로그바·램퍼드·크레스포·로번·테리)도 4.9)
DATE_FIX = {"38058": "2006-04-09"}
# 출전 분(경기 JSON 교체 기록): 2005.10.26 리그컵 3라운드 찰턴전(연장·승부차기, 선발·교체 없음) 120분(API 90, 테리 자료와 같음)
MIN_FIX = {"992876": 120}
MIN_EST = set()
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"Persikabo 1973": "PS TNI", "Bhayangkara Presisi Lampung FC": "Bhayangkara FC"}   # 인도네시아: 2017년 당시 이름(TM은 뒤에 바뀐 이름)
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return OPP_NAME.get(o, o)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"GB1", "FR1", "ES1", "IT1", "GR1", "IN1L", "AZ1"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in ("GBCS", "FRCH"): return "df"                 # 커뮤니티 실드·트로페 데 샹피옹 = 국내컵 결승 비중(기존 선수 자료와 같음)
    if cid == "ELQ": return "elq"                           # 유로파리그 1차 예선(서바일 2019)
    if cid == "EPP": return "elk"                           # 컵위너스컵 8강 = 유로파 토너먼트(아넬카·바티스투타 선례)
    if cid == "EL":
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                        # 32강(intermediate stage)·16강·8강(다른 첼시 선수 자료와 같음)
    if cid in ("FAC", "CGB", "FRC", "FRL", "CDR", "GRP"):
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or (cid == "FAC" and (r.startswith("sixth") or r.startswith("6th"))): return "dk"   # FA컵 6라운드 = 8강(쿠프 드 프랑스 'Sixth Round'는 64강 다음 32강)
        return "dc"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"         # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                        # 2라운드·3라운드·32강(intermediate stage)·16강·8강 = 토너먼트(데포·비두카·세도르프 선례)
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if "16" in r: return "cl16"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
        return "clk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid == "FAC": return 1                               # FA컵 재경기(TM '3rd round 2nd leg' 사우스엔드 2009.1.14 포함)는 단판
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    if cid in ("CGB", "CL", "ELQ", "CDR", "GRP"): return (1, 1)   # UEFA 대회(2020-21까지)·리그컵 준결승·코파 델 레이(2018-19까지)·그리스 컵: 원정 다득점·연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    t = TIES.get(gid)
    if not t: sys.exit("다른 차전 없음 " + gid)
    oid = t["other_leg_id"]; club_name = G[gid]["club"]
    o = TIES[oid]; fh, fa = map(int, re.match(r"(\d+)-(\d+)", o["final"]).groups())
    if o["home"] == club_name: return (fh, fa)
    if o["away"] == club_name: return (fa, fh)
    sys.exit("다른 차전 편 판정 실패 " + gid)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd or g["competitionId"] == "FAC": return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# 클럽 구분: Transfermarkt 이적 기록 날짜(tm_transfer_history.json)
CLUBS = [("basess", "2003-07-01"), ("lyoess", "2005-08-19"), ("cheess", "2012-08-31"), ("rmaess", "2013-07-01"), ("cheess", "2014-01-27"),
         ("miless", "2015-07-01"), ("panaess", "2017-03-13"), ("perbess", "2019-03-16"), ("sabess", None)]
TM_CLUB = {"595": "basess", "1041": "lyoess", "631": "cheess", "418": "rmaess", "5": "miless", "265": "panaess", "14105": "perbess", "57890": "sabess"}
JUL10 = {"basess", "lyoess", "sabess"}; CAL = {"perbess"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    y = int(d[:4]); m = int(d[5:7]); k = club_of(d)
    if k in CAL: return str(y)
    s_ = y if (m >= 8 or (k in JUL10 and d[5:] >= "07-10")) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
ADD_M = []   # Transfermarkt에 없는 경기 없음(en.wiki 경력 표·soccerbase와 경기 수 같음)
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    row = [ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"] or 0))]
    if g["gameId"] in MIN_EST: row.append(1)
    M.append(row)
M += ADD_M
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# 골 시각 고침 없음(모든 골이 ESPN·영어 위키백과 시즌 경기 상자와 ±2분 안)
ORDER_FIX = {}
EV_MIN_FIX = {}
EV_MIN_FIX_M = {}
for gid, order in ORDER_FIX.items():
    def k_(e):
        for i, o in enumerate(order):
            mm_, _, sc = o.partition("|")
            if e["minute"] == mm_ and (not sc or e["scorer"] == sc): return i
        return 99
    EVS[gid] = sorted(EVS[gid], key=k_)

A_CHECK = {     # 경기 기사로 판정한 Transfermarkt 도움(judgments.md 4절, 기사 원문 raw/articles·web_checks.csv)
 "83386|73": (False, "2007.11.28 챔스 조별 로센보리 원정 73분 조 콜 골: TM 유형 'Shot on goal', 기사(friardale, PA) 에시앙의 슈팅이 막힌 뒤 조 콜이 리바운드를 넣음 → 슈팅 리바운드"),
 "1028913|46": (False, "2010.8.14 웨스트브롬전 45+1분 드로그바 직접 프리킥 골: TM 유형 빈칸이나 기사(friardale, PA) '물룸부가 에시앙을 걸어 넘어뜨렸고 드로그바가 프리킥을 수비벽 사이로' → 프리킥 유도(패스 아님)"),
 "2370513|25": (False, "2013.10.29 리그컵 16강 아스널 원정 25분 아스필리쿠에타 골: TM 유형 Pass이나 기사(friardale, PA) '에시앙이 램지와 공을 다툰 뒤 젱킨슨이 파비안스키에게 헤더 백패스를 짧게 했고 아스필리쿠에타가 가로채 넣음' → 마지막 터치가 상대 실수(흐른 공)"),
 "55625|92": (True, "2006.12.23 위건 원정 90+2분 로번 골: TM 유형 빈칸, 기사 '뛰어난 개인 골·로번이 돌파해 20m 슛'(만든 장면 설명 없음) — 패스를 부정하는 출처가 없어 2014.8 이전 선례대로 넣음"),
 "2884606|3": (False, "2017.10.15 PSM 마카사르 원정 3분 페브리 하리야디 골: 2014.8 이후 TM 단독(유형 빈칸) 도움. ESPN은 도움자 없음(인도네시아 리그 도움 자료 없음), 독립 기사 중 리푸탄6('에시앙의 패스를 마무리')만 에시앙을 적고 볼라닷컴·JPNN·안타라는 만든 선수를 적지 않음 → 다른 출처 두 곳 조건을 못 채워 뺌"),
 "947042|87": (True, "2007.10.31 리그컵 16강 레스터전 87분 셰우첸코 골: TM 유형 빈칸(에시앙 80분 투입), 기사(아이리시 타임스 '셰우첸코의 좋은 터닝 슈팅', 아이리시 이그재미너·RTE)는 만든 선수를 적지 않음 — 반박 출처가 없어 선례대로 넣음"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    k = f"{gid}|{mins(e['minute'])[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 단독(유형 " + (t or "빈칸") + ") 선례대로 넣음")); return None
    sys.exit("2014.8 이후 도움 " + k)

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
        mi, dm = mins(EV_MIN_FIX_M.get((gid, e["minute"]), EV_MIN_FIX.get((gid, e["scorer"]), e["minute"])))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), e["minute"], e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0   # PK 막힌 뒤 리바운드 골은 일반 골
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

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
NO_ALIAS = {"cd nacional"}   # 별칭 표가 우루과이 Club Nacional 쪽에 'CD Nacional'을 묶어 둠 — 마데이라의 CD 나시오날은 따로
def key(n):
    k = norm(n); k = MANUAL_ALIAS.get(k, k)
    if k in NO_ALIAS: return k
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 이 선수만 쓴 팀-시즌만 건너뜀
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", ROOT, "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
if not TRACKED:
    TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "ess.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("vandijk", "kimminjae", "casemiro", "lozano"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "hamburger", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913", "1846", "05", "04", "96", "1919"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
def same_match(o, d, cid):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand:   # 표기만 다른 같은 팀(토큰 비교). 두 이름이 같은 시즌의 서로 다른 팀으로 표에 있으면 쓰지 않음(예: Real Madrid / Atlético de Madrid)
        s_ = eu(d)
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o)
                and not ((key(x[1]), s_) in TABLE and (key(o), s_) in TABLE)]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
    return cand, {(x[2], x[12]) for b, x in cand}
SAME_FALLBACK = []

# ---------------------------------------------------------------- 순위 라벨 → Elo (tools/league_rank_apply.py)
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools"))
import league_points as PTS
MAPNEED = []
_SW = {"fc", "afc", "the"}
def _nn(n): return " ".join(t for t in norm(n).split() if t not in _SW)
def lv_value(lv, d, o=None):
    mm = re.match(r"^(\S+) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
    if mm:   # 순위 없음: 그 나라·단계·시즌 기준점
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

def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def seasons_for(cid, d):
    if cid in ("FRCH",) and d[5:7] == "07": return [eu(d[:4] + "-08-01"), d[:4]]   # 7월 트로페 데 샹피옹 = 새 시즌(아이유 자료 선례)
    return [eu(d), d[:4]]

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_essien.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d, cid)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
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

ADD_E = []   # 추가 골 없음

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
for typ, d, o, comp, mi, dm, gf, ga, ko, pk in ADD_E:
    elo, lv = opp_elo(o, d, "FAC")
    E.append([typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, dm, lv, 0])
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv and "--mapneed" not in sys.argv:
    print(ELO_SRC)
    seen = set()
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]):
        k = (o, v[1], v[2])
        if k in seen: continue
        seen.add(k); print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

# ---------------------------------------------------------------- ESPN 골 대조(2001-02 이후)
ESPN_CHK = rd("espn_essien_check.csv")
ESPN_N = sum(1 for r in ESPN_CHK if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Essien"))
ESPN_GAMES = len({r["tm_gameId"] for r in ESPN_CHK if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Essien")})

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
def same_team(a, b, d):
    if key(a) == key(b): return True
    if (key(a), eu(d)) in TABLE and (key(b), eu(d)) in TABLE: return False   # 서로 다른 두 팀(예: Real Madrid / Atlético de Madrid)
    return bool(toks(a)) and toks(a) == toks(b)
CROSS = []
VRE = re.compile(r"Michael Essien|에시앙")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(에시앙 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        if x[0] == "g" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "a" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 골에 에시앙 도움 표기", b, x[9], x[4], x[1], "에시앙 자료에 도움 없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1], r[9])]
            if hit: CROSS.append(("에시앙 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음", "타인 행 도움자: " + str(hit[0][13])))
    for r in E:
        for x in oe:
            if x[9] == r[9] and same_team(x[1], r[1], r[9]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회", "단판"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], x[1], dd))
                break
    for m in M:
        for mm in om:
            if mm[0] == m[0] and key(mm[1]) == key(m[1]) and mm[2] != m[2]:
                CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        if any(mm[0] == m[0] and key(mm[1]) == key(m[1]) for mm in om): SHARED[b] += 1

# ---------------------------------------------------------------- 클럽·시즌
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    _s = season_of(ldate(g)); _s = _s if len(_s) == 4 else _s[2:4] + "/" + _s[5:7]
    if _s != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"basess": ("바스티아", "2000~2003"), "lyoess": ("리옹", "2003~2005"), "cheess": ("첼시", "2005~2014"), "rmaess": ("레알 마드리드 (임대)", "2012~2013"),
           "miless": ("AC 밀란", "2014~2015"), "panaess": ("파나티나이코스", "2015~2016"), "perbess": ("페르시브 반둥", "2017"), "sabess": ("서바일", "2019~2020")}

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
    for a in A_STATUS:
        if not a[4].startswith("2014.8 이전"): print(a)
    print("TM 단독 유지", sum(1 for a in A_STATUS if a[4].startswith("2014.8 이전")))
    for c in CROSS: print(c)
    print("ESPN", ESPN_N, ESPN_GAMES); print("SAME_FALLBACK", SAME_FALLBACK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_essien.py"), encoding="utf-8").read())   # NOTE_LINES
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "cwc", "clg", "cl16"]:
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
    if r[9] > CUTOFF: problems.append(("기준일 뒤", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const ESS_E={J(E)};\nconst ESS_M={J(M)};\nconst ESS_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "map_need": sorted(set(MAPNEED)),
               "table_label_diffs": TABLE_DIFF, "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
