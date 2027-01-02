#!/usr/bin/env python3
"""안드레스 과르다도 (Andrés Guardado, Transfermarkt 20506, ESPN 76932): raw/ -> guardado.json + grd.js (판정 근거는 judgments.md)

  python3 players/guardado/build_guardado.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/guardado/build_guardado.py --debug | --stat | --ties

케디라 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자·UEFA 경기 API(raw/goals_check.csv).
도움은 2014.8 전 TM(선례, 반박 자료 있으면 뺌), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·UEFA 경기 API·경기 기사·경기 기록 사이트 2곳).
TM에 없는 경기 없음(TM 642경기 그대로).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "grd.js")
OUT_JSON = os.path.join(HERE, "guardado.json")
ME = "20506"
ME_KO = "안드레스 과르다도"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대, 수집 단계에서 CET 자정 자리표시 26경기는 ESPN 킥오프 날짜로, 멕시코 17시 킥오프 10경기는 현지 날짜로 정리, raw/date_source_diffs.csv).
# 2014.11.27 에스토릴 원정(유로파 조별)은 전반 뒤 폭우로 중단되어 후반을 11.28에 치렀으나 경기 날짜는 11.27(같은 경기 다른 선수 자료와 같게).
DATE_FIX = {}
MIN_FIX = {}   # 연장·승부차기 11경기 모두 TM 값이 교체·연장·퇴장 기록과 맞음(raw/extra_time_check.csv)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}
def opp(g):
    return OPP_RENAME.get(_opp(g), _opp(g))
def _opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["guardado_date"]: _OC[r["guardado_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"ES1", "ES2", "L1", "NL1", "MEX1", "MEXA"}
SUPER = set()
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·영어 위키백과.
CUP_CODE = {
    "947634": "mlp", "947637": "mlp",   # 리귈라 클라우수라 2007 8강 아메리카 1·2차전
    "4605888": "mlp",                   # 리귈라 클라우수라 2025 8강 1차전 크루스 아술
    "926963": "dc",                     # 코파 델 레이 2008-09 32강 1차전 엘체
    "2269533": "dc",                    # 코파 델 레이 2012-13 32강 1차전 코스타 브라바(라고스테라)
    "2382248": "dc", "2382263": "dc",   # 코파 델 레이 2013-14 32강 짐나스틱 1·2차전
    "3148382": "dk",                    # 코파 델 레이 2018-19 8강 1차전 에스파뇰(2차전 다른 선수 자료 dk)
    "4203994": "dc", "4227811": "dc",   # 코파 델 레이 2023-24 1·2라운드(단판)
    "2367207": "elg", "2367311": "elg", # 유로파 2013-14 조별 스완지
    "4390809": "lcg", "4391289": "lcg", # 리그스컵 2024 조별(포틀랜드, 콜로라도 — 무승부면 바로 승부차기)
}
GROUP = set()
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC]
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ", "UEFA", "UEQ", "UI", "UCOL", "USC"}
LIGUILLA = {"POMX", "POME"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산 가운데 과르다도 골·도움이 있는 경기(raw/tm_two_leg_ties_extra.csv):
# 코파 델 레이 2013-14 32강 짐나스틱 2차전(1차전 2013.12.8 원정 0-0).
# gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {"2382263": (2, "2013-12-08", (0, 0))}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg", "lcg"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CDR": return (1, 1)     # 코파 델 레이(2019-20 전 두 경기 합산: 원정 다득점·연장)
    if cid in LIGUILLA: return (0, 0)  # 리귈라(합계 동률이면 정규 단계 상위 팀 진출, 원정 다득점·연장 없음 — 다른 선수 자료와 같게)
    sys.exit("합산 규칙 없음 " + cid)
def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

OTHER_LEG = {}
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
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 아틀라스(2005.8~2007.5) → 데포르티보 라코루냐(2007.8~2012.5, 2011-12 세군다) → 발렌시아(2012.8~2014.1) → 레버쿠젠 임대(2014.2~5)
# → PSV(2014.8~2017.5) → 레알 베티스(2017.8~2024.1) → 클럽 레온(2024.1~2025.5), 2025 은퇴
CLUBS = [("atlgrd", "2007-07-01"), ("depgrd", "2012-07-01"), ("valgrd", "2014-02-01"), ("levgrd", "2014-07-01"),
         ("psvgrd", "2017-07-01"), ("betgrd", "2024-01-20"), ("leogrd", None)]
TM_CLUB = {"8590": "atlgrd", "897": "depgrd", "1049": "valgrd", "15": "levgrd", "383": "psvgrd", "150": "betgrd", "4941": "leogrd"}
CAL = set()
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
JUL10 = {"psvgrd"}            # PSV는 7월 10일 기준(2016.7.31 요한 크라위프 실드가 2016-17, 다른 PSV 선수 선례)
JUL1 = {"atlgrd", "leogrd"}   # 멕시코 클럽은 7월 1일 기준(아페르투라가 7월에 시작, 파추카·톨루카·아틀라스·레온 선례)
def season_of(d):
    c = club_of(d)
    if c in JUL10 or c in JUL1:
        y = int(d[:4]); s_ = y if d[5:] >= ("07-10" if c in JUL10 else "07-01") else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
EXTRA_M = []
M.sort(key=lambda m: m[0])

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

# 골 시각 고침: 없음(TM 그대로. ESPN keyEvent는 2007~2012 경기에서 대체로 1분 늦게 셈 — 같은 골 다른 출처와 대조, raw/goals_check.csv)
EV_MIN_FIX = {}
PK_FIX = {}
GOAL_EXCL = {}

ART = "경기 기사"
A_CHECK = {      # 개별 판정(judgments.md 2절): key "현지 날짜|분" -> (넣음 여부, 근거). ESPN 도움자가 과르다도인 2014.8 이후 도움은 자동으로 넣음.
    # 2014.8 뒤 PSV 에레디비시(ESPN에 도움자 자료 없음) — Transfermarkt + 다른 출처
    "2015-10-24|84": (True, "FotMob 경기 기록(다른 선수 자료 수집 때 저장) + ESPN 스페인어 경기 기사 '왼쪽 끝까지 가서 올린 크로스를 로카디아가 헤더'"),
    "2015-11-08|2": (True, "Sports Mole 경기 기사 'Moreno … after being teed up by Andres Guardado'"),
    "2015-12-12|74": (True, "Sports Mole 경기 기사 'Davy Propper flicked on an Andres Guardado free kick' + Foot Mercato 계열 경기 기록"),
    "2016-01-17|84": (False, "2014.8 이후 Transfermarkt + 경기 기록 사이트 1곳(Foot Mercato 계열 foot-direct)뿐 — NOS 등 경기 기사는 역습이라고만 적고 패스한 선수를 적지 않음"),
    "2016-01-24|21": (True, "ESPN 스페인어 경기 기사 '과르다도가 두 번 모레노에게(헤더)' + Foot Mercato 계열 fussballtransfers 경기 기록"),
    "2016-01-24|23": (True, "ESPN 스페인어 경기 기사 '과르다도가 두 번 모레노에게(헤더)' + Foot Mercato 계열 fussballtransfers 경기 기록"),
    "2016-01-24|37": (True, "ESPN 스페인어 경기 기사 '37분 다시 도움' + Foot Mercato 계열 fussballtransfers 경기 기록(나르싱)"),
    "2016-01-27|8": (True, "Omroep Brabant 경기 기사 '그의 크로스를 득점왕 더용이 8분 헤더로 넣음 … 과르다도의 8번째 도움'"),
    "2016-02-27|82": (True, "ESPN 스페인어 경기 기사(과르다도 크로스 → 더용 2-0) + Omroep Brabant '과르다도의 완벽한 프리킥 뒤 더용 골'"),
    "2016-10-29|93": (True, "ESPN 스페인어 경기 기사 '과르다도의 도움은 90+3분, 왼쪽에서 크로스로 페레이로에게'"),
    "2017-01-14|59": (True, "Voetbalprimeur 경기 영상 기사(과르다도의 '절묘한 패스'로 프뢰퍼 2-0) + PSV 서포터즈협회 경기 기사(역습 침투 패스) + Mediotiempo 경기 기사 + Foot Mercato 경기 기록"),
    "2017-03-04|62": (True, "TUDN 경기 기사 '이번에는 왼쪽 프리킥을 찬 과르다도의 패스로(모레노 헤더)'"),
    "2017-03-18|50": (True, "FCUpdate 경기 기사(프뢰퍼와 주고받은 과르다도가 시엄 더용에게 내줌)"),
    "2016-08-20|86": (False, "2014.8 이후 Transfermarkt + 경기 기록 사이트 1곳(Foot Mercato)뿐 — 경기 기사 못 찾음"),
    "2016-09-24|47": (True, "FCUpdate 문자 중계(과르다도 프리킥을 더용이 헤더로 1-2) + Foot Mercato 경기 기록 + psv.supporters.nl 경기 기사(전반 추가시간 더용 헤더)"),
    "2017-04-09|47": (True, "El Heraldo de SLP 경기 기사(이시마-미랭 골은 과르다도 패스, 과르다도 도움 3개) + ESPN 칼럼(골 1·도움 3) + voetbalblog.nl(코너킥 헤더)"),
    "2017-04-09|56": (True, "ESPN 칼럼·El Heraldo de SLP(이 경기 과르다도 도움 3개) + voetbalblog.nl(코너킥에서 판깅컬 골)"),
    "2017-04-09|84": (True, "ESPN 칼럼·El Heraldo de SLP(이 경기 과르다도 도움 3개) — 이 골을 따로 묘사한 기사는 없고 경기 도움 수로 배정"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    s = SEC.get((d, tm_min(e))) or {}
    esp = s.get("espn_assist_match") == "1"
    ue = "ASSIST Andrés Guardado" in s.get("uefa", "")
    if d >= GAP:
        if esp or ue:
            A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM" + (" + ESPN 도움자 과르다도" if esp else "") + (" + UEFA 경기 기록" if ue else ""))); return None
        sys.exit("2014.8 이후 판정 없는 도움 " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + ")" + (", ESPN 도움자 같음" if esp else "") + (", UEFA 같음" if ue else ""))); return None


raw_rows, judg = [], []
EXCL_G = collections.Counter()
EV_ORDER = {}
for gid, fx in EV_ORDER.items():
    evs = EVS[gid]; head = []
    for nm, after in fx:
        e = next(x for x in evs if x["scorer"] == nm and x not in head); e = dict(e); e["score_home_away_after"] = after; head.append(e)
    EVS[gid] = head + [x for x in evs if x["scorer"] not in [h["scorer"] for h in head]]
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue   # 과르다도 골·도움 칸 없는 경기는 건너뜀
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        if is_g and (gid, tm_min(e)) in GOAL_EXCL:
            judg.append(("TM 골 제외(자책골 정정)", ldate(g), opp(g), tm_min(e), GOAL_EXCL[(gid, tm_min(e))])); is_g = False; EXCL_G[gid] += 1
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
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
            pk = PK_FIX.get((gid, tm_min(e), e["scorer_id"]), 1 if e["penalty"] == "1" else 0)
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

ADD_A = []   # TM에 과르다도 도움 행이 없는 도움: 없음(ESPN만 적은 2005.10.1 아틀란테·2006.3.11 하과레스·2006.10.28 과달라하라는 넣지 않음)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "grd.js") or "src/data/" + b not in TRACKED: continue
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
# 승점 표 map에 아직 없는 이 선수 상대(정본 elo/league_points_other.json에 넣을 줄 — 보고). 메모리에서만 더해 값을 계산.
MAP_ADD = {
    "리가MX 2006-07": {"Tecos FC@17": [0, 16],              # 아페르투라 2006 17위(UAG)
                       "Club Atlético Morelia@10": [1, 9]},  # 클라우수라 2007 10위
    "리가MX 2024-25": {"CF America@8": [1, 7]},             # 아페르투라 2024 8위
    "세군다 2011-12": {"FC Barcelona Atlètic": [0, 7], "Córdoba CF": [0, 5], "UD Almería": [0, 6], "Celta de Vigo": [0, 1]},
    "스페인 3부 2013-14": {"Gimnàstic de Tarragona": [1, 3]},   # 세군다 B 3조 4위
    "에레디비시 2015-16": {"Feyenoord Rotterdam": [0, 2]},
}
for _k, _m in MAP_ADD.items():
    for _n, _p in _m.items():
        if _n in PTS.O["seasons"][_k].get("map", {}) and PTS.O["seasons"][_k]["map"][_n] != _p: sys.exit("map 충돌 " + _k + " " + _n)
        PTS.O["seasons"][_k].setdefault("map", {})[_n] = _p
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
MANV = {}   # 리그 모형 밖(라벨 해석 안 됨) 상대의 손 값
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
MAND = {}   # 경기 날짜별 라벨(멕시코: 경기 날짜에 진행 중이던 단계 순위) (TM 상대 이름, 날짜) -> lv
def mand(o, d, lv): MAND[(o, d)] = lv
exec(open(os.path.join(HERE, "man_guardado.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SAME_BAD = set()
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    if (o, d) in MAND:
        lv = MAND[(o, d)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(경기 날짜 단계 순위)"] += 1
        ELO_LOG[(o, d)] = ("mand", e, lv); NEW_TS[(o, d)] = (e, lv)
        k = key(o)
        for s in seasons_for(cid, d):
            if (k, s) in TABLE:
                for (e2, lv2) in set(TABLE[(k, s)]):
                    if lv2 == lv and e2 != e: TABLE_DIFF.append((o, s, e2, lv2, e))
        return e, lv
    k = key(o)
    for s in seasons_for(cid, d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = MANV[(k, s)] if (k, s) in MANV else lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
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

# ---------------------------------------------------------------- 골 대조(ESPN·위키·RSSSF·maisfutebol)
GC = rd("goals_check.csv")
GC = [r for r in GC if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if "Guardado" in r["espn_scorer_event"])
WIKI_N = sum(1 for r in GC if "Guardado" in r["enwiki_box"])
UEFA_N = sum(1 for r in GC if "GOAL Andrés Guardado" in r["uefa"])
NO2 = [r for r in GC if not ("Guardado" in r["espn_scorer_event"] or "GOAL Andrés Guardado" in r["uefa"] or "Guardado" in r["enwiki_box"])]
GOAL_MIN_DIFF = []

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
VRE = re.compile(r"Guardado|과르다도")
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
SEASON_OK = {"4390809", "4391289"}   # 리그스컵 2024(TM 시즌 표기 2024) — 7월 1일 기준 2024-25
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if g["gameId"] not in SEASON_OK and ldate(g)[:7] != "2020-08" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"atlgrd": "아틀라스", "depgrd": "데포르티보 라코루냐", "valgrd": "발렌시아", "levgrd": "레버쿠젠(임대)", "psvgrd": "PSV", "betgrd": "레알 베티스", "leogrd": "클럽 레온"}
SPELLS = []   # (클럽 키, 시작, 끝) — 첼시는 두 번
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
    # 은퇴 — 마지막 클럽도 끝 연도까지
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
    print("GOAL 2nd 없음", [(r["date_local"], r["tm_minute"]) for r in NO2], "ESPN", ESPN_N, "WIKI", WIKI_N, "UEFA", UEFA_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("CUP_CHECK", CUP_CHECK)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_guardado.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "atlgrd", "depgrd", "valgrd", "levgrd", "psvgrd", "betgrd", "leogrd", "mlp", "lcg", "lck", "MEXA", "MEX1", "POME", "POMX", "USMX", "NLSC", "NLP", "ES2", "L1", "LPO", "UEQ", "UI", "IT1", "ES1", "TR1", "UAE1", "RU1", "UAEP", "UALC", "UASC", "RUP", "TRP", "TRS", "ACLQ", "AFCL", "SCI", "SUC", "CDR", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "CIT", "FRC", "FRL", "acl", "aclk", "EXTRA_M", "EXTRA_E", "QSCP_GROUP", "lg", "ecg", "eck", "ELQ", "POCP", "KLUB", "elk", "elf", "elsf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GRD_E={J(E)};\nconst GRD_M={J(M)};\nconst GRD_NOTE={J(NOTE)};\n")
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
