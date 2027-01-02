#!/usr/bin/env python3
"""에메르송 (Emerson Ferreira da Rosa, Transfermarkt 70, ESPN 12339·106842): raw/ -> emerson.json + players/emerson/emr.js (판정 근거는 judgments.md)

  python3 players/emerson/build_emerson.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/emerson/build_emerson.py --debug | --stat | --ties

다닐루 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(같은 날 다른 경기 행은 상대 이름으로 거름, 여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE, cup_emerson.py).
범위: TM performance-game 1군 클럽 공식 경기 501경기(그레미우·레버쿠젠·로마·유벤투스·레알 마드리드·밀란·산투스)
 + TM에 없는 그레미우 캄페오나투 가우슈·코파 두 브라질 경기 가운데 Gremiopedia 경기 기록지(선발·교체·골 분)가 있는 공식 경기(gremio_emerson.py).
골은 TM 경기 기록 + ESPN·UEFA·Gremiopedia·en.wiki 경기 상자(raw/goals_check.csv).
도움은 2014.8 전이라 TM 단일 출처 허용(PK 유도·슈팅 리바운드 제외), Gremiopedia에만 있는 도움은 다른 출처 2곳 확인이 없으면 뺌(acheck_emerson.py).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "emr.js")
OUT_JSON = os.path.join(HERE, "emerson.json")
ME = "70"
ME_KO = "에메르송"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
# 골 시각·순서 고침(경기 기사 다수 쪽): (gameId, 득점자 id, TM 분) -> (분, 골 뒤 스코어 홈-원정). 같은 경기 다른 골의 골 뒤 스코어도 같이 고침.
EV_PATCH = {}
for e in rd("tm_events.csv"):
    k = (e["gameId"], e["scorer_id"], e["minute"])
    if k in EV_PATCH: e["minute"], e["score_home_away_after"] = EV_PATCH[k]; e["addedTime"] = "0"
    EVS[e["gameId"]].append(e)
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0), sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 그레미우 경기는 TM 시각 미상(자리값)이라 날짜만 쓰는데, 15경기는 그레미우 쪽 출처 셋이 하루 늦은 날짜로 일치 →
#  Gremiopedia 경기 기록지(요일·킥오프 시각 적힘), gremiodados(Correio do Povo·Folha 기반 경기 글 제목 날짜), jogosdogremio(시즌 경기 목록) 날짜로 고침.
#  RSSSF braz96 라운드 날짜 범위(예 13라운드 10.5~6, 17라운드 10.26~27)와도 맞음(raw/date_source_diffs.csv).
DATE_FIX = {r["gameId"]: r["source_date"] for r in rd("date_source_diffs.csv") if r["source"].startswith("Gremiopedia ficha")}
if len(DATE_FIX) != 15: sys.exit("날짜 고침 수 " + str(len(DATE_FIX)))
# 출전 분: TM 그대로. 승부차기 3경기는 연장 없이 바로 승부차기라 90분 기준으로 고침(raw/extra_time_check.csv):
MIN_FIX = {
    "4748272": 51,   # 1994.11.10 코파 CONMEBOL 16강 2차전 상파울루 원정 0-0, 승부차기 5-6: RSSSF '0-0 0-0 0-0 5-6p'(연장 표기 없음), Gremiopedia 기록지 39분 투입·연장 언급 없음,
                     #   1990년대 CONMEBOL 대회는 연장 없이 승부차기(카푸·주니뉴 선례) — TM은 120분 기준 81분
    "4748796": 5,    # 1995.11.2 수페르코파 8강 2차전 리버 원정 3-2(합계 4-4), 승부차기 2-4: RSSSF '2-1 2-3 2-4 p.'(연장 표기 없음) — TM 85분 투입(120분 기준 35분), Gremiopedia는 80분 투입
    "4733052": 45,   # 1994.11.5 파라나전: TM 경기 기록 교체(카를리뉴스 ↔ 에메르송, 시각 0 = 미상)인데 playedMinutes 90 — Gremiopedia 기록지 하프타임('int') 교체 → 45분
    "980839": 90,    # 1997.7.18 DFB-리가포칼 준결승 카를스루에 2-2, 승부차기 6-5: de.wiki '2:2 (1:2) (6:5 i. E.)', 리가포칼은 연장 없이 승부차기 — TM 120분 풀타임
}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set); _OCX = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["emerson_gameId"])
    if not g or r["other_date"] != ldate(g): continue
    _w = lambda n: set(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).split()) - {"olympique", "fc", "sc", "fcs", "ca", "club", "atletico", "cd", "de", "cf", "calcio", "ac", "us", "ss", "ssc", "afc", "real"}
    _w6 = lambda n: {t[:6] for t in _w(n)}
    if r["relation"].startswith("teammate") and not (_w6(r["other_opponent"]) & _w6(r["opponent"])): continue
    if r["relation"].startswith("opponent") and not (_w6(r["other_opponent"]) & _w6(r["club"])): continue
    _OC[r["emerson_gameId"]].add(r["other_comp"])
    if r["other_opponent"] in (r["opponent"], r["club"]): _OCX[r["emerson_gameId"]].add(r["other_comp"])
for gid, v in _OCX.items(): _OC[gid] = v
# 같은 날 같은 상대 이름이지만 다른 경기: 1996.8.14 코파 데 오로 준결승 상파울루전(마나우스, RSSSF oro96·en.wiki 1996 Copa de Oro) — 제 호베르투 자료의 같은 날 상파울루전은 포르투게자 리그 경기(lg)
for gid in ("4055558",): _OC.pop(gid, None)   # 상대 이름이 정확히 같은 행이 있으면 그것만(같은 날 FC Barcelona 클럽 월드컵 결승 등 거름)
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v} {ldate(G[gid])} {opp(G[gid])}")
LEAGUE = {"ES1", "IT1", "L1", "BRA1", "BRP7"}   # 브라질 세리에 A 1996 결선 단계(8강~결승)도 리그(같은 경기 제 호베르투·카푸 자료 lg, 단판·합산 없이 리그 비중)
SUPER = set()
CUP_CODE = {}
TIE_RULE = {}
MANUAL_TIE = {}
GROUP = set()   # 리그식 단계 경기(cup_emerson.py)
exec(open(os.path.join(HERE, "cup_emerson.py"), encoding="utf-8").read())   # 다른 선수 자료에 없는 컵·대륙 경기 대회 코드(경기별)
_NOCODE = []
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    _NOCODE.append((gid, cid, ldate(g), opp(g), g["gameDay"])); return "?"
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg") or comp_of(g) in GROUP_CODES: return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in TIE_RULE: return TIE_RULE[cid](d)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    if gid in MANUAL_TIE: return MANUAL_TIE[gid][1], MANUAL_TIE[gid][2]
    j = _legj(gid)
    if not j: sys.exit("다른 차전 없음 " + gid)
    og = j["gameId"]; club = G[gid]["clubId"]
    ours, theirs = (j["home"], j["away"]) if j["homeClubId"] == club else (j["away"], j["home"])
    od = ldate(G[og]) if og in G else ("0000" if MI[gid]["secondLegScore"] else "9999")
    return od, (ours, theirs)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g) or g["competitionId"] in LEAGUE: return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 그레미우(1993.6~1997.7) → 레버쿠젠(1997.7~2000.5) → 로마(2000.8~2004.5) → 유벤투스(2004.8~2006.5) → 레알(2006.8~2007.6) → 밀란(2007.8~2009.5) → 산투스(2009.8~9, 은퇴)
CLUBS = [("greemr", "1997-07-10"), ("levemr", "2000-07-01"), ("romemr", "2004-07-01"), ("juvemr", "2006-07-01"), ("rmaemr", "2007-07-01"), ("milemr", "2009-07-01"), ("sanemr", None)]
TM_CLUB = {"210": "greemr", "15": "levemr", "12": "romemr", "506": "juvemr", "418": "rmaemr", "5": "milemr", "221": "sanemr"}
CAL = {"greemr", "sanemr"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    # index.html seasonOf와 같게: 브라질 클럽(아메리카 MG·산투스·플라멩구)은 달력 연도, 유럽 클럽은 8월 1일 기준(2020년 8월 경기는 2019-20 — 저장소 공통)
    c = club_of(d)
    if c in CAL: return d[:4]
    if c == "levemr" and d[5:7] == "07" and d[8:] >= "10": return eu(d, 7)   # 레버쿠젠 7월 10일 기준(1997.7.18 리가포칼 = 1997-98)
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
EXTRA_M = []
exec(open(os.path.join(HERE, "gremio_emerson.py"), encoding="utf-8").read())   # TM에 없는 그레미우 가우슈·코파 두 브라질 공식 경기(Gremiopedia 기록지)
M.extend(GP_M)
M.sort(key=lambda m: m[0])
if _NOCODE:
    for x in _NOCODE: print('대회 코드 없음', x)
    sys.exit(1)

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

# 골 시각은 TM 기준. 고친 것 2개(다른 출처 셋 이상이 같은 값):
EV_MIN_FIX = {}   # cup_emerson.py에서 채움: (gameId, TM 시각, 득점자 id) -> 고친 시각
PK_FIX = {}
GOAL_EXCL = {}
ADD_A = {}
A_CHECK = {}   # 개별 판정(judgments.md): key "현지 날짜|분" -> (넣음 여부, 근거)
exec(open(os.path.join(HERE, "acheck_emerson.py"), encoding="utf-8").read())
# TM에 밀리탕 도움 행이 없는 도움(출처 2곳 이상 + 경기 기사)은 acheck_emerson.py의 ADD_A: (gameId, TM 골 시각) -> 근거
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["gameId"], r["tm_minute"])] = r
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
    if e["assist_type"].startswith("Deflect"): return "굴절"
    if t == "Deflected": return "굴절"
    s = SEC.get((gid, tm_min(e))) or {}
    if d >= GAP:
        if "/ Emerson" in s.get("espn_keyevent", "") or "ASSIST" in s.get("uefa_api", ""):
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + " + ".join(x for x in ["ESPN 경기 기록 도움자 에메르송" if "/ Emerson" in s.get("espn_keyevent", "") else "", "UEFA 경기 기록 도움" if "ASSIST" in s.get("uefa_api", "") else ""] if x))); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    src = "; ".join(x for x in [s.get("espn_keyevent", "") and "ESPN " + s["espn_keyevent"], s.get("espn_commentary", "") and "ESPN 해설 " + s["espn_commentary"][:60],
                                s.get("uefa_api", "") and "UEFA " + s["uefa_api"], s.get("repo_teammate", "") and "동료 자료 " + s["repo_teammate"]] if x)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + (src[:90] or "두 번째 출처 없음"))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) or (gid, tm_min(e)) in ADD_A for e in EVS[gid]): continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        add_a = (gid, tm_min(e)) in ADD_A
        if add_a:
            if e["assist_id"] == ME: sys.exit("ADD_A인데 TM 도움 있음 " + gid)
            is_a = True
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            if add_a:
                A_STATUS.append((ldate(g), gid, tm_min(e), e["scorer"], "넣음(TM 밖): " + ADD_A[(gid, tm_min(e))])); why = None
            else:
                why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = PK_FIX.get((gid, tm_min(e), e["scorer_id"]), 1 if e["penalty"] == "1" else 0)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    fin = MI[gid]["final"].split(" ")[0]
    if (cnt["h"], cnt["a"]) != tuple(map(int, fin.split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] + EXCL_G[gid] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + sum(1 for k in PK_FIX if k[0] == gid) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "emr.js") or "src/data/" + b not in TRACKED: continue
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
    if mm:   # 순위 없음 라벨은 league_rank_apply.py와 같은 기준점 값
        v = _LRA["norank_value"](lv)
        if v is None: sys.exit("순위 없음 라벨 값 없음 " + lv)
        return v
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
MANV = {}   # 리그 모형 밖(라벨 해석 안 됨) 상대의 손 값
def STAGE_RE(d):
    """라싱 시기 아르헨티나 상대는 경기 날짜에 진행 중이던 단계의 라벨만 씀"""
    return None
MAND = {}   # 날짜별 직접 라벨(같은 시즌 안에서 단계가 다른 상대): (key, 현지 날짜) -> lv
def mand(o, d, lv): MAND[(key(o), d)] = lv
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_emerson.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    # 라싱 시기(아르헨티나 상대): 상대 Elo 통합표의 단계별 시즌 표기(피날 2013 = 2012-13, 이니시알 2013 = 2013, 피날 2014 = 2014, 2016)만 봄
    # — "2013-14"로 찾으면 같은 이름의 다른 팀(잉글랜드 Arsenal FC 등)과 섞임
    return [season_of(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SAME_BAD = set()
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    if (k, d) in MAND:
        lv = MAND[(k, d)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, d)] = (e, lv); return e, lv
    for s in seasons_for(cid, d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = MANV[(k, s)] if (k, s) in MANV else lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        cands = [x for x in TABLE.get((k, s), []) if not STAGE_RE(d) or re.search(STAGE_RE(d), x[1])]
        if cands:
            (e, lv), _ = collections.Counter(cands).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, cid, season_of(d))); return 0, "?"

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
for typ, o_, d, comp, mi, gf, ga, pk, dm, nt in GP_E:
    elo, lv = opp_elo(o_, d, "BRRS")
    E.append([typ, o_, elo, comp, mi, gf, ga, 0, pk, d, 0, dm, lv, nt])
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

# ---------------------------------------------------------------- 골 대조
GC = rd("goals_check.csv")
GC = [r for r in GC if r["role"] == "goal"]
GC2_N = sum(1 for r in GC if r["grade"].startswith("A"))
GOAL_MIN_DIFF = [(r["date_local"], r["opponent"], r["tm_minute"], r["minute_differences"]) for r in GC if r["minute_differences"]]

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
VRE = re.compile(r"^Emerson$|에메르송")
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
SEASON_OK = set()
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if "/" in g["season"] and len(season_of(ldate(g))) > 4 and g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"greemr": "그레미우", "levemr": "바이어 레버쿠젠", "romemr": "로마", "juvemr": "유벤투스", "rmaemr": "레알 마드리드", "milemr": "밀란", "sanemr": "산투스"}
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
    print("GOAL 2nd", GC2_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_emerson.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf",
            "CDR", "CIT", "SUC", "CLI", "CS", "CCL", "CAMC", "USMX", "POUS", "MLS1", "ARGC", "ARG1", "AR1N", "ARCA", "IT1", "ES1", "KLUB", "CL", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK", "EV_PATCH",
            "greemr", "levemr", "romemr", "juvemr", "rmaemr", "milemr", "sanemr", "lg", "lcg", "lck", "mlp", "mlpf", "ccc", "lib", "csa", "DATE_FIX", "ADD_A"]:
    if re.search(r"(?<![A-Za-z0-9])" + re.escape(bad) + r"(?![A-Za-z0-9])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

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
    open(OUT_JS, "w", encoding="utf-8").write(f"const EMR_E={J(E)};\nconst EMR_M={J(M)};\nconst EMR_NOTE={J(NOTE)};\n")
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
