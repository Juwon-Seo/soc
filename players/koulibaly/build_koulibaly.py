#!/usr/bin/env python3
"""칼리두 쿨리발리 (Kalidou Koulibaly, Transfermarkt 93128): raw/ -> koulibaly.json + players/koulibaly/kou.js (판정 근거는 judgments.md)

  python3 players/koulibaly/build_koulibaly.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/koulibaly/build_koulibaly.py --debug | --stat | --ties | --map
  선택: --no-forfeit(2026.5.7 메데인 몰수 경기 출전 빼기), --no-tmonly(2014.8 전 Transfermarkt 단독 도움 5개 빼기)

조르지뉴 build(같은 수집기 raw 형식)에 칸셀루·밀린코비치사비치·미트로비치 build의 프랑스·벨기에·사우디·AFC 대회 처리를 합친 것.
골은 ESPN 경기 기록·위키백과·voetbalkrant(벨기에)와 대조, 도움은 2014.8 전 Transfermarkt 경기 기록 + voetbalkrant 문자 중계,
뒤는 Transfermarkt + ESPN 득점 기록 도움자·문자 중계·선수 통계, 기사(judgments.md 4절).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "kou.js")
OUT_JSON = os.path.join(HERE, "koulibaly.json")
ME = "93128"
ME_KO = "칼리두 쿨리발리"
GAP = "2014-08-01"
CUTOFF = "2026-12-16"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
CLUBNAME = {r["id"]: re.sub(r"^\[.*?\]\s*", "", r["name"]) for r in rd("tm_club_names.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라·도시 시간대) 그대로. 사우디 4경기 TM 자리표시(베를린 0시)는 수집 단계에서 현지 날짜로 고쳐져 있음(ESPN·다른 선수 자료와 같음).
# 2013.10.6 헨트 원정: nl.wiki 10.5, TM·ESPN·voetbalkrant 경기 보고서(일요일 저녁, 2013.10.6 게재) 10.6 → 10.6(judgments.md 2절)
DATE_FIX = {}
# 출전 분: TM 그대로(연장 경기 11개는 TM 값이 실제 길이·교체·퇴장과 맞음, 2020.6.17 코파 이탈리아 결승은 연장 없이 승부차기 90 — judgments.md 2절)
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp_raw(n):
    if n.isdigit(): n = CLUBNAME[n]
    n = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", n).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", n).strip()
def opp(g): return opp_raw(g["opponent"])
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"FR2", "BE1", "EJPL", "IT1", "GB1", "SA1"}   # EJPL = 벨기에 챔피언십 플레이오프(리그 비중)
SUPER = {"SCI", "BESC"}                               # 수페르코파 이탈리아나·벨기에 슈퍼컵 = 국내컵 결승 비중
CUPS = {"FRC", "CCB", "CIT", "FAC", "CGB", "SAKC"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid == "SASS": return "dsf" if r.startswith("semi") else "df"   # 사우디 슈퍼컵 4팀(밀린코비치사비치·미트로비치 자료와 같음)
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"     # 쿠프 드 프랑스 3~5라운드(TM 표기), 벨기에컵 6라운드·16강, 코파 이탈리아 16강, FA컵·리그컵 3라운드, 킹스컵 1라운드·16강
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "ELQ": return "elq"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                        # 32강('intermediate stage')·2라운드(32강)·16강·8강
    if cid == "ARBC":   # 아랍 클럽 챔피언스컵 2023(밀린코비치사비치 자료와 같음)
        if r.startswith("group"): return "arab"
        if r.startswith("quarter"): return "arabk"
        if r.startswith("semi"): return "arabsf"
        if r.startswith("final"): return "arabf"
    if cid in ("AFCL", "ACLE"):
        if r.startswith(("group", "last 16", "round of 16")): return "acl"
        if r.startswith("quarter"): return "aclk"
        if r.startswith("semi"): return "aclsf"
        if r.startswith("final"): return "aclf"
    if cid == "KLUB": return "cwc"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0                     # 챔스·유로파·AFC 챔스·아랍 클럽컵 조별, 클럽 월드컵 2025 조별(리그식)
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "CLQ", "ELQ"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CIT": return (1, 1) if d < "2022-07-01" else (0, 1)
    if cid == "CCB": return (1, 1)     # 벨기에컵 8강·준결승 두 경기: 원정 다득점·연장(미트로비치·토르강 아자르 자료와 같음)
    if cid in ("AFCL", "ACLE"): return (0, 1)   # AFC 챔스 2023-24부터 원정 다득점 없음
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    t = TIES.get(gid); club = G[gid]["clubId"]
    if t:
        oid = t["other_leg_id"]
        if oid in MI:
            o = MI[oid]; fh, fa = map(int, re.match(r"(\d+)-(\d+)", o["final"]).groups())
            if o["home_id"] == club: return (fh, fa)
            if o["away_id"] == club: return (fa, fh)
    x = TIES_X.get(gid)
    if x:
        m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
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

# ---------------------------------------------------------------- 클럽·시즌
# 메스(2010.7 유소년에서 1군) → 2012.7.1 헹크 → 2014.7.1 나폴리 → 2022.7.16 첼시 → 2023.7.1 알힐랄(Transfermarkt 이적 기록)
CLUBS = [("metkou", "2012-07-01"), ("gnkkou", "2014-07-01"), ("napkou", "2022-07-16"), ("chekou", "2023-07-01"), ("hilkou", None)]
TM_CLUB = {"347": "metkou", "1184": "gnkkou", "6195": "napkou", "631": "chekou", "1114": "hilkou"}
CAL = set()
JUL10 = {"hilkou"}   # 알힐랄: 7월 10일 기준(아랍 클럽컵 2023.7.27~ → 2023-24, 클럽 월드컵 2025.6~7.4 → 2024-25; 밀린코비치사비치·칸셀루 자료와 같음)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
NO_ADD = set(a for a in sys.argv if a.startswith("--no-"))
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# Transfermarkt에 없는 경기 없음(모든 시즌 TM = 위키백과 합계)
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["goal_desc"] == "Own goal" or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m

EV_MIN_FIX = {}
PK_NO = set()   # PK 골 없음

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"], r["tm_scorer"])] = r
# 도움 판정(judgments.md 4절): 키 = "TM 경기 id|분"
A_CHECK = {
    # 우디네세 원정 35분 라흐마니: TM 'Shot on goal'. ESPN 문자 중계 '쿨리발리 왼발 슈팅이 오른쪽으로 빗나감' 직후 라흐마니가 골문 앞에서 머리로 방향을 바꿔 넣음
    # (90min '쿨리발리가 잘못 맞혔지만 라흐마니에게 연결', goal.com 평점 '라흐마니 골도 그의 도움', ESPN 득점 기록 도움자) → 동료가 빗나간 슈팅 방향만 바꾼 골 = 도움
    "3614559|35": (True, "TM 'Shot on goal'이지만 빗나가던 슈팅을 라흐마니가 머리로 방향만 바꾼 골(ESPN 득점 기록 도움자·문자 중계, 90min, goal.com)"),
    # 코파 이탈리아 16강 베로나전 12분 메르턴스: TM 단독(ESPN 도움자 없음), 기사(코리에레 델로 스포르트·football-italia 등)는 하프라인부터 단독 돌파 → 두 번째 출처 없음
    "2642691|12": (False, "2014.8 이후 Transfermarkt 단독(ESPN 도움자 없음, 기사는 메르턴스 단독 돌파)"),
}
# TM에 없는 도움(ESPN 득점 기록 도움자·문자 중계 'Assisted by Kalidou Koulibaly' + footmercato 경기 기록 'PD K. Koulibaly') — 2017.9.23 SPAL 원정 83분 굴람(2-2 → 2-3)
ADD_ASSIST = [("2897217", "83", "Faouzi Ghoulam")]
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e) and t == "Shot on goal": return "상대 자책골 유도(Transfermarkt 유형 'Shot on goal', voetbalkrant '고도가 쿨리발리의 공을 골라인에서 걷어내지 못함')"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    s = SEC.get((e["date_local"], tm_min(e), e["scorer"])) or {}
    if s.get("espn_keyevent_assister") == "Kalidou Koulibaly":
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+ESPN 득점 기록 도움자·문자 중계(유형 " + (t or "빈칸") + ")")); return None
    src = s.get("second_sources", "")
    if "voetbalkrant" in src or "arabnews" in src:
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+" + src.split(" ")[0] + "(유형 " + (t or "빈칸") + ")")); return None
    if s.get("espn_roster_assists") == "1":
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+ESPN 선수 통계 도움 1(사우디 리그 ESPN 득점 기록에 도움자 칸 없음, 유형 " + (t or "빈칸") + ")")); return None
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM 단독(유형 " + (t or "빈칸") + ")")); return None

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
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            if (gid, tm_min(e)) in PK_NO:
                pk = 0
                judg.append(("PK 막힌 뒤 리바운드 골(PK 아님)", ldate(g), opp(g), tm_min(e)))
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

for gid, mn, sc in ADD_ASSIST:
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        if e["minute"].strip() == mn and e["scorer"] == sc:
            if e["assist_id"]: sys.exit("TM 도움자 있음 " + gid)
            bh, ba = map(int, e["score_before_home_away"].split("-"))
            gf, ga = (bh, ba) if side == "h" else (ba, bh)
            raw_rows.append(("a", gid, int(mn), 0, gf, ga, 0, sc))
            A_STATUS.append((ldate(g), gid, mn, sc, "TM 도움자 없음, ESPN 득점 기록 도움자·문자 중계 + footmercato 경기 기록"))
            break
    else: sys.exit("추가 도움 골 없음 " + gid)

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): print("  [PK 수 차이]", gid, ldate(g), g["penGoals"], sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"))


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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "kou.js") or "src/data/" + b not in TRACKED: continue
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
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False   # 서로 다른 두 팀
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
exec(open(os.path.join(HERE, "man_koulibaly.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if club_of(d) in CAL:
        if cid in ("KLUB", "FIC1"): return [eu(d), d[:4]]          # 클럽 월드컵·인터콘티넨털컵 유럽·아프리카 상대는 가을~봄 시즌
        return [d[:4], eu(d)]
    return list(dict.fromkeys([season_of(d), eu(d), d[:4]]))
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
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

# ---------------------------------------------------------------- 골 대조(ESPN·위키)
GAE = [r for r in rd("koulibaly_goal_assist_events.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GAE if re.match(r"\d+'.*Koulibaly /", r["espn_goal"]))
SB_N = 0
GOAL_MIN_DIFF = []
for r in GAE:
    a = mins(r["tm_minute"])[0]
    m = re.match(r"(\d+)'(?:\+(\d+)')?", r["espn_goal"])
    if m:
        b = int(m.group(1)) + int(m.group(2) or 0)
        if a != b: GOAL_MIN_DIFF.append((r["date_local"], r["tm_minute"], "ESPN " + str(b)))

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
VRE = re.compile(r"Koulibaly|쿨리발리")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(콜 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("콜 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 콜 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
DATE_DIFF = []
import datetime as _dt
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌 점검
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s_ = season_of(ldate(g)); tms = g["season"]
    if len(s_) == 4:
        if s_ != tms and not (g["competitionId"] == "FIC1" and tms == "25/26"): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s_)
    elif g["competitionId"] == "ARBC" and tms == "22/23": pass   # 아랍 클럽컵 2023(TM 시즌 22/23)은 7월 10일 기준 2023-24(밀린코비치사비치 자료와 같음)
    elif g["competitionId"] == "KLUB" and tms == "2025": pass   # 클럽 월드컵 2025(TM 시즌 2025)는 7월 10일 기준 2024-25
    elif ldate(g)[5:7] != "07" and s_[2:4] + "/" + s_[5:7] != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + ldate(g))
CLUB_KO = {"metkou": ("메스", "2010~2012"), "gnkkou": ("헹크", "2012~2014"), "napkou": ("나폴리", "2014~2022"),
           "chekou": ("첼시", "2022~2023"), "hilkou": ("알힐랄", "2023~")}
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
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("ESPN", ESPN_N, "SB", SB_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_koulibaly.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "POCC", "ELQ", "GB1", "GB2", "GB3", "CGB", "FAC", "KLUB"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const KOU_E={J(E)};\nconst KOU_M={J(M)};\nconst KOU_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "goal_minute_diffs": GOAL_MIN_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
