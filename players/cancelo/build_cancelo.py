#!/usr/bin/env python3
"""주앙 칸셀루 (João Cancelo, Transfermarkt 182712, ESPN 176399): raw/ -> cancelo.json + players/cancelo/jca.js (판정 근거는 judgments.md)

  python3 players/cancelo/build_cancelo.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/cancelo/build_cancelo.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

캉테 build(같은 수집기 raw 형식, 같은 Elo 방식: 같은 경기 → 팀×시즌 통합표 → 직접 라벨)를 칸셀루에 맞춘 것.
골·도움은 Transfermarkt 경기 JSON(tm_events.csv), ESPN(457경기, cancelo_goal_assist_events.csv), 다른 수집기가 저장한 FotMob 기록, 경기 기사(judgments.md)와 대조.
벤피카 B(포르투갈 2부 리저브 팀) 51경기 2골 18도움은 raw/tm_games_reserve.csv에만 있고 제외(주앙 펠릭스·베르나르두 실바·레앙 선례).
순위 라벨 행의 Elo는 tools/league_rank_apply.py parse()/value()(+ tools/league_points.py 승점 모형)로 라벨에서 계산.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "jca.js")
OUT_JSON = os.path.join(HERE, "cancelo.json")
ME = "182712"
ME_KO = "주앙 칸셀루"
CUTOFF = "2026-12-07"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 458경기(벤피카 B는 이 파일에 없음)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
GA = {}
for r in rd("cancelo_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["tm_minute"], r["event"])] = r

# ---------------------------------------------------------------- 날짜·출전 분
DATE_FIX = {}
MIN_FIX = {}   # 출전 분 고침 정리는 judgments.md 2절
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp_raw(n): return re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", n).strip()
OPP_NAME = {}
def opp(g): n = opp_raw(g["opponent"]); return OPP_NAME.get(n, n)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"PO1", "ES1", "IT1", "GB1", "L1", "SA1"}
CUP = {"POCP", "CDR", "CIT", "FAC", "CGB", "DFB", "SAKC"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r == "sixth round" and cid == "FAC": return "dk"   # FA컵 6라운드 = 8강(v1.306)
        return "dc"                                        # 쿠프 드 프랑스 TM 'Third~Seventh Round'·16강, 리그컵 1~4라운드, 킹스컵 1라운드·16강, 튀르키예컵 조별
    if cid in ("USC", "GBCS", "SCI"): return "df"   # 커뮤니티 실드·수페르코파 이탈리아나(2019.1 단판) = 국내컵 결승 비중
    if cid == "SASS":
        if r.startswith("semi"): return "dsf"
        return "df"
    if cid == "CL":
        if r.startswith("group"): return "clg"           # 2026-27 'Group Stage' = 리그 페이즈
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "CLQ": return "clq"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"                                       # 32강(intermediate stage)·녹아웃 플레이오프·16강·8강
    if cid == "KLUB": return "cwc"                         # 클럽 월드컵: 단계와 관계없이 같은 비중(하베르츠·벤제마 자료 선례)
    if cid in ("AFCL", "ACLE"):
        if r.startswith("quarter"): return "aclk"
        return "acl"                                       # 조별·16강(벤제마 자료 선례)
    if cid == "ARBC":
        if r.startswith("group"): return "arab"
        return "arabk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0
    return 1

def tie_rule(cid, d):
    if cid in ("CL", "EL", "CLQ"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CDR": return (int(d < "2019-07-01"), 1)                # 코파 델 레이: 2018-19까지 원정 다득점(문서 규칙)
    if cid == "CGB": return (0, 0) if d >= "2018-07-01" else (1, 1)   # 리그컵 준결승: 2018-19부터 원정 다득점·연장 없이 승부차기
    if cid in ("AFCL",): return (0, 1)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

OTHER_LEG = {}
EXTRA = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
OTHER_SCORE = {}
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
def other_leg(gid):
    if gid in OTHER_SCORE: return OTHER_SCORE[gid]
    if gid in TIES:   # other_leg_score = 다른 차전 홈-원정
        t = TIES[gid]; fh, fa = map(int, t["other_leg_score"].split("-"))
        # 다른 차전은 홈·원정이 바뀜: 이 경기 홈 팀이 다른 차전 원정
        return (fa, fh) if t["home"] == G[gid]["club"] else (fh, fa)
    g = G[gid]; club = g["clubId"]
    oid = MI[gid]["other_leg_id"] or OTHER_LEG.get(gid)
    if not oid and gid in EXTRA:
        m_ = re.match(r"(\d+) \S+ [HA] (\d+)-(\d+) \(club-opp\)", EXTRA[gid]["other_leg"])
        if m_: return (int(m_.group(2)), int(m_.group(3)))
    if not oid or oid not in MI: sys.exit("다른 차전 없음 " + gid)
    o = MI[oid]
    if o["addition"] not in ("none", ""): sys.exit("다른 차전(1차전)에 승부차기/연장 " + gid)
    fh, fa = map(int, re.split(r"[-:]", o["final"]))
    if o["home_id"] == club: return (fh, fa)
    if o["away_id"] == club: return (fa, fh)
    sys.exit("다른 차전 스코어 없음 " + gid)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd: return None
    rule = tie_rule(g["competitionId"], ldate(g))
    s = side_of(gid)
    ag, et = rule
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 벤피카 → 발렌시아(2014.8.20, 임대 뒤 완전 이적) → 인테르(2017.8.22 임대) → 유벤투스(2018.6.27) → 맨시티(2019.8.7) → 바이에른(2023.1.31 임대)
# → 바르셀로나(2023.9.1 임대) → 알힐랄(2024.8.27) → 바르셀로나(2026.1.13 임대, 2026.8.20 완전 이적; 같은 키) — 영어 위키백과
CLUBS = [("benjca", "2014-08-20"), ("valjca", "2017-08-22"), ("intjca", "2018-06-27"), ("juvjca", "2019-08-07"), ("mcijca", "2023-01-31"),
         ("bayjca", "2023-09-01"), ("barjca", "2024-08-27"), ("hiljca", "2026-01-13"), ("barjca", None)]
TM_CLUB = {"294": "benjca", "1049": "valjca", "46": "intjca", "506": "juvjca", "281": "mcijca", "27": "bayjca", "131": "barjca", "1114": "hiljca"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    y = int(d[:4]); m = int(d[5:7])
    if club_of(d) == "hiljca":                              # 알힐랄: 7월 10일 기준(밀린코비치사비치 등 알힐랄 선례, 2025 클럽 월드컵 = 2024-25)
        s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    if "2020-08-01" <= d < "2020-09-01": return "2019-20"
    if club_of(d) == "mcijca" and m == 7 and d[8:] >= "10" and y != 2020:   # 맨시티 7월 커뮤니티 실드 = 새 시즌(데 브라위너·포든 분기)
        return f"{y}-{str(y + 1)[2:]}"
    s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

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

A_CHECK = {   # 판정이 필요한 Transfermarkt 도움(judgments.md 5절)
 "3081047|18": (False, "2018.10.20 제노아전 18분 호날두 골: TM 'Pass'지만 칸셀루 슈팅이 막힌 뒤 흐른 공을 호날두가 밀어 넣음(ESPN 문자 중계 '칸셀루 슈팅 막힘', FourFourTwo·유벤투스 구단 기사) — 슈팅 리바운드"),
 "3081146|81": (False, "2018.11.11 밀란 원정 81분 호날두 골: TM 'Pass'지만 돈나룸마가 칸셀루 슈팅을 쳐낸 공을 호날두가 넣음(ESPN 문자 중계 '칸셀루 슈팅 선방', Eurosport·SI 기사) — 골키퍼 선방 리바운드"),
 "3081347|30": (True, "2019.4.13 SPAL 원정 30분 킨 골: TM 'Shot on goal'이지만 칸셀루의 약한 중거리 슈팅을 킨이 방향만 바꿔 넣음(Sky Sports '칸셀루 슈팅의 방향을 바꿈', FourFourTwo) — 동료가 슈팅 방향만 바꾼 골은 도움(사용자 규칙), ESPN 도움자도 칸셀루"),
 "3591983|53": (False, "2021.9.25 첼시 원정 53분 제주스 골: TM 유형 빈칸·ESPN 도움자 칸셀루지만 칸셀루 중거리 슈팅이 수비에 막혀 제주스 앞으로 흐름(ESPN 문자 중계 '칸셀루 슈팅 막힘', Sky Sports·Yahoo/PA 기사 'blocked into Jesus' path') — 상대 몸에 맞은 리바운드"),
 "3911833|7": (True, "2022.10.5 코펜하겐전 7분 홀란 골: TM 'Cross' + FotMob(다른 수집기 저장본) 도움자 칸셀루 — 2곳 일치(ESPN은 도움자 없음)"),
 "4404908|65": (True, "2024.10.18 알파이하전 65분 알다우사리 골: TM 'Pass', ESPN 도움자 없음(사우디 리그). Fox Sports·Betfred·Sporting Life 경기 기록(같은 자료 계열, 1곳으로 셈) + Arab News 기사('칸셀루 크로스를 주장이 머리로') — 다른 출처 2곳"),
 "4404896|15": (True, "2024.10.26 알타아원전 15분 미트로비치 골: TM 'Pass' + FotMob(다른 수집기 저장본) 도움자 칸셀루 — 2곳 일치"),
 "4410957|14": (True, "2024.11.30 알샤바브 원정 14분 밀린코비치사비치 골: TM 'Pass', ESPN 도움자 없음. Sporting Life 경기 기록 + Saudi Gazette('칸셀루의 정확한 크로스')·Arab News 기사 — 다른 출처 2곳 이상"),
 "4410797|87": (True, "2024.12.7 알라에드전 87분 마르코스 레오나르두 골: TM 'Cross', ESPN 득점 기록에 도움자 없음. ESPN 문자 중계('칸셀루의 크로스로 도움') + Arab News 기사('칸셀루 크로스를 머리로') + Sporting Life 경기 기록 — 다른 출처 2곳 이상"),
 "4410827|89": (True, "2025.1.16 알파테흐전 89분 알함단 골: TM 'Cross', ESPN 도움자 없음. Saudi Gazette·A Bola 기사(칸셀루 크로스, 알함단 헤더) — 다른 출처 2곳"),
 "4410938|23": (True, "2025.2.22 알이티하드 원정 23분 마르코스 레오나르두 골: TM 'Cross' + FotMob(다른 수집기 저장본) 도움자 칸셀루 — 2곳 일치"),
}
FORCE_A = {}   # ESPN에만 있는 도움: 없음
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
    ev = GA.get((gid, e["minute"], "assist"))
    if ev and ev["espn_result"] == "ESPN assister = Cancelo":
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN 일치(2곳)")); return None
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "2014.8 이전 TM 일반 유형 선례대로 넣음")); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "뺌: 2014.8 이후 TM 단독, 다른 출처 2곳 못 찾음"))
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"
ESPN_ONLY = []
GOAL_NOESPN = {}
GOAL_DIFF = {}
SCORE_FIX = {}

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        k = f"{gid}|{e['minute']}"
        forced = k in FORCE_A
        is_a = (e["assist_id"] == ME and e["scorer_id"] != ME) or forced
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), e["minute"], e["assist_type"]))
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if k in SCORE_FIX and (is_g or is_a): gf, ga = SCORE_FIX[k]
        if not (is_g or is_a): continue
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), e["minute"], e["scorer"], e["assist_type"])); continue
            if forced:
                if e["assist_id"] not in ("", ME) or is_og(e): sys.exit("FORCE_A 대상 이상 " + k)
                A_STATUS.append((ldate(g), gid, e["minute"], e["scorer"], "넣음(ESPN 단독+기사 2곳): " + FORCE_A[k]))
            else:
                why = assist_reason(e, ldate(g), gid)
                if why:
                    judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))   # TM 이름의 겹친 빈칸 정리
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            ev = GA.get((gid, e["minute"], "goal"))
            if gid in GOAL_NOESPN:
                if not ev or ev["espn_result"] != "no ESPN game": sys.exit("ESPN 없음 표시 다름 " + gid)
            elif k in GOAL_DIFF: pass
            elif not ev or ev["espn_result"] != "ESPN scorer = Cancelo": sys.exit("ESPN 득점자 다름 " + gid + " " + e["minute"])
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
for x in ESPN_ONLY: judg.append(("ESPN 단독 도움 제외",) + x)
if len([k for k in FORCE_A if any(r[0] == "a" and f"{r[1]}" == k.split("|")[0] for r in raw_rows)]) != len(FORCE_A): sys.exit("FORCE_A 누락")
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "jca.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("rodri", "hummels", "thiagosilva", "godin"):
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
SAME_FALLBACK = []
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if d.startswith("2020-08"): s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def distinct(a, b, d):
    ss = {d[:4], eu(d)}
    return key(a) != key(b) and any((key(a), s) in TABLE for s in ss) and any((key(b), s) in TABLE for s in ss)
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand:
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o) and not distinct(x[1], o, d)]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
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
FIXED = {}   # 순위 없는 라벨의 값(같은 해·같은 단계 기존 값)
def lv_value(lv, d, o=None):
    if lv in FIXED: return FIXED[lv]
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

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_cancelo.py"), encoding="utf-8").read())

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
    if len(vals) > 1 and len({e for e, _ in vals}) == 1:
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    lv = man_get(o, d)
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, eu(d))] = (e, lv); return e, lv
    cy = [str(int(d[:4]) - 1)] if d[5:7] <= "02" else [d[:4]]
    h = table_hit(o, [eu(d)]) or (table_hit(o, cy) if cid in ("CL", "EL", "CLQ", "KLUB", "AFCL", "ACLE", "ARBC") else None)
    if h:
        (e, lv), s = h
        ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
        p = _LRA["parse"](lv, d)
        if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
        return e, lv
    MISS.append((o, d, cid, eu(d))); return 0, "?"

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
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue
    rk = int(mm.group(2)); tabs = ent["tables"]
    best = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))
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
    if a[8] != b[8]: d.append(f"PK {a[8]}/{b[8]}")
    return d
def same_team(a, b, d):
    if key(a) == key(b): return True
    return bool(toks(a)) and toks(a) == toks(b) and not distinct(a, b, d)
CROSS = []
VRE = re.compile(r"Cancelo|칸셀루")
G_DATES = {m[0] for m in M}
DATE_NEAR = []
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
M_BY = {m[0]: m for m in M}
M_KEYS = {(m[0][:7], key(m[1])): m for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[9] not in G_DATES: continue
        if not same_team(x[1], M_BY[x[9]][1], x[9]): continue      # 같은 편(같은 상대) 기록만
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E_BY[x[9]] if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(칸셀루 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = E_BY[x[9]]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("칸셀루 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] in ("도움 제외", "ESPN 단독 도움 제외") and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2:
                    CROSS.append(("칸셀루 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:50]))
        if x[0] == "a" and not VRE.search(str(x[13] or "")):
            for r in rs:
                if r[0] == "g" and abs(r[4] - x[4]) <= 1: CROSS.append(("주의: 칸셀루 골에 다른 도움자", b, x[9], x[4], x[13]))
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
    s = season_of(ldate(g)); tms = g["season"]
    if len(s) == 4:
        if s != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
    elif s[2:4] + "/" + s[5:7] != tms and not (len(tms) == 4 and g["competitionId"] == "KLUB") and g["gameId"] not in (): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
PERIODS = [("SL 벤피카", "2014", None, "2014-08-20"), ("발렌시아", "2014~2017", "2014-08-20", "2017-08-22"), ("인테르", "2017~2018", "2017-08-22", "2018-06-27"),
           ("유벤투스", "2018~2019", "2018-06-27", "2019-08-07"), ("맨체스터 시티", "2019~2023", "2019-08-07", "2023-01-31"), ("바이에른 뮌헨", "2023", "2023-01-31", "2023-09-01"),
           ("바르셀로나", "2023~2024", "2023-09-01", "2024-08-27"), ("알힐랄", "2024~2026", "2024-08-27", "2026-01-13"), ("바르셀로나", "2026~", "2026-01-13", None)]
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
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS:
        if not a[4].startswith("TM+ESPN"): print(a)
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
exec(open(os.path.join(HERE, "note_cancelo.py"), encoding="utf-8").read())
NOTE_LINES = note_lines()
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elsf", "elf", "ecq", "ecg", "eck", "clg", "cl16", "TM "]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const JCA_E={J(E)};\nconst JCA_M={J(M)};\nconst JCA_NOTE={J(NOTE)};\n")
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
