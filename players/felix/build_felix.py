#!/usr/bin/env python3
"""주앙 펠릭스 (João Félix, Transfermarkt 462250): raw/ -> felix.json + players/felix/jfx.js (판정 근거는 judgments.md)

  python3 players/felix/build_felix.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/felix/build_felix.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

펠릭스 build 스크립트(같은 수집기 raw 형식)를 펠릭스에 맞춰 고친 것. 골·도움은 Transfermarkt 경기 JSON, ESPN(343경기 중 333경기),
코망 자료 수집 때 저장된 FotMob 알나스르 경기 이벤트(fotmob_cache_from_coman.csv), 경기 기사(judgments.md)와 대조.
순위 라벨 행의 Elo는 tools/league_rank_apply.py parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값, 없으면 MAN의 직접 라벨.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "jfx.js")
OUT_JSON = os.path.join(HERE, "felix.json")
ME = "462250"
ME_KO = "주앙 펠릭스"
CUTOFF = "2026-12-04"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 1군 317경기(2군·유스 기록 없음)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM UTC를 경기장 시간대(리스본·마드리드·런던·로마·리야드)로 바꾼 날짜(date_local). 날짜가 바뀌는 경기 없음.
DATE_FIX = {"3886463": "2022-12-29"}   # 아틀레티코-엘체 라리가: TM 12.30, ESPN 킥오프 2022-12-29 20:30Z·구단 기사·경기 기사 모두 12.29(목) 마드리드 — 모라타 자료와 같은 12.29
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
OPP_NAME = {}
def opp(g):
    o = re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()
    return OPP_NAME.get(o, o)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"PO1", "ES1", "GB1", "IT1", "SA1"}
CUP = {"POPO", "POCP", "FAC", "CGB", "SAKC", "CDR", "CIT", "SUC", "SASS"}   # 수페르코파(4팀)·사우디 슈퍼컵: 준결승 dsf·결승 df(레반도프스키·호날두 자료와 같음)
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth round"): return "dk"
        return "dc"
    if cid in ("POSU", "GBCS"): return "df"                # 슈퍼컵·커뮤니티 실드 = 국내컵 결승 비중(선례)
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"             # 2024-25 리그 페이즈('Group Stage')
        if r.startswith("last 16") or r.startswith("intermediate"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CLI":
        if r.startswith("group"): return "lib"
        return "libk"
    if cid == "CS":
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    if cid == "ACLE":
        if r.startswith("group"): return "acl"             # 리그 단계
        return "aclk"
    if cid == "ACL2":
        if r.startswith("group") or r.startswith("last 16"): return "ac2"
        if r.startswith("quarter"): return "ac2k"
        if r.startswith("semi"): return "ac2sf"
        if r.startswith("final"): return "ac2f"
    if cid == "UCOL":
        if r.startswith("group"): return "ecg"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE and cid != "URUP": return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d, rnd):
    if cid in ("CL", "EL"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "POPO": return (1, 1)                                      # 타사 드 포르투갈 준결승 2018-19: 원정 다득점·연장(벤피카는 원정 다득점으로 탈락)
    if cid == "CLQ": return (1, 1)                                       # 챔스 플레이오프 2018-19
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
        o = MI[oid]
        if o["addition"] not in ("none", ""): sys.exit("다른 차전(1차전)에 승부차기/연장 " + gid)
        fh, fa = map(int, re.split(r"[-:]", o["final"]))
        if o["home_id"] == club: return (fh, fa)
        if o["away_id"] == club: return (fa, fh)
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
CLUBS = [("benjf", "2019-07-03"), ("atmjf", "2023-01-11"), ("chejf", "2023-09-01"), ("barjf", "2024-08-21"), ("chejf", "2025-02-03"), ("miljf", "2025-07-29"), ("nasjf", None)]
TM_CLUB = {"294": "benjf", "13": "atmjf", "631": "chejf", "131": "barjf", "5": "miljf", "18544": "nasjf"}
CAL = set()
JUL10 = set()   # 7월 공식 경기 없음 — 모든 클럽 기본 8월 1일 기준
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    c = club_of(d); y = int(d[:4]); m = int(d[5:7]); dd = int(d[8:10])
    if c in CAL: return str(y)
    if d.startswith("2020-08"): return "2019-20"           # 2020년 8월 경기(기본 규칙, 챔스 8강 라이프치히전)
    s_ = y if (m >= 8 or (c in JUL10 and m == 7 and dd >= 10)) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX[g["gameId"]] if g["gameId"] in MIN_FIX else int(g["playedMinutes"])])
ADD_E = []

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

OG_FIX = set(); SCORER_FIX = {}; GOAL_ADJ = {}
A_CHECK = {   # ESPN 득점 이벤트·FotMob에 도움자가 없는 Transfermarkt 도움: 경기 기사로 판정(judgments.md 3절)
 "4113061|45+1": (False, "2023.10.8 그라나다 원정 45+1분 라민 야말 골: TM 패스만(ESPN 득점 이벤트·문자 중계 도움자 없음, ESPN 선수 기록 도움 0). 기사끼리 엇갈림 — Soccerway '펠릭스가 찔러 준 공', TNT '펠릭스 슈팅이 굴절돼 야말에게', 90min '펠릭스 슈팅을 골키퍼가 쳐 낸 공' — 패스로 적은 독립 출처 2곳 없음(리바운드·굴절 가능성)"),
 "4618871|89": (True, "2025.9.23 킹스컵 제다 원정 89분 시마칸 골: TM 코너킥 + Soccerway 포르투갈판 '펠릭스 골·도움' + Lao Động/ysscores 경기 기사 '펠릭스 코너킥을 시마칸이 헤더'(다른 출처 2곳; FotMob 저장본은 도움자 없음, ESPN 선수 기록 도움 1)"),
 "4709338|42": (True, "2025.11.23 알할리지전 42분 웨슬리 골: TM 패스 + A Bola 기사(펠릭스가 공을 빼앗아 웨슬리에게 패스) + Outlook India 경기 기사(다른 출처 2곳; ESPN 선수 기록 도움 1, Fox Sports 경기 기록도 도움 펠릭스)"),
 "4707675|84": (True, "2025.11.26 AFC 챔스 투 이스티클롤 원정 84분 마네 골: TM 패스 + Soccerway 포르투갈판 '마네(84분)에게 도움' + Daily Guardian 기사 사진 설명(펠릭스의 스루 패스)(다른 출처 2곳; ESPN 선수 기록 도움 1)"),
 "4707692|29": (True, "2025.12.24 AFC 챔스 투 알자우라전 29분 알암리 골: TM 코너킥 + VAVEL 문자 중계·101greatgoals 경기 기사 '펠릭스 코너킥을 알암리가 헤더'(다른 출처 2곳, 근거 중간; ESPN 선수 기록 도움 1, FotMob 저장본은 도움자 없음)"),
 "4709370|67": (True, "2025.12.30 알이티파크 원정 67분 호날두 골: TM 유형 '슈팅'(굴절 슈팅) — Gulf News·Arab News·WorldSoccerTalk 모두 펠릭스의 슈팅이 호날두 등에 맞고 방향이 바뀌어 들어간 골로 적음. 동료가 펠릭스 슈팅의 방향만 바꾼 골이라 사용자 규칙(동료가 슈팅 방향만 바꿔 득점하면 슈팅한 선수 도움)대로 도움(ESPN 선수 기록 도움 1)"),
 "4709447|50": (True, "2026.1.21 다막 원정 50분 호날두 골: TM 패스 + RTP(Lusa) '펠릭스 도움으로 호날두 골' + Goal/Gulf News '펠릭스가 침투 패스'(다른 출처 2곳; ESPN 선수 기록 도움 1)"),
 "4709459|40": (True, "2026.2.2 알리야드 원정 40분 마네 골: TM 패스 + A Bola 경기 기사(펠릭스의 수비 뒤 패스를 마네가 마무리) + Band·Gazeta Esportiva 기사(다른 출처 2곳; ESPN 선수 기록 도움 1)"),
 "4750165|90+5": (True, "2026.3.7 네옴전 90+5분 시마칸 골: TM(유형 빈칸) + Gulf News·Arab News '펠릭스 프리킥을 시마칸이 헤더'(다른 출처 2곳; ESPN 선수 기록 도움 1)"),
 "4750255|90+1": (True, "2026.3.14 알할리지 원정 90+1분 앙젤루 골: TM 패스 + beIN Sports 경기 기사·The National '펠릭스가 앙젤루에게 내줌'(다른 출처 2곳; ESPN 선수 기록 도움 1)"),
 "4827278|24": (True, "2026.4.19 AFC 챔스 투 8강 알와슬 원정 24분 이니고 마르티네스 골: TM 코너킥 + Gulf News·The National '펠릭스 코너킥 헤더' + Flashscore 포르투갈판 '펠릭스 도움'(다른 출처 2곳 이상; ESPN 선수 기록 도움 2)"),
 "4827278|26": (True, "2026.4.19 AFC 챔스 투 8강 알와슬 원정 26분 알암리 골: TM 코너킥 + Gulf News '펠릭스의 다시 위협적인 크로스' + Flashscore 포르투갈판 '펠릭스 도움들'(다른 출처 2곳; ESPN 선수 기록 도움 2)"),
 "4971033|11": (True, "2026.8.18 킹스컵 알디리야 원정 11분 시마칸 골: TM 패스 + A Bola '펠릭스 2골 1도움' + Heavy 문자 중계 '펠릭스 도움으로 시마칸 동점골'·ysscores '펠릭스 낮은 크로스'(다른 출처 2곳 이상; ESPN 선수 기록 도움 1)"),
 "4976880|74": (True, "2026.8.25 알이티파크 원정 74분 마네 골: TM 패스 + Arab News·africasoccer '펠릭스의 스루 패스를 마네가 마무리'(다른 출처 2곳; ESPN 선수 기록 도움 2)"),
 "4976880|77": (True, "2026.8.25 알이티파크 원정 77분 알암리 골: TM 코너킥 + Arab News·Jordan News '펠릭스 코너킥을 알암리가 가까이서 마무리'(다른 출처 2곳; ESPN 선수 기록 도움 2)"),
 "4976935|49": (True, "2026.10.23 알파이살리 원정 49분 호날두 골: TM 프리킥 + Gazeta Esportiva·101greatgoals '펠릭스 프리킥을 호날두가 헤더'. ESPN·FotMob·Opta 등 데이터 업체는 상대 지로투 자책골로 적었으나 사우디 프로리그가 공식 기록으로 호날두 골 인정(allfootball·Gulf News 보도) → 리그 공식 기록대로 호날두 골·펠릭스 도움(호날두 자료에는 이 골 없음 — 사용자 확인 필요)"),
 "4976997|24": (True, "2026.10.29 알홀루드전 24분 앙젤루 골: TM 패스 + WorldSoccerTalk '24분 펠릭스 힐 패스' + Blueprint·Flashscore '4도움(앙젤루·마네·호날두)'(다른 출처 2곳; ESPN 선수 기록 도움 4)"),
 "4976997|38": (True, "2026.10.29 알홀루드전 38분 마네 골: TM(유형 빈칸) + Blueprint '마네 도움' + Flashscore 포르투갈판 '4도움'(ESPN 선수 기록 도움 4 = 이 경기 펠릭스 골 아닌 알나스르 골 5개 중 마네 도움인 81분 골을 뺀 4개)"),
 "4976997|66": (True, "2026.10.29 알홀루드전 66분 호날두 골: TM 패스 + Blueprint·WorldSoccerTalk '호날두 골 도움' + Flashscore '4도움'(ESPN 선수 기록 도움 4; 81분 호날두 골은 마네 도움 — 마네 자료와 같음)"),
 "4976997|72": (True, "2026.10.29 알홀루드전 72분 호날두 골: TM 패스 + Blueprint·WorldSoccerTalk + Flashscore '4도움'(ESPN 선수 기록 도움 4)"),
}
# Transfermarkt에 도움자가 없지만 다른 출처로 판정한 도움: (gameId, TM 분) -> (넣음?, 이유)
EXTRA_A = {}
A_STATUS = []
FM_GJ = {}   # 코망 자료 수집(2026.11) 때 저장된 FotMob 알나스르 경기 이벤트에서 도움자가 펠릭스인 골: (gameId, 분)
with open(os.path.join(HERE, "fotmob_cache_from_coman.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if "Félix" in r["assistStr"]: FM_GJ[(r["tm_gameId"], int(r["time"]) + int(r["overloadTime"] or 0))] = r["scorer"]
def fm_hit(gid, minute):
    m = mins(minute)[0]
    return any(g_ == gid and abs(t_ - m) <= 2 for g_, t_ in FM_GJ)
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
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 일반 유형 선례대로 넣음")); return None
    if ESPN_GJ.get((gid, e["minute"])):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 일치(2곳)")); return None
    if fm_hit(gid, e["minute"]):
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+FotMob(저장본) 일치(2곳)")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: 2014.8 이후 TM 단독, 다른 출처 2곳 못 찾음"))
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"
ESPN_GJ = {}
for r in rd("fel_assists_all.csv"):   # ESPN 득점 이벤트 도움자 또는 Opta 문자 중계가 펠릭스(둘 중 하나가 펠릭스이고 다른 하나가 다른 사람을 적지 않음)
    ke, cm = r["espn_keyevent"].startswith("assister=João Félix"), r["espn_commentary"].startswith("assister=João Félix")
    if r["tm_names_felix"] == "1" and (ke or cm):
        ESPN_GJ[(r["tm_gameId"], r["minute_tm"])] = True

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        xa = EXTRA_A.get((gid, e["minute"]))
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if xa:
            if e["assist_id"] or sd != side or is_og(e): sys.exit("EXTRA_A 대상 이상 " + gid)
            A_STATUS.append((ldate(g), gid, e["minute"], e["scorer"], ("넣음: " if xa[0] else "뺌: ") + xa[1]))
            if xa[0]: raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"]))
            else: judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], xa[1]))
            continue
        if not (is_g or is_a): continue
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "jfx.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("cunha", "maddison", "kulusevski", "solanke"):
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
    if d.startswith("2020-08"): return "2019-20"   # 2020년 8월(챔스 8강) = 2019-20
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
EUROPE = {"GB1", "FAC", "CGB", "CL", "EL", "CLQ", "UCOL", "PO1", "POPO", "POCP", "ES1", "CDR", "SUC", "IT1", "CIT", "SA1", "SAKC", "SASS"}
def seasons_for(d, cid):
    if cid in EUROPE: return [eu(d)]
    if cid in ("ACL2", "ACLE"): return [eu(d), d[:4]]   # AFC 대회: 상대 리그가 가을-봄 또는 달력 연도
    return [d[:4]]

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_felix.py"), encoding="utf-8").read())   # 직접 정한 상대 라벨(순위 출처 judgments.md 4절)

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
    if len(vals) > 1 and len({e for e, _ in vals}) == 1:   # Elo는 같고 라벨 꼬리 표기만 다름: 같은 경기 행에서 가장 많은 라벨
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    h = table_hit(o, seasons_for(d, cid)) or (table_hit(o, [d[:4]]) if cid in ("CL", "EL") else None)   # 달력 연도 리그 상대(보되/글림트 2025)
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
    elo, lv = opp_elo(o, d, "PO1")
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
MAP_OVERRIDE = {}
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue   # 기존 값 재사용 행: map 줄을 더하면 다른 선수 값이 바뀌므로 넣지 않음
    rk = int(mm.group(2)); tabs = ent["tables"]
    best = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))   # 조별 표 여럿(아르헨티나 2016): 이름이 가장 비슷한 표·행
    sc_, ri, ti = best
    if (mm.group(1), o) in MAP_OVERRIDE: ti, ri = MAP_OVERRIDE[(mm.group(1), o)]; sc_ = 1.0
    MAP_LINES[(mm.group(1), o)] = (tabs[ti]["rows"][ri][0], [ti, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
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
VRE = re.compile(r"F[ée]lix|펠릭스")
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
            CROSS.append(("타인 도움(펠릭스 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = [r for r in E_BY[x[9]] if same_team(x[1], r[1], r[9])]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("펠릭스 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2], x[9]):
                    CROSS.append(("TM 펠릭스 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:40]))
            if rs and x[9] in ("2019-02-03", "2019-02-06", "2019-04-28", "2020-10-17", "2022-01-13", "2023-10-08", "2025-03-08", "2025-11-08", "2025-12-30", "2026-10-23"):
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
        if s[2:4] + "/" + s[5:7] != tms : sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("벤피카", "2018~2019", None, "2019-07-03"), ("아틀레티코 마드리드", "2019~2023", "2019-07-03", "2023-01-11"), ("첼시 임대", "2023", "2023-01-11", "2023-09-01"),
           ("바르셀로나 임대", "2023~2024", "2023-09-01", "2024-08-21"), ("첼시", "2024~2025", "2024-08-21", "2025-02-03"), ("AC 밀란 임대", "2025", "2025-02-03", "2025-07-29"), ("알나스르", "2025~", "2025-07-29", None)]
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
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS:
        if not a[4].startswith("2014.8 이전"): print(a)
    print("TM 단독 유지", sum(1 for a in A_STATUS if a[4].startswith("2014.8 이전")))
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
exec(open(os.path.join(HERE, "note_felix.py"), encoding="utf-8").read())
NOTE_LINES = note_lines()
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elsf", "elf", "cwc", "clg", "cl16", "csa", "lib"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const JFX_E={J(E)};\nconst JFX_M={J(M)};\nconst JFX_NOTE={J(NOTE)};\n")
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
