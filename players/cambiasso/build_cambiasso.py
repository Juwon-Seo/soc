#!/usr/bin/env python3
"""에스테반 캄비아소 (Esteban Matías Cambiasso, Transfermarkt 7520): raw/ -> cambiasso.json + players/cambiasso/cmb.js (판정 근거는 judgments.md)

  python3 players/cambiasso/build_cambiasso.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/cambiasso/build_cambiasso.py --debug | --stat | --ties

마르코스 알론소 build(같은 수집기 raw 형식)를 고친 것. 아르헨티나 리그·메르코수르·리베르타도레스 코드는 아이마르·포를란 선례,
인데펜디엔테 1998 아페르투라의 Transfermarkt 누락 경기 4개는 Página/12 경기 기사·RSSSF 일정으로 추가(EXTRA).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "cmb.js")
OUT_JSON = os.path.join(HERE, "cambiasso.json")
ME = "7520"
ME_KO = "에스테반 캄비아소"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 레알 마드리드 B(2군, 1996-97 세군다·1997-98 세군다 B와 승격 플레이오프) 48경기 4골은 넣지 않음(2군 규칙, 알론소 카스티야·카르바할·마타·모라타 선례)
RESERVE = {"6767"}
RES_GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior" and g["clubId"] in RESERVE]
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior" and g["clubId"] not in RESERVE]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 1998 아페르투라 TM 시각이 중부 유럽 자정 자리표시인 2경기는 RSSSF 아르헨티나 1998-99 일정(요일 표기,
# players/aimar/rsssf/arg99.txt)·Página/12로 고침 — 아이마르(리버)·리켈메(보카) 자료의 같은 경기 날짜와 같음.
# 2000~2001 비유럽 자리표시 스탬프 9경기는 date_local이 포를란 자료(같은 인데펜디엔테 경기)와 모두 같아 그대로.
DATE_FIX = {"4453181": "1998-09-20",   # 리버전(아페르투라 7라운드) RSSSF [Sep 20, Sun], aim.js 같은 날짜
            "4453335": "1998-11-29"}   # 보카 원정(17라운드) RSSSF [Nov 29, Sun], Página/12 1998.11.29 '오늘', riq.js 같은 날짜
# 출전 분: TM 그대로, 다만 2013.3.14 유로파 16강 2차전 토트넘 원정(연장)은 TM 90 → 120(ESPN 출전 명단 선발·교체 없음, 동료 자료 사네티·코바치치·아데바요르·카스트로 모두 120)
MIN_FIX = {"2293174": 120}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 상대 이름: Transfermarkt 'Internacional de Palmira'(id 17467)는 2002년 당시 코르툴루아(리베르타도레스 2002 7조, RSSSF·위키백과) — 다른 선수 자료의 'Cortuluá'와 같은 팀
# 'Club Almagro'는 아이마르·사비올라 자료와 같은 이름(Elo 통합표 이름 묶임 방지)
OPP_RENAME = {"Internacional de Palmira": "Cortuluá", "Club Almagro": "Club Almagro (Buenos Aires)"}
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return OPP_RENAME.get(o, o)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ARG1", "ARGC", "ES1", "IT1", "GB1", "GR1"}
CUP = {"CDR", "CIT", "FAC", "GRP"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in ("SUC", "USC", "SCI"): return "df"            # 수페르코파(2003 두 경기)·UEFA 슈퍼컵·수페르코파 이탈리아나 = 국내컵 결승 비중
    if cid in ("KLUB", "WEPO"): return "cwc"                # 클럽 월드컵 2010·인터콘티넨털컵 2002
    if cid in ("ELQ",): return "elq"                        # 유로파 예선 3라운드·플레이오프
    if cid == "CLQ": return "clq"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        if cid == "FAC" and (r.startswith("sixth") or r.startswith("6th")): return "dk"
        return "dc"                                         # FA컵 3·5라운드, 코파 델 레이 2·3라운드·16강, 코파 이탈리아 3라운드·16강, 그리스컵 조별·16강
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                        # 32강('intermediate stage')·16강
    if cid == "CL":
        if r.startswith("group"): return "clg"              # 2002-03 2차 조별('Group 3') 포함
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"                                        # 조별·16강(아이마르·리켈메 선례)
    if cid == "CMER":                                       # 코파 메르코수르 = 수다메리카나 비중(아이마르·포를란·리켈메 선례)
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return 0
    if "leg" in r: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "ELQ"): return (int(d < "2021-07-01"), 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("CDR", "SUC"): return (1, 1)                 # 스페인 국내 대회 2018-19까지 원정 다득점·연장
    if cid == "CIT": return (int(d < "2022-07-01"), 1)      # 코파 이탈리아 2021-22까지 원정 다득점·연장(2004-05·2005-06 두 경기 결승 포함)
    if cid == "GRP": return (1, 1)                          # 그리스컵 두 경기 라운드: 원정 다득점·연장(베르바토프·시세·에시앙 선례)
    if cid == "CLI": return (0, 0) if d < "2005-01-01" else (1, 0)   # 리베르타도레스 2004년까지 원정 다득점 없음(아이마르·리켈메·사비올라 선례)
    if cid == "CMER": return (1, 0)                         # 메르코수르(아이마르·사비올라·주니뉴 선례, 규정은 추정)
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
    if "leg" not in rnd or g["competitionId"] == "FAC": return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 레알 마드리드 B(제외) → 1998.8 인데펜디엔테 임대(레알 소유) → 2001.7 리버 플레이트 → 2002.7 레알 마드리드 → 2004.7 인테르 → 2014.8 레스터 → 2015.8 올림피아코스(2017 은퇴)
CLUBS = [("indcb", "2001-07-01"), ("rivcb", "2002-07-01"), ("rmcb", "2004-07-01"), ("intcb", "2014-08-01"), ("leicb", "2015-08-01"), ("olycb", None)]
TM_CLUB = {"1234": "indcb", "209": "rivcb", "418": "rmcb", "46": "intcb", "1003": "leicb", "683": "olycb"}
CAL = {"indcb", "rivcb"}   # 아르헨티나 클럽은 달력 연도(포를란 indfrl·이과인 rvhg 선례)
JUL10 = set()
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
# Transfermarkt에 없는 인데펜디엔테 경기(1998 아페르투라, TM '명단 제외'): Página/12 경기 기사가 캄비아소의 출전을 적은 경기만 넣음(골·도움 없음).
# 날짜는 RSSSF 아르헨티나 1998-99 일정(요일 표기)과 Página/12 기사. 출전 분은 선발·교체 기록이 없어 추정(다섯째 값 1).
# (날짜, 상대, TM 대회 코드, 라운드, 분, 근거)
EXTRA = [
    ("1998-08-23", "Racing Club", "ARG1", "Matchday 3", 90,
     "라싱전(홈 1-3): 8.23 38분께 정전으로 중단(0-2), 남은 52분은 8.26에 치름(시작일로 셈). Página/12 8.24 — 실점 두 장면이 캄비아소의 실수에서 비롯, 8.27 — 재개 경기 54분 골 장면에서 캄비아소 헤더, 막판 볼 손실(교체 명단에 없음)"),
    ("1998-09-13", "CA Vélez Sarsfield", "ARG1", "Matchday 6", 90,
     "벨레스 원정 1-1: Página/12 9.14 '캄비아소의 두 번 알까기 … 캄비아소의 활약'. RSSSF 9.13(일)"),
    ("1998-10-04", "CA San Lorenzo de Almagro", "ARG1", "Matchday 9", 90,
     "산로렌소전(홈 3-1): Página/12 10.5 '어제' 경기, '재능 있는 캄비아소가 중원에 균형을 줌'. RSSSF 10.4(일)"),
    ("1998-10-10", "CA Talleres", "ARG1", "Matchday 10", 45,
     "탈레레스 원정 0-1: Página/12 10.18 — 탈레레스전 퇴장(부심 모욕으로 4경기 출장 정지). 퇴장 시각을 찾지 못해 45분 추정. 날짜는 Página/12 10.10 '오늘 오후'·RSSSF 10.10(토)"),
]
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
for d, o, cid, rnd, mn, src in EXTRA:
    M.append([d, o, comp_of(cid, rnd), mn, 1])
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


SEC = {}
for r in rd("assists_second_sources.csv"):
    SEC[(r["date_local"], r["minute"] + (f"+{r['added']}" if r["added"] not in ("", "0") else ""), r["scorer"])] = r
A_CHECK = {   # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    "2251337|28": (True, "2012.10.21 카타니아전 카사노 헤더 골: ESPN 경기 기록 도움자는 사네티지만 ESPN 문자 중계 'Assisted by Esteban Cambiasso with a through ball', 인테르 구단 경기 기록 '캄비아소의 좋은 패스가 수비 라인을 넘김', worldfootball 도움 캄비아소 → 넣음"),
    "2630722|86": (False, "2015.12.2 그리스컵 파네얄리오스전 콜로보스 골: Transfermarkt 단독(ESPN 경기 없음), 확인 기사를 찾지 못함 → 2014.8 이후 단일 출처 규칙으로 뺌"),
    "2764441|49": (False, "2016.12.1 그리스컵 하니아전 파르도 골: Transfermarkt 단독(ESPN 경기 없음), 득점자만 적은 기록뿐 도움자 확인 출처를 찾지 못함 → 뺌"),
}
A_FIX = {}   # Transfermarkt 도움자를 고친 것 없음
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(tm_min(e))[0]}"
    if (gid, tm_min(e)) in A_FIX:
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음(도움자 고침): " + A_FIX[(gid, tm_min(e))])); return None
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t == "Handball (opponent)": return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    s = SEC.get((e["date_local"], tm_min(e), e["scorer"])) or {}
    if d >= GAP:
        if s.get("espn_status", "").startswith("ESPN keyEvent confirms"):
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이후 TM+ESPN 경기 기록 도움자·문자 중계(유형 " + (t or "빈칸") + ")")); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + ((s.get("espn_status") or "") + " " + (s.get("other_source") or "")).strip()[:80])); return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = (e["assist_id"] == ME or (gid, tm_min(e)) in A_FIX) and e["scorer_id"] != ME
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "cmb.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_cambiasso.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

ARG_TEAMS = set()   # 아르헨티나 팀(리그 상대) — 메르코수르·리베르타도레스 상대일 때도 그 시기 진행 중이던 단계 키
def seasons_for(cid, d, o=None):
    y = d[:4]
    stage = "Clausura" if d[5:7] <= "07" else "Apertura"   # 클라우수라 2~7월, 아페르투라 8~12월(TM ARG1/ARGC와 같음)
    if cid == "ARG1": return [f"{y}/Apertura"]
    if cid == "ARGC": return [f"{y}/Clausura"]
    if cid in ("CMER", "CLI"):
        return ([f"{y}/{stage}"] if o is not None and key(o) in ARG_TEAMS else []) + [y]
    return [eu(d), y]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(cid, d, o):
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

for g in GAMES:
    if g["competitionId"] in ("ARG1", "ARGC"): ARG_TEAMS.add(key(opp(g)))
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

# ---------------------------------------------------------------- 골 대조(ESPN·soccerbase·위키)
GAE = [r for r in rd("malonso_goal_assist_events.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GAE if re.match(r"\d+'.*Marcos Alonso /", r["espn_goal"]))
SB_N = sum(1 for r in GAE if re.search(r"Marcos Alonso\| \((?:pen )?\d", r["soccerbase_goalscorers"]))
GOAL_MIN_DIFF = []
for r in GAE:
    a = mins(r["tm_minute"])[0]
    m = re.match(r"(\d+)'(?:\+(\d+)')?", r["espn_goal"])
    if m:
        b = int(m.group(1)) + int(m.group(2) or 0)
        if a != b: GOAL_MIN_DIFF.append((r["date_local"], r["tm_minute"], "ESPN " + str(b)))
    w = re.search(r"Marcos Alonso\| \(((?:pen )?[\d, ]+)\)", r["soccerbase_goalscorers"])
    if w and str(a) not in [x.strip().replace("pen ", "") for x in w.group(1).split(",")]: GOAL_MIN_DIFF.append((r["date_local"], r["tm_minute"], "soccerbase " + w.group(1)))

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
VRE = re.compile(r"Marcos Alonso|M\. Alonso|마르코스 알론소")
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
    if club_of(ldate(g)) not in CAL and ldate(g)[5:7] != "07" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"rmamal": ("레알 마드리드", "2010"), "bolmal": ("볼턴", "2010~2013"), "fiomal": ("피오렌티나", "2013~2016"), "sunmal": ("선덜랜드(임대)", "2014"),
           "chemal": ("첼시", "2016~2022"), "barmal": ("바르셀로나", "2022~2024"), "celmal": ("셀타", "2024~")}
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
exec(open(os.path.join(HERE, "note_malonso.py"), encoding="utf-8").read())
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const MAL_E={J(E)};\nconst MAL_M={J(M)};\nconst MAL_NOTE={J(NOTE)};\n")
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
