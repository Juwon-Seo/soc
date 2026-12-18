#!/usr/bin/env python3
"""프렝키 더용 (Frenkie de Jong, Transfermarkt 326330, ESPN 219022): raw/ -> frenkiedejong.json + players/frenkiedejong/fdj.js (판정 근거는 judgments.md)

  python3 players/frenkiedejong/build_frenkiedejong.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/frenkiedejong/build_frenkiedejong.py --debug | --stat | --ties

자카 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(같은 날 다른 경기 행은 상대 이름으로 거름, 여러 값이면 멈춤), 없으면 경기별 지정(CUP_CODE).
범위: TM performance-game 1군 클럽 공식 경기 396경기 전부(빌럼 II·아약스·바르셀로나). 욍 아약스(2군)·유소년·대표팀·친선 제외. TM에 없는 경기 없음.
골은 TM 경기 기록 + ESPN·UEFA·영어 위키 경기 상자·같은 경기 다른 선수 자료(raw/goals_check.csv).
도움은 모두 2014.8 이후라 TM + 두 번째 출처(ESPN keyEvent 도움자·UEFA 경기 API·Sporting Life 문자 중계 도움자·경기 기사).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "fdj.js")
OUT_JSON = os.path.join(HERE, "frenkiedejong.json")
ME = "326330"
ME_KO = "프렝키 더용"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
# 같은 분 골 순서: 골 뒤 스코어 합 순
for _k in EVS: EVS[_k].sort(key=lambda e: (int(e["minute"] or 0), sum(map(int, e["score_home_away_after"].split("-")))))

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM date_local(경기장 나라 시간대). CET 자정 자리표시 0경기, 다른 선수 자료 같은 경기 386경기와 날짜 차이 0(raw/other_players_same_games.csv).
DATE_FIX = {}
# 출전 분: TM 그대로. 교체·퇴장 계산과 차이 0(raw/tm_minutes_check.csv), ESPN·UEFA 선발/교체 분과 1분 안 일치. 연장·승부차기 12경기 모두 ESPN 기간 3·4 있음(raw/extra_time_check.csv).
MIN_FIX = {}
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
    g = G.get(r["dejong_gameId"])
    if not g or r["other_date"] != ldate(g): continue
    # 같은 날 다른 경기(동료 자료의 다른 상대, 상대 팀 선수 자료의 다른 'Arsenal')는 뺌
    _w = lambda n: set(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).split()) - {"manchester", "olympique", "fc", "sc", "fcs", "deportivo", "real", "cf", "cd", "ud", "club", "de"}
    if r["relation"].startswith("teammate") and not (_w(r["other_opponent"]) & _w(r["opponent"])): continue
    _OC[r["dejong_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
LEAGUE = {"NL1", "ES1"}
SUPER = set()
# 다른 선수 자료에 없는 컵·대륙 경기(경기별). 단계는 TM 라운드·영어 위키백과 클럽 시즌 문서.
CUP_CODE = {
    "2629043": "dc",                       # KNVB 베이커르 2015-16 2라운드 고어헤드 이글스(빌럼 II)
    "2763359": "dc",                       # KNVB 베이커르 2016-17 2라운드 코작컨 보이스
    "2765894": "elg",                      # 유로파 2016-17 조별 파나시나이코스
    "2770666": "dc",                       # KNVB 베이커르 2016-17 16강 캄뷔르
    "2928262": "dc",                       # KNVB 베이커르 2017-18 2라운드 더 데이크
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
UEFA_CIDS = {"CL", "CLQ", "EL", "ELQ"}

def _legj(gid):
    m = MI[gid]
    s = m["firstLegScore"] or m["secondLegScore"]
    return json.loads(s) if s else None
# TM 경기 기록에 차전 표시가 없는 두 경기 합산(골·도움이 있는 경기만 필요): gameId -> (차전, 다른 차전 날짜, 1차전 스코어(우리, 상대) — 2차전만)
MANUAL_TIE = {
}
def is_leg(g):
    return g["gameId"] in MANUAL_TIE or bool(_legj(g["gameId"]))

def ko_of(g):
    if g["competitionId"] in LEAGUE or comp_of(g) == "lg": return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg", "ecg"): return 0
    if g["gameId"] in GROUP: return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in UEFA_CIDS: return (1 if d < "2021-07-01" else 0, 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "CDR": return (1 if d < "2021-07-01" else 0, 1)   # 국왕컵 두 경기 합산: 2020-21까지 원정 다득점(다른 바르셀로나 선수 자료와 같은 규칙인지 --ties로 대조)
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
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if (gid in MANUAL_TIE and MANUAL_TIE[gid][0] == 2) or (gid not in MANUAL_TIE and MI[gid]["firstLegScore"]): return [2, 1 if s == "h" else 0, ours, theirs, ag, et]
    return [1, 1 if s == "h" else 0, 0, 0, ag, et]

COMP_CHECK = [sum(1 for gid in G if gid in _OC), sum(1 for gid in G if gid not in _OC)]

# ---------------------------------------------------------------- 클럽·시즌
# 빌럼 II(2015.5~2015.10, 2015-16은 아약스 소속 임대) → 아약스(2016.9~2019.5) → 바르셀로나(2019.8~, 현역)
CLUBS = [("wilfj", "2016-07-01"), ("ajxfj", "2019-07-01"), ("barfj", None)]
TM_CLUB = {"403": "wilfj", "610": "ajxfj", "131": "barfj"}
CAL = set()
JUL10 = {"ajxfj"}   # 아약스는 7월 10일 기준(2017.7.26·2018.7.25 챔스 예선이 새 시즌, 지예흐 ajazy·훈텔라르 ajahu 등 아약스 선례)
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d, cut=8):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= cut else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    c = club_of(d)
    if c in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    # 계산기 공통 규칙: 2020년 8월 경기는 2019-20(2020.8.8 나폴리·8.14 바이에른 챔스)
    if d.startswith("2020-08"): return "2019-20"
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

# 골 시각은 TM 그대로(다른 출처와 차이: 2011.5.15 툰 53분 — TM·ESPN·fcb-archiv 53, 영어 위키 경기 상자 45; 2016.9.17 헐 TM 90+3 / ESPN 90+2;
# 2015.10.31 헤르타 PK TM 55 / ESPN 54; 2023.5.28 울버햄프턴 11·14분 두 골 — ESPN만 순서를 바꿔 적음). 고친 것 없음.
EV_MIN_FIX = {}
PK_FIX = {}
GOAL_EXCL = {}

# Sporting Life 문자 중계(경기 기록 업체 해설, ESPN 문자 중계와 같은 형식): sportinglife.com/football/live/<번호>/commentary 의 'Goal! … Assisted by …' 줄.
SL = {
    "2017-09-09": "32900", "2017-11-18": "32971", "2017-11-26": "32976", "2017-12-10": "32999", "2017-12-24": "33025",
    "2018-12-02": "56983", "2019-02-24": "57096", "2019-04-06": "57080", "2020-01-30": "96455",
}
A_CHECK = {      # 개별 판정(judgments.md 도움 절): key "현지 날짜|분" -> (넣음 여부, 근거). ESPN keyEvent 도움자가 더용인 도움은 자동으로 넣음.
    "2017-09-09|88": (True, "Sporting Life 문자 중계 'Huntelaar … Assisted by Frenkie de Jong' + afc-ajax.info '88: Huntelaar, assist: Frenkie de Jong'"),
    "2017-10-25|26": (True, "KNVB 베이커르 더 데이크전. nhnieuws.nl 경기 기사 '프렝키 더용의 섬세한 패스 뒤 시엄 더용이 2-0' + afc-ajax.info 'assisted by Frenkie de Jong'(ESPN 해설은 도움자 없음)"),
    "2017-11-18|75": (True, "Sporting Life 문자 중계 'Van de Beek … Assisted by Frenkie de Jong' + ajaxdaily.com 경기 분석 '지예흐와 2대1 뒤 더용이 박스를 가로질러 빈 판더베이크에게 패스'(afc-ajax.info는 도움자 없음)"),
    "2017-11-26|60": (True, "Sporting Life 문자 중계 'Kluivert … from outside the box … Assisted by Frenkie de Jong' + Goal.com 프랑스어 경기 기사(goal.com/fr/news/le-fils-de-kluivert-soffre-un-coup-de-chapeau/7vneu7dzenz51r9osjew626jc) '후반에 두 번, 프렝키 더용의 패스로(deux fois au retour des vestiaires sur des services de … Frenkie De Jong)' + Foot Mercato 문자 중계(footmercato.net/live/72496271572633668-ajax-vs-roda-jc) '3-1 J. Kluivert (PD F. de Jong)'. eredivisie.com·Sky Sports·nhnieuws는 '25m 단독 골·중거리 슛'으로 패스한 선수를 적지 않음, afc-ajax.info 도움 없음 — 제외 사유(리바운드·굴절 등) 아님"),
    "2017-11-26|75": (True, "nhnieuws.nl '프렝키 더용의 크로스를 판더베이크가 발리' + eredivisie.com 'Van de Beek latching onto a Frenkie de Jong cross' + Sporting Life·afc-ajax.info 도움"),
    "2017-11-26|85": (True, "Sporting Life 문자 중계 'Kluivert … Assisted by Frenkie de Jong' + Goal.com 프랑스어 기사 '후반 클라위버르트의 두 골 모두 더용의 패스' + Foot Mercato 문자 중계 '5-1 J. Kluivert (PD F. de Jong)' + NOS(2204677) '교체 투입된 프렝키 더용의 도움들'; nhnieuws '침투 패스를 잡아 안으로 들어와 슛', afc-ajax.info 도움 없음"),
    "2017-12-10|64": (True, "Goal.com 경기 기사 '쇠네가 더용의 패스를 받아 견제를 버티고 슈바프를 제친 뒤 슛' + Sporting Life 문자 중계 도움 더용(vi.nl '좋은 개인 동작 뒤 강슛', afc-ajax.info 도움 없음)"),
    "2017-12-24|63": (True, "Sporting Life 문자 중계 'Kluivert … Assisted by Frenkie de Jong' + ELF Voetbal 기사(elfvoetbal.nl/article/275500, 더용의 빌럼 II전 다섯 경기) '더용이 클라위버르트의 1-1 도움을 줬다(De Jong leverde de assist voor de 1-1 van Justin Kluivert)'. eredivisie.com '페널티 박스 가장자리에서 단독 골'(패스 언급 없음), afc-ajax.info 도움 없음 — 제외 사유 아님"),
    "2018-12-02|43": (False, "출처 부족으로 뺌: Sporting Life 문자 중계 'Assisted by Frenkie de Jong'뿐. 경기 기사(Hart van Nederland·Eurosport/TNT '멋진 중거리 슛')는 득점자만, afc-ajax.info 도움 없음, 두 번째 독립 출처 없음"),
    "2019-02-24|74": (False, "출처 부족으로 뺌: Sporting Life 문자 중계 도움 더용뿐. vi.nl '지예흐가 먼 거리 슛으로'·Omroep West '페널티 박스 가장자리에서 강슛'·nhnieuws '지예흐의 중거리 슛'(패스한 선수 언급 없음), afc-ajax.info 'no assist given', eredivisie.com·Sky Sports·Sports Mole 도움자 없음. 더용의 침투 패스는 2분 뒤 돌베리 1-4 골(판더베이크 경유, 2차 도움)"),
    "2019-04-06|14": (True, "NOS(2279318) '도움을 준 프렝키 더용과 타디치의 연계 끝에 판더베이크' + vi.nl 경기 기사 '더용이 공격을 시작해 타디치에게 공을 돌려받고 판더베이크에게 헤더로 넘김' + nhnieuws(243548) '타디치의 띄운 공을 더용이 헤더로 되돌려 판더베이크가 발리' + afc-ajax.info 'Assist: Frenkie de Jong' + Sporting Life 'Assisted by Frenkie de Jong with a headed pass'. Sky Sports 리그 정리 기사만 '더용의 띄운 패스를 타디치가 헤더로 돌려줌'(순서 반대) — 다수 출처대로 마지막 패스 더용"),
    "2020-01-30|59": (True, "국왕컵 레가네스전. Sports Mole 경기 기사 '더용의 수비를 가르는 패스 뒤 메시가 달려 들어가 슛(굴절 몇 번)' + Goal.com(스페인어·프랑스어) '더용의 공간 패스' (ESPN·Sporting Life 해설은 도움자 없음; 굴절은 메시 슈팅 쪽 — 바르셀로나 공식 보고서 '굴절로 3-0')"),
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
    if t == "Deflected": return "굴절"
    s = SEC.get((d, tm_min(e))) or {}
    if "/ Frenkie de Jong" in s.get("espn_keyevent", ""):
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "넣음: TM + ESPN keyEvent 도움자 더용" + (" + UEFA 경기 기록" if "ASSIST" in s.get("uefa_api", "") else ""))); return None
    sys.exit("판정 없는 도움 " + k)


raw_rows, judg = [], []
EXCL_G = collections.Counter()
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    if not any(ME in (e["scorer_id"], e["assist_id"]) for e in EVS[gid]): continue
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
    fin = MI[gid]["final"].split(" ")[0]
    if (cnt["h"], cnt["a"]) != tuple(map(int, fin.split("-"))) and MI[gid]["addition"] == "none":
        judg.append(("경기 기록 골 수와 최종 스코어 다름", ldate(g), opp(g), cnt, MI[gid]["final"]))

ADD_A = []   # TM에 더용 도움 행이 없는 도움: 없음(raw/extra_assist_candidates.csv 0행)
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "fdj.js") or "src/data/" + b not in TRACKED: continue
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
MANV = {}   # 리그 모형 밖(라벨 해석 안 됨) 상대의 손 값
def man(o, s, lv, v=None):
    MAN[(key(o), s)] = lv
    if v is not None: MANV[(key(o), s)] = v
exec(open(os.path.join(HERE, "man_frenkiedejong.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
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
VRE = re.compile(r"Frenkie de Jong|F\. de Jong|프렝키")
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
    if g["gameId"] not in SEASON_OK and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"wilfj": "빌럼 II", "ajxfj": "아약스", "barfj": "바르셀로나"}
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
exec(open(os.path.join(HERE, "note_frenkiedejong.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clk", "clq", "clsf", "clf", "ecq", "ecg",
            "ELQ", "EL", "CL", "C1", "SCC", "GB1", "L1", "CGB", "FAC", "GBCS", "DFB", "CLQ", "CUP_CODE", "MANUAL_TIE", "PK_FIX", "A_CHECK",
            "wilfj", "ajxfj", "barfj", "lg", "NL1", "NLP", "ES1", "CDR", "SUC", "cl16", "clqf", "EXTRA_M", "DATE_FIX", "elsf", "elf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const FDJ_E={J(E)};\nconst FDJ_M={J(M)};\nconst FDJ_NOTE={J(NOTE)};\n")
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
