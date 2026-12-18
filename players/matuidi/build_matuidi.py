#!/usr/bin/env python3
"""블레즈 마튀디 (Blaise Matuidi, Transfermarkt 33923, ESPN 85010): raw/ -> matuidi.json + players/matuidi/bmt.js (판정 근거는 judgments.md)

  python3 players/matuidi/build_matuidi.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/matuidi/build_matuidi.py --debug | --stat | --ties

아르샤빈 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 699경기(트루아·생테티엔·PSG·유벤투스·인터 마이애미). 대표 경기 제외. TM에 없는 경기 없음(en.wiki 통산 699경기와 같음).
골: TM 경기 기록 + ESPN·UEFA·영어 위키 경기 상자·같은 경기 다른 선수 자료(raw/goals_check.csv).
도움: 2014.8 전은 TM(선례)이되 두 번째 출처가 없는 것은 프랑스 매체 경기 기사로 보완 조사, 2014.8 뒤는 TM + 두 번째 출처(ESPN keyEvent·UEFA 경기 기록·경기 기사).
PK 유도·슈팅 리바운드·자책골 유도 제외. 판정은 judgments.md.
"""

import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "bmt.js")
OUT_JSON = os.path.join(HERE, "matuidi.json")
ME = "33923"
ME_KO = "블레즈 마튀디"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
def _evk(e):
    return (int(e["minute"] or 0), int(e["addedTime"] or 0), sum(map(int, e["score_home_away_after"].split("-"))))
for _k in EVS: EVS[_k].sort(key=_evk)

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). CET 자정 자리표시 1경기(2005-01-08 쿠프 드 프랑스 알비전) — judgments.md 4절.
DATE_FIX = {}
# 출전 분: TM 그대로. 연장 8경기는 raw/extra_time_check.csv(2010-02-03 빌프랑슈·2013-04-17 에비앙 실제 연장 120분, 2012-11-27 리그컵·2020-06-17 코파 결승은 연장 없이 승부차기 90분)
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_RENAME = {}
def opp(g):
    o = _opp(g)
    return OPP_RENAME.get(o, o)
def _opp(g):
    o = g["opponent"] if isinstance(g, dict) else g
    o = re.sub(r"\s*\(\s*-\s*\d{4}\s*\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\)", "", o).strip()
    return o.strip()

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set); _OCO = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    g = G.get(r["matuidi_gameId"])
    if not g or r["flag"] == "ignore" or r["relation"].startswith("FALSE"): continue
    if r["other_date"] in (r["matuidi_date"], ldate(g)):
        (_OC if r["relation"].startswith("teammate") else _OCO)[r["matuidi_gameId"]].add(r["other_comp"])
for gid, v in _OCO.items():
    if gid not in _OC: _OC[gid] = v
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"FR1", "FR2", "IT1", "MLS1"}
SUPER = {"FRCH", "SCI"}          # 트로페 데 샹피옹·수페르코파 이탈리아나 = 국내컵 결승 비중(다른 선수 자료와 같음)
# 다른 선수 자료에 없는 컵 경기(경기별). 단계는 TM 라운드·위키백과 대회 문서.
CUP_CODE = {
    "2862057": "dc",    # 쿠프 드 프랑스 2004-05 64강(32es de finale) 알비 홈
    "999599": "dk",     # 쿠프 드 프랑스 2009-10 8강 랑스 원정(같은 경기 파예 자료 dk)
    "2445439": "dc",    # 쿠프 드 라 리그 2006-07 32강 르망 홈(같은 경기 그라피치 자료 dc)
    "1052859": "dc",    # 쿠프 드 라 리그 2010-11 32강 니스 홈
    "1055906": "dc",    # 쿠프 드 라 리그 2010-11 16강 보르도 홈
    "3485749": "mlp",   # MLS컵 플레이오프 2020 플레이인 내슈빌 원정(단판)
}
UEFA_CIDS = {"UEFA", "CL", "EL", "ELQ"}
def comp_of(g):
    gid, cid = g["gameId"], g["competitionId"]
    if gid in _OC: return next(iter(_OC[gid]))
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if gid in CUP_CODE: return CUP_CODE[gid]
    sys.exit("대회 코드 없음 " + gid + " " + cid + " " + ldate(g))
CUP_CHECK = [(gid, CUP_CODE[gid], next(iter(_OC[gid]))) for gid in CUP_CODE if gid in _OC and CUP_CODE[gid] != next(iter(_OC[gid]))]

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
_XL = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    mm = re.match(r"(\d+) (\d{4}-\d\d-\d\d) \S+ (home|away) (\d+)-(\d+) \(club-opp\)", r["other_leg"])
    if mm: _XL[r["gameId"]] = (mm.group(2), int(mm.group(4)), int(mm.group(5)))
