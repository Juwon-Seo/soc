#!/usr/bin/env python3
"""가브리에우 제주스 (Gabriel Jesus, Transfermarkt 363205): raw/ -> gabrieljesus.json + players/gabrieljesus/gjs.js (판정 근거는 judgments.md)

  python3 players/gabrieljesus/build_gabrieljesus.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/gabrieljesus/build_gabrieljesus.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

루이스 파비아누 build 스크립트(같은 수집기 raw 형식)를 제주스에 맞춰 고친 것. 골·도움은 Transfermarkt 경기 JSON, ESPN(453경기 전부),
다른 선수 raw의 FotMob 사본(258경기), 경기 기사(judgments.md)와 대조. 순위 라벨 행의 Elo는 tools/league_rank_apply.py
parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산. 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이
elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 MAN의 직접 라벨(순위 출처는 judgments.md).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "gjs.js")
OUT_JSON = os.path.join(HERE, "gabrieljesus.json")
ME = "363205"
ME_KO = "가브리에우 제주스"
CUTOFF = "2026-12-02"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 453경기 전부 1군(유스·2군 행 없음)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM UTC를 경기장 시간대(상파울루·런던·마드리드)로 바꾼 날짜(date_local). 브라질 저녁 경기는 UTC보다 하루 앞.
# TM 시각 없는 경기(자정 자리표시)·날짜 다른 경기는 ESPN 킥오프 시각(현지)과 팔메이라스 공식 경기 기사로 고침:
#   2015.11.18 아틀레치쿠-PR 원정(ESPN 11-18 23:00Z = 현지 21:00, 제 호베르투 자료 11.18), 2016.6.25 크루제이루 원정(ESPN 22:00Z = 현지 19:00, 구단 기사 태그 25-06-2016),
#   2016.10.13 크루제이루전 아라라쿠아라(TM 10-12, ESPN·구단 기사 '13일 목요일 밤'), 2016.11.17 아틀레치쿠-MG 원정(ESPN 11-17 23:00Z = 현지 21:00)
DATE_FIX = {"2626674": "2015-11-18", "2702131": "2016-06-25", "2770184": "2016-10-13", "2778084": "2016-11-17"}
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 2016.2.10 파울리스타 원정 0-0: TM 상대 'Osasco Sporting'(TM 21829)이지만 ESPN 'Palmeiras at Oeste', 위키백과 파울리스타 2016 참가 팀,
#   같은 경기 제 호베르투 자료(zer.js 'Oeste FC') → 오이스치. 2016.3.20 Grêmio Osasco Audax(TM 16083)는 다른 경기·다른 팀
# 2016 리베르타도레스 나시오나우(몬테비데오, TM 'Club Nacional' 866): 통합표 별칭에서 'Club Nacional'이 포르투갈 CD Nacional(마데이라)과 묶여 있어
#   같은 시즌(2015-16) 값이 섞이므로 하메스·디에구 자료의 표기 'Club Nacional de Football'을 씀
OPP_NAME = {"Osasco Sporting": "Oeste FC", "Club Nacional": "Club Nacional de Football"}
def opp(g):
    o = re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()
    return OPP_NAME.get(o, o)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "GB1", "ES1"}
STATE = {"BCP1", "BCPF"}                 # 캄페오나투 파울리스타 1단계·결선: 국내컵 낮은 비중(디에구·네이마르·게레로·파투·루이스 파비아누 선례)
CUP = {"BRC", "FAC", "CGB"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth round"): return "dk"   # FA컵 6라운드 = 8강
        return "dc"
    if cid == "GBCS": return "df"                          # 커뮤니티 실드 = 국내컵 결승 비중(포든·기오케레스 선례)
    if cid == "CL":
        if r.startswith("group"): return "clg"             # 2024-25부터 리그 페이즈('Group Stage')
        if r.startswith("last 16") or r.startswith("intermediate"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        return "elk"
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if cid in STATE and r == "": return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    if cid in ("CL", "EL"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CGB": return (1, 1) if d < "2018-07-01" else (0, 0)       # 리그컵 준결승: 2017-18까지 원정 다득점·연장, 2018-19부터 둘 다 없음
    if cid in STATE: return (0, 0)                                       # 주 선수권 결선: 원정 다득점·연장 없음(바로 승부차기)
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)       # 코파 두 브라질 2017까지 원정 다득점, 연장 없음
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

SHOOTOUT_FIRST = {}
def other_leg(gid):
    g = G[gid]; t = TIES.get(gid)
    if not t: sys.exit("다른 차전 없음 " + gid)
    oid = t["other_leg_id"]; club = g["clubId"]
    if oid in MI:
        o = MI[oid]
        if o["addition"] not in ("none", ""): sys.exit("다른 차전(1차전)에 승부차기/연장 " + gid)
        fh, fa = map(int, re.split(r"[-:]", o["final"]))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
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
CLUBS = [("palgj", "2017-01-01"), ("mcigj", "2022-07-04"), ("arsgj", "2026-09-01"), ("bargj", None)]
TM_CLUB = {"1023": "palgj", "281": "mcigj", "11": "arsgj", "131": "bargj"}
CAL = {"palgj"}
JUL10 = set()
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    c = club_of(d); y = int(d[:4]); m = int(d[5:7]); dd = int(d[8:10])
    if c in CAL: return str(y)
    if d.startswith("2020-08"): return "2019-20"           # 2020년 8월 챔스 경기(기본 규칙)
    s_ = y if (m >= 8 or (c in JUL10 and m == 7 and dd >= 10)) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
ADD_E = []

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

OG_FIX = set(); SCORER_FIX = {}; GOAL_ADJ = {}
A_CHECK = {   # 경기 기사로 판정한 Transfermarkt 도움(judgments.md 3절)
 "3592043|31": (True, "2021.10.23 브라이턴 원정 31분 포든 골: TM 'Shot on goal'이지만 ESPN·FotMob 모두 제주스 도움, AP(Fox Sports)·Irish Times 'Grealish 슈팅이 막혀 제주스에게, 제주스 슈팅이 포든 발뒤꿈치에 맞고 들어감', NBC 'Jesus' shot deflected off Foden' — 동료가 그의 슈팅 방향만 바꾼 골(사용자 규칙)"),
 "3592099|90": (False, "2021.11.28 웨스트햄전 90분 페르난지뉴 골: TM만 제주스, ESPN·FotMob·Fox Sports 박스스코어는 귄도안 — 다른 출처가 다른 도움자를 적음"),
 "4095136|17": (False, "2023.9.30 본머스 원정 17분 사카 골: TM 'Header'만 제주스, 프리미어리그 경기 기사·arseblog '제주스 헤더가 가까운 골대에 맞고 나온 것을 사카가 헤더로 넣음' — 골대 리바운드"),
 "5035959|65": (True, "2026.10.13 갈라타사라이 원정 65분 아데예미 골: TM 패스 + FotMob 제주스(2곳), ESPN 도움자 없음"),
}
# Transfermarkt에 도움자가 없지만 다른 출처로 판정한 도움: (gameId, TM 분) -> (넣음?, 이유)
EXTRA_A = {
 ("3136575", "62"): (True, "2019.1.9 리그컵 준결승 1차전 버턴전 62분 포든 골(6-0): TM 도움자 없음, ESPN·FotMob 모두 제주스(2곳)"),
 ("2621590", "69"): (False, "2015.9.16 플루미넨시 원정 69분 바리오스 골(1-1): ESPN만 제주스. 팔메이라스 공식 경기 기사 '오른쪽 크로스 뒤 흐른 공', Gazeta Esportiva '하파에우 마르키스 크로스, 제주스가 슈팅하려다 넘어졌고 흐른 공을 바리오스가 차 넣음' — 흐른 공(도움 아님)"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    k = f"{gid}|{e['minute']}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 일반 유형 선례대로 넣음")); return None
    if ESPN_GJ.get((gid, e["minute"])):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 일치(2곳)")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: 2014.8 이후 TM 단독, 다른 출처 2곳 못 찾음"))
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"
ESPN_GJ = {}
for r in rd("gj_assists_all.csv"):
    if r["espn"].startswith("ESPN names GJ") and r["tm_assist_type"] and not r["tm_assist_type"].startswith("(no TM"):
        ESPN_GJ[(r["tm_gameId"], r["minute"])] = True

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
        xa = EXTRA_A.get((gid, e["minute"]))
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if xa:
            if e["assist_id"] or sd != side or is_og(e): sys.exit("EXTRA_A 대상 이상 " + gid)
            A_STATUS.append((ldate(g), gid, e["minute"], e["scorer"], ("넣음: " if xa[0] else "뺌: ") + xa[1]))
            if xa[0]: raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"]))
            else: judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], xa[1]))
            continue
        if not (is_g or is_a): continue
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
if len({(k) for k in EXTRA_A}) != sum(1 for a in A_STATUS if any(a[1] == k[0] and a[2] == k[1] for k in EXTRA_A)): sys.exit("EXTRA_A 일부 못 찾음")

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0) + GOAL_ADJ.get(gid, 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "gjs.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("olmo", "gerardmoreno", "pazzini", "grafite"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "hamburger", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913",
        "1846", "05", "04", "96", "1919", "clube", "futebol", "esporte", "associacao", "regatas", "do", "da", "e", "sociedade", "esportiva"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand:
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o) and not distinct(x[1], o, d)]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
    return cand, {(x[2], x[12]) for b, x in cand}
SAME_FALLBACK = []
def distinct(a, b, d):   # 두 이름이 같은 시즌의 서로 다른 팀으로 통합표에 있으면 다른 팀(예: Real Madrid / Atlético de Madrid)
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
    if "순위 없음" in lv.split(" (")[0]:   # 순위 없는 행: 그 단계 기준점(tools/league_rank_apply.py base())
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
EUROPE = {"GB1", "FAC", "CGB", "GBCS", "CL", "EL", "ES1"}
def seasons_for(d, cid):
    if cid in EUROPE: return [eu(d)]
    if cid == "CLI": return [d[:4], eu(d)]   # 남미 대회: 달력 연도 리그, 가을-봄 리그(우루과이 2015-16)
    return [d[:4]]

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
# 직접 정한 상대 라벨(순위 출처 judgments.md 4절)
CP = "(Campeonato Paulista (São Paulo state); 리그 수준 추정)"
man("Agremiação Sportiva Arapiraquense (AL)", "2015-01-01", "브라질 3부 2015 6위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2015-12-31")
man("CA River Plate Montevideo", "2016-01-01", "우루과이 1부 2015-16 연간 9위/16팀", "2016-06-30")
man("Esporte Clube São Bento (SP)", "2016-01-01", "브라질 4부 2016 3위/68팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2016-12-31")
man("Club Nacional de Football", "2016-01-01", "우루과이 1부 2015-16 연간 2위/16팀", "2016-06-30")
man("CA Rosario Central", "2016-01-01", "아르헨티나 1부 2016 7위/15팀 (Primera División Zone 1)", "2016-06-30")
man("FK Bodø/Glimt", "2022-07-01", "노르웨이 1부 2022 2위/16팀 (Eliteserien)", "2022-12-31")   # 통합표 노르웨이 달력 연도 키 2022와 같은 라벨
for _o in ("EC XV de Piracicaba", "Rio Claro Futebol Clube (SP)", "São Bernardo FC"):
    man(_o, "2016-01-01", "브라질 5부 2016 순위 없음 " + CP, "2016-12-31")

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
    if len(vals) > 1 and len({e for e, _ in vals}) == 1:   # Elo는 같고 라벨 꼬리 표기만 다름: 같은 경기 행에서 가장 많은 라벨
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    h = table_hit(o, seasons_for(d, cid))
    if h:
        (e, lv), s = h
        ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
        p = _LRA["parse"](lv, d)
        if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
        return e, lv
    lv = man_get(o, d)
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, seasons_for(d, cid)[0])] = (e, lv); return e, lv
    MISS.append((o, d, cid, seasons_for(d, cid)[0])); return 0, "?"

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
for typ, d, o, comp, mi, gf, ga, ko, pk, tie in ADD_E:
    elo, lv = opp_elo(o, d, "BRA1")
    row = [typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, 0, lv, 0]
    if tie: row.append(tie)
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
MAP_OVERRIDE = {("브라질 3부 2015", "Agremiação Sportiva Arapiraquense (AL)"): (0, 5)}   # 표 이름 'ASA'(약칭) — 순위표 6번째 행
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue   # 기존 값 재사용 행: map 줄을 더하면 다른 선수 값이 바뀌므로 넣지 않음
    rk = int(mm.group(2)); tabs = ent["tables"]
    best = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))   # 조별 표 여럿(아르헨티나 2016): 이름이 가장 비슷한 표·행
    sc_, ri, ti = best
    if (mm.group(1), o) in MAP_OVERRIDE: ti, ri = MAP_OVERRIDE[(mm.group(1), o)]; sc_ = 1.0
    MAP_LINES[(mm.group(1), o)] = (tabs[ti]["rows"][ri][0], [ti, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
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
VRE = re.compile(r"Jesus|제주스")
G_DATES = {m[0] for m in M}
DATE_NEAR = []
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
M_BY = {m[0]: m for m in M}
M_KEYS = {(m[0][:7], key(m[1])): m for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[9] not in G_DATES: continue
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E_BY[x[9]] if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(제주스 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = [r for r in E_BY[x[9]] if same_team(x[1], r[1], r[9])]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("제주스 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 제주스 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:40]))
            if rs and x[9] in ("2021-10-23", "2021-11-28", "2023-09-30", "2019-01-09", "2015-09-16", "2026-02-15", "2026-10-13"):
                CROSS.append(("판정 바뀐 경기의 타인 골", b, x[9], x[4], x[1], x[13]))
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
    if club_of(ldate(g)) not in CAL:
        s = season_of(ldate(g)); tms = g["season"]
        if s[2:4] + "/" + s[5:7] != tms : sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("팔메이라스", "2015~2016", None, "2017-01-01"), ("맨체스터 시티", "2017~2022", "2017-01-01", "2022-07-04"),
           ("아스널", "2022~2026", "2022-07-04", "2026-09-01"), ("FC 바르셀로나", "2026~", "2026-09-01", None)]
def per(lo, hi):
    inr = lambda d: (lo is None or d >= lo) and (hi is None or d < hi)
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
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS:
        if not a[4].startswith("2014.8 이전"): print(a)
    print("TM 단독 유지", sum(1 for a in A_STATUS if a[4].startswith("2014.8 이전")))
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
def note_lines():
    first, last = M[0], M[-1]
    nm = lambda o: {"Red Bull Bragantino": "레드불 브라간치누", "Sabah FK": "사바흐"}.get(o, o)
    pal, mci, ars, bar = (v[2] for v in ST)
    L = []
    L.append(f"가브리에우 제주스(팔메이라스·맨체스터 시티·아스널·FC 바르셀로나)의 클럽 공식 경기 {NG}경기({d_(first[0])} {nm(first[1])}전 ~ {d_(last[0])} {nm(last[1])}전)에서 나온 {NGo}골 {NA}도움(PK 골 {NPK}개), 친선경기·브라질 대표팀(U-20·올림픽 대표 포함) 제외")
    L.append("클럽별 경기·골·도움: " + ", ".join(f"{n}({y}) {v[0]}·{v[1]}·{v[2]}" for n, y, v in ST) + f". 출전 분 합계 {MIN_TOT:,}분")
    L.append("출처: 경기 목록·출전 분은 Transfermarkt 선수 경기 성적(453경기, 유스·2군 경기 없음), 골 시각·골 순서·도움은 Transfermarkt 경기 기록. 모든 경기를 ESPN 경기 기록(득점자·도움자·출전 명단)과 대조(160골 모두 같은 득점자, 출전 분 차이 3분 이내), 2017~2026 경기 일부는 FotMob 경기 기록(다른 선수 자료로 받아 둔 258경기)과도 대조. Transfermarkt·영어 위키백과 클럽·시즌·대회별 경기 수와 골 수는 모두 같음")
    L.append("캄페오나투 파울리스타(상파울루주 선수권) 2015·2016: 1단계 16경기·결선 4경기(2015 준결승 코린치안스전 승부차기 승·결승 1차전 산투스전, 2016 8강 상베르나르두전·준결승 산투스전 승부차기 패)를 넣음(디에구·파투·게레로·루이스 파비아누 선례). 2015 결승 2차전은 명단에만 있고 출전하지 않음")
    L.append("도움: Transfermarkt 경기 기록 도움 77개 중 69개를 넣고 1개를 더함. 뺀 것 — PK 유도 5개(2017.12.6 챔스 샤흐타르 원정 아궤로, 2020.1.26 FA컵 풀럼전 귄도안, 2020.6.28 FA컵 뉴캐슬 원정 더브라위너, 2022.10.9 리버풀전·2024.4.6 브라이턴 원정 사카), 상대 자책골 유도 1개(2026.2.15 FA컵 위건전 23분 잭 헌트 자책골), 골대 리바운드 1개(2023.9.30 본머스 원정 17분 사카 골 — 프리미어리그·아스널 경기 기사 '제주스의 헤더가 가까운 골대에 맞고 나온 것을 사카가 헤더로 넣음', ESPN·FotMob 도움자 없음), 다른 출처가 다른 도움자를 적은 1개(2021.11.28 웨스트햄전 90분 페르난지뉴 골 — ESPN·FotMob·폭스 스포츠 경기 기록은 귄도안의 도움). 2021.10.23 브라이턴 원정 31분 포든 골은 Transfermarkt 유형이 '슈팅'이지만 ESPN·FotMob 모두 제주스 도움이고 AP·아이리시 타임스·NBC 기사가 '제주스의 슈팅이 포든에게 맞고 들어감'으로 적어 동료가 슈팅 방향만 바꾼 골이라 도움으로 넣음. 2026.10.13 챔스 갈라타사라이 원정 65분 아데예미 골은 Transfermarkt·FotMob 두 곳(ESPN 도움자 없음)이라 넣음. 더한 것 — 2019.1.9 리그컵 준결승 1차전 버턴전 62분 포든 골(6-0): Transfermarkt 도움자 없음, ESPN·FotMob 모두 제주스. 넣지 않은 것 — 2015.9.16 플루미넨시 원정 69분 바리오스 골: ESPN만 제주스 도움, 팔메이라스 경기 기사 '오른쪽 크로스 뒤 흐른 공'·가제타 에스포르치바 '하파에우 마르키스의 크로스를 제주스가 차려다 넘어졌고 흐른 공을 바리오스가 넣음'이라 도움 아님. 나머지 도움은 모두 Transfermarkt·ESPN 두 곳이 그의 도움으로 적음(2019.10.26 애스턴 빌라전 46분 스털링 골의 Transfermarkt 유형 '헤더' 포함)")
    L.append("골: 자책골 없음, 본인 PK 골의 본인 도움 없음. PK 골 6개는 Transfermarkt·ESPN이 같음. 골 전 스코어는 리포트 골 순서대로 셈. 승부차기 경기(2015 파울리스타 준결승, 2015 코파 두 브라질 준결승 2차전·결승 2차전, 2016 파울리스타 준결승, 리그컵 2017.10.24 울버햄프턴전·2017.12.19·2018.12.18 레스터 원정·2021.10.27 웨스트햄 원정·2025.12.23 크리스털 팰리스전, 2019 커뮤니티 실드, 2023 유로파 16강 2차전 스포르팅전, 2024 챔스 16강 2차전 포르투전, 2025.1.12 FA컵 맨체스터 유나이티드전)은 승부차기 골을 빼고 봄")
    L.append("출전 분: Transfermarkt 그대로(2016.4.6 리베르타도레스 로사리오 센트랄 원정은 73분 퇴장). ESPN 출전 기록과 모두 3분 이내")
    L.append("날짜: 경기 현지 날짜(Transfermarkt 경기 시각을 경기장 시간대로 바꿈, 브라질 저녁 경기는 UTC보다 하루 앞). Transfermarkt에 시각이 없거나 날짜가 다른 4경기는 ESPN 킥오프 시각과 팔메이라스 경기 기사로 고침: 2015.11.18 아틀레치쿠-PR 원정, 2016.6.25 크루제이루 원정, 2016.10.13 크루제이루전(아라라쿠아라, Transfermarkt 10.12), 2016.11.17 아틀레치쿠-MG 원정. 2016.2.10 파울리스타 원정 상대는 Transfermarkt 표기 'Osasco Sporting'이지만 ESPN·위키백과 기준 오이스치(Oeste)")
    L.append("대회 비중: 브라질 세리에 A·프리미어리그·라리가는 리그. 캄페오나투 파울리스타는 국내컵 낮은 비중(1단계는 무승부 1점, 단판 결선은 단판, 두 경기 결승은 원정 다득점·연장 없음). 코파 두 브라질·FA컵·리그컵은 국내컵(16강까지 낮은 비중, 8강(FA컵 6라운드)부터 높은 비중·준결승·결승), 커뮤니티 실드는 국내컵 결승 비중, 리베르타도레스 2016 조별, 챔스(2024-25부터 리그 단계는 조별과 같은 비중)·유로파는 단계별 비중")
    L.append(f"두 경기 합산 기록 {NTIE}개({NTIEG}경기)는 합산 S로 계산함: 코파 두 브라질(2017까지 원정 다득점, 연장 없음), 챔스(2020-21까지 원정 다득점·연장, 2021-22부터 원정 다득점 없이 연장), 리그컵 준결승(2017-18까지 원정 다득점·연장, 2018-19부터 둘 다 없음). 다른 차전 스코어는 Transfermarkt 리포트. 2020 챔스 8강(리옹)·2021 결승(첼시)은 단판")
    L.append("리그 수준: 같은 경기·같은 팀×시즌이 다른 선수 자료에 있으면 그 값(제 호베르투·아궤로·스털링·더브라위너·외데고르·사카·야말 등), 없으면 리그 모형(시즌 평균 + 순위, 표 있는 시즌은 그 시즌 승점·득실). 직접 정한 순위: 코파 두 브라질 2015 ASA(브라질 3부 2015 최종 6위/20팀), 리베르타도레스 2016 리버 플레이트(몬테비데오)·나시오나우(우루과이 2015-16 연간 9위·2위/16팀), 로사리오 센트랄(아르헨티나 2016 1조 7위/15팀), 파울리스타 2016 상벤투(브라질 4부 세리에 D 2016 최종 3위/68팀), 유로파 2022-23 보되/글림트(노르웨이 2022 2위). 그해 전국 리그(A~D)에 없고 주 리그만 한 2016 파울리스타 상대(XV 지 피라시카바·히우 클라루·상베르나르두)는 5부 기준점(리그 수준 추정, 통합표 같은 범주의 다른 2016 값과 다를 수 있음)")
    L.append("시즌 구분: 팔메이라스는 달력 연도, 맨체스터 시티·아스널·바르셀로나는 8월 1일 기준(2020.8 챔스 경기는 2019-20, 커뮤니티 실드는 모두 8월이라 그 시즌). Transfermarkt 시즌 표기와 모두 같음. 클럽 구분(Transfermarkt 이적일): 2017.1.1 맨체스터 시티(첫 경기 2017.1.21), 2022.7.4 아스널, 2026.9.1 FC 바르셀로나")
    L.append("우승·수상(Transfermarkt 업적 + 영어 위키백과): 브라질 세리에 A 2016·코파 두 브라질 2015(팔메이라스), 프리미어리그 2017-18·2018-19·2020-21·2021-22, FA컵 2018-19, 리그컵 2018·2019·2020·2021, 커뮤니티 실드 2018·2019(맨체스터 시티), 프리미어리그 2025-26(아스널). 아스널 커뮤니티 실드 2023(2023-24 시즌)은 그가 경기에 나서지 않아 Transfermarkt 업적에 없지만 그 시즌 1군 기록이 있어 넣음(같은 팀 다른 선수 자료와 같음). 개인: 2016 브라질 세리에 A 최우수 선수(CBF 크라키 두 브라질레이랑)·올해의 팀, 2016 볼라 지 오루(플라카르), 2018-19 FA컵·리그컵 득점 1위(각 5골, Transfermarkt 업적). 대표팀 우승(코파 아메리카 2019, 올림픽 2016)과 준우승(챔스 2020-21·2025-26, 리그컵 2025-26)은 넣지 않음")
    L.append(f"현역: 2026년 12월 2일까지 반영(마지막 경기 {d_(last[0])} 사바흐전)")
    return L

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_gabrieljesus.inc"), encoding="utf-8").read()) if False else None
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GJS_E={J(E)};\nconst GJS_M={J(M)};\nconst GJS_NOTE={J(NOTE)};\n")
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
