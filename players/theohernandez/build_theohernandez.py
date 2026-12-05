#!/usr/bin/env python3
"""Theo Hernández(테오 에르난데스): raw/ -> theohernandez.json + players/theohernandez/thh.js (판정 근거는 judgments.md)

  python3 players/theohernandez/build_theohernandez.py                    # 파일 쓰기
  python3 players/theohernandez/build_theohernandez.py --debug            # Elo 출처 로그·도움 제외 목록
  python3 players/theohernandez/build_theohernandez.py --cross            # 다른 선수 자료 대조(같은 경기·서로 도움)
  python3 players/theohernandez/build_theohernandez.py --root=<복사본> ... # 그 복사본의 src/data·elo를 씀(검증용), 출력도 그 복사본 src/data/thh.js

마르티넬리(build_martinelli.py) 빌드를 바탕으로 함. FotMob 대신 ESPN 경기 기록(keyEvents)을 두 번째 경기별 출처로 씀(FotMob API는 2026.11.30부터 막힘).
입력: raw/tm_games.csv(출전), raw/tm_events.csv(골·도움, Transfermarkt 경기 JSON), raw/tm_match_info.csv(홈·원정, 다른 차전),
raw/theohernandez_goal_assist_events.csv(TM 골·도움 ↔ ESPN 이벤트 대조), <root>/elo/opponent_elo_by_team_season.csv·aliases.csv·ents.json, <root>/src/data/*.js.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess
from datetime import date as Date

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = False
if len(sys.argv) > 1 and sys.argv[1].startswith("--root="):
    ROOT = sys.argv.pop(1).split("=", 1)[1]; SCRATCH = True
ELO = os.path.join(ROOT, "elo")
OUT_JS = os.path.join(ROOT, "src", "data", "thh.js") if SCRATCH else os.path.join(HERE, "thh.js")
OUT_JSON = os.path.join(HERE, "theohernandez.json")
ME = "테오 에르난데스"
GAP = "2014-08-01"

def rd(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")
for g in GAMES: g["opponent"] = g["opponent"].strip()
G = {g["gameId"]: g for g in GAMES}
EVENTS = rd("tm_events.csv")
INFO = {r["gameId"]: r for r in rd("tm_match_info.csv")}
GA = {}
for r in rd("theohernandez_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["tm_minute"], r["event"], r["scorer"])] = r

# ---------------------------------------------------------------- 판정 표 (judgments.md)
# ESPN이 도움을 적지 않은 Transfermarkt 도움 중 다른 출처로 확인해 넣은 것
ADD_CONFIRMED = {
    "4523539|80": "2025.1.6 수페르코파 결승 인테르전 80분 풀리식 골: ESPN 경기 기사('controlled a cross from Hernández') · Goal.com 경기 기사(테오의 크로스) — Transfermarkt 'Cross'",
    "4777299|49": "2025.11.29 킹스컵 8강 알파테흐전 49분 마르쿠스 레오나르두 골: Okaz(사우디 일간지) 경기 기사(테오의 크로스를 교체 투입된 마르쿠스 레오나르두가 마무리, 검색 요약) · The Daily Guardian 경기 기사('a break from midfielder Theo Hernandez allowed him the time to pick out ... Marcos Leonardo for the fourth', 원문 확인) — Transfermarkt 'Pass', ESPN·알힐랄 구단 기사는 득점자만",
    "4750217|18": "2026.4.28 다막전 18분 밀린코비치사비치 헤더 골: soccernews.com 경기 기사('a searching cross from Theo Hernandez') · mykhel.com 문자 중계('Assisted by Theo Hernandez with a cross') — Transfermarkt 'Cross'",
}
# 확인 못 해 뺀 단일 출처 도움
EXCL_A = {}

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"ES1", "IT1", "SA1"}
CUP = {"CDR", "CIT", "SAKC"}
SUPER = {"SUC", "SCI"}

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"      # 코파 델 레이 32강('intermediate stage')·16강, 코파 이탈리아 16강, 킹스컵 32강('First Round')·16강
    if cid in SUPER:
        if r.startswith("semi"): return "dsf"   # 4팀 수페르코파 이탈리아나 준결승(2023-24부터)
        return "df"                            # 수페르코파 데 에스파냐 2017(두 경기 결승), 수페르코파 이탈리아나 결승
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith(("last 16", "intermediate")): return "cl16"   # 2024-25 녹아웃 플레이오프(페예노르트)는 16강 비중(바이에른·셀틱 선례)
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "ELQ": return "elq"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith(("intermediate", "last 16", "quarter")): return "elk"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
    if cid == "ACLE":
        if r.startswith(("group", "round of 16")): return "acl"   # AFC 챔피언스리그 엘리트 리그 단계·16강
        if r.startswith("quarter"): return "aclk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def leg_of(g):
    r = g["round"].lower()
    if "leg" not in r: return 0
    return 1 if "1st" in r else 2

def ko_of(g):
    if leg_of(g) or g["competitionId"] in LEAGUE or g["round"].lower().startswith("group"): return 0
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
    if cid in ("CL", "EL"): ag, et = int(d < "2021-07-01"), 1
    elif cid == "CDR": ag, et = 1, 1          # 코파 델 레이 두 경기 합산(2019-20 전): 원정 다득점·연장
    elif cid == "SUC": ag, et = 1, 1          # 수페르코파 데 에스파냐 2017(두 경기): 원정 다득점·연장
    elif cid == "CIT": ag, et = int(d < "2022-07-01"), 1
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

# 표에 없는 팀-시즌: 라벨만 정하고 값은 league_rank_apply가 라벨로 맞춤(아래 값은 같은 규칙으로 계산한 값)
MAN = {
    (key("Red Star Belgrade"), "2020-21"): (None, "세르비아 1부 2020-21 1위/20팀 (Serbian SuperLiga)"),
}
ELO_SRC = collections.Counter(); ELO_LOG = []
PREF = {"SA1": "사우디", "SAKC": "사우디", "IT1": "세리에", "CIT": "세리에", "SCI": "세리에", "ES1": ("라리가", "세군다", "스페인"), "CDR": ("라리가", "세군다", "스페인")}

def opp_elo(opp, d, cid, season):
    k = key(opp)
    seasons = [season]
    if cid in ("CL", "EL", "ELQ", "ACLE"): seasons += [str(int(season[:4])), str(int(season[:4]) + 1)]
    for s in seasons:
        if (k, s) in TABLE:
            cand = TABLE[(k, s)]
            pref = PREF.get(cid)
            if pref and len(set(cand)) > 1 and any(lv.startswith(pref) for _, lv in cand):
                cand = [x for x in cand if x[1].startswith(pref)]   # 별칭으로 묶인 다른 나라 같은 이름 팀(알아흘리 SFC/SC) 구분
            (e, lv), _ = collections.Counter(cand).most_common(1)[0]
            ELO_SRC["팀×시즌 통합표"] += 1; ELO_LOG.append((d, opp, e, lv, "table " + s, sorted(set(TABLE[(k, s)]))))
            return e, lv
    if (k, season) in MAN:
        e, lv = MAN[(k, season)]
        if e is None: e = MAN_VAL.get((k, season), 0)
        ELO_SRC["새 팀-시즌(순위 라벨)"] += 1; ELO_LOG.append((d, opp, e, lv, "man", []))
        return e, lv
    return None

# 새 팀-시즌 값: 복사본에서 league_rank_apply --apply 로 정해진 값(라벨 그대로)을 다시 씀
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

OWN_GOALS = []
for e in EVENTS:
    gid = e["gameId"]; g = G.get(gid)
    if not g: continue
    tag = f"{gid}|{e['minute']}"
    isg, isa = e["theohernandez_scorer"] == "1", e["theohernandez_assist_other"] == "1"
    if e["theohernandez_self_assist"] == "1":
        EXCL_CNT["본인 PK 골 본인 도움"] += 1; EXCL_LIST["본인 PK 골 본인 도움"].append((ldate(g), g["opponent"], e["minute"]))
    if e["theohernandez_own_goal"] == "1":
        OWN_GOALS.append((ldate(g), g["opponent"], e["minute"])); judg.append(("골 제외", ldate(g), g["opponent"], e["minute"], "본인 자책골"))
    if not (isg or isa): continue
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
    ev = GA.get((gid, e["minute"], "goal" if isg else "assist", e["scorer"]))
    if ev is None: sys.exit("대조 표에 없음 " + tag)
    if isg:
        if e["own_goal"] == "1" or not ours: sys.exit("이상한 골 " + tag)
        if ev["espn_result"] != "ESPN scorer = Theo": sys.exit("ESPN 득점자 다름 " + tag)
        add_row("g", mi, dm, gf, ga, int(e["penalty"] == "1"), 0, tie, comp, ko, g, et)
    if isa:
        why = None
        if e["own_goal"] == "1" or not ours: why = "상대 자책골에 준 도움"
        elif e["assist_type"] == "Penalty: Fouled player": why = "PK 유도"
        elif e["assist_type"] == "Shot on goal": why = "'Shot on goal'(막힌 슈팅 리바운드)"
        elif tag in EXCL_A: why = "단일 출처(확인 못 함)"
        if why:
            EXCL_CNT[why] += 1; EXCL_LIST[why].append((d, opp, e["minute"], e["scorer"], e["assist_type"]))
            judg.append(("도움 제외", d, opp, e["minute"], e["scorer"], why, EXCL_A.get(tag, ""))); continue
        if ev["espn_result"] == "ESPN assister = Theo":
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
        elif tag in ADD_CONFIRMED:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+다른 출처 2곳"))
            judg.append(("도움 포함(다른 출처)", d, opp, e["minute"], e["scorer"], ADD_CONFIRMED[tag]))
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
    print(ELO_SRC, EXCL_CNT)
    for k, v in EXCL_LIST.items(): print(k, v)
    seen = set()
    for x in ELO_LOG:
        kk = (x[1], x[2], x[3])
        if kk in seen: continue
        seen.add(kk); print(x)

# ---------------------------------------------------------------- 다른 선수 자료 대조(다른 파일은 고치지 않음)
def _sub(a, b):
    A, B = set(a.split()), set(b.split())
    return bool(A) and bool(B) and (A <= B or B <= A)
def load_all():
    out = {}
    tracked = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
    for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
        if os.path.relpath(fn, ROOT) not in tracked: continue
        if os.path.basename(fn) in ("hon.js", "thh.js", "finals.js", "clubcolors.js"): continue
        s = open(fn, encoding="utf-8").read()
        m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
        if m: out[os.path.basename(fn)] = json.loads(m.group(2))
    return out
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
ISME = lambda s: "theo hernandez" in norm(s or "")
TEAM_KEYS = {"5": "ac milan", "418": "real madrid", "681": "real sociedad", "1108": "deportivo alaves", "1114": "al hilal sfc"}
CROSS = []
if "--cross" in sys.argv or (__name__ == "__main__" and len(sys.argv) == 1):
    ALLF = load_all()
    BYD = collections.defaultdict(list)
    for fn, ent in ALLF.items():
        for x in ent: BYD[x[9]].append((fn, x))
    gd = {}
    for g in GAMES: gd[g["date_local"]] = g
    for fn, ent in ALLF.items():
        for x in ent:   # 다른 선수 도움 → 테오 골
            if x[0] == "a" and ISME(x[13]):
                hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 3]
                CROSS.append(("도움→테오 골", fn, x[9], x[4], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for d, g in gd.items():
        mine = [r for r in E if r[9] == d]
        ours_k = key(g["club"]); opp_k = key(g["opponent"])
        for fn, x in BYD.get(d, []):
            xk = key(x[1])
            if xk == opp_k or _sub(xk, opp_k):   # 같은 편(동료) 기록
                if mine:
                    dd = [t for t in cmp_rows(mine[0], x) if t.startswith(("대회", "Elo", "lv", "합산", "단판"))]
                    CROSS.append(("같은 편 같은 경기", fn, d, x[1], dd or "같음"))
                if x[0] == "g":
                    for r in mine:
                        if r[0] == "a" and abs(r[4] - x[4]) <= 2:
                            CROSS.append(("테오 도움→" + fn + " 골", d, r[4], r[13], cmp_rows(r, x) or "같음"))
                if x[0] == "a" and not ISME(x[13]):
                    for r in mine:
                        if r[0] == "g" and abs(r[4] - x[4]) <= 1:
                            CROSS.append(("주의: 같은 시각 다른 도움", fn, d, x[4], x[13]))
            elif xk == ours_k or _sub(xk, ours_k) or ("milan" in xk and g["clubId"] == "5") or ("hilal" in xk and g["clubId"] == "1114"):
                CROSS.append(("상대 편 같은 경기", fn, d, x[0], x[4], x[5], x[6], x[3]))
    # 테오 도움인데 동료 파일에 골 행이 없는 경우(동료가 계산기에 있을 때)
if __name__ == "__main__" and "--cross" in sys.argv:
    for c in CROSS: print(c)

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("alathh", "2017-07-05", "데포르티보 알라베스 (임대)", "2016~2017"), ("rmathh", "2018-08-10", "레알 마드리드", "2017~2018"),
         ("rsothh", "2019-07-06", "레알 소시에다드 (임대)", "2018~2019"), ("milthh", "2025-07-10", "AC 밀란", "2019~2025"),
         ("hilthh", None, "알힐랄", "2025~")]
def club_of(d):
    for k, u, _, _ in CLUBS:
        if u is None or d < u: return k
CLUB_KO = {k: n for k, u, n, y in CLUBS}
ST = collections.OrderedDict((k, [0, 0, 0, 0]) for k, *_ in CLUBS)
for m in M: ST[club_of(m[0])][0] += 1; ST[club_of(m[0])][3] += m[3]
for r in E: ST[club_of(r[9])][1 if r[0] == "g" else 2] += 1
TMC = {"1108": "alathh", "418": "rmathh", "681": "rsothh", "5": "milthh", "1114": "hilthh"}
for g in GAMES:
    if club_of(ldate(g)) != TMC[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])

# ---------------------------------------------------------------- 설명(NOTE)
sys.path.insert(0, HERE)
from note_theohernandez import make_note
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
N_TM_A = sum(1 for e in EVENTS if e["gameId"] in G and e["theohernandez_assist_other"] == "1")
NOTE = make_note(dict(M=M, E=E, ST=ST, CLUB_KO=CLUB_KO, NG=NG, NGo=NGo, NA=NA, NPK=NPK, MIN_TOT=MIN_TOT, NTIE=NTIE, NTIEG=NTIEG,
                      N_TM_A=N_TM_A, EXCL_CNT=EXCL_CNT, EXCL_LIST=EXCL_LIST, SRC=ELO_SRC, A_STATUS=A_STATUS, OWN=OWN_GOALS))
for badw in ["dc", "dk", "dsf", "ko", "OTHER_LEG", "seasonOf", "v1.", "SELFA", "GAP", "TM "]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const THH_E={J(E)};\nconst THH_M={J(M)};\nconst THH_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "elo_log": ELO_LOG},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골({NPK} PK) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE} · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