MANUAL_TIE = {}
GROUP_CODES = {"clg", "elg"}
def is_leg(g):
    if comp_of(g) in GROUP_CODES or comp_of(g) == "lg": return False
    gid = g["gameId"]
    return gid in MANUAL_TIE or bool(_legj(gid)) or gid in _XL

def ko_of(g):
    if comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in GROUP_CODES: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA 대회: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CIT": return (1, 0)       # 코파 이탈리아 준결승 두 경기: 원정 다득점, 연장 없이 승부차기(다른 유벤투스 선수 자료와 같음)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    if g["venue"] in ("home", "away"): return g["venue"][0]
    sys.exit("편 판정 실패 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if gid in MANUAL_TIE:
        leg, od, (ours, theirs) = MANUAL_TIE[gid]
    elif _legj(gid):
        j = _legj(gid); club = g["clubId"]
        ours, theirs = (j["home"], j["away"]) if j["homeClubId"] == club else (j["away"], j["home"])
        leg = 2 if MI[gid]["firstLegScore"] else 1
    else:
        od, ours, theirs = _XL[gid]
        leg = 2 if od < ldate(g) else 1
    if leg == 2: return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 트루아(2004.11~2007.6) → 생테티엔(2007.7~2011.7) → PSG(2011.7~2017.8) → 유벤투스(2017.8~2020.9) → 인터 마이애미(2020.9~2021.11, 2022.12 은퇴 발표)
CLUBS = [("trobmt", "2007-07-01"), ("stebmt", "2011-08-01"), ("psgbmt", "2017-08-17"), ("juvbmt", "2020-09-01"), ("miabmt", None)]
TM_CLUB = {"1095": "trobmt", "618": "stebmt", "583": "psgbmt", "506": "juvbmt", "69261": "miabmt"}
JUL10 = {"trobmt", "psgbmt"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c == "miabmt": return d[:4]   # MLS = 달력 연도
    if c in JUL10:   # 트루아(리그1 2005-06 개막 2005.7.30)·PSG(트로페 데 샹피옹 2017.7.29) = 7월 10일 기준(TM 시즌과 같음)
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    if d.startswith("2020-08"): return "2019-20"   # 계산기 공통 규칙(2020.8.1 세리에A 마지막 라운드 로마전)
    return eu(d, 8)


# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = str(s).strip()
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

# 골 시각: TM 기준(1분 차이는 그대로). 고친 것(judgments.md 2절):
#  - 2013-10-27 생테티엔 원정 동점골: TM 90 → 90+4(maxifoot 경기 기사 '90e+4', FourFourTwo 94분, 영어 위키 경기 상자 90+4; ESPN 90+3). 추가시간 골은 확실(Sports Mole 'last-minute equaliser')
#  - 2017-04-18 메스 원정 결승골: TM 90 → 90+3(ESPN 90+3 헤더, 영어 위키 경기 상자 90+3, 같은 골 도움 행 파스토레 자료 93분)
EV_MIN_FIX = {("2330915", "90", ME): "90+4", ("2735590", "90", ME): "90+3"}
PK_FIX = {}
GOAL_EXCL = {}

# TM 도움 개별 판정: key "현지 날짜|분" -> (넣음 여부, 근거). ESPN keyEvent 도움자가 마튀디인 도움은 자동으로 넣음.
NO2 = "보완 조사(ESPN·UEFA·위키 경기 상자·maxifoot·L'Est-Éclair·구단·지역지 검색, 2차 보완에서 프랑스어·영어 경기 기사 재검색)로도 두 번째 출처를 찾지 못함"
A_CHECK = {
    "2005-10-02|71": (False, "출처 부족으로 뺌: TM(유형 Pass)만. " + NO2 + ". 득점 분도 출처마다 다름(TM 71, ESPN 79, 다른 경기 기록 72~73), ESPN 도움자 없음"),
    "2007-03-10|92": (False, "출처 부족으로 뺌: TM만. " + NO2 + "(1-3 패배 경기, 경기 기사 못 찾음)"),
    "2007-09-15|21": (True, "TM + maxifoot 경기 기사(2007-09-15, m.maxifoot.fr/football/article-4369.htm) 일란 두 번째 골 'profitant cette fois du travail de Matuidi et de son centre devant le but (2-0, 22e)' — 마튀디 크로스(ESPN 22분 일란 골 도움자 없음)"),
    "2008-10-02|76": (True, "TM + UEFA.com 경기 기사 'St-Etienne and PSG lead French charge'(2008-10-02) 'Gomis put the result beyond doubt … with his second in the 76th minute after latching on to a Blaise Metuidi pass'(이름 오기) — 마튀디 패스(UEFA 2008 경기 기록은 도움 미기록, jpost 75분)"),
    "2012-03-04|27": (True, "TM + ESPN 도움자 + maxifoot 경기 기사(article-14917) 'L'Argentin héritait du ballon aux 30 mètres, avant d'effectuer un joli une-deux avec Matuidi … de fusiller Ochoa dans la surface (27e, 1-0)', 'Matuidi est à l'origine de l'ouverture du score par Pastore' — 2대1 패스"),
    "2014-01-08|15": (True, "TM + maxifoot 경기 기사 'L'international tricolore sert en retrait Thiago Motta qui se jette et marque du bout du pied', 평점란 'Passeur décisif en prime pour Thiago Motta au quart d'heure'(maxifoot.fr/football/article-20686.htm)"),
    "2014-03-16|14": (False, "막히거나 굴절된 슈팅에서 나온 골: AP 'Matuidi had a goal attempt blocked by Jeremy Clement, but Ibrahimovic pounced on the loose ball', Sports Mole 'Matuidi's initial effort deflected into the path of Ibrahimovic', UEFA.com 'a deflected low drive', FourFourTwo 경기 기사(fourfourtwo.com/news/ligue-1-psg-2-saint-etienne-0) 'Matuidi, who appeared to be offside, saw a shot blocked after being played in by Ibrahimovic' 뒤 이브라히모비치가 흘러나온 공을 넣음. maxifoot 경기 기사(article-21251)만 'Bayal remet malencontreusement le ballon dans la course de Matuidi … qui centre depuis le côté gauche de la surface pour la reprise croisée d'Ibra'로 크로스라 적음(AFP는 오프사이드 항의만). 묘사 넷이 막힌/굴절된 슈팅이라 TM 도움을 뺌"),
    # 2014.8 뒤 ESPN keyEvent 도움자가 없는 것
    "2015-04-08|81": (True, "TM + maxifoot·CulturePSG 경기 기사 'Lancé en profondeur par Matuidi suite à un contre, il évite Ruffier d'un grand pont avant de marquer de près (3-1, 81e)'"),
    "2016-05-21|82": (True, "TM + Europe 1 경기 기사(마튀디가 혼자 치고 올라가 이브라히모비치 두 번째 골 연결, 82분; maxifoot 81분)"),
    "2019-08-31|19": (True, "TM + 유벤투스 구단 경기 기사 'Matuidi sale sulla sinistra e appoggia a Higuain'(juventus.com/it/news/news/2019/juve-napoli-un-incredibile-4-3.php)"),
}
# TM에 마튀디 도움이 없는 골에 넣는 도움: key "현지 날짜|TM 분" -> 근거
ADD_A = {
    "2014-02-23|56": "ESPN keyEvent·해설 55분 'Assisted by Blaise Matuidi' + FourFourTwo 경기 기사 'his pass was flicked into the path of Lavezzi by Matuidi'(fourfourtwo.com/news/ligue-1-toulouse-2-psg-4); TM 도움 칸 빈칸",
}
SEC = {}
for r in rd("assists_second_sources.csv"):
    if r["tm_minute"]: SEC[(r["date_local"], r["tm_minute"])] = r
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
    s = SEC.get((d, tm_min(e)))
    if s is None: sys.exit("도움 두 번째 출처 행 없음 " + k)
    espn_ok = "/ Blaise Matuidi" in s["espn_keyevent"] or "Assisted by Blaise Matuidi" in s["espn_commentary"]
    uefa_ok = "ASSIST" in s["uefa_api"]
    src = "; ".join(x for x in ["ESPN 도움자" if espn_ok else "", "UEFA 경기 기록 도움자" if uefa_ok else ""] if x)
    if d >= GAP:
        if not espn_ok: sys.exit("2014.8 이후 판정 없는 도움 " + k)
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: 2014.8 이후 TM + " + src)); return None
    if not src: sys.exit("2014.8 전 두 번째 출처 없는 도움(판정 필요) " + k)
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), " + src)); return None


raw_rows, judg = [], []
ADD_USED = set()
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    has_add = any(f"{ldate(g)}|{mins(tm_min(e))[0]}" in ADD_A for e in EVS[gid])
    if not has_add and not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue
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
        ak = f"{ldate(g)}|{mins(tm_min(e))[0]}"
        add = ak in ADD_A and e["scorer_id"] != ME and sd == side and not is_og(e)
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a or add): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if add:
            ADD_USED.add(ak)
            judg.append(("TM 밖 도움 추가", ldate(g), opp(g), tm_min(e), e["scorer"], ADD_A[ak]))
            A_STATUS.append((ldate(g), gid, tm_min(e), e["scorer"], "넣음(TM 밖): " + ADD_A[ak]))
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split()))); continue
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
    fin = MI[gid]["final"].split(" ")[0]
    if (cnt["h"], cnt["a"]) != tuple(map(int, fin.split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))
