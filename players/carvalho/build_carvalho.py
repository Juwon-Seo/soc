#!/usr/bin/env python3
"""히카르두 카르발류 (Ricardo Alberto Silveira de Carvalho, Transfermarkt 9828, ESPN 12668, soccerbase 27862): raw/ -> carvalho.json + players/carvalho/rcv.js (판정 근거는 judgments.md)

  python3 players/carvalho/build_carvalho.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/carvalho/build_carvalho.py --debug | --stat | --ties

다비드 루이스 build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)·컵 경기별 지정으로 정하고
같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 대회 코드와 대조(다르면 멈춤).
골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자(raw/goals_check.csv). 1997~2001 포르투갈 경기는 TM 단일(대조 사이트 막힘, 선례대로 TM).
도움은 2014.8 전 TM(선례, 반박 기사가 있으면 뺌), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·문자 중계).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "rcv.js")
OUT_JSON = os.path.join(HERE, "carvalho.json")
ME = "9828"
ME_KO = "히카르두 카르발류"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). TM 시각 미정 51경기(중부유럽 자정 자리표시: 세투발·알베르카·포르투 2001-02·첼시 2004.10.30)는
# TM 화면 날짜(중부유럽 날짜) 그대로 — 포르투 2001-02 7경기는 영어 위키 시즌 상자 날짜와 같음(judgments.md 2절).
# 고친 날짜 4경기(judgments.md 2절):
DATE_FIX = {"2855841": "1998-05-09",   # 1부 33라운드 레싸-보아비스타: TM은 32라운드와 같은 1998-05-03(중복). soccerway 경기 주소 1998-05-09, 33라운드 포르투 7-2 살게이루스 5.10 주말
            "290": "2004-04-07",       # 챔스 8강 2차전 리옹 원정: UEFA·영어 위키·ESPN·soccerbase·11v11·fbref 2004-04-07(수요일), TM 04-06
            "2816486": "2004-10-27",   # 리그컵 3라운드 웨스트햄: 웨스트햄 구단 기사(2004/october/27-october)·영어 위키·ESPN·soccerbase·리그컵 문서 10-27, TM 10-26
            "38058": "2006-04-09"}     # 프리미어리그 웨스트햄: RTÉ(2006/0409)·dawn '일요일'·웨스트햄 구단 기사(09-april)·위키·soccerbase 04-09, TM 04-08
MIN_FIX = {"946240": 90,    # 2007-08-05 커뮤니티 실드 맨유: 연장 없이 바로 승부차기(ESPN period 1·2·5) → 90(TM 120). 같은 경기 다른 선수 자료도 90분 이하
           "956401": 90}    # 2009-08-09 커뮤니티 실드 맨유: 연장 없이 승부차기(ESPN period 1·2·5, 위키 '정규시간 2-2 뒤 승부차기') → 90(TM 120)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"PO1", "GB1", "ES1", "FR1", "CSL"}
SUPER = {"POSU", "GBCS", "SUC", "USC"}   # 수페르타사·커뮤니티 실드·수페르코파·UEFA 슈퍼컵 = 국내컵 결승 비중
# 타사 드 포르투갈·리그컵·FA컵·코파 델 레이·쿠프 드 프랑스·쿠프 드 라 리그·중국 FA컵: 경기별 지정(영어 위키 시즌 문서 라운드, 같은 경기 다른 선수 자료와 대조)
CUP_CODE = {
    # 레싸 타사 1997-98: 4라운드 판냥이스·5라운드 이스트렐라 포르탈레그르·6라운드(16강) 스포르팅
    "4560736": "dc", "4560676": "dc", "4560644": "dc",
    # 포르투 타사 2001-02: 5라운드 산타 클라라·6라운드 비제우 / 2002-03: 4·5·6라운드, 8강 바르징, 준결승 나바우, 결승 레이리아 /
    #  2003-04: 4라운드 보아비스타, 8강 히우 아브, 준결승 브라가, 결승 벤피카
    "4069508": "dc", "4069481": "dc",
    "3368825": "dc", "3368826": "dc", "4023610": "dc", "3368827": "dk", "3368828": "dsf", "3368829": "df",
    "3360779": "dc", "3360776": "dk", "3360775": "dsf", "3360774": "df",
    # 첼시 리그컵: 2004-05 3R 웨스트햄·8강 풀럼·결승 리버풀, 2006-07 4R 애스턴 빌라·8강 뉴캐슬·준결승 위컴·결승 아스널, 2007-08 8강 리버풀·준결승 에버턴 두 경기·결승 토트넘
    "2816486": "dc", "993220": "dk", "948844": "df", "948841": "dc", "948842": "dk", "992879": "dsf", "948843": "df",
    "947052": "dk", "947053": "dsf", "947056": "dsf", "947057": "df",
    # 첼시 FA컵: 2004-05 5R 뉴캐슬, 2005-06 3R 허더즈필드·5R 콜체스터·6R 뉴캐슬, 2006-07 3R 매클스필드·4R 노팅엄·6R 토트넘(재경기)·준결승 블랙번,
    #  2007-08 4R 위건·6R 반즐리, 2008-09 3R 사우스엔드·4R 입스위치, 2009-10 5R 카디프
    "2266152": "dc", "945483": "dc", "945543": "dc", "945549": "dk", "66775": "dc", "66828": "dc", "67382": "dk", "67531": "dk", "67694": "dsf",
    "88670": "dc", "89821": "dk", "933443": "dc", "934684": "dc", "997772": "dc",
    # 레알 코파 델 레이: 2010-11 16강 레반테·8강 아틀레티코 두 경기·준결승 세비야 두 경기·결승 바르셀로나, 2011-12 8강 바르셀로나,
    #  2012-13 32강 알코야노 두 경기·16강 셀타 두 경기·8강 발렌시아·준결승 바르셀로나
    "1064209": "dc", "1072027": "dk", "1072031": "dk", "1074399": "dsf", "1074401": "dsf", "1076632": "df", "1178301": "dk",
    "2269532": "dc", "2269547": "dc", "2282714": "dc", "2282723": "dc", "2286539": "dk", "2288674": "dsf",
    # 모나코 쿠프 드 프랑스: 2013-14 64강 GOAL·32강 니스·준결승 갱강, 2014-15 64강 님, 2015-16 64강 생장 볼리외·32강 에비앙
    "2388598": "dc", "2422056": "dc", "2453210": "dsf", "2518982": "dc", "2645520": "dc", "2654390": "dc",
    # 모나코 쿠프 드 라 리그: 2014-15 8강 갱강·준결승 바스티아, 2015-16 16강 보르도
    "2518999": "dk", "2528143": "dsf", "2637057": "dc",
    # 상하이 SIPG 중국 FA컵 2017: 4라운드 창저우(당시 스자좡)·준결승 2차전 광저우 헝다
    "2848823": "dc", "2903770": "dsf"}
CUPS = {"POPO", "CGB", "FAC", "CDR", "FRC", "FRL", "CHFA"}
def comp_of(g):
    cid, gd, s = g["competitionId"], int(g["gameDay"]), g["season"]
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in CUPS: return CUP_CODE[g["gameId"]]
    if cid == "CLQ": return "clq"                           # 2001-02 예선 3라운드 배리 타운, 2015-16 예선 3라운드 영 보이스·플레이오프 발렌시아
    if cid == "EL": return "elg"                            # 2015-16 조별
    if cid == "UEFA":                                       # 2002-03: 1·2·4라운드·8강(2·3·8·10) 토너먼트, 준결승(11·12), 결승(13)
        return {11: "elsf", 12: "elsf", 13: "elf"}.get(gd, "elk")
    if cid == "CL":
        if s == "01/02": return "clg"                       # 2001-02 1·2차 조별(1~12)
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
        if gd <= 12: return "clsf"
        return "clf"                                        # 2003-04 결승 모나코, 2007-08 결승 맨유(순번 15)
    sys.exit("모르는 대회 " + cid + " " + s + " " + str(gd))

LEG_X = set()
def is_leg(g):
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in LEG_X or (g["competitionId"] == "CLQ") or \
        (g["competitionId"] in ("UEFA", "CDR", "CGB", "CHFA") and bool(TIES_X.get(g["gameId"], {}).get("other_leg")))

def ko_of(g):
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ", "EL", "UEFA"): return (1, 1)     # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid in ("CGB", "CDR"): return (1, 1)                 # 리그컵 준결승·코파 델 레이 두 경기: 원정 다득점·연장
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    x = TIES_X.get(gid)
    if x:
        m = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return DATE_FIX.get(m.group(1), m.group(2)), (int(m.group(3)), int(m.group(4)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if ldate(g) < od: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# 같은 경기 다른 선수 자료의 출전 행 대회 코드와 대조(raw/other_players_same_games.csv, 날짜가 같은 행만)
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["carv_date"]: _OC[r["carv_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# 레싸(1997-98 임대) → 포르투(1998-99) → 세투발(1999-2000 임대) → 알베르카(2000-01 임대) → 포르투(2001~2004) → 2004.7 첼시 → 2010.8 레알 → 2013.7 모나코 → 2017.2 상하이 SIPG
CLUBS = [("lecrcv", "1998-07-01"), ("porrcv", "1999-07-01"), ("setrcv", "2000-07-01"), ("alvrcv", "2001-07-01"), ("porrcv", "2004-07-01"),
         ("chercv", "2010-08-01"), ("rmarcv", "2013-07-01"), ("monrcv", "2017-02-01"), ("siprcv", None)]
TM_CLUB = {"3267": "lecrcv", "720": "porrcv", "1085": "setrcv", "2521": "alvrcv", "631": "chercv", "418": "rmarcv", "162": "monrcv", "27190": "siprcv"}
CAL = {"siprcv"}   # 상하이 SIPG: 달력 연도(TM 시즌 2017과 같음)
JUL10 = {"porrcv", "monrcv"}   # 7월 10일 기준: 2001-07-25·08-01 챔스 예선 배리 타운(TM 01/02), 2015-07-28 챔스 예선 영 보이스(TM 15/16)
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
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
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

# 골 시각: 출처가 셋 이상이고 TM이 소수일 때만 다수 출처 값(raw/goals_check.csv). 1:1로 갈리거나 TM이 다수면 TM 유지 → 수정 0.
EV_MIN_FIX = {}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "gameId|분" -> (넣음 여부, 근거)
    # 2014.8 이전 쟁점
    "38761|35": (True, "2014.8 전 Transfermarkt(유형 헤더) + 경기 기사(dawn.com) '카르발류가 램퍼드 코너를 머리로 떨어뜨렸고 갈라스가 흐른 공을 마무리' — 헤더 패스라 제외 유형 아님"),
    "88399|48": (False, "Transfermarkt만 도움(유형 패스) — Sky Sports·Irish Times 경기 기사 '램퍼드 코너에 드로그바와 카르발류가 공에 닿지 못했고 칼루가 가까이서 밀어 넣음'(카르발류 접촉 없음), ESPN 도움자 없음"),
    "960955|83": (False, "카르발류 크로스가 볼턴 수비수 나이트에 맞고 들어간 골(Sky Sports: 이바노비치 압박 속 나이트가 마지막으로 건드림, 처음엔 나이트 자책골로 기록, 뒤에 이바노비치 골로 정정) — 굴절·상대 자책골 유도 성격이라 도움 제외"),
    # 2014.8 이후: TM + 두 번째 출처
    "2482201|71": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움자·문자 중계 'Assisted by Ricardo Carvalho'"),
    "2518982|33": (False, "2014.8 이후 Transfermarkt 단독 — ESPN 경기 기록 베르나르두 실바 골 도움자 없음, 경기 기사(gazetaesportiva)도 패스한 선수 언급 없음"),
    "2835361|8": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 'Ricardo Carvalho (Shanghai SIPG) Assists'"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(tm_min(e))[0]}"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected": return "굴절"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:160] or "?"))); return None


raw_rows, judg = [], []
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
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
    if (cnt["h"], cnt["a"]) != tuple(map(int, MI[gid]["final"].split(" ")[0].split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

# Transfermarkt에 도움 행이 없는 도움: 없음
ADD_A = []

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "rcv.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_carvalho.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in ("CSL", "CHFA"): return [d[:4]]   # 중국 대회 상대는 달력 연도 시즌
    return [eu(d), d[:4]]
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

# ---------------------------------------------------------------- 골 대조(ESPN·soccerbase·위키)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if r["espn_minute"].strip())
WIKI_N = sum(1 for r in GC if r["enwiki_box_minute"].strip())
GC2_N = sum(1 for r in GC if r["espn_minute"].strip() or r["enwiki_box_minute"].strip())
GOAL_MIN_DIFF = [(r["date_local"], r["tm_minute"], "ESPN " + r["espn_minute"], "위키 " + r["enwiki_box_minute"]) for r in GC if "분" in r["grade"]]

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
VRE = re.compile(r"Ricardo Carvalho|카르발류")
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
    if club_of(ldate(g)) not in CAL and ldate(g)[:7] != "2020-08" and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
    if club_of(ldate(g)) in CAL and season_of(ldate(g)) != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"lecrcv": "레싸", "porrcv": "포르투", "setrcv": "비토리아 세투발", "alvrcv": "알베르카", "chercv": "첼시", "rmarcv": "레알 마드리드", "monrcv": "모나코", "siprcv": "상하이 SIPG"}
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
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "GOAL_MIN_DIFF", GOAL_MIN_DIFF, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_carvalho.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg", "lib", "libk", "libsf", "libf",
            "ELQ", "ECLQ", "UCOL", "GB1", "FR1", "PO1", "BRA1", "ZYP1", "CGB", "FAC", "FRC", "FRL", "POPO", "POCP", "POSU", "BRC", "BRCG", "BRCF", "BRCE", "BRNE", "SCBR", "RECO", "CLI", "CPO1", "CYSC", "KLUB", "CLQ", "USC", "GBCS", "FRCH",
            "lecrcv", "porrcv", "setrcv", "alvrcv", "chercv", "rmarcv", "monrcv", "siprcv", "ES1", "CDR", "SUC", "CSL", "CHFA"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const RCV_E={J(E)};\nconst RCV_M={J(M)};\nconst RCV_NOTE={J(NOTE)};\n")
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
