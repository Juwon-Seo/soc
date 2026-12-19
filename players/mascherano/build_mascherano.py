#!/usr/bin/env python3
"""하비에르 마스체라노 (Javier Mascherano, Transfermarkt 19981, ESPN 40380): raw/ -> mascherano.json + players/mascherano/jms.js (판정 근거는 judgments.md)

  python3 players/mascherano/build_mascherano.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/mascherano/build_mascherano.py --debug | --stat | --ties

피케(바르셀로나)·테베스(리베르타도레스·코린치안스·아르헨티나 대회) build 스크립트를 마스체라노에 맞춰 고친 것. FotMob 없음 —
골·도움은 ESPN 경기 기록·lfchistory.net·Pagina/12 등 경기 기사(raw/web_checks.csv)와 대조.
순위 라벨 행의 Elo는 tools/league_rank_apply.py parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "jms.js")
OUT_JSON = os.path.join(HERE, "mascherano.json")
ME = "19981"
ME_KO = "하비에르 마스체라노"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIEX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 코린치안스 2006 세리에 A 두 경기: TM 경기 시각(UTC)을 상파울루 시간으로 바꾸면 8.15·8.22이나 ESPN·RSSSF braz06 일정은 8.16(수)·8.23(수)
# (테베스 자료 tvz.js도 2006.8.16 플루미넨시) → 8.16·8.23
DATE_FIX = {}
for _g in GAMES:
    if _g["date_local"] == "2006-08-15" and "Fluminense" in _g["opponent"]: DATE_FIX[_g["gameId"]] = "2006-08-16"
    if _g["date_local"] == "2006-08-22" and "Juventude" in _g["opponent"]: DATE_FIX[_g["gameId"]] = "2006-08-23"
assert len(DATE_FIX) == 2, DATE_FIX
MIN_FIX = {}   # 출전 분 고침 없음(퇴장 9경기·연장 없는 승부차기 2경기 모두 TM 선수 경기 성적 값)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"GB1", "ES1", "ARG1", "ARGC", "BRA1", "CSL", "AR1N"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid == "CDLP":   # 코파 데 라 리가 프로페시오날 2020(코파 마라도나) 조별 단계 = 1부 전 팀 리그식(테베스 선례)
        if r.startswith("group"): return "lg"
        sys.exit("CDLP 라운드 " + rnd)
    if cid == "BCP1": return "dc"   # 캄페오나투 파울리스타(주 선수권, 테베스·네이마르 선례)
    if cid in ("CDR", "FAC", "CGB", "CHFA", "ARCA"):   # 16강까지 국내컵, 8강 이후 단계별
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid in ("SUC", "USC"): return "df"   # 수페르코파(두 경기 결승)·UEFA 슈퍼컵 = 국내컵 결승 비중
    if cid == "KLUB": return "cwc"
    if cid == "CLQ": return "clq"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"   # UEFA컵 2006-07 1라운드 = 유로파 예선(테베스 선례)
        sys.exit("UEFA 라운드 " + rnd)
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"   # 32강(Second Round)·16강·8강
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"
    if cid == "CS":
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid == "FAC": return 1
    if "leg" in r: return 0
    if cid in LEAGUE or cid in ("BCP1", "CDLP"): return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    r = rnd.lower()
    if cid in ("CL", "EL", "CLQ", "UEFA"): return (int(d < "2021-07-01"), 1)
    if cid == "CDR": return (int(d < "2019-07-01"), 1)
    if cid == "SUC": return (1, 1)
    if cid == "CLI":
        if d < "2005-01-01": return (0, 0)              # 2004년까지 원정 다득점·연장 없이 승부차기(리켈메·테베스 선례)
        if r.startswith("final") and d >= "2008-01-01": return (0, 1)
        return (1, 0)
    if cid == "CS": return (1, 0)                       # 리켈메·팔카오·테베스 선례
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    """(우리, 상대) 다른 차전 스코어"""
    if gid in TIEX:
        mm = re.match(r"\d+ \S+ [HA] (\d+)-(\d+) \(club-opp\)", TIEX[gid]["other_leg"])
        if mm: return (int(mm.group(1)), int(mm.group(2)))
    m = MI[gid]
    if not m["other_leg_score"]: sys.exit("다른 차전 없음 " + gid)
    oh, oa = map(int, m["other_leg_score"].split("-"))   # 다른 차전의 홈-원정 순
    return (oa, oh) if side_of(gid) == "h" else (oh, oa)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd or g["competitionId"] == "FAC": return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 리버 플레이트(2003.8 데뷔) → 코린치안스(2005.7) → 웨스트햄(2006.8.31) → 리버풀(2007.1 임대 등록, 2008.2 완전 이적) → 바르셀로나(2010.8.28)
# → 허베이 화샤 싱푸(2018.1.26) → 에스투디안테스(2019.11 계약, 첫 경기 2020.1.25) → 2020.11.15 은퇴
CLUBS = [("rivjms", "2005-07-05"), ("corjms", "2006-08-31"), ("whjms", "2007-02-01"), ("livjms", "2010-08-28"),
         ("barjms", "2018-01-26"), ("hebjms", "2019-12-01"), ("estjms", None)]
TM_CLUB = {"209": "rivjms", "199": "corjms", "379": "whjms", "31": "livjms", "131": "barjms", "36630": "hebjms", "288": "estjms"}
CAL = {"rivjms", "corjms", "hebjms", "estjms"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d): return d[:4] if club_of(d) in CAL else eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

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

EV_MIN_FIX = {}   # 골 시각 고침 없음(2005.2.23 올메도전 골: TM 18분 = Pagina/12 18분; ESPN 17분·RSSSF 16분)
G_DROP = {}       # TM 골 중 뺄 것 없음(2009.11.29 에버턴전 12분은 TM도 요보 자책골)

ESPN_A = {(r["tm_gameId"], r["tm_minute"]) for r in rd("espn_mascherano_check.csv") if r["role"] == "assist" and r["result"].startswith("ESPN assister = Mascherano")}
A_CHECK = {     # 경기 기사로 판정한 Transfermarkt 도움(judgments.md 4절, raw/web_checks.csv)
 "3297728|31": (True, "2004.5.26 리베르타도레스 8강 2차전 데포르티보 칼리 원정 31분 카베나기 골: TM 유형 Cross, Pagina/12 2004.5.27 '막시 로페스와 마스체라노의 좋은 연계로 카베나기가 혼자 들어가 넣음' — 반박 없음, 2014.8 이전 선례대로 넣음"),
 "3765636|46": (False, "2004.11.21 인데펜디엔테전 45+1분 가스톤 페르난데스 헤더 골: TM은 마스체라노 크로스, Pagina/12 Líbero 2004.11.22 경기 기사는 '간돌피가 오른쪽에서 올린 공을 페르난데스가 머리로' — 경기 기사가 반박해 뺌"),
 "3766870|52": (True, "2004.12.5 로사리오 센트랄전 52분 쿠에바스 골: Pagina/12 Líbero 2004.12.6 '마스체라노가 쿠에바스에게 절묘한 패스' → 넣음"),
}
# 2005.7.27 크루제이루전 12분 호제르 골(TM 유형 빈칸): 2005 브라질 리그는 ESPN 기록 없음, 기사 못 찾음, 반박도 없음 → 2014.8 이전 선례대로 넣음(아래 일반 규칙)
A_CHECK_GAME = {   # (날짜, TM 분) → 판정
 ("2008-04-22", "43"): (False, "2008.4.22 챔스 준결승 1차전 첼시전 43분 카위트 골: TM 유형 'Shot on goal'(lfchistory는 마스체라노를 도움으로 적음) — UEFA·Sky 기사: 마스체라노의 빗맞은 슈팅이 높이 뜬 뒤 마켈렐레·애슐리 콜이 처리를 못 한 공을 카위트가 넣음(동료가 방향만 바꾼 슈팅이 아님) → 슈팅 리바운드라 뺌"),
 ("2009-01-28", "41"): (True, "2009.1.28 위건 원정 41분 베나윤 골: TM 유형 빈칸, lfchistory.net·리버풀 구단 기사 '베나윤의 침투를 잘 찾아냄' → 넣음"),
 ("2007-09-01", "56"): (True, "2007.9.1 더비전 56분 토레스 골: TM 유형 빈칸, lfchistory.net·Sky Sports(마스체라노가 공을 뺏어 토레스에게) → 넣음"),
 ("2009-03-10", "88"): (True, "2009.3.10 챔스 16강 2차전 레알 마드리드전 88분 도세나 골: TM 유형 빈칸, lfchistory.net(89분) → 넣음"),
 ("2009-09-22", "66"): (True, "2009.9.22 리그컵 3라운드 리즈 원정 66분 은고그 골: TM Pass, lfchistory.net → 넣음"),
 ("2010-08-15", "46"): (True, "2010.8.15 아스널전 46분 은고그 골: TM Pass, lfchistory.net → 넣음"),
 ("2012-08-23", "56"): (True, "2012.8.23 수페르코파 1차전 레알 마드리드전 56분 페드로 골: TM 유형 Cross, UEFA.com·Ahram '마스체라노의 긴 패스를 받은 페드로' → 넣음(ESPN은 그 시기 도움자 없음)"),
 ("2019-07-27", "36"): (False, "2019.7.27 충칭전 36분 마르캉 골: TM 단독(유형 Pass), ESPN 도움자 없음, 다른 출처(경기 기사) 2곳을 못 찾음 → 2014.8 이후 단일 출처 규칙으로 뺌"),
 ("2019-09-21", "23"): (False, "2019.9.21 톈진 테다전 23분 페르난지뉴 골: TM 단독(유형 Corner), ESPN 도움자 없음, Sports Mole 등 경기 요약에 도움자 없음 → 2014.8 이후 단일 출처 규칙으로 뺌"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(e['minute'])[0]}"
    ck = A_CHECK.get(k) or A_CHECK_GAME.get((d, e["minute"]))
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if ck:
        ok, why = ck
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Handball (opponent)": return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if (gid, e["minute"]) in ESPN_A:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 도움(유형 " + (t or "빈칸") + ")")); return None
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 단독(유형 " + (t or "빈칸") + ") 선례대로 넣음")); return None
    sys.exit("2014.8 이후 판정 없는 도움 " + k + " " + d)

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
            # PK 골: TM 골 유형 'Penalty'. 2018.5.2 중국 FA컵 산둥전 78분은 본인 PK가 막힌 뒤 리바운드('Penalty rebound') → PK 골 아님
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" and e["goal_desc"] != "Penalty rebound" else 0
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "jms.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("maldini", "cafu", "puyol", "chiellini"):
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
exec(open(os.path.join(HERE, "man_mascherano.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d): return [season_of(d), eu(d), d[:4]]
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

# ---------------------------------------------------------------- ESPN 골 대조
ECHK = rd("espn_mascherano_check.csv")
ESPN_N = sum(1 for r in ECHK if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Mascherano"))
ESPN_DIFF = [(r["date_utc"], r["tm_minute"], r["espn_minute"], r["result"]) for r in ECHK if r["role"] == "goal" and not r["result"].startswith("ESPN scorer = Mascherano")]
ESPN_MIN = []
for r in ECHK:
    if r["role"] == "goal" and r["result"].startswith("ESPN scorer = Mascherano") and r["espn_minute"]:
        em = r["espn_minute"].replace("'", "").replace("’", "")
        a = mins(r["tm_minute"])[0]; b = sum(int(x) for x in em.split("+"))
        if abs(a - b) > 2: ESPN_MIN.append((r["date_utc"], r["tm_minute"], r["espn_minute"]))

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
VRE = re.compile(r"Mascherano|마스체라노")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(마스체라노 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("마스체라노 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 마스체라노 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
CLUB_KO = {"rivjms": ("리버 플레이트", "2003~2005"), "corjms": ("코린치안스", "2005~2006"), "whjms": ("웨스트햄 유나이티드", "2006~2007"),
           "livjms": ("리버풀", "2007~2010"), "barjms": ("바르셀로나", "2010~2018"), "hebjms": ("허베이 화샤 싱푸", "2018~2019"), "estjms": ("에스투디안테스", "2019~2020")}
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
    print("ESPN", ESPN_N, ESPN_DIFF, "ESPN_MIN", ESPN_MIN)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_mascherano.py"), encoding="utf-8").read())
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const JMS_E={J(E)};\nconst JMS_M={J(M)};\nconst JMS_NOTE={J(NOTE)};\n")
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