if set(ADD_A) - ADD_USED: sys.exit("쓰이지 않은 도움 추가 " + str(set(ADD_A) - ADD_USED))
if set(A_CHECK) - {f"{a[0]}|{mins(a[2])[0]}" for a in A_STATUS}: sys.exit("쓰이지 않은 도움 판정 " + str(set(A_CHECK) - {f"{a[0]}|{mins(a[2])[0]}" for a in A_STATUS}))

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
        if r["선수"] == ME_KO: continue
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "bmt.js") or "src/data/" + b not in TRACKED: continue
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
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie",
        "moscow", "dynamo", "spartak", "lokomotiv", "torpedo", "krasnodar", "sporting"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False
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

MAN = {}   # 직접 라벨: (key, 시즌) -> lv
MANV = {}
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_matuidi.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 6절)

# 자동 라벨: raw/opp_ranks.csv(elo/league_points_*.json 순위표 자동 대조) — 같은 경기 다른 선수 자료·직접 라벨·기존 팀×시즌 값이 없을 때만
# rank_suggested(순위표 자동 대조 + 수집 에이전트가 이름 겹침·잘못된 자동 매칭을 고친 값, fix_note) 사용
BIG5 = ("프리미어리그", "라리가", "분데스리가", "리그1", "세리에A")
AUTO = {}
for r in rd("opp_ranks.csv"):
    mm = re.match(r"^(.*?) (\d+)/(\d+)$", r["rank_suggested"].strip())
    if not mm: continue
    tk = mm.group(1)
    lv = f"{tk} {mm.group(2)}위" if tk.startswith(BIG5) else f"{tk} {mm.group(2)}위/{mm.group(3)}팀"
    AUTO[(key(opp(r["opponent"])), r["date_local"])] = lv

