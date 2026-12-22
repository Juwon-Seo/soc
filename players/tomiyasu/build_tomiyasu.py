#!/usr/bin/env python3
"""도미야스 다케히로 (冨安健洋, Takehiro Tomiyasu, Transfermarkt 331560, ESPN 238004): raw/ -> tomiyasu.json + players/tomiyasu/tkt.js (판정 근거는 judgments.md)

  python3 players/tomiyasu/build_tomiyasu.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/tomiyasu/build_tomiyasu.py --debug | --stat | --ties

엔도 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 TM 대회 id·경기 순번·J.League 공식 기록의 대회 단계(raw/tm_vs_jleague.csv jl_comp)·경기별 지정.
골은 TM 경기 기록 + ESPN keyEvent·J.League 공식 득점 기록(raw/goals_check.csv). 도움은 2014.8 뒤라 모두 TM + 두 번째 출처.
아비스파 후쿠오카는 달력 연도, 신트트라위던은 7월 10일 기준, 볼로냐·아스널·아약스·크리스털 팰리스는 8월 1일 기준.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "tkt.js")
OUT_JSON = os.path.join(HERE, "tomiyasu.json")
ME = "331560"
ME_KO = "도미야스 다케히로"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    if r["other_leg"]: TIES_X[r["gameId"]] = r
JL = {r["gameId"]: r for r in rd("tm_vs_jleague.csv")}

# ---------------------------------------------------------------- 날짜·상대·출전 분
# 날짜: TM date_local(경기장 나라 시간대). TM 시각 미정(중부유럽 자정 자리표시) 1경기(2019-08-18 코파 이탈리아 피사)는 ESPN 킥오프(18:45Z)와 날짜 같음.
#  날짜 차이 0(raw/date_source_diffs.csv: 킥오프 시각만 3경기 다름), 같은 경기 동료 자료와 날짜 차이 없음.
DATE_FIX = {}
OPP_FIX = {}
NAME_FIX = {}
# 출전 분: TM 그대로(J리그 공식 교체 시각 52경기 차이 0, ESPN 209경기 선발·교체 차이 0, UEFA 15경기 같음).
#  연장: 2020-11-25 코파 스페치아(ESPN AET, 선발·교체 없음 120분), 2023-03-16 EL 스포르팅(9분 부상 교체),
#  2026-05-24 에레디비시 유럽 플레이오프 결승 위트레흐트(연장 전반 95분 투입 25분 — ESPN·Fox Sports·sportschau 95분 교체, ajax.nl 90+5)
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    if g["gameId"] in OPP_FIX: return OPP_FIX[g["gameId"]]
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return NAME_FIX.get(o, o)

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["tomiyasu_date"]: _OC[r["tomiyasu_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
# 리그 비중: J2·J1(2016 2스테이지 JL12, 엔도·가마다 선례)·J1 승격 플레이오프 2017(승격 플레이오프는 리그, 애슐리 콜 승격 플레이오프 선례)·
#  벨기에 1부 + 유로파 플레이오프(엔도·가마다 선례)·세리에A·프리미어리그·에레디비시 + 유럽 대항전 플레이오프(쇠를로트·카위트·다비즈 등 선례)
LEAGUE = {"JAP2", "JL12", "J1PO", "BE1", "POBE", "IT1", "GB1", "NL1", "PONL"}
SINGLE_PO = {"J1PO", "PONL"}   # 단판 플레이오프(2017 J1 승격 PO 준결승·결승, 2025-26 에레디비시 유럽 PO 준결승·결승) — 리그 비중 단판(애슐리 콜 승격 PO 결승 단판 선례)
SUPER = set()
CUP_CODE = {
    # 천황배: 2015 3회전 마치다 / 2016 2회전 가고시마 / 2017 2회전 미야자키 산업경영대·3회전 쓰쿠바대 (모두 16강 전)
    "2621802": "dc",
    # 벨기에컵: 2018-19 6라운드 뒤펠(16강 전)
    # 코파 이탈리아: 2019-20 3라운드 피사, 2020-21 3라운드 레지나·4라운드 스페치아(16강 전)
}
def japc_stage(g):
    s = JL[g["gameId"]]["jl_comp"]
    if "予選" in s or "グループ" in s: return "group"
    if "準々決勝" in s: return "qf"
    if "準決勝" in s: return "sf"
    if "決勝" in s: return "final"
    sys.exit("모르는 리그컵 단계 " + s)
def comp_rule(g):
    cid = g["competitionId"]
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if g["gameId"] in CUP_CODE: return CUP_CODE[g["gameId"]]
    if cid == "JAPC": return {"group": "dc", "qf": "dk", "sf": "dsf", "final": "df"}[japc_stage(g)]
    if cid == "JEMP": return "dc"
    if cid == "CCB" and int(g["gameDay"]) <= 3: return "dc"
    if cid == "CIT" and int(g["gameDay"]) <= 4: return "dc"
    return None
def comp_of(g):
    gid = g["gameId"]; c = comp_rule(g)
    if gid in _OC:
        o = next(iter(_OC[gid]))
        if c is not None and c != o: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {c} {o}")
        return o
    if c is None: sys.exit("대회 코드 없음 " + gid + " " + g["competitionId"] + " " + ldate(g))
    return c

def is_leg(g):
    cid = g["competitionId"]
    if cid in LEAGUE: return False
    if cid in ("CL", "EL") and comp_of(g) in ("clg", "elg"): return False
    if cid == "JAPC" and japc_stage(g) == "group": return False
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in TIES_X

def ko_of(g):
    if g["competitionId"] in SINGLE_PO: return 1
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    if g["competitionId"] == "JAPC" and japc_stage(g) == "group": return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL"): return (1 if d < "2021-07-01" else 0, 1)
    if cid == "JAPC": return (1, 1)
    if cid == "CGB": return (0, 0)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    m = MI[gid]
    for fld in ("firstLegScore", "secondLegScore"):
        if m[fld]:
            o = json.loads(m[fld]); club = G[gid]["clubId"]
            od = ldate(G[o["gameId"]]) if o["gameId"] in G else None
            if o["homeClubId"] == club: sc = (o["home"], o["away"])
            elif o["awayClubId"] == club: sc = (o["away"], o["home"])
            else: sys.exit("다른 차전 편 판정 실패 " + gid)
            if od is None: sys.exit("다른 차전 날짜 없음 " + gid)
            return od, sc
    x = TIES_X.get(gid)
    if x:
        mm = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if mm: return mm.group(2), (int(mm.group(3)), int(mm.group(4)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if ldate(g) < od: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 아비스파 후쿠오카(2015~2017) → 2018.1 신트트라위던 → 2019.7 볼로냐 → 2021.8.31 아스널(2025.7.4 계약 해지) → 무소속 → 2025.12.16 아약스(반 시즌) → 2026.8.7 크리스털 팰리스
CLUBS = [("avitk", "2018-01-01"), ("stvtk", "2019-08-01"), ("boltk", "2021-09-01"), ("arstk", "2025-07-05"), ("ajatk", "2026-08-01"), ("cpatk", None)]
TM_CLUB = {"9597": "avitk", "475": "stvtk", "1025": "boltk", "11": "arstk", "610": "ajatk", "873": "cpatk"}
CAL = {"avitk"}   # J리그 클럽 = 달력 연도
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
JUL10 = {"stvtk"}   # 신트트라위던: 벨기에 1부 2018-19 개막전 2018.7.28 세르클러 브뤼허(TM 18/19) — 7월 10일 기준(엔도·가마다 신트트라위던 선례)
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)
JCOMP = {"JAP2", "JL12", "J1PO", "JAPC", "JEMP"}

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
M.sort(key=lambda m: m[0])
COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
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

# 골 시각: TM 그대로(골 7개 모두 ESPN 또는 J리그 공식 기록과 분 같음, raw/goals_check.csv). 본인 자책골 2(2018-12-01 앤트워프 17분·2020-10-18 사수올로 77분)는 골 아님.
EV_MIN_FIX = {}
GOAL_EXCL = {}
ESPN_A = "2014.8 이후 Transfermarkt + ESPN 경기 기록 해설 'Assisted by Takehiro Tomiyasu'"
A_CHECK = {      # 개별 판정(judgments.md 4절): key "날짜|분" -> (넣음 여부, 근거)
    "2016-08-31|90": (False, "2014.8 이후 Transfermarkt 단독 — J리그 공식 문자 속보는 '미시마가 화려한 페인트로 페널티 지역 오른쪽에서 왼발 슈팅'으로 패스한 선수를 적지 않았고, FC 도쿄 공식 경기 결과(fctokyo.co.jp/match/schedule/result/20160831/)·J리그 공식 대회 기사(jleague.jp/leaguecup/2016/news/20160831.html '90분 미시마에게 동점골 허용')·사커킹 2차전 기사에도 도움 서술 없음, 아비스파 공식 경기 보고는 검색되지 않음. 두 번째 출처 없음"),
    "2019-12-15|53": (True, ESPN_A),
    "2020-02-22|92": (True, ESPN_A + "(ESPN 90+1분)"),
    "2020-07-12|16": (True, ESPN_A),
    "2021-11-27|66": (True, ESPN_A),
    "2022-10-20|71": (True, ESPN_A + " + UEFA 경기 기록 도움"),
    "2023-01-22|53": (True, ESPN_A),
    "2023-11-29|27": (True, ESPN_A + "(UEFA 경기 기록에는 이 골 도움자 없음)"),
    "2023-11-29|46": (True, ESPN_A + " + UEFA 경기 기록 도움"),
    "2023-12-02|6": (True, ESPN_A),
    "2026-05-24|96": (False, "2014.8 이후 Transfermarkt + ESPN 경기 기록('Assisted by Takehiro Tomiyasu following a set piece situation')이 도움으로 적었지만 장면 묘사는 도미야스의 패스가 아님 — 풋볼채널(https://www.footballchannel.jp/?p=898674) '고츠의 프리킥 뒤 흘러나온 공을 클라선이 왼발로 넣었고, 그 슈팅 전에 공이 도미야스 몸에 맞았다고 해서 도움이 붙음(가입 뒤 첫 도움은 뜻밖의 형태)', 사커킹(https://www.soccer-king.jp/news/world/ned/20260524/2163320.html) '크로스의 흘러나온 공을 클라선이 발리', Sporza(https://sporza.be/nl/sport/voetbal/~3335571/) '갑자기 공이 클라선 발 앞에 떨어짐', NOS '프리킥 뒤 발 앞에 떨어진 공', Flashscore '흘러나온 공', 아약스 공식 경기 보고(english.ajax.nl)·Fox Sports 도움자 없음 → 몸에 맞고 흐른 공(굴절)이라 뺌"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected" or "Deflected" in e["goal_desc"]: return "굴절"
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:160] or "?"))); return None

raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외(득점자 정정)", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if not (is_g or is_a): continue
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
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "tkt.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_tomiyasu.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in JCOMP: return [d[:4]]
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SAME_BAD = set()
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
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
    g = G[gid]; d = ldate(g); cid = g["competitionId"]
    comp = comp_of(g); ko = ko_of(g)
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

# ---------------------------------------------------------------- 골 대조(ESPN·J.League 공식·영어 위키 경기 상자)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if "ESPN" in r["other_sources"])
JL_N = sum(1 for r in GC if "J리그 공식" in r["other_sources"])
GC2_N = sum(1 for r in GC if r["grade"] == "A")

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
VRE = re.compile(r"Tomiyasu|도미야스")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(도미야스 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("도미야스 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 도미야스 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
            if mm[0] != m[0] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
MIN_DIFF = []
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)

# ---------------------------------------------------------------- 클럽·시즌 점검
SEASON_TM_EXC = set()
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s = season_of(ldate(g))
    tms = s if club_of(ldate(g)) in CAL and "-" not in s else s[2:4] + "/" + s[5:7]
    if g["gameId"] in SEASON_TM_EXC: continue
    if tms != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g) + " " + s)
CLUB_KO = {"avitk": "아비스파 후쿠오카", "stvtk": "신트트라위던", "boltk": "볼로냐", "arstk": "아스널", "ajatk": "아약스", "cpatk": "크리스털 팰리스"}
SPELLS = []
_st = "0000"
for k_, u in CLUBS:
    SPELLS.append((k_, _st, u or "9999")); _st = u or "9999"
def per(sp):
    k_, a_, b_ = sp
    inr = lambda d: a_ <= d < b_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
def yrs(sp):
    ds = [m[0] for m in M if sp[1] <= m[0] < sp[2]]
    a_, b_ = ds[0][:4], ds[-1][:4]
    if sp[2] == "9999": return a_ + "~"
    return a_ if a_ == b_ else a_ + "~" + b_
ST = [(CLUB_KO[sp[0]], yrs(sp), per(sp)) for sp in SPELLS if per(sp)[0]]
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
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "JL", JL_N, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_tomiyasu.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "clg", "cl16", "clk", "lg",
            "JAP1", "JAP2", "JL11", "JL12", "JAPC", "JEMP", "JASP", "SUNC", "SURU", "AFCL", "KLUB", "BE1", "POBE", "CCB", "L1", "L2", "L1PO",
            "GB1", "FAC", "CGB", "GBCS", "CL", "EL", "acl", "aclk", "aclsf", "aclf", "cwc", "mlpf", "elsf",
            "avitk", "stvtk", "boltk", "arstk", "ajatk", "cpatk", "J1PO", "PONL", "IT1", "CIT", "NL1"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const TKT_E={J(E)};\nconst TKT_M={J(M)};\nconst TKT_NOTE={J(NOTE)};\n")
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
