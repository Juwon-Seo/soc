#!/usr/bin/env python3
"""파비뉴 (Fabinho, Fabio Henrique Tavares, Transfermarkt 225693): raw/ -> fabinho.json + players/fabinho/fbn.js (판정 근거는 judgments.md)

  python3 players/fabinho/build_fabinho.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/fabinho/build_fabinho.py --debug | --stat | --ties

파비뉴 build(같은 수집기 raw 형식)를 파비뉴에 맞춰 고친 것. 컵 라운드는 영어 위키백과 시즌 문서 경기 상자(라운드 이름), 챔스·AFC 대회는 TM 경기 순번,
같은 경기 다른 선수 자료(모나코·리버풀·알이티하드·트라브존스포르 동료)의 출전 행 대회 코드와 대조. 골은 TM 경기 기록 + ESPN keyEvent·영어 위키 경기 상자.
도움은 2014.8 전 TM(선례), 뒤는 TM + 다른 출처(ESPN 경기 기록 도움자·Fox Sports 박스스코어·Sporting Life·경기 기사).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools, datetime as _dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "fbn.js")
OUT_JSON = os.path.join(HERE, "fabinho.json")
ME = "225693"
ME_KO = "파비뉴"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

ALL_GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
GAMES = ALL_GAMES
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
# 날짜: TM 경기 시각(UTC)을 경기장 시간대로 바꾼 현지 날짜(date_local). 코모·바리 경기는 이탈리아어 위키백과 시즌 문서 날짜와 대조
# (다른 2경기: 1997.10.15 파르마 원정 코파(위키 10.14, 같은 경기 기존 자료 lth.js도 10.15), 1997.5.14 카르피 원정(위키 5.11) — TM 날짜 유지, 골·도움 없음).
def ldate(g): return g["date_local"]
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    return re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "FR1", "GB1", "SA1", "TR1"}
CUPS = {"FRC", "FRL", "FAC", "CGB", "SAKC"}
MON = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}
WROUND = {}
for r in rd("wiki_en_season_matches.csv"):
    mm = re.match(r"(\d+) (\w+) (\d{4})", r["date"].strip())
    if mm and mm.group(2) in MON: WROUND[f"{mm.group(3)}-{MON[mm.group(2)]:02d}-{int(mm.group(1)):02d}"] = r["round"]
# 위키 시즌 문서 경기 상자 날짜가 없거나 하루 다른 컵 경기: 라운드는 TM 경기 순번·대진과 같은 경기 다른 선수 자료 코드로 확인
CUP_FIX = {"2529699": "dc",    # 2015.2.11 쿠프 드 프랑스 16강 렌(위키 상자 2.10)
           "2836499": "dsf",   # 2017.1.25 리그컵 준결승 낭시(위키 상자 1.24)
           "3098074": "dc",    # 2018.9.26 리그컵 3라운드 첼시
           "3306915": "dc",    # 2020.1.26 FA컵 4라운드 슈루즈버리
           "3322354": "dc"}    # 2020.3.3 FA컵 5라운드 첼시

def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d): return eu(d)

def cl_code(d, gd):
    s = eu(d)
    if s >= "2024-25": sys.exit("2024-25 이후 챔스 없음")
    if gd <= 6: return "clg"
    if gd <= 8: return "cl16"
    if gd <= 10: return "clk"
    return "clsf" if gd <= 12 else "clf"

def comp_of(g):
    cid, gd = g["competitionId"], int(g["gameDay"])
    if cid in LEAGUE: return "lg"
    if cid in ("FRCH", "GBCS", "USC"): return "df"        # 트로페 데 샹피옹·커뮤니티 실드·UEFA 슈퍼컵 = 국내컵 결승 비중
    if cid == "SASS": return "dsf"                         # 사우디 슈퍼컵 2025(4팀) 준결승
    if cid == "KLUB": return "cwc"                         # 클럽 월드컵 2023(1라운드·2라운드)
    if cid == "CL": return cl_code(ldate(g), gd)
    if cid == "CLQ": return "clq"
    if cid == "EL": return "elg" if gd <= 6 else sys.exit("유로파 토너먼트 없음")
    if cid == "UCOL": return "ecg" if gd <= 6 else sys.exit("컨퍼런스 토너먼트 없음")
    if cid == "AFCL": return "acl" if gd <= 8 else "aclk"   # 2023-24: 조별 1~6, 16강 7~8, 8강 9~10
    if cid == "ACLE": return "acl" if gd <= 9 else "aclk"   # 2025-26: 리그 단계 1~8, 16강 9(단판), 8강 11
    if cid in CUPS:
        if g["gameId"] in CUP_FIX: return CUP_FIX[g["gameId"]]
        w = WROUND.get(ldate(g), "")
        if not w: sys.exit("컵 라운드 없음 " + g["gameId"] + " " + ldate(g))
        if w.startswith("Final"): return "df"
        if w.startswith("Semi"): return "dsf"
        if w.startswith("Quarter"): return "dk"
        if w.startswith(("Round of", "Third round", "Fourth round")): return "dc"
        sys.exit("모르는 라운드 " + w + " " + g["gameId"])
    sys.exit("모르는 대회 " + cid)

# 두 경기 합산: TM firstLeg/secondLeg(챔스 녹아웃·AFC 챔스 2023-24 16강·8강·리그컵 2021-22 준결승) + 챔스 예선(같은 상대 다른 차전, tm_two_leg_ties_extra)
for gid, r in TIES_X.items():
    if r["comp"] == "CLQ" and r["other_leg"] and gid not in TIES:
        o = r["other_leg"].split()
        sc = re.search(r"(\d+)-(\d+) \(club-opp\)", r["other_leg"])
        TIES[gid] = {"clq_other": (o[1], int(sc.group(1)), int(sc.group(2)))}

def is_leg(gid): return gid in TIES

def ko_of(g):
    cid = g["competitionId"]; c = comp_of(g)
    if cid in LEAGUE: return 0
    if c in ("clg", "elg", "ecg"): return 0
    if cid == "AFCL" and int(g["gameDay"]) <= 6: return 0
    if cid == "ACLE" and int(g["gameDay"]) <= 8: return 0
    if is_leg(g["gameId"]): return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "CLQ"): return (int(d < "2021-07-01"), 1)   # UEFA: 2020-21까지 원정 다득점(연장 포함)
    if cid == "AFCL": return (0, 1)                              # AFC: 2023-24부터 원정 다득점 없음, 연장 뒤 승부차기
    if cid == "CGB": return (0, 0)                               # 잉글랜드 리그컵 준결승 2018-19부터: 둘 다 없이 승부차기
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def leg_no(gid):
    t = TIES[gid]
    if "clq_other" in t: return 2 if t["clq_other"][0] < ldate(G[gid]) else 1
    return 2 if t["firstLegScore"] else 1

def other_leg(gid):
    t = TIES[gid]; club = G[gid]["clubId"]
    if "clq_other" in t: return t["clq_other"][1], t["clq_other"][2]
    j = json.loads(t["firstLegScore"])
    if j["homeClubId"] == club: return (j["home"], j["away"])
    if j["awayClubId"] == club: return (j["away"], j["home"])
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    if not is_leg(gid): return None
    g = G[gid]; s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    if leg_no(gid) == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전
# 출전 분: TM 그대로(연장·승부차기 15경기 raw/extra_time_check.csv로 확인: 커뮤니티 실드 2019·2020은 연장 없이 승부차기라 67·90분).
# 2014.1.26 마르세유전 교체 투입: TM 79분 / ESPN 70분 → worldfootball 문자 중계도 70분 투입이라 20분(다수 출처).
MIN_FIX = {"2330997": 20}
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
def tm_min(e): return e["minute"] + (("+" + e["addedTime"]) if e["addedTime"] not in ("", "0") else "")
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
ESPN_EV = collections.defaultdict(list)
for r in rd("espn_fabinho_events.csv"): ESPN_EV[r["gameId"]].append(r)
# 개별 판정(judgments.md 4절): key (날짜, TM 분) -> (넣음 여부, 근거)
A_CHECK = {
    ("2013-08-18", "44"): (True, "2014.8 이전 TM 단독(ESPN 문자 중계·sportsmole 문자 중계에 도움 선수 언급 없음) — 같은 기간 선례대로 넣음(사용자 확인 항목)"),
    ("2014-04-16", "36"): (True, "2014.8 이전 TM + 경기 기사(sportsmole·uefa.com 'Berbatov was picked out in the box by Fabinho', 검색 요약)"),
    ("2017-05-06", "40"): (False, "ESPN keyEvent·문자 중계와 경기 기사(Reuters 계열·Stadium Astro)가 모두 르마의 크로스를 도움으로 적음 — 파비뉴 패스는 그 앞 단계(도움 전 패스)"),
    ("2019-10-27", "52"): (True, "ESPN 문자 중계 'Assisted by Fabinho', Sky Sports 'Fabinho's floated ball into the area finds Henderson'. 리버풀 구단 문자 중계는 로즈와 엉키며 공이 '살짝' 굴절됐다고 적음 — 패스 방향이 바뀐 굴절이 아니라 보고 넣음(사용자 확인 항목)"),
    ("2023-08-19", "90"): (False, "Fox Sports 박스스코어는 함달라 도움, ESPN 도움 표기 없음, 클라로스포츠 기사만 파비뉴 패스를 언급 — 다른 출처 2곳 확인이 안 돼 뺌(사용자 확인 항목)"),
    ("2023-11-24", "54"): (True, "2014.8 이후 TM + Fox Sports 박스스코어 'assisted by Fabinho' + Sporting Life"),
    ("2024-02-04", "54"): (False, "2014.8 이후 TM 단독(유형 빈칸) — ESPN·FotMob·기사에 도움 선수 언급 없음(365Scores도 이 골은 도움 없음)"),
    ("2025-04-10", "45+7"): (True, "2014.8 이후 TM + Fox Sports 박스스코어 + 사우디 프로리그 공식 인터뷰(에르난데스 '파비뉴가 공을 줬다')"),
    ("2025-08-30", "51"): (True, "2014.8 이후 TM + Fox Sports 박스스코어 + The National('파비뉴의 띄운 크로스를 머리로')"),
    ("2026-04-08", "38"): (True, "2014.8 이후 TM + Sporting Life + 365Scores"),
    ("2026-05-14", "19"): (True, "2014.8 이후 TM + Fox Sports 박스스코어 + Sporting Life. 디아비 슈팅이 수비수 칼보에 맞고 굴절돼 들어갔으나(Band) 굴절은 슈팅 쪽이고 득점자도 디아비로 기록 — 파비뉴 패스는 도움"),
    ("2015-07-28", "64"): (True, "2014.8 이후 TM + 경기 기사(uefa.com·sportsmole 'Moutinho played the ball back to Fabinho, who crossed to the second post for Kurzawa', 검색 요약)"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]; mstr = tm_min(e)
    k = (d, mstr)
    if is_og(e): return "상대 자책골 유도('" + (t or "빈칸") + "')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if e["penalty"] == "1" or e["api_actionId"] == "204": return "PK 골(도움 유형 " + (t or "빈칸") + ") — PK 관련 칸이라 도움 아님"
    if k in A_CHECK:
        ok, why = A_CHECK.pop(k)
        A_STATUS.append((d, gid, mstr, e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    s = SEC.get((d, mstr)) or {}
    if s.get("second_source_status") == "확인" and ("ESPN keyEvent 1" in s.get("espn_check", "") or "해설 1" in s.get("espn_check", "")):
        A_STATUS.append((d, gid, mstr, e["scorer"], ("2014.8 이전" if d < GAP else "2014.8 이후") + " TM(유형 " + (t or "빈칸") + ") + ESPN 경기 기록 도움자(" + s["espn_check"] + ")"))
        return None
    sys.exit("판정 없는 도움 " + d + " " + mstr)

# 골 판정: 2018.5.12 생테티엔전 90+1분 골은 TM 유형 빈칸(PK 표시 없음)이지만 TM 도움 칸 'Penalty: Fouled player'(르마), ESPN 'converts the penalty',
# 영어 위키 경기 상자 pen. → PK 골. 2024.5.27 알나스르 원정 90+2분 골은 TM 'Penalty rebound' — 본인 PK가 막힌 뒤 리바운드(Flashscore·Trivela) → 일반 골(TM과 같음).
PK_FIX = {"2942910": 1}
# 골 시각: TM 45분 → ESPN·영어 위키 추가시간 표기(45+2, 45+1). 2016.1.3 생장볼리외전 53·88분(ESPN 53·87, 위키 52·86), 2018.1.6 물랭전 53분(ESPN 53, 위키 54)은 TM.
GMIN_FIX = {("2701617", "45"): "45+2", ("2942662", "45"): "45+1"}
raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        if f"{cnt['h']}-{cnt['a']}" != e["score_home_away_after"]: sys.exit(f"골 순서 이상 {gid} {tm_min(e)}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 PK 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(tm_min(e))
        if is_a:
            if sd != side:
                judg.append(("상대 골 관련 선수 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            if gid in PK_FIX: pk = PK_FIX.pop(gid)
            if (gid, tm_min(e)) in GMIN_FIX: mi, dm = mins(GMIN_FIX.pop((gid, tm_min(e))))
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

if A_CHECK or PK_FIX or GMIN_FIX: sys.exit(f"쓰이지 않은 개별 판정 {A_CHECK} {PK_FIX} {GMIN_FIX}")

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) + (1 if gid == "2942910" else 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "fbn.js") or "src/data/" + b not in TRACKED: continue
    try: P, oe, om = load_js(fn)
    except AttributeError: continue   # penrank.js 등 선수 자료가 아닌 파일
    OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "madrid", "munich", "manchester"}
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

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_fabinho.py"), encoding="utf-8").read())

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in ((d[:4], eu(d)) if cid in ("BRA1", "BCP1", "BCPF") else (eu(d), d[:4])):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, season_of(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g)
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d, g["competitionId"])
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
# ---------------------------------------------------------------- 골 대조(ESPN keyEvent·영어 위키 경기 상자, 골 전 스코어)
GA_EV = [r for r in rd("fabinho_goal_assist_events.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GA_EV if "ESPN keyEvent scorer(1st participant) Fabinho within 3 min: 1" in r["flags"])
WIKI_N = sum(1 for r in GA_EV if "enwiki box names Fabinho: 1" in r["flags"])
GB_CHECK = []
for r in GA_EV:
    hit = [x for x in raw_rows if x[0] == "g" and x[1] == r["gameId"] and str(x[3] or x[2]) == r["tm_minute"]]
    if not hit: GB_CHECK.append(("골 없음", r["date_local"], r["tm_minute"])); continue
    if f"{hit[0][4]}-{hit[0][5]}" != r["score_before_club_opp"]: GB_CHECK.append(("골 전 스코어 다름", r["date_local"], r["tm_minute"], hit[0][4:6], r["score_before_club_opp"]))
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
VRE = re.compile(r"^Fabinho$|파비뉴")
G_DATES = {m[0] for m in M}
for b, (oe, om) in OTHERS.items():
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(파비뉴 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("파비뉴 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 파비뉴 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
DATE_DIFF = []
for b, (oe, om) in OTHERS.items():
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))

# ---------------------------------------------------------------- 클럽·시즌
# 레알 마드리드 임대(2012-13, 1군 1경기) → 2013.7 모나코 → 2018.7.1 리버풀 → 2023.7.31 알이티하드 → 2026.8.24 트라브존스포르(현역).
# 시즌: 모나코 monfb는 7월 10일 기준(2015.7.28·2016.7.27 챔스 예선, 2017.7.29 트로페 데 샹피옹이 새 시즌), 나머지는 기본 8월 1일.
CLUBS = [("rmfb", "2013-07-01"), ("monfb", "2018-07-01"), ("livfb", "2023-07-31"), ("ittfb", "2026-08-24"), ("trbfb", None)]
TM_CLUB = {"418": "rmfb", "162": "monfb", "31": "livfb", "8023": "ittfb", "449": "trbfb"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
CLUB_KO = {"rmfb": ("레알 마드리드", "2013"), "monfb": ("모나코", "2013~2018"), "livfb": ("리버풀", "2018~2023"), "ittfb": ("알이티하드", "2023~2026"), "trbfb": ("트라브존스포르", "2026~")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_, _ in CLUBS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "ESPN", ESPN_N, "WIKI", WIKI_N)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("GB_CHECK", GB_CHECK)
    print("SHARED", SHARED.most_common(25))
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_fabinho.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "cwc", "clg", "cl16", "clq", "clk", "clsf", "clf"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const FBN_E={J(E)};\nconst FBN_M={J(M)};\nconst FBN_NOTE={J(NOTE)};\n")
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