def seasons_for(cid, d):
    s = [season_of(d), d[:4]]
    for x in (eu(d, 8), eu(d, 7)):
        if x not in s: s.append(x)
    return s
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
            lv = MAN[(k, s)]; e = MANV[(k, s)] if (k, s) in MANV else lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    for s in seasons_for(cid, d):
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    lv = AUTO.get((k, d))
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["순위표 자동 라벨"] += 1
        ELO_LOG[(o, d)] = ("auto", e, lv); NEW_TS[(o, season_of(d))] = (e, lv); return e, lv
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
VRE = re.compile(r"Matuidi|마튀디")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(이 선수 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("이 선수 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 이 선수 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
SEASON_BAD = []
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    sn = season_of(ldate(g)); tms = g["season"]
    ok = (tms == sn) if len(sn) == 4 else (sn[2:4] + "/" + sn[5:7] == tms)
    if not ok: SEASON_BAD.append((g["gameId"], ldate(g), g["competitionId"], tms, sn))
CLUB_KO = {"trobmt": "트루아", "stebmt": "생테티엔", "psgbmt": "PSG", "juvbmt": "유벤투스", "miabmt": "인터 마이애미"}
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
    print("COMP_CHECK", COMP_CHECK, "CUP_CHECK", CUP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SEASON_BAD", collections.Counter((x[2], x[3], x[4]) for x in SEASON_BAD))
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_matuidi.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf",
            "UEFA_CIDS", "ELQ", "CLQ", "FR1", "FR2", "FRC", "FRL", "FRCH", "IT1", "CIT", "SCI", "MLS1", "POUS", "mlp", "CUP_CODE", "MANUAL_TIE", "PK_FIX",
            "trobmt", "stebmt", "psgbmt", "juvbmt", "miabmt", "lg", "DATE_FIX", "ADD_A", "A_CHECK", "elsf", "elf", "EV_MIN_FIX"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const BMT_E={J(E)};\nconst BMT_M={J(M)};\nconst BMT_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "season_vs_tm": SEASON_BAD,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
