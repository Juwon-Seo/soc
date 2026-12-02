#!/usr/bin/env python3
"""루이스 파비아누 (Luís Fabiano, Transfermarkt 19082): raw/ -> luisfabiano.json + players/luisfabiano/lfb.js (판정 근거는 judgments.md)

  python3 players/luisfabiano/build_luisfabiano.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/luisfabiano/build_luisfabiano.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

게레로·테리 build 스크립트(같은 수집기 raw 형식)를 루이스 파비아누에 맞춰 고친 것. FotMob 없음 — 골·도움은 ESPN(2005 이후 경기,
브라질 도움자는 2014년부터)·soccer-spain.com 경기 기사·경기 기사 검색(web_checks.csv, judgments.md)·영어 위키백과 시즌 경기 상자·
Folha de S.Paulo/UOL 경기 기사(2001~2003, Transfermarkt에 없는 경기)와 대조. 순위 라벨 행의 Elo는 tools/league_rank_apply.py
parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산. 같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이
elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 man_luisfabiano.py의 직접 라벨(순위 출처는 judgments.md).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lfb.js")
OUT_JSON = os.path.join(HERE, "luisfabiano.json")
ME = "19082"
ME_KO = "루이스 파비아누"
CUTOFF = "2026-12-02"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 658경기 전부 1군(유스·2군 행 없음)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM UTC를 경기장 시간대로 바꾼 날짜(date_local). ESPN 경기 시각과 하루 다른 3경기는 ESPN(수요일 저녁 경기):
# 2014 파울리스타 모지 미링전(TM 01-23 00:00 현지 / ESPN 01-22 22:00), 히우 클라루전(01-30 → 01-29), 2014 리그 아틀레치쿠-PR 원정(TM 05-27 / ESPN 05-28 22:00, 파투 자료와 같음)
DATE_FIX = {"4351476": "2014-01-22", "4351495": "2014-01-29", "2454386": "2014-05-28"}
MIN_FIX = {}
# 2001.10.21 포르투게자전(3687322): API played인데 분 빈칸, 경기 JSON은 교체 명단·투입 시각 0 → 교체 출전, 분 추정(아래 SUB_AVG)
MIN_EST_SUB = {"3687322"}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {"FCSB": "Steaua Bucharest"}   # 2007 챔스 조별 상대: 통합표·같은 경기 다른 세비야 선수 자료 표기
def opp(g): return OPP_NAME.get(*(lambda o: (o, o))(re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()))
# 코파 두 브라질 2라운드 원정 2골 차 이상 승리로 2차전 없이 끝난 경기(2001 세아라 4-2, 2012 바이아 지 페이라 5-2): 1차전으로 둠(파투·게레로 선례)
RND_FIX = {"4520020": "Second Round 1st leg", "3828361": "Second Round 1st leg"}
def rnd_of(g): return RND_FIX.get(g["gameId"], g["round"] or "")

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "BRP7", "FR1", "PO1", "ES1", "CLO"}   # BRP7 = 세리에 A 2002 결선(8강) — 호비뉴 같은 경기처럼 리그
STATE = {"BCP1", "BCPF", "BRCR", "BRCF"}              # 파울리스타·카리오카(타사 히우·결승): 국내컵 낮은 비중(디에구·네이마르·게레로·파투 선례)
CUP = {"BRC", "CDR", "FRL", "CHFA"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid in ("SUC", "USC", "RECO"): return "df"          # 수페르코파·UEFA 슈퍼컵·레코파 = 국내컵 결승 비중
    if cid == "WEPO": return "cwc"                         # 인터콘티넨털컵 2004(콰레스마 같은 경기)
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if "16" in r: return "cl16"
        return "clk"
    if cid == "CLQ": return "clq"
    if cid == "UEFA":
        if r.startswith("first round"): return "elq"       # UEFA컵 1라운드(2009년 이전) = 유로파 예선
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                       # 32강(intermediate stage)·16강·8강
    if cid == "EL":
        if r.startswith("group"): return "elg"
        return "elk"                                       # 2010-11 32강(TM 'Second Round')
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"
    if cid in ("CS", "CMER"):                              # 코파 메르코수르 = 수다메리카나 비중(주니뉴·포를란 선례)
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
    if cid in ("CL", "CLQ", "UEFA", "EL", "CDR", "SUC"): return (1, 1)   # UEFA 대회·코파 델 레이·수페르코파: 원정 다득점·연장
    if cid in STATE: return (0, 0)                                       # 주 선수권 결선: 원정 다득점·연장 없음
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)       # 코파 두 브라질 2017까지 원정 다득점, 연장 없음
    if cid in ("CLI", "CS", "RECO"):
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
        o = MI[oid]; fh, fa = map(int, o["final"].split("-"))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
    if t["other_leg_score"]:
        oh, oa = map(int, re.split(r"[-:]", t["other_leg_score"]))
        return (oh, oa) if side_of(gid) == "a" else (oa, oh)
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
CLUBS = [("ponlfb", "2000-07-01"), ("renlfb", "2001-01-31"), ("saolfb", "2002-01-01"), ("renlfb", "2002-07-01"), ("saolfb", "2004-08-31"),
         ("porlfb", "2005-07-01"), ("sevlfb", "2011-03-13"), ("saolfb", "2016-01-01"), ("tqjlfb", "2017-02-17"), ("vaslfb", None)]
TM_CLUB = {"1134": "ponlfb", "273": "renlfb", "585": "saolfb", "720": "porlfb", "368": "sevlfb", "33714": "tqjlfb", "978": "vaslfb"}
CAL = {"ponlfb", "saolfb", "tqjlfb", "vaslfb"}
JUL10 = {"renlfb"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    c = club_of(d); y = int(d[:4]); m = int(d[5:7]); dd = int(d[8:10])
    if c in CAL: return str(y)
    s_ = y if (m >= 8 or (c in JUL10 and m == 7 and dd >= 10)) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
SP_SUB_IN = [int(g["playedMinutes"]) for g in GAMES if g["clubId"] == "585" and g["date_local"] < "2005" and g["isStarting"] in ("0", "False") and g["playedMinutes"]]
SUB_AVG = round(sum(SP_SUB_IN) / len(SP_SUB_IN))
SP_SUB_OFF = [int(g["playedMinutes"]) for g in GAMES if g["clubId"] == "585" and g["date_local"] < "2005" and g["isStarting"] in ("1", "True")
              and g["playedMinutes"] and 45 < int(g["playedMinutes"]) < 90 and not g["red"] and g["gameState"] == "regularly_terminated"]
OFF_AVG = round(sum(SP_SUB_OFF) / len(SP_SUB_OFF))
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    if g["gameId"] in MIN_EST_SUB:
        M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), SUB_AVG, 1]); continue
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# Transfermarkt에 없는 경기(2001 토르네이우 히우-상파울루·파울리스타·코파 두스 캄페앙스, 2002 코파 두스 캄페앙스, 2003 파울리스타 1단계):
# 영어 위키백과 시즌 경기 상자(날짜·스코어·득점자·분) + 같은 경기 Folha de S.Paulo/UOL 경기 기사(선발·교체·득점 분)가 모두 그의 골을
# 적은 13경기만 넣음(크레스포·리켈메 선례). 골 없는 경기는 출전 근거가 없어 넣지 않음.
# (날짜, 상대, 대회 코드, 분, est, 단판, [골: (분, 우리, 상대, pk)], tie, 메모)
FULL, OFF, UNK = "full", "off", "unk"
# 2001 과라니 상대 이름은 같은 해 카카 자료(kak.js)의 표기 Guarani FC를 씀(승점 표 map 키)
ADD = [
 ("2001-02-28", "Botafogo de Futebol e Regatas", "dc", OFF, 1, [(51, 1, 1, 0), (85, 3, 1, 0)], [1, 0, 0, 0, 0, 0], "토르네이우 히우-상파울루 결승 1차전(마라카낭), Folha: 후반 6분·40분, 르나치뉴와 교체"),
 ("2001-03-03", "Associação Atlética Ponte Preta", "dc", FULL, 0, [(71, 0, 2, 0)], None, "파울리스타 7라운드 2-2, Folha: 후반 26분, 교체 없음"),
 ("2001-03-17", "AA Portuguesa (SP)", "dc", OFF, 0, [(7, 0, 0, 0)], None, "파울리스타 9라운드 4-4(산투스), Folha: 7분, 파비아누 소자와 교체"),
 ("2001-03-25", "Guarani FC", "dc", UNK, 0, [(66, 1, 0, 0)], None, "파울리스타 10라운드 4-1, Folha: 후반 21분(명단 없음)"),
 ("2001-04-29", "Sport Club Corinthians Paulista", "dc", UNK, 0, [(23, 1, 0, 0), (54, 2, 0, 0)], None, "파울리스타 15라운드 3-1, Folha: 23분·후반 9분(명단 없음)"),
 ("2001-06-23", "Sport Club do Recife", "dk", FULL, 1, [(39, 0, 0, 0), (89, 3, 2, 0)], [1, 1, 0, 0, 0, 0], "코파 두스 캄페앙스 1단계(8강) 1차전 4-2(마세이오), Folha: 39분·후반 44분"),
 ("2001-06-27", "Sport Club do Recife", "dk", FULL, 1, [(80, 1, 0, 0)], [2, 0, 4, 2, 0, 0], "같은 대회 2차전 0-5(주앙 페소아), Folha: 후반 35분"),
 ("2001-07-04", "Coritiba Foot Ball Club", "dsf", OFF, 1, [(67, 1, 1, 0), (74, 2, 1, 0)], [2, 0, 2, 0, 0, 0], "같은 대회 준결승 2차전 코리치바 1-4(1차전 2-0), Folha: 후반 22분·29분, 카카와 교체"),
 ("2001-07-08", "CR Flamengo", "df", FULL, 1, [(16, 0, 1, 0), (71, 2, 4, 0)], [1, 0, 0, 0, 0, 0], "같은 대회 결승 1차전 플라멩구 5-3, Folha: 16분·후반 26분"),
 ("2002-07-07", "Cruzeiro Esporte Clube", "dc", OFF, 0, [(36, 0, 0, 1)], None, "코파 두스 캄페앙스 2002 C조 1-1(나타우), Folha: 36분 PK, 산드루 이로시와 교체"),
 ("2002-07-13", "Grêmio Foot-Ball Porto Alegrense", "dc", OFF, 0, [(49, 0, 0, 0)], None, "같은 대회 C조 그레미우 0-2, Folha: 후반 4분, 이로시와 교체"),
 ("2003-02-15", "Santos FC", "dc", FULL, 0, [(83, 1, 1, 0)], None, "파울리스타 2003 2조, UOL: 후반 38분, 교체 없음"),
 ("2003-02-23", "EC Santo André", "dc", FULL, 0, [(33, 0, 0, 0)], None, "파울리스타 2003 2조 2-2, UOL: 33분, 교체 없음"),
]
ADD_E = []
for d, o, comp, mk, ko, goals, tie, memo in ADD:
    if mk == FULL: M.append([d, o, comp, 90])
    elif mk == OFF: M.append([d, o, comp, OFF_AVG, 1])
    else: M.append([d, o, comp, 90, 1])
    for mi, gf, ga, pk in goals:
        ADD_E.append(("g", d, o, comp, mi, gf, ga, 0 if tie else ko, pk, tie))   # 두 경기 합산 행은 단판 0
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

# 골 판정 고침(judgments.md 3절)
# 2006.9.28 UEFA컵 1라운드 2차전 아틀로미토스전 2분: TM은 루이스 파비아누 골이나 UEFA 경기 기사('two early own goals'), ESPN(1분 크리스치아누 호샤 자책골),
#   soccer-spain(3분 아포스톨로풀로스 자책골), 영어 위키백과 시즌 상자(파비아누 29분만) → 상대 자책골(세비야 득점은 그대로, 그의 골 아님)
OG_FIX = {("66090", "2")}
# 2008.11.13 코파 델 레이 16강 2차전 폰페라디나전 39분: TM 카누테 골, ESPN 29분 루이스 파비아누(해트트릭 29·49·66), Trivela 경기 기사
#   '29분 로마릭의 패스를 받아 첫 골 … 49분 … 66분 세 번째', 2008-09 코파 델 레이 득점 1위 6골(위키백과)과도 맞음 → 그의 29분 골
SCORER_FIX = {("926978", "39"): "29"}
GOAL_ADJ = {"66090": -1, "926978": +1}

A_CHECK = {   # 경기 기사로 판정한 Transfermarkt 도움(근거는 raw/web_checks.csv, judgments.md 4절)
 "3687155|75": (False, "2001.8.29 유벤투지 원정 75분 프란사 골: Folha 경기 기사 '크로스 → 프란사 헤더를 골키퍼 디에구가 막음 → 수비 혼전 뒤 흐른 공을 프란사가 다시 차 넣음' — 골키퍼 선방 뒤 리바운드 골"),
 "84527|87": (False, "2007.12.12 챔스 조별 슬라비아 프라하 원정 87분 다니 아우베스 골: 통신 기사 '두다가 역습을 이끌어 아우베스에게 줌'(루이스 파비아누 언급 없음) — 다른 출처가 다른 도움자를 적음"),
 "1153172|59": (False, "2011.10.5 크루제이루전 59분 시세루 골: Tribuna de Minas '히바우두가 시세루에게 내줌' — 다른 출처가 다른 도움자를 적음"),
 "1161140|21": (False, "2011.11.5 바이아 원정 21분 웰링톤 골: 경기 기사(Brasil 247·Bahia Notícias) '홈 수비 실수를 가로채 골키퍼 디오니스 머리 위로 넘긴 뒤 슈팅' — 개인 플레이, 파비아누 관여 없음"),
 "1164814|51": (True, "2011.11.19 아메리카-MG전 51분 주앙 골: TM 패스, DOL 경기 기사 '파비아누가 측면에서 때린 슈팅을 주앙이 먼 쪽 골대에서 밀어 넣음'·'파비아누 2골 1도움' — 동료가 그의 슈팅 방향만 바꾼 골(사용자 규칙) + 기사가 도움으로 셈"),
 "2206455|16": (False, "2012.6.30 크루제이루 원정 16분 루카스 골: Tribuna de Minas(가제타 프레스) '파비아누가 가운데로 치고 나가 수비수와 경합했고 공이 루카스에게 흘러감' — 경합 뒤 흐른 공(도움 아님)"),
 "2206688|59": (False, "2012.8.30 보타포구전 59분 오스바우두 골: TM 'Shot on goal', Jornal da Paraíba '파비아누 헤더의 리바운드', Jornal de Brasília '파비아누가 먼저 찼으나 제페르송이 막았고 이어 오스바우두' — 골키퍼 선방 리바운드"),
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
for r in rd("lf_assists_all.csv"):
    if r["espn"].startswith("ESPN names LF"): ESPN_LF[r["tm_gameId"]] = True

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    evs = EVS[gid]
    for e in evs:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        if (gid, e["minute"]) in SCORER_FIX:
            e = dict(e, scorer_id=ME, scorer="Luís Fabiano", minute=SCORER_FIX[(gid, e["minute"])], assist_id="", assist_type="")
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "lfb.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("kramaric", "zapata", "milinkovic", "asensio"):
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
EUROPE = {"FR1", "FRL", "PO1", "ES1", "CDR", "SUC", "USC", "CL", "CLQ", "UEFA", "EL"}
def seasons_for(d, cid):
    if cid in EUROPE: return [eu(d)]
    if cid == "WEPO": return [d[:4], eu(d)]
    if cid in ("CLI", "CS", "CMER"): return [d[:4], eu(d)]   # 남미 대회: 달력 연도 리그, 가을-봄 리그(볼리비아 2012-13 등)
    return [d[:4]]

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_luisfabiano.py"), encoding="utf-8").read())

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
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue   # 기존 값 재사용 행: map 줄을 더하면 다른 선수 값이 바뀌므로 넣지 않음
    rk = int(mm.group(2)); tabs = ent["tables"]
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
VRE = re.compile(r"Lu[ií]s Fabiano|파비아누")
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
            CROSS.append(("타인 도움(파비아누 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = [r for r in E_BY[x[9]] if same_team(x[1], r[1], r[9])]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("파비아누 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 파비아누 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:40]))
            if x[9] in ("2008-11-13", "2001-08-29", "2006-09-28"):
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
        if s[2:4] + "/" + s[5:7] != tms and not (g["competitionId"] == "WEPO"): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("폰치 프레타", "1998~2000", None, "2000-07-01"), ("스타드 렌 1기", "2000~2001", "2000-07-01", "2001-01-31"),
           ("상파울루 1기 (임대)", "2001", "2001-01-31", "2002-01-01"), ("스타드 렌 2기", "2002", "2002-01-01", "2002-07-01"),
           ("상파울루 2기", "2002~2004", "2002-07-01", "2004-08-31"), ("FC 포르투", "2004~2005", "2004-08-31", "2005-07-01"),
           ("세비야", "2005~2011", "2005-07-01", "2011-03-13"), ("상파울루 3기", "2011~2015", "2011-03-13", "2016-01-01"),
           ("톈진 취안젠", "2016", "2016-01-01", "2017-02-17"), ("바스쿠 다 가마", "2017", "2017-02-17", None)]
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
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "SUB_AVG", SUB_AVG, "OFF_AVG", OFF_AVG)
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
exec(open(os.path.join(HERE, "note_luisfabiano.py"), encoding="utf-8").read())   # NOTE_LINES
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const LFB_E={J(E)};\nconst LFB_M={J(M)};\nconst LFB_NOTE={J(NOTE)};\n")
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
