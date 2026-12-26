#!/usr/bin/env python3
"""앙토니 마르시알 (Anthony Martial, Transfermarkt 182877): raw/ -> martial.json + players/martial/amr.js (판정 근거는 judgments.md)

  python3 players/martial/build_martial.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/martial/build_martial.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

맥토미니 build 스크립트(같은 수집기 raw 형식)를 마르시알에 맞춰 고친 것. 골·도움은 Transfermarkt 경기 JSON과
ESPN(443경기), 경기 기사(judgments.md)를 대조. 순위 라벨 행의 Elo는 tools/league_rank_apply.py parse()/value()
(+ tools/league_points.py 승점 모형)로 라벨에서 계산. 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이
elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 MAN의 직접 라벨(순위 출처는 judgments.md).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "amr.js")
OUT_JSON = os.path.join(HERE, "martial.json")
ME = "182877"
ME_KO = "앙토니 마르시알"
CUTOFF = "2026-12-03"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 447경기(리옹 B·모나코 2군·리옹 U17 16경기는 tm_games_youth_reserve.csv, 제외)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIEX = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM UTC를 경기장 시간대로 바꾼 날짜(date_local). 몬테레이 저녁 경기 20경기는 UTC보다 하루 앞(D10, 수집 단계에서 반영).
DATE_FIX = {}
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"Thonon Évian Grand Genève FC": "FC Évian Thonon Gaillard",   # 같은 클럽(TM 현재 이름), 다른 선수 자료 이름
            "Volos FC": "Volos NFC"}                                       # 같은 클럽(2017 창단), 이전 시즌 표 이름
def opp(g):
    o = re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()
    return OPP_NAME.get(o, o)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"FR1", "GB1", "ES1", "GR1", "MEXA", "MEX1", "POGR"}   # 그리스 우승 플레이오프(POGR)는 리그(벨기에·그리스 선례)
CUP = {"FAC", "CGB", "FRC", "FRL", "GRP"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or (cid == "FAC" and (r.startswith("sixth round") or r.startswith("6th round"))): return "dk"   # FA컵 6라운드(재경기 포함) = 8강
        return "dc"
    if cid == "GBCS": return "df"                          # 커뮤니티 실드 = 국내컵 결승 비중
    if cid == "CLQ": return "clq"
    if cid == "ECLQ": return "ecq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16") or r.startswith("intermediate"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "POMX":                                      # 리가MX 리기야 = MLS 플레이오프 비중(지냑·하메스 선례)
        if r.startswith("semi"): return "mlpsf"
        if r.startswith("final"): return "mlpf"
        return "mlp"
    if cid == "CCL":                                       # 북중미 챔스: 1라운드·16강 ccc, 8강 ccck
        if r.startswith("quarter"): return "ccck"
        if r.startswith("semi"): return "cccsf"
        if r.startswith("final"): return "cccf"
        return "ccc"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid == "POMX": return 1                             # 리기야는 단판 계산(v1.317 선례)
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    if cid in ("CL", "EL", "CLQ"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CGB": return (0, 0)                         # 리그컵 준결승 2018-19부터 원정 다득점·연장 없음
    if cid == "GRP": return (1, 1)                         # 그리스컵 2024-25: 원정 다득점·연장(위키백과 2024-25 Greek Football Cup)
    if cid == "CCL": return (1, 0)                         # 북중미 챔스: 원정 다득점, 연장 없이 승부차기
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    g = G[gid]; t = TIES.get(gid) or {"other_leg_id": ""}
    oid = t["other_leg_id"]; club = g["clubId"]
    if oid in MI:
        o = MI[oid]
        if o["addition"] not in ("none", ""): sys.exit("다른 차전(1차전)에 승부차기/연장 " + gid)
        fh, fa = map(int, re.split(r"[-:]", o["final"]))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
    x = TIEX.get(gid)
    if x:
        m_ = re.match(r"^\d+ \S+ ([HA]) (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m_: return (int(m_.group(2)), int(m_.group(3)))
    sys.exit("다른 차전 스코어 없음 " + gid)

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
CLUBS = [("lyoamr", "2013-07-01"), ("monamr", "2015-09-01"), ("munamr", "2022-01-25"), ("sevamr", "2022-07-01"),
         ("munamr", "2024-09-19"), ("aekamr", "2025-09-12"), ("mtyamr", None)]
TM_CLUB = {"1041": "lyoamr", "162": "monamr", "985": "munamr", "368": "sevamr", "2441": "aekamr", "2407": "mtyamr"}
CAL = set()
JUL10 = {"monamr", "aekamr"}   # 7월 유럽 예선을 새 시즌으로(2015.7.28 영 보이스 = 2015-16, 2025.7.24 하포엘 베에르셰바 = 2025-26; TM·위키백과 시즌과 같음)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    c = club_of(d); y = int(d[:4]); m = int(d[5:7]); dd = int(d[8:10])
    if c in CAL: return str(y)
    if d.startswith("2020-08"): return "2019-20"           # 2020년 8월 유로파 경기(기본 규칙)
    s_ = y if (m >= 8 or (c in JUL10 and m == 7 and dd >= 10)) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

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
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

A_CHECK = {   # 경기 기사로 판정한 Transfermarkt 도움(judgments.md 3절)
 "2604366|75": (True, "2015.7.28 챔스 예선 영 보이스 원정 75분 파샬리치 골: TM 'Pass'. ESPN은 이 경기 도움 자료 없음(짧은 형식). 스포츠 몰 경기 기사 'Martial set up Mario Pasalic', maxifoot 경기 기사 '왼쪽에서 마르시알이 뒤로 내준 공을 파샬리치가 받아 왼발 슛', sporteden 경기 기록 도움 마르시알 — 다른 출처 2곳 이상"),
 "2676312|67": (False, "2016.4.13 FA컵 8강 재경기 웨스트햄 원정 67분 펠라이니 골: TM 'Pass'지만 ESPN 문자 중계는 '마르시알의 슛이 막힘' 다음 펠라이니 골(도움자 없음), FourFourTwo '마르시알의 굴절된 슛을 펠라이니가 밀어 넣음', 잉글랜드 축구협회 기사 '빗나간 슛이 펠라이니 앞으로' — 상대에 막힌 슛의 리바운드"),
 "2697987|59": (True, "2016.8.14 본머스 원정 59분 루니 헤더 골: TM 'Shot on goal'이지만 ESPN 도움자 마르시알, ESPN 문자 중계 '마르시알 슛이 빗나감' 직후 루니 헤더, FourFourTwo '루니가 마르시알의 빗맞은 발리를 구석으로 방향만 바꿈', 아이리시 타임스 같은 서술 — 골키퍼·골대·상대에 맞지 않은 그의 슛을 동료가 방향만 바꾼 골(사용자 규칙 a)"),
 "4403417|9": (False, "2024.11.9 아스테라스 아크토르전 9분 하지사피 골: TM 단독(ESPN은 이 경기 도움 자료 없음), 경기 기사(Skai 등)에 그의 패스 서술 없음"),
 "4503532|53": (True, "2024.12.18 그리스컵 8강 1차전 PAOK전 53분 라멜라 골: TM 'Pass'. ESPN은 그리스컵 자료 없음. iefimerida·CNN 그리스(같은 문장) '마르시알이 왼쪽을 파고들어 라멜라 왼발에 맞춘 도움', 타 네아 '피네다→마르시알, 마르시알이 내준 공을 라멜라가 페널티 지점에서 넣음', 파라폴리티카 '마르시알의 리턴 패스' — 다른 출처 2곳 이상"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if t.startswith("Handball"): return "상대 PK의 핸드볼 반칙('Handball (opponent)')"
    k = f"{gid}|{e['minute']}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal":
        if ESPN_A.get((gid, e["minute"])): sys.exit("ESPN 확인 'Shot on goal' 판정 필요 " + gid)
        return "슈팅 리바운드('Shot on goal', Transfermarkt 단독, 다른 출처 없음)"
    if t == "Deflected": return "굴절"
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 일반 유형 선례대로 넣음")); return None
    if ESPN_A.get((gid, e["minute"])):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 일치(2곳)")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: 2014.8 이후 TM 단독, 다른 출처 2곳 못 찾음"))
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"
ESPN_A = {}
for r in rd("espn_mar_check.csv"):
    if r["role"] == "assist" and r["status"] == "ESPN assister = Martial":
        ESPN_A[(r["tm_gameId"], r["tm_minute"])] = True
ESPN_G = {(r["tm_gameId"], r["tm_minute"]) for r in rd("espn_mar_check.csv") if r["role"] == "goal" and r["status"] == "ESPN scorer = Martial"}
# ESPN 확인 밖의 골(judgments.md 2절): 그리스컵 2골(ESPN 자료 없음, TM + 그리스 경기 기사), 볼로스전 54분(ESPN 짧은 형식 짝짓기 오류, ESPN도 마르시알 54분 골)
ESPN_G |= {("4468335", "45+1"), ("4468342", "80"), ("4408846", "54")}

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
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if not (is_g or is_a): continue
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), e["minute"], e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            if (gid, e["minute"]) not in ESPN_G: sys.exit("ESPN 확인 안 된 골 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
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
def key(n):
    k = norm(n)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "amr.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("nunez", "gakpo", "bacca", "kubo"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "hamburger", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913",
        "1846", "05", "04", "96", "1919", "clube", "futebol", "esporte", "associacao", "regatas", "do", "da", "e", "sociedade", "esportiva", "united", "city"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
SAME_FALLBACK = []
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand:
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o) and not distinct(x[1], o, d)]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
    return cand, {(x[2], x[12]) for b, x in cand}
def distinct(a, b, d):
    ss = {d[:4], eu(d)}
    return key(a) != key(b) and any((key(a), s) in TABLE for s in ss) and any((key(b), s) in TABLE for s in ss)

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
    if "순위 없음" in lv.split(" (")[0]:
        p = _LRA["parse"](lv.split(" (")[0].replace(" 순위 없음", " 1위/20팀"), d)
        return int(round(_LRA["base"](*p[:4])))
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
SEASON_FIX = {("BSC Young Boys", "2015-07-28"): "2015-16"}   # 7월 예선이지만 스위스 2015-16 리그가 7.18에 이미 시작(브리프 규칙)
def seasons_for(d, cid, o=None):
    if o and (o, d) in SEASON_FIX: return [SEASON_FIX[(o, d)]]
    if o and key(o) in CALOPP: return [d[:4], eu(d)]   # 달력 연도 리그 상대(노르웨이 등)
    return [eu(d)]
CALOPP = set()

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
# 직접 정한 상대 라벨(순위 출처 judgments.md 4절)
GRL = " (Super League Greece, 플레이오프·스플릿 뒤 최종 순위)"   # 위키백과 2024-25 Super League Greece 최종 순위표(elo/league_points_other.json 표와 같음)
man("Aris Thessaloniki", "2024-08-01", "그리스 1부 2024-25 5위/14팀" + GRL, "2025-07-31")
man("Asteras Aktor", "2024-08-01", "그리스 1부 2024-25 6위/14팀" + GRL, "2025-07-31")
man("Olympiacos Piraeus", "2024-08-01", "그리스 1부 2024-25 1위/14팀" + GRL, "2025-07-31")
man("OFI Crete", "2024-08-01", "그리스 1부 2024-25 8위/14팀" + GRL, "2025-07-31")
man("Volos NFC", "2024-08-01", "그리스 1부 2024-25 11위/14팀" + GRL, "2025-07-31")
man("Panetolikos", "2024-08-01", "그리스 1부 2024-25 10위/14팀" + GRL, "2025-07-31")
man("Mazatlán FC", "2026-01-01", "리가MX 2025-26 16위/18팀 (Liga MX 클라우수라 2026, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", "2026-06-30")   # TM MEX1 2025 표·위키백과 Clausura 2026 표 16위
man("CSD Xelajú MC", "2026-01-01", "과테말라 1부 2025-26 1위/12팀 (Liga Nacional 클라우수라 2026, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", "2026-06-30")   # 위키백과 2025-26 Liga Bantrab 클라우수라 표 1위(승점 39), Emisoras Unidas 2026.4.26 '1위 확정'
MAP_FORCE = {}   # 마사틀란 클라우수라 16위: 기존 map 'Mazatlán FC'(아페르투라 16위 줄)가 그대로 잡힘. 'Mazatlán FC@16' 키는 같은 순위(아페르투라 16위)의
                # 기존 행(하메스 로드리게스)까지 바꿔서 넣지 않음 — 단계(아페르투라/클라우수라)를 가르는 map 키가 도구에 없음(judgments.md 4절)

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def table_hit(o, ks):
    for s in ks:
        if (key(o), s) in TABLE:
            return collections.Counter(TABLE[(key(o), s)]).most_common(1)[0][0], s
    return None
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1 and len({e for e, _ in vals}) == 1:
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    h = table_hit(o, seasons_for(d, cid, o))
    if h:
        (e, lv), s = h
        ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
        p = _LRA["parse"](lv, d)
        if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
        return e, lv
    lv = man_get(o, d)
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, seasons_for(d, cid, o)[0])] = (e, lv); return e, lv
    MISS.append((o, d, cid, seasons_for(d, cid, o)[0])); return 0, "?"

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

# ---------------------------------------------------------------- 승점 표 map 줄(elo/league_points_other.json)
def tnorm(x): return norm(re.sub(r"\(.*?\)", " ", x))
def row_of(rows, o, rk):
    def sc(i):
        a, b = set(tnorm(o).split()) - STOP, set(tnorm(rows[i][0]).split()) - STOP
        if b and b <= a | {"fc"}: return 1.0
        return PTS.sim(tnorm(o), tnorm(rows[i][0]))
    if 0 < rk <= len(rows) and sc(rk - 1) >= 0.5: return sc(rk - 1), rk - 1
    return max((sc(i), i) for i in range(len(rows)))
MAP_LINES = {}
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue
    rk = int(mm.group(2)); tabs = ent["tables"]
    best = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))
    sc_, ri, ti = best
    MAP_LINES[(mm.group(1), o)] = (tabs[ti]["rows"][ri][0], [ti, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
for (h_, k_), (t_, pos_) in MAP_FORCE.items():
    if any(r[1] == k_.split("@")[0] and r[12].startswith(h_ + " " + k_.split("@")[1] + "위") for r in E) and k_ not in PTS.O["seasons"][h_].get("map", {}):
        MAP_LINES[(h_, k_)] = (t_, pos_, int(k_.split("@")[1]), 1.0, "아페르투라 같은 팀 줄과 구별")
if "--map" in sys.argv:
    for (h, k), v in sorted(MAP_LINES.items()): print(f"{h} | {k} | {v[0]} | {v[1]} {v[4]} sim={v[3]}")
    sys.exit(0)
if "--applymap" in sys.argv:   # 스크래치 복사본 전용
    if os.path.realpath(ROOT) == "/home/user/soc": sys.exit("정본에는 쓰지 않음")
    fp = os.path.join(ELO, "league_points_other.json"); O_ = json.load(open(fp, encoding="utf-8"))
    for (h, k), v in MAP_LINES.items(): O_["seasons"][h].setdefault("map", {})[k] = v[1]
    json.dump(O_, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("map 줄", len(MAP_LINES)); sys.exit(0)

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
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
    return bool(toks(a)) and toks(a) == toks(b) and not distinct(a, b, d)
CROSS = []
VRE = re.compile(r"Martial|마르시알")
G_DATES = {m[0] for m in M}
DATE_NEAR = []
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
M_BY = {m[0]: m for m in M}
M_KEYS = {(m[0][:7], key(m[1])): m for m in M}
JUDGED_DATES = ("2014-10-25", "2015-07-28", "2016-04-13", "2016-05-17", "2016-08-14", "2024-11-09", "2024-12-18", "2013-11-24", "2019-04-13", "2020-07-19", "2020-07-26", "2020-08-10", "2020-10-04", "2020-10-20", "2021-02-02", "2021-03-07", "2023-11-26")
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[9] not in G_DATES: continue
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E_BY[x[9]] if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(마르시알 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = [r for r in E_BY[x[9]] if same_team(x[1], r[1], r[9])]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("마르시알 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 마르시알 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:40]))
            if x[9] in JUDGED_DATES and (rs or key(x[1]) == key(M_BY[x[9]][1])):
                CROSS.append(("판정 경기의 타인 행", b, x[9], x[4], x[1], x[13]))
        if x[0] == "a" and x[9] in JUDGED_DATES and key(x[1]) == key(M_BY[x[9]][1]):
            CROSS.append(("판정 경기의 타인 도움 행", b, x[9], x[4], x[1], x[13]))
        if rs:
            dd = [t for t in cmp_rows(rs[0], x) if t.startswith(("Elo", "lv", "대회", "단판"))]
            if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, x[9], x[1], dd))
    for mm in om:
        m = M_BY.get(mm[0])
        if m and key(mm[1]) == key(m[1]) and mm[2] != m[2]:
            CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
        if not m:
            m2 = M_KEYS.get((mm[0][:7], key(mm[1])))
            if m2 and abs(int(mm[0][8:]) - int(m2[0][8:])) == 1: DATE_NEAR.append((b, m2[0], mm[0], m2[1]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for mm in om:
        m = M_BY.get(mm[0])
        if m and key(mm[1]) == key(m[1]): SHARED[b] += 1

for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s = season_of(ldate(g)); tms = g["season"]
    if s[2:4] + "/" + s[5:7] != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("올랭피크 리옹", "2012~2013", None, "2013-07-01"), ("AS 모나코", "2013~2015", "2013-07-01", "2015-09-01"),
           ("맨체스터 유나이티드", "2015~2024", "MUN", None), ("세비야", "2022 임대", "2022-01-25", "2022-07-01"),
           ("AEK 아테네", "2024~2025", "2024-09-19", "2025-09-12"), ("몬테레이", "2025~2026", "2025-09-12", None)]
def per(lo, hi):
    inr = lambda d: (lo is None or d >= lo) and (hi is None or d < hi)
    if lo == "MUN": inr = lambda d: club_of(d) == "munamr"
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per(lo, hi)) for n, y, lo, hi in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A(JSON 행)", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
def note_lines():
    first, last = M[0], M[-1]
    L = []
    L.append(f"앙토니 마르시알(올랭피크 리옹·AS 모나코·맨체스터 유나이티드·세비야·AEK 아테네·몬테레이)의 클럽 공식 경기 {NG}경기({d_(first[0])} 이로니 키르야트 시모나전 ~ {d_(last[0])} 크루스 아술전)에서 나온 {NGo}골 {NA}도움(PK 골 {NPK}개), 친선경기·프랑스 대표팀 제외")
    L.append("클럽별 경기·골·도움: " + ", ".join(f"{n}({y}) {v[0]}·{v[1]}·{v[2]}" for n, y, v in ST) + f". 출전 분 합계 {MIN_TOT:,}분")
    L.append(f"출처: 경기 목록·출전 분은 Transfermarkt 선수 경기 성적({NG}경기), 골 시각·골 순서·도움은 Transfermarkt 경기 기록. ESPN 경기 기록(득점자·도움자·출전 명단)을 443경기와 대조해 ESPN이 다루는 114골 모두 같은 득점자, 선발·교체 여부 모두 같음. ESPN에 없는 그리스컵 4경기는 Transfermarkt와 그리스 경기 기사로 확인. Transfermarkt·위키백과(영어·스페인어·프랑스어) 클럽·시즌별 경기 수와 골 수는 모두 같음")
    L.append("뺀 경기: 올랭피크 리옹 B(프랑스 4부 CFA, 2군) 2012-13 11경기 5골, AS 모나코 2군(CFA) 2013-14 4경기 3골, 리옹 U17 1경기는 1군 경기가 아니라 넣지 않음")
    L.append(f"도움: Transfermarkt 선수 기록 도움 {TM_A}개 중 {NA}개를 넣음. 뺀 것 — PK 유도 9개(2019.4.13 웨스트햄전 포그바, 2020.7.19 FA컵 준결승 첼시전·2020.7.26 레스터 원정·2020.8.10 유로파 8강 코펜하겐전·2020.10.4 토트넘전·2020.10.20 챔스 PSG 원정·2021.2.2 사우샘프턴전·2021.3.7 맨체스터 시티 원정 브루누 페르난드스, 2023.11.26 에버턴 원정 래시포드), 슈팅 리바운드 2개(2014.10.25 바스티아 원정 84분 카라스코 골 — Transfermarkt 유형 '슈팅', ESPN 도움자 없음; 2016.4.13 FA컵 8강 재경기 웨스트햄 원정 67분 펠라이니 골 — ESPN 문자 중계상 그의 슛이 상대에 막힌 뒤 펠라이니가 넣음), 2014.8 이후 Transfermarkt 단독 1개(2024.11.9 아스테라스 아크토르전 9분 하지사피 골, ESPN은 이 경기 도움 자료가 없고 경기 기사에서 그의 패스를 확인 못 함). 넣은 판정: 2016.8.14 본머스 원정 59분 루니 헤더 골은 Transfermarkt 유형이 '슈팅'이지만 ESPN이 그의 도움으로 적고 FourFourTwo·아이리시 타임스가 '빗맞은 그의 발리를 루니가 헤더로 방향만 바꿈'으로 적어 동료가 슛의 방향만 바꾼 골로 보고 넣음. 2015.7.28 챔스 예선 영 보이스 원정 75분 파샬리치 골(ESPN 도움 자료 없음)은 스포츠 몰·maxifoot 경기 기사, 2024.12.18 그리스컵 PAOK전 53분 라멜라 골(ESPN 자료 없음)은 그리스 경기 기사 세 곳(iefimerida·타 네아·파라폴리티카)이 그의 패스로 적어 넣음. 나머지는 Transfermarkt·ESPN 두 곳이 그의 도움으로 적음(2014.8 이전 2013.12.3 니스전 리비에르 골 포함, 유형 빈칸 포함). Transfermarkt가 그를 PK 골의 도움으로도 적은 4개(본인이 얻은 PK)는 도움 아님. ESPN에만 그의 도움으로 적힌 2016.5.17 본머스전 43분 루니 골은 Transfermarkt가 마타의 도움으로 적고 기사도 엇갈려 넣지 않음(2013.11.24 낭트전 ESPN 표기는 다른 장면 문구가 붙은 자료 오류)")
    L.append("골: 2020.10.20 챔스 PSG 원정 55분 자책골은 그의 골이 아님. 골 전 스코어는 리포트 골 순서대로 셈. 그리스컵 두 골(2024.10.30 아리스전 45+1분, 2024.12.3 아리스 원정 80분)은 ESPN 자료가 없어 Transfermarkt와 그리스 경기 기사(iefimerida 등)로 확인. 2025.1.5 볼로스 원정 54분 골은 ESPN 짧은 기록도 그의 54분 골로 적음. 승부차기 경기(2014.12.17 쿠프 드 라 리그 리옹전, 2015.2.4 쿠프 드 라 리그 준결승 바스티아전, 2015.10.28 리그컵 미들즈브러전, 2018.9.25 리그컵 더비전, 2023.4.23 FA컵 준결승 브라이턴전)은 Transfermarkt 최종 스코어에 승부차기 골이 들어 있어 빼고 봄")
    L.append("출전 분: Transfermarkt 그대로(선발·교체 시각과 맞음; 2018.9.25 리그컵 더비전은 연장 없이 승부차기라 90분, 2020.10.4 토트넘전은 28분 퇴장)")
    L.append("날짜: 경기 현지 날짜(Transfermarkt 경기 시각을 경기장 시간대로 바꿈). 몬테레이의 멕시코 저녁 경기 20경기는 UTC 날짜보다 하루 앞(예: 2026.1.16 마사틀란전, 마지막 경기 2026.3.17 크루스 아술 원정)")
    L.append("대회 비중: 리그1·프리미어리그·라리가·그리스 1부(우승 플레이오프 3경기 포함)·리가MX 아페르투라/클라우수라는 리그. 쿠프 드 프랑스·쿠프 드 라 리그·FA컵·리그컵·그리스컵은 국내컵(16강까지 낮은 비중, 8강(FA컵 6라운드·재경기 포함)부터 높은 비중·준결승·결승), 커뮤니티 실드는 국내컵 결승 비중. 챔스 예선·조별·16강·8강, 유로파 조별·토너먼트(32강 포함)·준결승·결승, 컨퍼런스리그 예선은 단계별 비중. 리가MX 리기야(8강·준결승)는 MLS 플레이오프 비중(단판 계산), 북중미 챔스 1라운드·16강은 북중미 챔스 비중. 2020 유로파 8강 코펜하겐전(쾰른)·준결승 세비야전은 단판")
    L.append(f"두 경기 합산 기록 {NTIE}개({NTIEG}경기)는 합산 S로 계산함: 챔스·유로파 2020-21까지 원정 다득점·연장, 2021-22부터 연장만; 리그컵 준결승(2023 노팅엄 포리스트)은 원정 다득점·연장 없음; 그리스컵 2024-25 16강·8강은 원정 다득점·연장; 북중미 챔스는 원정 다득점, 연장 없이 승부차기. 다른 차전 스코어는 Transfermarkt 리포트")
    L.append("리그 수준: 같은 경기·같은 팀×시즌이 다른 선수 자료에 있으면 그 값(래시포드·마타·포그바·브루누 페르난드스·맥토미니·루니·루카쿠·베르바토프·베르나르두 실바·카라스코 등), 없으면 리그 모형(시즌 평균 + 순위, 표 있는 시즌은 그 시즌 승점·득실). 직접 정한 순위: 그리스 1부 2024-25 플레이오프 뒤 최종 순위(올림피아코스 1위·아리스 5위·OFI 8위·파네톨리코스 10위·볼로스 11위, 위키백과 최종 순위표), 2026.1.16 마사틀란(리가MX 클라우수라 2026 정규리그 16위/18팀, Transfermarkt·위키백과 표), 2026.2.11 북중미 챔스 셰랄라후(과테말라 1부 클라우수라 2026 정규리그 1위/12팀, 위키백과·현지 기사 — 경기 날짜에 진행 중이던 단계). 2015.7.28 영 보이스는 7월 경기지만 스위스 2015-16 리그가 이미 시작해 2015-16 값")
    L.append("시즌 구분: 8월 1일 기준(2020.8 유로파 경기는 2019-20). 모나코·AEK는 7월 10일 기준이라 2015.7.28 챔스 예선 영 보이스 원정은 2015-16, 2025.7.24 컨퍼런스리그 예선 하포엘 베에르셰바전은 2025-26(Transfermarkt·위키백과 시즌과 같음). 리가MX 아페르투라 2025·클라우수라 2026은 한 시즌(2025-26). 클럽 구분(Transfermarkt 이적일): 2013.7.1 모나코, 2015.9.1 맨체스터 유나이티드, 2022.1.25~6.30 세비야 임대, 2024.9.19 AEK 아테네(맨체스터 유나이티드 마지막 경기 2023.12.9 본머스전), 2025.9.12 몬테레이")
    L.append("우승·수상(Transfermarkt 업적): 유로파리그 2016-17, FA컵 2015-16, 리그컵 2016-17·2022-23, 커뮤니티 실드 2016(맨체스터 유나이티드). 개인: 골든 보이 2015. 대표팀(네이션스리그 2021 등)·준우승·출전 기록은 넣지 않음")
    L.append(f"현역(무소속): 2026년 6월 몬테레이와 계약을 합의 해지한 뒤 새 클럽 없음(Transfermarkt 2026.7.6 무소속), 은퇴 발표 없음. 2026년 12월 3일까지 반영(마지막 경기 {d_(last[0])} 크루스 아술전)")
    return L

NOTE_LINES = note_lines()
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "cwc", "clg", "cl16", "csa", "lib"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const AMR_E={J(E)};\nconst AMR_M={J(M)};\nconst AMR_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "date_near": DATE_NEAR, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "map_need": sorted(set(MAPNEED)),
               "table_label_diffs": TABLE_DIFF, "map_lines": [[h, k, v[0], v[1]] for (h, k), v in sorted(MAP_LINES.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
