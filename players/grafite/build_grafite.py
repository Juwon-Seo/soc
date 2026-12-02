#!/usr/bin/env python3
"""그라피치 (Grafite, Transfermarkt 37772): raw/ -> grafite.json + players/grafite/grf.js (판정 근거는 judgments.md)

  python3 players/grafite/build_grafite.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/grafite/build_grafite.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

루이스 파비아누 build 스크립트(같은 수집기 raw 형식)를 그라피치에 맞춰 고친 것. FotMob 없음 — 골·도움은 ESPN(2005 리베르타도레스 일부,
2006 이후 프랑스·독일, 2014 AFC 챔스, 2015 이후 브라질 경기; 브라질 도움자는 2016년부터)·다른 선수 자료에서 복사한 FotMob 기록(2010-11 볼프스부르크 일부)·
경기 기사(web_checks.csv, judgments.md)·영어 위키백과 시즌 경기 상자와 대조. 순위 라벨 행의 Elo는 tools/league_rank_apply.py
parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산. 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이
elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 man_grafite.py의 직접 라벨(순위 출처는 judgments.md).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "grf.js")
OUT_JSON = os.path.join(HERE, "grafite.json")
ME = "37772"
ME_KO = "그라피치"
PFX = "GRF"
CUTOFF = "2026-12-02"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALLG = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 558경기 전부 1군(유스·2군 행 없음)
# 2005.7.6 리베르타도레스 결승 1차전 아틀레치쿠 파라나엔시전(3298223): TM은 선발 90분이나 ESPN 경기 명단(선발 11명·교체 7명)과
# 영어 위키백과 결승 문서(선발·교체 명단)에 그라피치 없음, 영어·포르투갈어 위키백과 본문 '6월 부상·수술로 결승 두 경기 명단에 없음' → 출전 뺌
REMOVE = {"3298223"}
GAMES = [g for g in ALLG if g["gameId"] not in REMOVE]
G = {g["gameId"]: g for g in ALLG}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM UTC를 경기장 시간대로 바꾼 날짜(date_local). 브라질 경기 중 ESPN 경기가 있는 것은 ESPN 킥오프(UTC−3) 날짜를 씀:
# TM이 22:00/23:00 UTC로 적은 2015~2017 경기 8개를 수집기가 독일 자정 자리표시로 보고 다음 날로 적었으나 ESPN 시각도 같은 UTC → 브라질 저녁 경기(하루 앞)
ESPN_UTC = {r["tm_gameId"]: r["espn_date_utc"] for r in rd("espn_tm_map.csv")}
BR_CLUBS = {"1785", "210", "3197", "585", "679"}
DATE_FIX = {}
for gid, u in ESPN_UTC.items():
    g = G[gid]
    if g["clubId"] in BR_CLUBS and g["competitionId"] != "KLUB":
        dt = datetime.datetime.fromisoformat(u.replace("Z", "+00:00")) - datetime.timedelta(hours=3)
        if dt.date().isoformat() != g["date_local"]: DATE_FIX[gid] = dt.date().isoformat()
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"Osasco Sporting": "Oeste FC", "FC Rapid 1923": "Rapid Vienna", "Dibba SCC": "Dibba Al-Fujairah Club",
            "Al-Shaab CSC": "Al-Shaab"}   # 알샤아브: elo_table.js가 같은 날 같은 값(1260)인 'Dubai CSC'와 'csc' 토큰으로 묶어 버리는 것을 피함   # TM 'Osasco Sporting'(21829) = 오에스치(2017 세리에 B), 다른 선수 자료 표기
def opp(g):
    o = re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()
    return OPP_NAME.get(o, o)
RND_FIX = {}
def rnd_of(g): return RND_FIX.get(g["gameId"], g["round"] or "")

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "BRA2", "FR1", "L1", "UAE1", "QSL", "RSK1"}
STATE = {"BCP1", "BCPF", "BRPE", "BRPR", "BRNE", "BRNF"}   # 주 선수권(파울리스타·페르남부카누·파라나엔시)·지역 대회(코파 두 노르데스치): 국내컵 낮은 비중
CUP = {"BRC", "FRL", "FRC", "DFB", "UALC"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "KLUB": return "cwc"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        return "cl16"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"       # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("group"): return "elg"
        return "elk"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        return "elk"                                       # 2009-10 32강(TM 'Second Round')·8강
    if cid in ("AFCL", "ACLQ"):                            # AFC 챔스 예선 플레이오프·조별·16강(헐크·파투 선례)
        if r.startswith("quarter"): return "aclk"
        return "acl"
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
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if cid in STATE and (r == "" or r.startswith("group")): return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    r = rnd.lower()
    if cid in ("CL", "UEFA", "EL", "AFCL"): return (1, 1)     # UEFA 대회·AFC 챔스: 원정 다득점·연장
    if cid == "BRNF": return (1, 0)                            # 코파 두 노르데스치 2016: 원정 다득점, 연장 없이 승부차기(위키백과 대진표 '(a)')
    if cid in STATE: return (0, 0)                             # 주 선수권 결선: 원정 다득점·연장 없음
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)
    if cid in ("CLI", "CS"):
        if d < "2005-01-01" or d >= "2022-01-01": return (0, 0)
        if r.startswith("final"): return (0, 1)
        return (1, 0)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    g = G[gid]; t = TIES.get(gid)
    if not t: sys.exit("다른 차전 없음 " + gid)
    oid = t["other_leg_id"]; club = g["clubId"]
    if oid in MI:
        o = MI[oid]; fh, fa = map(int, re.split(r"[-:]", o["final"]))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
    if t["other_leg_score"]:
        oh, oa = map(int, re.split(r"[-:]", t["other_leg_score"]))
        return (oh, oa) if side_of(gid) == "a" else (oa, oh)
    sys.exit("다른 차전 스코어 없음 " + gid)

# 승부차기로 끝난 2차전의 TM 'final'은 승부차기 포함(예 7-5) → 1차전 스코어로 쓸 일은 없음(2차전만 다른 차전 참조). 1차전 final은 정규 스코어.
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
CLUBS = [("scrgrf", "2002-01-01"), ("gregrf", "2003-01-01"), ("seogrf", "2003-07-15"), ("goigrf", "2004-01-01"), ("saogrf", "2006-02-01"),
         ("lmgrf", "2007-09-01"), ("wobgrf", "2011-07-01"), ("ahlgrf", "2015-01-01"), ("sadgrf", "2015-07-01"), ("scrgrf", "2017-01-01"),
         ("capgrf", "2017-08-01"), ("scrgrf", None)]
TM_CLUB = {"1785": "scrgrf", "210": "gregrf", "6500": "seogrf", "3197": "goigrf", "585": "saogrf", "1164": "lmgrf", "82": "wobgrf",
           "15541": "ahlgrf", "656": "sadgrf", "679": "capgrf"}
CAL = {"scrgrf", "gregrf", "seogrf", "goigrf", "saogrf", "capgrf"}
JUL10 = {"wobgrf"}   # 볼프스부르크: 7월 10일 기준(2009.7.31 DFB-포칼 1라운드 = 2009-10, Transfermarkt·제코 자료와 같음)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    c = club_of(d); y = int(d[:4]); m = int(d[5:7]); dd = int(d[8:10])
    if c in CAL: return str(y)
    s_ = y if (m >= 8 or (c in JUL10 and m == 7 and dd >= 10)) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
# 2001~2004 브라질 교체 출전 8경기는 API 출전 분이 비어 있음(경기 JSON 교체 시각 0 자리표시) → 같은 기간(2001~2004 브라질 클럽) 교체 출전 평균 분으로 추정
BR_SUB = [int(g["playedMinutes"]) for g in GAMES if g["clubId"] in BR_CLUBS and g["date_local"] < "2005" and g["isStarting"] in ("0", "False") and g["playedMinutes"]]
SUB_AVG = round(sum(BR_SUB) / len(BR_SUB))
M = []; MIN_EST = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    if not g["playedMinutes"]:
        if g["isStarting"] in ("1", "True"): sys.exit("선발 분 없음 " + g["gameId"])
        M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), SUB_AVG, 1]); MIN_EST.append(ldate(g)); continue
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# Transfermarkt에 없는 알아흘리 국내 컵 경기 중 경기 기사로 출전·골(시각·순서)이 확인된 결승 2경기만 넣음(크레스포·리켈메·루이스 파비아누 선례)
# (날짜, 상대, 대회 코드, 분, est, 단판, [골: (분, 우리, 상대, pk)], tie, 메모)
ADD = [
 ("2012-05-21", "Al-Shabab Al-Arabi Club", "df", 120, 0, 1, [(72, 0, 1, 1)], None,
  "에티살라트컵(리그컵) 2011-12 결승, 마크툼 스타디움, 1-1 뒤 연장·승부차기 5-3. Gulf News '72분 그라피치 PK 동점골'(9분 키에자 선제골), The National '69분 PK 판정 뒤 2분 지연 후 그라피치가 PK로 동점', 승부차기 4번째 키커(연장까지 뜀)"),
 ("2013-05-28", "Al-Shabab Al-Arabi Club", "df", 90, 1, 1, [(15, 1, 0, 0)], None,
  "UAE 대통령컵 2012-13 결승 4-3(아부다비). Gulf News '6분 아드난 후세인 선제골, 9분 뒤 그라피치가 아미르 무바라크의 패스를 받아 2-0'(PK는 49분경 막힘), The National '15분 안에 알발루시와 그라피치가 두 골', Emirates 24/7 득점자 명단에 그라피치. 추가시간에 두 번째 경고로 퇴장 → 90분 추정"),
]
ADD_E = []
for d, o, comp, mi_, est, ko, goals, tie, memo in ADD:
    M.append([d, o, comp, mi_] + ([1] if est else []))
    for mi, gf, ga, pk in goals:
        ADD_E.append(("g", d, o, comp, mi, gf, ga, 0 if tie else ko, pk, tie))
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

OG_FIX = set()
SCORER_FIX = {}
GOAL_ADJ = {}

A_CHECK = {   # 경기 기사로 판정한 Transfermarkt 도움(근거는 raw/web_checks.csv, judgments.md 4절)
 "2636958|51": (True, "2015.11.14 세리에 B 보타포구 원정 51분 렐레 골: TM 도움(유형 빈칸), Gazeta Esportiva 경기 기사 '역습에서 공이 그라피치에게 왔고 그가 렐레에게 내줘 밀어 넣기만 하면 됐다', Lance 경기 기사 '그라피치 1골 1도움' — 다른 출처 2곳"),
 "2678524|82": (True, "2014.10.23 UAE 리그 알다프라 원정 82분 카를로스 무뇨스 골: TM 도움(패스), Sport360 경기 기사 '루이스 히메네스가 그라피치의 패스를 흘려 무뇨스에게 연결(dummy), 무뇨스가 82분 만회골' — 기사가 그라피치의 패스를 골로 이어진 패스로 적음(사용자 규칙 (b)). 다른 독립 기사는 못 찾음(확인 요청)"),
 "2534696|98": (False, "2015.2.17 AFC 챔스 예선 플레이오프 알와흐다 원정 98분 할판 이브라힘 골: 2014.8 이후 TM 단독, ESPN 도움자 없음, The National·Gulf Times·QSL·Khaleej Times 기사에 도움자 언급 없음"),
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
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 일반 유형(" + (t or "빈칸") + ") 선례대로 넣음")); return None
    if ESPN_LF.get(gid):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 일치(2곳)")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: 2014.8 이후 TM 단독, 다른 출처 2곳 못 찾음"))
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"
ESPN_LF = {}
for r in rd("gr_assists_all.csv"):
    if r["espn"].startswith("ESPN names Grafite") and r["tm_gameId"]: ESPN_LF[r["tm_gameId"]] = True

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G or gid in REMOVE: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    evs = EVS[gid]
    for e in evs:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        if (gid, e["minute"]) in SCORER_FIX:
            e = dict(e, scorer_id=ME, scorer="Grafite", minute=SCORER_FIX[(gid, e["minute"])], assist_id="", assist_type="")
            judg.append(("TM 다른 선수 골 → 그의 골", ldate(g), opp(g), e["minute"]))
        og_fix = (gid, e["minute"]) in OG_FIX
        if og_fix: judg.append(("TM 그의 골 → 상대 자책골", ldate(g), opp(g), e["minute"]))
        is_g = e["scorer_id"] == ME and not is_og(e) and not og_fix
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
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

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if gid in REMOVE: continue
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "grf.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("gerardmoreno", "pazzini", "gabrieljesus", "olmo"):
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
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o) and not distinct(x[1], o, d) and (o, x[1]) not in NOT_SAME]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
    return cand, {(x[2], x[12]) for b, x in cand}
SAME_FALLBACK = []
NOT_SAME = {("CA Juventus (SP)", "Juventus FC")}   # 같은 날 유벤투스(이탈리아) 경기와 이름 토큰만 같음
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
EUROPE = {"FR1", "FRL", "FRC", "L1", "DFB", "CL", "UEFA", "EL", "UAE1", "UALC", "QSL"}
def seasons_for(d, cid):
    if cid in ("CL", "UEFA", "EL"): return [eu(d), d[:4]]   # 달력 연도 리그 상대(러시아 등)
    if cid in EUROPE: return [eu(d)]
    if cid in ("AFCL", "ACLQ"): return [eu(d), d[:4]]        # AFC 챔스: 가을-봄 리그(UAE·카타르·사우디·이란), 달력 연도 리그(우즈베키스탄)
    if cid in ("KLUB", "CLI", "CS"): return [d[:4], eu(d)]
    return [d[:4]]

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_grafite.py"), encoding="utf-8").read())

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
    elo, lv = opp_elo(o, d, "UAE1")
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
# 표가 여럿인 키의 손 map 줄, 그리고 상대 팀이 없는 표(독일 4부 2008-09 표는 레기오날리가 노르트뿐 — 하이덴하임은 쥐트)는 map 줄 없이 순위 곡선
MAP_MANUAL = {}   # 브라질 3부 2005(표 3개)는 map 줄을 넣어도 승점 모형이 값을 주지 않음(기존 모지 미링 행과 같이 순위 곡선) → 넣지 않음
MAP_SKIP = {"독일 4부 2008-09"}
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue   # 기존 값 재사용 행: map 줄을 더하면 다른 선수 값이 바뀌므로 넣지 않음
    rk = int(mm.group(2)); tabs = ent["tables"]
    if (mm.group(1), o) in MAP_MANUAL: MAP_LINES[(mm.group(1), o)] = MAP_MANUAL[(mm.group(1), o)]; continue
    if mm.group(1) in MAP_SKIP: continue
    if len(tabs) != 1: print("  [표 여럿]", mm.group(1), o); continue
    sc_, ri = row_of(tabs[0]["rows"], o, rk)
    MAP_LINES[(mm.group(1), o)] = (tabs[0]["rows"][ri][0], [0, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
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
VRE = re.compile(r"Grafite|그라피치")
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
            CROSS.append(("타인 도움(그라피치 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = [r for r in E_BY[x[9]] if same_team(x[1], r[1], r[9])]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("그라피치 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 그라피치 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:40]))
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
        if s[2:4] + "/" + s[5:7] != tms and g["competitionId"] not in ("AFCL", "ACLQ", "KLUB"): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("산타 크루스 1기", "2001", None, "2002-01-01"), ("그레미우", "2002", "2002-01-01", "2003-01-01"),
           ("FC 서울(안양 LG)", "2003", "2003-01-01", "2003-07-15"), ("고이아스", "2003", "2003-07-15", "2004-01-01"),
           ("상파울루", "2004~2006", "2004-01-01", "2006-02-01"), ("르망", "2006~2007", "2006-02-01", "2007-09-01"),
           ("VfL 볼프스부르크", "2007~2011", "2007-09-01", "2011-07-01"), ("알아흘리(두바이)", "2011~2014", "2011-07-01", "2015-01-01"),
           ("알사드", "2015", "2015-01-01", "2015-07-01"), ("산타 크루스 2기", "2015~2016", "2015-07-01", "2017-01-01"),
           ("아틀레치쿠 파라나엔시", "2017", "2017-01-01", "2017-08-01"), ("산타 크루스 3기", "2017", "2017-08-01", None)]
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
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "SUB_AVG", SUB_AVG, "DATE_FIX", DATE_FIX, "MIN_EST", MIN_EST)
    for j in judg: print(j)
    for a in A_STATUS:
        if not a[4].startswith("2014.8 이전"): print(a)
    print("TM 단독 유지", sum(1 for a in A_STATUS if a[4].startswith("2014.8 이전")))
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_grafite.py"), encoding="utf-8").read())   # NOTE_LINES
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GRF_E={J(E)};\nconst GRF_M={J(M)};\nconst GRF_NOTE={J(NOTE)};\n")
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
