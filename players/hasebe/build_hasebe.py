#!/usr/bin/env python3
"""하세베 마코토 (長谷部誠, Makoto Hasebe, Transfermarkt 39259, ESPN 114598): raw/ -> hasebe.json + players/hasebe/hsb.js (판정 근거는 judgments.md)

  python3 players/hasebe/build_hasebe.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/hasebe/build_hasebe.py --debug | --stat | --ties

엔도 build(같은 수집기 raw 형식)를 고친 것. 대회 코드는 같은 경기 다른 선수 자료(raw/other_players_same_games.csv)의 코드를 쓰고
(여러 값이면 멈춤), 없으면 TM 대회 id·경기 순번(gameDay)·J.League 공식 기록의 대회 단계(raw/tm_vs_jleague.csv jl_comp)·경기별 지정.
골은 TM 경기 기록 + J.League 공식 득점 기록·ESPN keyEvent·영어/일본어 위키 경기 상자·UEFA API(raw/goals_check.csv).
도움은 2014.8 전 TM(선례), 뒤는 TM + 두 번째 출처(ESPN 해설 도움자·경기 기사).
우라와는 달력 연도 시즌, 볼프스부르크·프랑크푸르트는 7월 10일 기준(프랑크푸르트 2020년 8월 유로파 16강 2차전은 2019-20), 뉘른베르크는 8월 1일 기준.
TM에 없는 경기 1개(2007.6.7 A3 챔피언스컵 산둥전, 위키백과 경기 상자의 하세베 골)를 90분 추정으로 더함.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "hsb.js")
OUT_JSON = os.path.join(HERE, "hasebe.json")
ME = "39259"
ME_KO = "하세베 마코토"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
# 같은 분 골 순서: TM 목록 순서가 골 뒤 스코어와 어긋나는 경기(2003.5.11 고베전 89분 두 골)는 골 뒤 스코어 합 순으로 정렬
for _k in EVS: EVS[_k].sort(key=lambda e: sum(map(int, e["score_home_away_after"].split("-"))))
TIES_X = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    if r["other_leg"]: TIES_X[r["gameId"]] = r
JL = {r["gameId"]: r for r in rd("tm_vs_jleague.csv")}

# ---------------------------------------------------------------- 날짜·상대·출전 분
# 날짜: TM date_local(경기장 나라 시간대). 우라와 경기 176개는 TM 시각 미정(중부유럽 자정 자리표시)이라 TM 화면 날짜(= 중부유럽 날짜)를 씀 —
#  J.League 공식 기록(J리그 대회 188경기)과 대조해 1경기만 다름. 고친 것 2경기:
#  - 2602846 J1 2nd 11절 가시와전: TM 2003-10-25 → J.League 공식 match_card(SFMS02) 2003-10-26(일), 하세베 86분 교체 투입.
#  - 3134275 천황배 4회전 후쿠오카전 3-1: TM 2004-11-09(화) → 일본어 위키백과 제84회 천황배 문서(4회전 11월 13·14일, 이 경기는 11월 14일 목록)
#    — 같은 4회전 FC 도쿄-센다이전은 FC 도쿄 구단 경기 결과 페이지가 2004.11.13(토), J1 경기는 11.6·11.20(그 사이 주말이 4회전) → 2004-11-14.
DATE_FIX = {"2602846": "2003-10-26", "3134275": "2004-11-14"}
OPP_FIX = {}
NAME_FIX = {}
# 출전 분: TM 그대로(J.League 공식 교체 분과 ±1 차이 5경기는 TM). 고친 것:
#  - 991937 2007-12-16 클럽 월드컵 3위 결정전 에투알 사헬 2-2(승부차기 4-2): 연장 없이 바로 승부차기(영어 위키백과 경기 상자에 연장 없음,
#    ESPN 경기 기간 전반·후반·승부차기만) → TM 120분이 아니라 90분.
#  - 2699124 2016-08-21 DFB 포칼 1라운드 마그데부르크 원정(연장·승부차기): TM 65분 투입(55분 출전)·경고 70분이지만 ESPN 54분 투입,
#    TNT Sports 문자 중계 55분 투입(카스타뇨스 대신)·경고 59분 → TM이 투입·경고 시각을 10분 늦게 적은 것으로 보고 55분 투입 65분 출전.
MIN_FIX = {"991937": 90, "2699124": 65}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    if g["gameId"] in OPP_FIX: return OPP_FIX[g["gameId"]]
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return NAME_FIX.get(o, o)

# ---------------------------------------------------------------- 대회 코드
_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["hasebe_date"]: _OC[r["hasebe_gameId"]].add(r["other_comp"])
for gid, v in _OC.items():
    if len(v) > 1: sys.exit(f"같은 경기 다른 선수 자료의 대회 코드가 여럿 {gid} {v}")
# 리그 비중: J1(2003·2004 1·2스테이지 JL11·JL12 포함)·분데스리가 + 승강 플레이오프 2016(두 경기 합산)
LEAGUE = {"JAP1", "JL11", "JL12", "L1", "L1PO"}
SUPER = {"JASP", "DFL"}   # 제록스 슈퍼컵 2006·DFL-슈퍼컵 2018 = 국내컵 결승 비중
CUP_CODE = {
    # 2004 J리그 챔피언십(1·2스테이지 우승팀 결승 두 경기, 요코하마 F. 마리노스): MLS컵 결승 비중(나카무라 2000년·엔도 2016년 J리그 챔피언십 결승 선례)
    "1071217": "mlpf", "1071218": "mlpf",
}
def japc_stage(g):
    s = JL[g["gameId"]]["jl_comp"]
    if "予選" in s or "グループ" in s: return "group"
    if "準々決勝" in s: return "qf"
    if "準決勝" in s: return "sf"
    if "決勝" in s: return "final"
    sys.exit("모르는 리그컵 단계 " + s)
def jemp_stage(g):
    # 천황배 2004~2007: TM 경기 순번 4 = 4회전, 5 = 5회전(16강), 6 = 8강, 7 = 준결승, 8 = 결승(일본어 위키백과 제84~87회 대회 문서 대진과 같음)
    return {4: "dc", 5: "dc", 6: "dk", 7: "dsf", 8: "df"}[int(g["gameDay"])]
def afcl_stage(g):
    # AFC 챔스 2007: 조별(1~6), 8강(7·8), 준결승(9·10), 결승(11·12) — 16강 없는 형식
    gd = int(g["gameDay"])
    if gd <= 6: return "acl"
    if gd <= 8: return "aclk"
    if gd <= 10: return "aclsf"
    return "aclf"
def comp_rule(g):
    cid = g["competitionId"]; gd = int(g["gameDay"] or 0)
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if g["gameId"] in CUP_CODE: return CUP_CODE[g["gameId"]]
    if cid == "JAPC": return {"group": "dc", "qf": "dk", "sf": "dsf", "final": "df"}[japc_stage(g)]
    if cid == "JEMP": return jemp_stage(g)
    if cid == "AFCL": return afcl_stage(g)
    if cid == "KLUB": return "cwc"
    if cid == "DFB": return {1: "dc", 2: "dc", 3: "dc", 4: "dk", 5: "dsf", 6: "df"}[gd]
    if cid == "UEFA": return "elq" if gd <= 2 else ("elg" if gd <= 7 else "elk")   # UEFA컵 2008-09: 1라운드 = 유로파 예선(문서 3절), 조별, 32강
    if cid == "EL": return "elg" if gd <= 6 else ("elk" if gd <= 12 else ("elsf" if gd <= 14 else "elf"))
    if cid == "ELQ": return "elq"
    if cid == "CL" and gd <= 6: return "clg"
    if cid == "UCOL" and gd <= 6: return "ecg"
    return None
def comp_of(g):
    gid = g["gameId"]; c = comp_rule(g)
    if gid in _OC:
        o = next(iter(_OC[gid]))
        if c is not None and c != o: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {c} {o}")
        return o
    if c is None: sys.exit("대회 코드 없음 " + gid + " " + g["competitionId"] + " " + ldate(g))
    return c

GROUP = {"clg", "elg", "ecg", "acl"}
def is_leg(g):
    cid = g["competitionId"]
    if cid in LEAGUE and cid != "L1PO": return False
    if comp_of(g) in GROUP: return False
    if cid == "JAPC" and japc_stage(g) == "group": return False
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in TIES_X

def ko_of(g):
    if g["competitionId"] in LEAGUE and g["competitionId"] != "L1PO": return 0
    if is_leg(g): return 0
    if comp_of(g) in GROUP: return 0
    if g["competitionId"] == "JAPC" and japc_stage(g) == "group": return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "EL", "UEFA", "ELQ"): return (1 if d < "2021-07-01" else 0, 1)
    if cid == "AFCL": return (1, 1)                 # AFC 챔스 2007 토너먼트: 원정 다득점·연장(2007.10.24 성남전 연장·승부차기)
    if cid == "JAPC": return (1, 1)                 # 나비스코컵 8강·준결승: 원정 다득점·연장(나가토모·가마다·엔도 선례)
    if cid == "L1PO": return (1, 1)                 # 분데스리가 승강 플레이오프 2016: 원정 다득점·연장(2020-21까지 원정 다득점, 고메스 선례)
    if cid == "SUNC": return (0, 1)                 # 2004 J리그 챔피언십: 합계 동점이면 연장·승부차기(2004.12.11 2차전 연장 뒤 승부차기)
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
            if od is None:
                x = TIES_X.get(gid)
                mm = re.match(r"(\d+) (\d{4}-\d{2}-\d{2})", x["other_leg"]) if x else None
                if not mm: sys.exit("다른 차전 날짜 없음 " + gid)
                od = mm.group(2)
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
# 우라와 레즈(2002~2007) → 2008.1 볼프스부르크 → 2013.9 뉘른베르크 → 2014.7 아인트라흐트 프랑크푸르트(2024.5 은퇴)
CLUBS = [("urahs", "2008-01-01"), ("wobhs", "2013-09-02"), ("fcnhs", "2014-07-01"), ("sgehs", None)]
TM_CLUB = {"828": "urahs", "82": "wobhs", "4": "fcnhs", "24": "sgehs"}
CAL = {"urahs"}   # J리그 클럽 = 달력 연도
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
# 볼프스부르크(2011.7.29 DFB 포칼 1라운드 라이프치히전 = TM 11/12)·프랑크푸르트(2019.7.25 유로파 예선 2라운드 플로라전 = TM 19/20) — 7월 10일 기준
#  (가마다 프랑크푸르트·엔도 슈투트가르트 선례). 프랑크푸르트 2020.8.6 유로파 16강 2차전 바젤 원정은 2019-20(가마다 같은 경기 선례).
JUL10 = {"wobhs", "sgehs"}
def season_of(d):
    if club_of(d) in CAL:   # 1월 1일 천황배 결승(2006.1.1·2007.1.1)은 앞 해 시즌(TM 시즌 2005·2006, 시미즈 오카자키·요코하마 나카무라 선례)
        return str(int(d[:4]) - 1) if d[5:7] == "01" else d[:4]
    if club_of(d) in JUL10:
        if "2020-07-01" <= d < "2020-09-01": return "2019-20"
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)
JCOMP = {"JAP1", "JL11", "JL12", "JAPC", "JEMP", "JASP", "SUNC"}

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# TM에 없는 경기(경기 단위 근거 있음): 2007.6.7 A3 챔피언스컵 1차전 산둥 루넝전(중국 지난, 3-4 패) — 영어·일본어 위키백과 대회 문서 경기 상자에
#  하세베 16분 선제골. 출전 분 자료 없음 → 90분 추정(다섯째 값 1). A3 챔피언스컵(한·중·일 리그 우승팀 + 개최국 준우승팀 4팀 리그전)은
#  나라 간 리그 대항 대회라 북중미 슈퍼리가(MLS-멕시코 2007) 선례대로 리그스컵 비중, 리그전이라 무승부 1점.
#  같은 대회 6.10 성남전·6.13 상하이 선화전은 선수 문서 시즌 합계(3경기 1골)만 있고 경기 단위 근거가 없어 넣지 않음.
EXTRA_M = [["2007-06-07", "Shandong Luneng Taishan", "lcg", 90, 1]]
EXTRA_E = [("g", "2007-06-07", "Shandong Luneng Taishan", "lcg", 16, 0, 0, 0, 0)]   # (유형, 날짜, 상대, 대회, 분, 골 전 우리, 상대, 단판, PK)
M += [list(x) for x in EXTRA_M]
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

# 골 시각: TM 그대로. J.League 공식 기록과 1분 차이 2골(2004.4.10 고베전 TM 69 / 공식 68, 2006.3.25 요코하마 원정 TM 90+1 / 공식 89 —
#  공식 기록은 같은 경기 다른 골도 TM보다 1분 이르게 적는 경우가 많아(경과 분 표기) TM의 분 표기를 씀), 2007.9.19 ACL 전북전 TM·ESPN 3 / 일본어 위키 4,
#  2005.12.29 천황배 오미야전 TM·일본어 위키 62·102 / 영어 위키 63·103 — 모두 TM.
EV_MIN_FIX = {}
GOAL_EXCL = {}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "날짜|분" -> (넣음 여부, 근거)
    "2011-03-20|40": (False, "2014.8 이전 Transfermarkt 단독(유형 빈칸)이지만 VfB 슈투트가르트 구단 경기 보고('Point rescued', 2011.3.20): 첼로치가 걷어낸 공이 시세루에 맞고 그라피테 발 앞에 떨어져 골 — 하세베 패스 없음(상대 걷어내기 굴절)"),
    "2014-09-23|46": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'"),
    "2014-12-17|58": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'"),
    "2015-09-12|30": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'"),
    "2016-05-07|14": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'"),
    "2017-01-27|33": (True, "2014.8 이후 Transfermarkt(프리킥) + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'"),
    "2023-05-03|55": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent·해설 'Assisted by Makoto Hasebe'(가마다 골)"),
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
    if t == "Deflected": return "굴절"   # 도움 패스가 굴절된 경우만(득점자 슈팅이 굴절된 골의 도움은 셈 — 2012.2.10 프라이부르크전 이라체크 골, ESPN 도움 하세베)
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + ((s.get("second_source_status", "") + " " + s.get("second_source_note", ""))[:160] or "?"))); return None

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "hsb.js") or "src/data/" + b not in TRACKED: continue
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
exec(open(os.path.join(HERE, "man_hasebe.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in JCOMP: return [d[:4]]
    y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1   # 7월 경기(2011.7.29 라이프치히 등)는 새 시즌도 찾음
    return list(dict.fromkeys([eu(d), f"{s_}-{str(s_ + 1)[2:]}", d[:4]]))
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
for typ, d, o, comp, mi, gf, ga, ko, pk in EXTRA_E:   # TM에 없는 경기의 골(위 EXTRA_M)
    elo, lv = opp_elo(o, d, "A3")
    E.append([typ, o, elo, comp, mi, gf, ga, ko, pk, d, 0, 0, lv, 0])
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
GC = rd("goals_check.csv")
ESPN_N = sum(1 for r in GC if r["espn_scorer_match"] == "1" and not r["grade"].startswith("TM vs"))
JL_N = sum(1 for r in GC if "하세베 골 1" in r["jleague_official"] or "하세베 골 2" in r["jleague_official"])
WIKI_N = sum(1 for r in GC if r["enwiki_box"] == "1")
GC2_N = sum(1 for r in GC if r["grade"].startswith("TM+"))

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
VRE = re.compile(r"Hasebe|하세베")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(하세베 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("하세베 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 하세베 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
SEASON_TM_EXC = {"991934", "991936", "991937"}   # 2007-12 클럽 월드컵 3경기: TM 시즌 07/08, 우라와 달력 연도 2007(J리그 시즌 안 대회)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s = season_of(ldate(g))
    tms = s if club_of(ldate(g)) in CAL and "-" not in s else s[2:4] + "/" + s[5:7]
    if g["gameId"] in SEASON_TM_EXC: continue
    if tms != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g) + " " + s)
CLUB_KO = {"urahs": "우라와 레즈", "wobhs": "볼프스부르크", "fcnhs": "뉘른베르크", "sgehs": "아인트라흐트 프랑크푸르트"}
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
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "JL", JL_N, "WIKI", WIKI_N, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_hasebe.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "clg", "cl16", "clk", "lg",
            "JAP1", "JAP2", "JL11", "JL12", "JAPC", "JEMP", "JASP", "SUNC", "SURU", "AFCL", "KLUB", "BE1", "POBE", "CCB", "L1", "L2", "L1PO",
            "GB1", "FAC", "CGB", "GBCS", "CL", "EL", "acl", "aclk", "aclsf", "aclf", "cwc", "mlpf", "elsf", "elf", "ecg", "lcg", "UCOL", "ELQ",
            "EXTRA_M", "EXTRA_E", "DATE_FIX", "MIN_FIX", "urahs", "wobhs", "fcnhs", "sgehs"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const HSB_E={J(E)};\nconst HSB_M={J(M)};\nconst HSB_NOTE={J(NOTE)};\n")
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
