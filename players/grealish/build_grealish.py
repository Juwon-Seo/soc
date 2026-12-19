#!/usr/bin/env python3
"""Jack Grealish(잭 그릴리시): raw/ -> grealish.json + players/grealish/jgr.js (판정 근거는 judgments.md)

  python3 players/grealish/build_grealish.py                    # 파일 쓰기
  python3 players/grealish/build_grealish.py --debug            # Elo 출처 로그·도움 제외 목록
  python3 players/grealish/build_grealish.py --cross            # 다른 선수 자료 대조(같은 경기·서로 도움·출전 행 대회 코드)
  python3 players/grealish/build_grealish.py --mapneed          # 승점 표 map에 없는 상대 이름
  python3 players/grealish/build_grealish.py --root=<복사본> ... # 그 복사본의 src/data·elo를 씀(검증용), 출력도 그 복사본 src/data/jgr.js

테오 에르난데스(build_theohernandez.py) 빌드를 바탕으로 함(같은 수집기 계열). FotMob 대신 ESPN 경기 기록이 두 번째 경기별 출처.
입력: raw/tm_games.csv(출전), raw/tm_events.csv(골·도움, Transfermarkt 경기 JSON), raw/tm_match_info.csv(홈·원정, 다른 차전),
raw/grealish_goal_assist_events.csv(TM 골·도움 ↔ ESPN 이벤트 대조), <root>/elo/opponent_elo_by_team_season.csv·aliases.csv, <root>/src/data/*.js.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = False
if len(sys.argv) > 1 and sys.argv[1].startswith("--root="):
    ROOT = sys.argv.pop(1).split("=", 1)[1]; SCRATCH = True
ELO = os.path.join(ROOT, "elo")
OUT_JS = os.path.join(ROOT, "src", "data", "jgr.js") if SCRATCH else os.path.join(HERE, "jgr.js")
OUT_JSON = os.path.join(HERE, "grealish.json")
ME = "잭 그릴리시"

def rd(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")
for g in GAMES: g["opponent"] = g["opponent"].strip()
G = {g["gameId"]: g for g in GAMES}
EVENTS = rd("tm_events.csv")
INFO = {r["gameId"]: r for r in rd("tm_match_info.csv")}
GA = {}
for r in rd("grealish_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["tm_minute"], r["event"], r["scorer"])] = r

# ---------------------------------------------------------------- 판정 표 (judgments.md)
# ESPN 키 이벤트에 도움자가 없지만 ESPN 키 이벤트 문장('Assisted by Jack Grealish') 또는 ESPN 문자 중계('assisted by')가 그릴리시를 적은 TM 도움
ESPN_TEXT = {"2332506|66", "2332399|89", "2332729|88", "2332684|85", "2332710|9", "2540193|85", "2551385|54", "2612536|50"}
# 2014.8 이전 TM 단독 도움(일반 유형) — 선례대로 넣음
TM_ONLY_PRE = {
    "2332383|71": "2013.9.17 레이턴 오리엔트전 71분 헤인스 헤더(TM 'Free kick'). ESPN 문자 중계는 같은 분에 그릴리시가 프리킥을 얻은 것만 적고 도움자 없음, East London Advertiser는 '왼쪽에서 올라온 공'(키커 이름 없음) — 반대 기사 없어 선례대로 넣음",
}
# 'Shot on goal'이지만 동료가 그릴리시 슈팅·크로스를 골 앞에서 머리로 방향만 바꾼 골(사용자 규칙 (a)) — 도움
SHOT_REDIRECT = {
    "2716141|25": "2016.8.16 허더즈필드전 25분 매코맥 헤더: ESPN 키 이벤트 'Assisted by Jack Grealish'(문자 중계: 그릴리시의 오른발 슈팅이 빗나가는 공을 매코맥이 골 앞에서 헤더), Sky Sports(PA) 경기 기사 'heading Jack Grealish's cross home from close range' — 골키퍼·골대 리바운드 아님",
}
# TM에 도움자가 없지만 ESPN과 다른 출처 2곳이 그릴리시 도움으로 적은 골
ESPN_ONLY_ADD = {
    "2612536|24": "2015.8.25 리그컵 2라운드 노츠 카운티전 24분 아다마 트라오레 골: ESPN 키 이벤트 'Assisted by Jack Grealish', Sports Mole 경기 기사 'Jack Grealish slipped in Adama Traore', FourFourTwo(Omnisport; beIN 같은 글) 'following great work from Jack Grealish' — TM은 도움자 없음",
}
EXCL_A = {}

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"GB1", "GB2", "GB3", "POCC"}
CUP = {"FAC", "CGB", "GBFL"}

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"          # 챔피언십 승격 플레이오프는 리그 비중(왓킨스·음뵈모·미트로비치 선례)
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith(("quarter", "sixth")): return "dk"     # FA컵 6라운드 = 8강
        return "dc"      # FA컵 1~5라운드·재경기, 리그컵 1~4라운드, 풋볼 리그 트로피
    if cid in ("GBCS", "USC"): return "df"  # 커뮤니티 실드·UEFA 슈퍼컵: 같은 경기 맨시티 동료 자료와 같음(국내컵 결승 비중)
    if cid == "KLUB": return "cwc"          # 클럽 월드컵 2023(베르나르두 실바 자료와 같음)
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith(("last 16", "intermediate")): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def leg_of(g):
    r = g["round"].lower()
    if "leg" not in r: return 0
    return 1 if "1st" in r else 2

def ko_of(g):
    cid = g["competitionId"]
    if leg_of(g) or cid in ("GB1", "GB2", "GB3") or g["round"].lower().startswith("group"): return 0
    return 1

def tie_of(g):
    leg = leg_of(g)
    if not leg: return None
    gid = g["gameId"]; inf = INFO[gid]; cid = g["competitionId"]; d = g["date_local"]
    o = INFO[inf["other_leg_id"]]
    if (o["date_utc"] < inf["date_utc"]) != (leg == 2): sys.exit("차전 순서 이상 " + gid)
    home = int(inf["home_id"] == g["clubId"])
    if (o["home_id"] == g["clubId"]) == bool(home): sys.exit("합산 홈 판정 이상 " + gid)
    fu = ft = 0
    if leg == 2:
        oh, oa = map(int, o["final"].split("-"))
        if o["home_id"] == g["clubId"]: fu, ft = oh, oa
        elif o["away_id"] == g["clubId"]: fu, ft = oa, oh
        else: sys.exit("다른 차전 팀 불일치 " + gid)
    if cid == "CL": ag, et = int(d < "2021-07-01"), 1
    elif cid == "POCC": ag, et = 0, 1        # 챔피언십 PO 준결승: 원정 다득점 없음·연장(왓킨스 선례)
    elif cid == "CGB": ag, et = 0, 0         # 리그컵 준결승 2018-19부터 원정 다득점·연장 없음(바로 승부차기, 맨시티 2019 버턴전 선례)
    else: sys.exit("합산 규칙 없음 " + cid)
    return [leg, home, fu, ft, ag, et]

# ---------------------------------------------------------------- 이름·Elo
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n); n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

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
        if r["선수"] == ME: continue
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

def season_eu(d):
    y, m = int(d[:4]), int(d[5:7]); s = y if m >= 8 else y - 1
    if d[:7] in ("2020-07", "2020-08"): s = 2019
    return f"{s}-{str(s + 1)[2:]}"

L1 = "잉글랜드 3부 2013-14 {}위/24팀 (Football League One, 리그 수준 추정)"
# 표에 없는 팀-시즌: 라벨만 정하고 값은 league_rank_apply가 라벨로 맞춤(순위: TM 최종 순위표 raw/tables + 위키백과 승점 표 elo/league_points_other.json)
MAN = {
    (key("Leyton Orient"), "2013-14"): (None, L1.format(3)),
    (key("Crewe Alexandra"), "2013-14"): (None, L1.format(19)),
    (key("Gillingham FC"), "2013-14"): (None, L1.format(17)),
    (key("Colchester United"), "2013-14"): (None, L1.format(16)),
    (key("Bradford City"), "2013-14"): (None, L1.format(11)),
    (key("Peterborough United"), "2013-14"): (None, L1.format(6)),
    (key("Shrewsbury Town"), "2013-14"): (None, L1.format(23)),
    (key("Port Vale FC"), "2013-14"): (None, L1.format(9)),
    (key("Barnsley FC"), "2017-18"): (None, "챔피언십 2017-18 22위/24팀"),
    (key("Norwich City"), "2017-18"): (None, "챔피언십 2017-18 14위/24팀"),
    (key("Bolton Wanderers"), "2018-19"): (None, "챔피언십 2018-19 23위/24팀"),
    (key("Birmingham City"), "2018-19"): (None, "챔피언십 2018-19 14위/24팀 (감점 전 순위)"),
    (key("West Bromwich Albion"), "2018-19"): (None, "챔피언십 2018-19 4위/24팀"),
    (key("Middlesbrough FC"), "2018-19"): (None, "챔피언십 2018-19 7위/24팀"),
    (key("Crewe Alexandra"), "2019-20"): (None, "잉글랜드 4부 2019-20 2위/24팀 (EFL League Two, 리그 수준 추정)"),
}
ELO_SRC = collections.Counter(); ELO_LOG = []

def opp_elo(opp, d, cid, season):
    k = key(opp)
    seasons = [season]
    if cid in ("CL", "USC", "KLUB"): seasons += [str(int(season[:4])), str(int(season[:4]) + 1)]
    for s in seasons:
        if (k, s) in TABLE:
            cand = TABLE[(k, s)]
            (e, lv), _ = collections.Counter(cand).most_common(1)[0]
            ELO_SRC["팀×시즌 통합표"] += 1; ELO_LOG.append((d, opp, e, lv, "table " + s, sorted(set(cand))))
            return e, lv
    if (k, season) in MAN:
        e, lv = MAN[(k, season)]
        if e is None: e = MAN_VAL.get((k, season), 0)
        ELO_SRC["새 팀-시즌(순위 라벨)"] += 1; ELO_LOG.append((d, opp, e, lv, "man", []))
        return e, lv
    return None

MAN_VAL = {}
_mv = os.path.join(HERE, "man_values.json")
if os.path.exists(_mv):
    for k2, v in json.load(open(_mv, encoding="utf-8")).items():
        t, s = k2.split("|"); MAN_VAL[(key(t), s)] = v

# ---------------------------------------------------------------- 출전
def ldate(g): return g["date_local"]
M = []
for g in GAMES:
    M.append([ldate(g), g["opponent"], comp_of(g["competitionId"], g["round"]), int(g["playedMinutes"])])
M.sort(key=lambda r: r[0])

# ---------------------------------------------------------------- 골·도움
def minute(s):
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0

rows, judg = [], []
missing_elo = set()
EXCL_CNT = collections.Counter(); EXCL_LIST = collections.defaultdict(list); UNDECIDED = []
A_STATUS = []
def add_row(typ, mi, dm, gf, ga, pk, note, tie, comp, ko, g, et=0):
    d = ldate(g); opp = g["opponent"]
    res = opp_elo(opp, d, g["competitionId"], season_eu(d))
    if res is None: missing_elo.add((opp, season_eu(d), g["competitionId"])); res = (0, "?")
    row = [typ, opp, res[0], comp, mi, gf, ga, ko, pk, d, et, dm, res[1], note]
    if tie: row.append(tie)
    rows.append(row)

OWN_GOALS = []; PASSIVE = []
for e in EVENTS:
    gid = e["gameId"]; g = G.get(gid)
    if not g: continue
    tag = f"{gid}|{e['minute']}"
    isg, isa = e["grealish_scorer"] == "1", e["grealish_assist_other"] == "1"
    if tag in ESPN_ONLY_ADD: isa = True
    if e["grealish_self_assist"] == "1":
        EXCL_CNT["본인 PK 골 본인 도움"] += 1; EXCL_LIST["본인 PK 골 본인 도움"].append((ldate(g), g["opponent"], e["minute"]))
    if e["grealish_own_goal"] == "1":
        OWN_GOALS.append((ldate(g), g["opponent"], e["minute"]))
    if not (isg or isa):
        if e["assist_id"] == "203460" and e["scoring_club"] != g["club"]:
            PASSIVE.append((ldate(g), g["opponent"], e["minute"], e["scorer"], e["assist_type"]))
        continue
    inf = INFO[gid]; our_home = inf["home_id"] == g["clubId"]
    h, a = map(int, e["score_home_away_after"].split("-"))
    side_home = e["side"] == "home"
    if side_home: h -= 1
    else: a -= 1
    ours = side_home == our_home
    gf, ga = (h, a) if our_home else (a, h)
    mi, dm = minute(e["minute"])
    cid = g["competitionId"]; comp = comp_of(cid, g["round"]); ko = ko_of(g); tie = tie_of(g)
    et = int(ko == 1 and tie is None and "+" not in e["minute"] and mi > 90)
    d = ldate(g); opp = g["opponent"]
    if isg:
        ev = GA.get((gid, e["minute"], "goal", e["scorer"]))
        if ev is None: sys.exit("대조 표에 없음 " + tag)
        if e["own_goal"] == "1" or not ours: sys.exit("이상한 골 " + tag)
        if ev["espn_result"] != "ESPN scorer = Grealish": sys.exit("ESPN 득점자 다름 " + tag)
        add_row("g", mi, dm, gf, ga, int(e["penalty"] == "1"), 0, tie, comp, ko, g, et)
    if isa:
        if tag in ESPN_ONLY_ADD:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "ESPN+다른 출처 2곳"))
            judg.append(("도움 포함(ESPN 단독+기사 2곳)", d, opp, e["minute"], e["scorer"], ESPN_ONLY_ADD[tag]))
            add_row("a", mi, dm, gf, ga, 0, e["scorer"], tie, comp, ko, g, et); continue
        if not ours and e["own_goal"] != "1":   # 상대 골의 수동 관여(2023 FA컵 결승 핸드볼 PK 허용) — 도움 아님
            PASSIVE.append((d, opp, e["minute"], e["scorer"], e["assist_type"])); continue
        ev = GA.get((gid, e["minute"], "assist", e["scorer"]))
        if ev is None: sys.exit("대조 표에 없음 " + tag)
        why = None
        if e["own_goal"] == "1" or not ours: why = "상대 자책골에 준 도움"
        elif e["assist_type"] == "Penalty: Fouled player": why = "PK 유도"
        elif e["assist_type"] == "Shot on goal" and tag not in SHOT_REDIRECT: why = "'Shot on goal'(막힌 슈팅 리바운드)"
        elif tag in EXCL_A: why = "단일 출처(확인 못 함)"
        if why:
            EXCL_CNT[why] += 1; EXCL_LIST[why].append((d, opp, e["minute"], e["scorer"], e["assist_type"]))
            judg.append(("도움 제외", d, opp, e["minute"], e["scorer"], why)); continue
        if tag in SHOT_REDIRECT:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
            judg.append(("도움 포함(동료가 방향만 바꾼 골)", d, opp, e["minute"], e["scorer"], SHOT_REDIRECT[tag]))
        elif ev["espn_result"] == "ESPN assister = Grealish":
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
        elif tag in ESPN_TEXT:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
            judg.append(("도움 포함(ESPN 문장·문자 중계)", d, opp, e["minute"], e["scorer"]))
        elif tag in TM_ONLY_PRE and d < "2014-08-01":
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM 단독(2014.8 이전)"))
            judg.append(("도움 포함(2014.8 이전 TM 단독)", d, opp, e["minute"], e["scorer"], TM_ONLY_PRE[tag]))
        else:
            UNDECIDED.append((tag, d, opp, e["minute"], e["scorer"], e["assist_type"])); continue
        add_row("a", mi, dm, gf, ga, 0, e["scorer"], tie, comp, ko, g, et)

bad = False
for u in UNDECIDED: print("판정 필요(TM 단독 도움):", u); bad = True
for x in sorted(missing_elo, key=lambda x: x[1]): print("Elo 없음:", x); bad = True
if bad and "--force" not in sys.argv: sys.exit(1)

rows.sort(key=lambda r: (r[9], r[4], 0 if r[0] == "g" else 1))
E = rows

if __name__ == "__main__" and "--debug" in sys.argv:
    print(len(M), "경기", sum(r[0] == "g" for r in E), "골", sum(r[8] for r in E), "PK", sum(r[0] == "a" for r in E), "도움", sum(m[3] for m in M), "분")
    print(ELO_SRC, EXCL_CNT, "passive", PASSIVE)
    for k, v in EXCL_LIST.items(): print(k, v)
    seen = set()
    for x in ELO_LOG:
        kk = (x[1], x[2], x[3])
        if kk in seen: continue
        seen.add(kk); print(x)

# ---------------------------------------------------------------- 승점 표 map 확인
def mapneed():
    pts = json.load(open(os.path.join(ELO, "league_points_other.json"), encoding="utf-8"))["seasons"]
    out = []; seen = set()
    for r in E:
        lv = r[12]; m = re.match(r"(.+?) (\d+)위/(\d+)팀", lv)
        if not m: continue
        head = m.group(1); rank = int(m.group(2))
        if head not in pts or (head, r[1]) in seen: continue
        seen.add((head, r[1])); v = pts[head]
        if r[1] in v.get("map", {}): continue
        tb = v["tables"][0]["rows"]
        row = rank - 1
        out.append((head, r[1], tb[row][0], [0, row]))
    return out
if __name__ == "__main__" and "--mapneed" in sys.argv:
    for x in mapneed(): print(f"{x[0]} | {x[1]} | {x[2]} | {x[3]}")

# ---------------------------------------------------------------- 다른 선수 자료 대조(다른 파일은 고치지 않음)
def _sub(a, b):
    A, B = set(a.split()), set(b.split())
    return bool(A) and bool(B) and (A <= B or B <= A)
def load_all():
    out = {}; outm = {}
    tracked = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
    for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
        if os.path.relpath(fn, ROOT) not in tracked: continue
        if os.path.basename(fn) in ("hon.js", "jgr.js", "finals.js", "clubcolors.js"): continue
        s = open(fn, encoding="utf-8").read()
        m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
        if m: out[os.path.basename(fn)] = json.loads(m.group(2))
        m = re.search(r"const (\w+)_M=(\[.*?\]);\n", s, re.S)
        if m: outm[os.path.basename(fn)] = json.loads(m.group(2))
    return out, outm
def cmp_rows(a, b, flip=False):
    diffs = []
    if abs(a[4] - b[4]) > 2: diffs.append(f"분 {a[4]}/{b[4]}")
    sa = (a[5], a[6]); sb = (b[6], b[5]) if flip else (b[5], b[6])
    if sa != sb: diffs.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: diffs.append(f"대회 {a[3]}/{b[3]}")
    if not flip:
        if a[2] != b[2]: diffs.append(f"Elo {a[2]}/{b[2]}")
        if a[12] != b[12]: diffs.append(f"lv {a[12]}/{b[12]}")
    if a[8] != b[8]: diffs.append(f"PK {a[8]}/{b[8]}")
    ta = a[14] if len(a) > 14 else None; tb = b[14] if len(b) > 14 else None
    if a[7] != b[7]: diffs.append(f"단판 {a[7]}/{b[7]}")
    if not flip and ta != tb: diffs.append(f"합산 {ta}/{tb}")
    if a[10] != b[10]: diffs.append(f"연장 {a[10]}/{b[10]}")
    return diffs
ISME = lambda s: "grealish" in norm(s or "")
CROSS = []
if "--cross" in sys.argv or (__name__ == "__main__" and len(sys.argv) == 1):
    ALLF, ALLM = load_all()
    BYD = collections.defaultdict(list)
    for fn, ent in ALLF.items():
        for x in ent: BYD[x[9]].append((fn, x))
    BYDM = collections.defaultdict(list)
    for fn, ent in ALLM.items():
        for x in ent: BYDM[x[0]].append((fn, x))
    gd = {g["date_local"]: g for g in GAMES}
    for fn, ent in ALLF.items():
        for x in ent:   # 다른 선수 도움 → 그릴리시 골
            if x[0] == "a" and ISME(x[13]):
                hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 3]
                CROSS.append(("도움→그릴리시 골", fn, x[9], x[4], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for d, g in gd.items():
        mine = [r for r in E if r[9] == d]
        ours_k = key(g["club"]); opp_k = key(g["opponent"])
        mm = [m for m in M if m[0] == d][0]
        for fn, x in BYDM.get(d, []):
            xk = key(x[1])
            if xk == opp_k or _sub(xk, opp_k):
                if x[2] != mm[2]: CROSS.append(("같은 편 출전 행 대회 다름", fn, d, x[1], x[2], mm[2]))
                else: CROSS.append(("같은 편 출전", fn, d))
        for fn, x in BYD.get(d, []):
            xk = key(x[1])
            if xk == opp_k or _sub(xk, opp_k):   # 같은 편(동료) 기록
                if mine:
                    dd = [t for t in cmp_rows(mine[0], x) if t.startswith(("대회", "Elo", "lv", "합산", "단판"))]
                    CROSS.append(("같은 편 같은 경기", fn, d, x[1], dd or "같음"))
                if x[0] == "g":
                    for r in mine:
                        if r[0] == "a" and abs(r[4] - x[4]) <= 2:
                            CROSS.append(("그릴리시 도움→" + fn + " 골", d, r[4], r[13], cmp_rows(r, x) or "같음"))
                if x[0] == "a" and not ISME(x[13]):
                    for r in mine:
                        if r[0] == "g" and abs(r[4] - x[4]) <= 1:
                            CROSS.append(("주의: 같은 시각 다른 도움", fn, d, x[4], x[13]))
            elif xk == ours_k or _sub(xk, ours_k):
                CROSS.append(("상대 편 같은 경기", fn, d, x[0], x[4], x[5], x[6], x[3], x[2], x[12]))
    # 그릴리시 도움인데 같은 경기 동료 파일에 골 행이 없는 경우
    for r in E:
        if r[0] != "a": continue
        for fn, x in BYD.get(r[9], []):
            if x[0] == "g" and abs(x[4] - r[4]) <= 2 and (key(x[1]) == key(r[1]) or _sub(key(x[1]), key(r[1]))):
                break
        else:
            sur = r[13].split()[-1].lower()
            for fn, ent in ALLM.items():
                if any(m[0] == r[9] and key(m[1]) == key(r[1]) for m in ent):
                    CROSS.append(("동료 출전 파일에 골 행 없음(확인)", fn, r[9], r[4], r[13]))
if __name__ == "__main__" and "--cross" in sys.argv:
    for c in CROSS:
        if c[0] != "같은 편 출전": print(c)
    print("같은 편 출전 행 대회 같음:", sum(1 for c in CROSS if c[0] == "같은 편 출전"))

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("ntsjgr", "2014-05-04", "노츠 카운티 (임대)", "2013~2014"), ("avljgr", "2021-08-05", "애스턴 빌라", "2014~2021"),
         ("mcijgr", "2025-08-12", "맨체스터 시티", "2021~2025"), ("evejgr", "2026-07-01", "에버턴 (임대)", "2025~2026"),
         ("mcijgr", "2026-09-01", "맨체스터 시티", "2026"), ("evejgr", None, "에버턴 (임대)", "2026~")]
def club_of(d):
    for k, u, _, _ in CLUBS:
        if u is None or d < u: return k
CLUB_KO = {"ntsjgr": "노츠 카운티", "avljgr": "애스턴 빌라", "mcijgr": "맨체스터 시티", "evejgr": "에버턴"}
ST = collections.OrderedDict((k, [0, 0, 0, 0]) for k in ["ntsjgr", "avljgr", "mcijgr", "evejgr"])
for m in M: ST[club_of(m[0])][0] += 1; ST[club_of(m[0])][3] += m[3]
for r in E: ST[club_of(r[9])][1 if r[0] == "g" else 2] += 1
TMC = {"1045": "ntsjgr", "405": "avljgr", "281": "mcijgr", "29": "evejgr"}
for g in GAMES:
    if club_of(ldate(g)) != TMC[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])

# ---------------------------------------------------------------- 설명(NOTE)
sys.path.insert(0, HERE)
from note_grealish import make_note
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
N_TM_A = sum(1 for e in EVENTS if e["gameId"] in G and e["grealish_assist_other"] == "1") - len(PASSIVE)   # 79 = performance-game 도움 수
NOTE = make_note(dict(M=M, E=E, ST=ST, CLUB_KO=CLUB_KO, NG=NG, NGo=NGo, NA=NA, NPK=NPK, MIN_TOT=MIN_TOT, NTIE=NTIE, NTIEG=NTIEG,
                      N_TM_A=N_TM_A, EXCL_CNT=EXCL_CNT, EXCL_LIST=EXCL_LIST, SRC=ELO_SRC, A_STATUS=A_STATUS, OWN=OWN_GOALS))
for badw in ["dc", "dk", "dsf", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "TM "]:
    if re.search(r"(?<![A-Za-z])" + re.escape(badw) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + badw)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []; seen = set()
for r in E:
    k = (r[0], r[9], r[4], r[5], r[6])
    if k in seen: problems.append(("중복", r))
    seen.add(k)
by = collections.defaultdict(list)
for r in E: by[r[9]].append(r)
mdates = collections.Counter(m[0] for m in M)
for d, rs in by.items():
    gs = sorted({(r[5], r[6], r[4]) for r in rs}, key=lambda x: (x[0] + x[1], x[2]))
    for a, b in zip(gs, gs[1:]):
        if b[0] < a[0] or b[1] < a[1]: problems.append(("스코어 역순", d, a, b))
    if d not in mdates: problems.append(("출전 없음", d))
for d, c in mdates.items():
    if c > 1: problems.append(("같은 날 출전 2개", d))
for r in E:
    if r[4] > 125 or r[4] < 1: problems.append(("분 범위", r))
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if r[2] < 900 and SCRATCH: problems.append(("Elo 이상", r))
for m in M:
    if m[3] < 1 or m[3] > 120: problems.append(("출전 분 범위", m))
if problems:
    for p in problems: print("점검:", p)
    if "--force" not in sys.argv: sys.exit(1)

# ---------------------------------------------------------------- 출력
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__" and len(sys.argv) == 1 or (__name__ == "__main__" and sys.argv[1:] == ["--force"]):
    open(OUT_JS, "w", encoding="utf-8").write(f"const JGR_E={J(E)};\nconst JGR_M={J(M)};\nconst JGR_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "passive_opponent_goal": PASSIVE, "cross_check": CROSS, "elo_sources": ELO_SRC, "elo_log": ELO_LOG},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골({NPK} PK) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE} · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
