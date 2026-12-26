#!/usr/bin/env python3
"""Sergej Milinković-Savić(세르게이 밀린코비치사비치): raw/ -> milinkovic.json + players/milinkovic/smk.js (판정 근거는 judgments.md)

  python3 players/milinkovic/build_milinkovic.py                    # 파일 쓰기
  python3 players/milinkovic/build_milinkovic.py --debug            # Elo 출처 로그·도움 제외 목록
  python3 players/milinkovic/build_milinkovic.py --cross            # 다른 선수 자료 대조(같은 경기·서로 도움)
  python3 players/milinkovic/build_milinkovic.py --root=<복사본> ... # 그 복사본의 src/data·elo를 씀(검증용), 출력도 그 복사본 src/data/smk.js

테오 에르난데스(build_theohernandez.py) 빌드를 바탕으로 함. 두 번째 경기별 출처는 ESPN(keyEvents)과 다른 수집자가 모아 둔 FotMob 행(fotmob_pooled_events.csv).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = False
if len(sys.argv) > 1 and sys.argv[1].startswith("--root="):
    ROOT = sys.argv.pop(1).split("=", 1)[1]; SCRATCH = True
ELO = os.path.join(ROOT, "elo")
OUT_JS = os.path.join(ROOT, "src", "data", "smk.js") if SCRATCH else os.path.join(HERE, "smk.js")
OUT_JSON = os.path.join(HERE, "milinkovic.json")
ME = "세르게이 밀린코비치사비치"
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
for r in rd("milinkovic_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["tm_minute"], r["event"], r["scorer"])] = r
SS = {}
for r in rd("second_source_summary.csv"):
    SS[(r["tm_gameId"], r["tm_minute"], r["event"])] = r

# ---------------------------------------------------------------- 판정 표 (judgments.md)
# ESPN·FotMob(모아 둔 행)·수집 단계 웹 확인 어느 것도 없던 Transfermarkt 단독 도움 중 다른 출처 2곳으로 확인해 넣은 것
ADD_CONFIRMED = {
    "2976947|11": "2017.12.14 코파 이탈리아 16강 치타델라전 11분 임모빌레 골: FotMob 경기 기록(검색 요약: 'assist by Sergej Milinkovic-Savic') — Transfermarkt 'Pass'와 같음(Transfermarkt+FotMob 두 출처)",
    "4222013|51": "2023.12.11 킹스컵 8강 알타아운전 51분 미트로비치 골: A Bola 문자 중계(51분 미트로비치 골, 사비치 도움) · Fox Sports 경기 기록('assisted by S. Milinkovic-Savic')",
    "4138365|59": "2024.3.1 알이티하드전 59분 말콤 헤더 골: Flashscore/Soccerway 브라질판 경기 기사('Milinkovic-Savic cruzou na cabeça de Malcom') · Fox Sports 경기 기록",
    "4325154|89": "2024.4.11 사우디 슈퍼컵 결승 알이티하드전 89분 말콤 골: 사우디 프로리그 공식 기사(역습에서 밀린코비치사비치의 패스를 받아 마무리) · ESPN 경기 기사(밀린코비치사비치가 역습에서 말콤에게 연결)",
    "4410755|62": "2025.4.4 알나스르전 62분 알불라이히 골: Goal.com 기사(밀린코비치사비치의 헤더 패스) · Fox Sports 경기 기록",
    "4410945|20": "2025.2.25 알훌루드전 20분 말콤 골: Arab News 경기 기사(밀린코비치사비치가 크로스를 머리로 말콤 앞에 떨어뜨림) · thefishy 경기 기록",
    "4706121|74": "2025.10.18 알이티파크전 74분 누녜스 헤더 골: Arab News 경기 기사(밀린코비치사비치의 크로스) · Sporting Life/mykhel 경기 기록",
    "4709383|35": "2026.1.4 다막전 35분 누녜스 골: Outlook India 경기 기사(밀린코비치사비치의 오른쪽 크로스) · mykhel·Sporting Life 문자 중계('Assisted by Sergej Milinkovic-Savic with a cross')",
    "4750159|81": "2026.3.6 알나즈마전 81분 벤제마 골: beIN Sports/soccernews 경기 기사(밀린코비치사비치가 골문 앞으로 내준 공을 벤제마가 밀어 넣음) · Sporting Life 경기 기록",
}
# 확인 못 해 뺀 단일 출처 도움(2014.8 이후)
EXCL_A = {
    "2550962|65": "2015.5.2 베베런전 65분 카스타뉴 골: voetbalkrant 한 곳(경기 페이지·문자 중계, 같은 매체)만 도움으로 적음, 다른 요약은 드 쾰라르 크로스라고 함",
    "3229519|62": "2020.7.26 베로나전 62분 코레아 골: ESPN·FotMob 모두 도움 없음(코너킥 뒤 장면), 기사 확인 못 함",
    "5136733|45+3": "2023.8.9 아랍 클럽 챔피언스컵 알샤바브전 45+3분 말콤 골: 도움 출처 없음",
    "4138365|67": "2024.3.1 알이티하드전 67분 압둘하미드 골: Fox Sports 경기 기록 한 곳뿐",
    "4138344|79": "2024.3.16 다막전 79분 살렘 알다우사리 골: Fox Sports·Sporting Life 등 같은 경기 기록 계열뿐, 기사 확인 못 함",
    "4138338|27": "2024.3.30 알샤바브전 27분 미트로비치 골: FotMob(모아 둔 행) 도움 없음, 리그 기사도 도움 없음",
    "4404877|45+3": "2024.9.28 알훌루드전 45+3분 알불라이히 골: Fox Sports·Sporting Life 경기 기록 계열뿐",
    "4709369|84": "2025.12.31 알훌루드전 84분 테오 에르난데스 골: Transfermarkt 골 유형 '직접 프리킥' — 직접 프리킥 골에는 도움이 없음(테오 자료에도 도움 없음)",
    "4750262|4": "2026.5.21 알파이하전 4분 만다시 골: Fox Sports·mykhel 경기 기록 계열뿐(분도 4분/8분으로 다름)",
    "4976896|15": "2026.8.28 알할리지전 15분 메이테 헤더 골: africasoccer.com 기사 한 곳뿐",
}
# Transfermarkt에 없는 도움(ESPN+FotMob 두 출처)
EXTRA_A = [("2726806", "12", "Keita Baldé", "ESPN 경기 기록 'Assisted by Sergej Milinkovic-Savic' · FotMob 'assist by Sergej Milinkovic-Savic' (Transfermarkt 도움자 없음)")]

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"SER1", "BE1", "POBE", "IT1", "SA1"}   # 벨기에 플레이오프 II = 리그 비중(데 브라위너·오심헨 선례)
CUP = {"SERP", "CIT", "SAKC"}

def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "SCI": return "df"
    if cid == "SASS": return "dsf" if r.startswith("semi") else "df"
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith(("intermediate", "last 16", "quarter")): return "elk"
    if cid == "UCOL":
        if r.startswith(("intermediate", "last 16", "quarter")): return "eck"
    if cid == "ARBC":   # 아랍 클럽 챔피언스컵 2023(마네·호날두·벤제마 자료와 같음)
        if r.startswith("group"): return "arab"
        if r.startswith("quarter"): return "arabk"
        if r.startswith("semi"): return "arabsf"
        if r.startswith("final"): return "arabf"
    if cid in ("AFCL", "ACLE"):
        if r.startswith(("group", "last 16", "round of 16")): return "acl"
        if r.startswith("quarter"): return "aclk"
        if r.startswith("semi"): return "aclsf"
        if r.startswith("final"): return "aclf"
    if cid == "KLUB": return "cwc"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def leg_of(g):
    r = g["round"].lower()
    if "leg" not in r: return 0
    return 1 if "1st" in r else 2

def ko_of(g):
    if leg_of(g) or g["competitionId"] in LEAGUE or g["round"].lower().startswith("group"): return 0
    return 1

def tie_rule(cid, d):
    if cid in ("CL", "EL", "CLQ", "UCOL"): return int(d < "2021-07-01"), 1
    if cid == "SERP": return 1, 1     # 세르비아컵 준결승: 원정 다득점·연장(블라호비치 자료와 같음)
    if cid == "CIT": return int(d < "2022-07-01"), 1
    if cid in ("AFCL", "ACLE"): return 0, 1   # AFC 챔스 2023-24부터 원정 다득점 없음(미트로비치·마네 자료와 같음)
    sys.exit("합산 규칙 없음 " + cid)

def tie_of(g):
    leg = leg_of(g)
    if not leg: return None
    gid = g["gameId"]; inf = INFO[gid]; cid = g["competitionId"]; d = g["date_local"]
    home = int(inf["home_id"] == g["clubId"])
    fu = ft = 0
    if leg == 2:
        oid = inf["other_leg_id"]
        if oid in INFO:
            o = INFO[oid]; oh, oa = map(int, o["final"].split("-"))
            if o["home_id"] == g["clubId"]: fu, ft = oh, oa
            elif o["away_id"] == g["clubId"]: fu, ft = oa, oh
            else: sys.exit("다른 차전 팀 불일치 " + gid)
        else:
            oh, oa = map(int, inf["other_leg_score"].split("-"))
            fu, ft = (oa, oh) if home else (oh, oa)    # 다른 차전은 홈·원정이 바뀜
    ag, et = tie_rule(cid, d)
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

# 표에 없는 팀-시즌: 라벨만 정하고 값은 league_rank_apply가 라벨로 맞춤(man_values.json)
CUR = "2026년 12월 1일 현재 순위"
MAN = {
    (key("FK Spartak Subotica"), "2013-14"): "세르비아 1부 2013-14 10위/16팀 (Serbian SuperLiga)",
    (key("FK Partizan Belgrade"), "2013-14"): "세르비아 1부 2013-14 2위/16팀 (Serbian SuperLiga)",
    (key("OFK Beograd"), "2013-14"): "세르비아 1부 2013-14 11위/16팀 (Serbian SuperLiga)",
    (key("Zulte Waregem"), "2014-15"): "벨기에 1부 2014-15 12위/16팀 (Belgian Pro League, 플레이오프·스플릿 뒤 최종 순위)",
    (key("SK Beveren"), "2014-15"): "벨기에 1부 2014-15 14위/16팀 (Belgian Pro League, 플레이오프·스플릿 뒤 최종 순위)",
    (key("Wydad Casablanca"), "2023-24"): "모로코 1부 2023-24 6위/16팀 (Botola Pro, 리그 수준 추정)",
    (key("Al-Shabab FC"), "2026-27"): f"사우디 프로리그 2026-27 8위/18팀 (Saudi Pro League, {CUR})",
}
MAN_VAL = {}
_mv = os.path.join(HERE, "man_values.json")
if os.path.exists(_mv):
    for k2, v in json.load(open(_mv, encoding="utf-8")).items():
        t, s = k2.split("|"); MAN_VAL[(key(t), s)] = v
ELO_SRC = collections.Counter(); ELO_LOG = []
PREF = {"SA1": "사우디", "SAKC": "사우디", "SASS": "사우디", "IT1": "세리에", "CIT": "세리에", "SCI": "세리에"}

def opp_elo(opp, d, cid, season):
    k = key(opp)
    if (k, season) in MAN:
        lv = MAN[(k, season)]; e = MAN_VAL.get((k, season), 0)
        ELO_SRC["새 팀-시즌(순위 라벨)"] += 1; ELO_LOG.append((d, opp, e, lv, "man", []))
        return e, lv
    seasons = [season]
    if cid in ("CL", "EL", "CLQ", "UCOL", "AFCL", "ACLE", "KLUB", "ARBC"): seasons += [d[:4]] + [x for x in (str(int(season[:4])), str(int(season[:4]) + 1)) if x != d[:4]]   # 달력 연도 리그는 경기 연도 먼저
    for s in seasons:
        if (k, s) in TABLE:
            cand = TABLE[(k, s)]
            pref = PREF.get(cid)
            if pref and len(set(cand)) > 1 and any(lv.startswith(pref) for _, lv in cand):
                cand = [x for x in cand if x[1].startswith(pref)]
            (e, lv), _ = collections.Counter(cand).most_common(1)[0]
            ELO_SRC["팀×시즌 통합표"] += 1; ELO_LOG.append((d, opp, e, lv, "table " + s, sorted(set(TABLE[(k, s)]))))
            return e, lv
    return None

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
A_STATUS = []; G_STATUS = collections.Counter()
def add_row(typ, mi, dm, gf, ga, pk, note, tie, comp, ko, g, et=0):
    d = ldate(g); opp = g["opponent"]
    res = opp_elo(opp, d, g["competitionId"], season_eu(d))
    if res is None: missing_elo.add((opp, season_eu(d), g["competitionId"])); res = (0, "?")
    row = [typ, opp, res[0], comp, mi, gf, ga, ko, pk, d, et, dm, res[1], note]
    if tie: row.append(tie)
    rows.append(row)

def score_before(e, g):
    inf = INFO[g["gameId"]]; our_home = inf["home_id"] == g["clubId"]
    h, a = map(int, e["score_home_away_after"].split("-"))
    side_home = e["side"] == "home"
    if side_home: h -= 1
    else: a -= 1
    ours = side_home == our_home
    gf, ga = (h, a) if our_home else (a, h)
    return ours, gf, ga

OWN_GOALS = []
extra_keys = {(gid, mn): (sc, why) for gid, mn, sc, why in EXTRA_A}
for e in EVENTS:
    gid = e["gameId"]; g = G.get(gid)
    if not g: continue
    tag = f"{gid}|{e['minute']}"
    isg, isa = e["milinkovic_scorer"] == "1", e["milinkovic_assist_other"] == "1"
    if e["milinkovic_self_assist"] == "1":
        EXCL_CNT["본인 PK 골 본인 도움"] += 1; EXCL_LIST["본인 PK 골 본인 도움"].append((ldate(g), g["opponent"], e["minute"]))
    if e["milinkovic_own_goal"] == "1":
        OWN_GOALS.append((ldate(g), g["opponent"], e["minute"]))
    if (gid, e["minute"]) in extra_keys:
        sc, why = extra_keys[(gid, e["minute"])]
        if e["scorer"] != sc or isa: sys.exit("추가 도움 대상 이상 " + tag)
        isa = True; judg.append(("도움 포함(ESPN+FotMob, TM 도움자 없음)", ldate(g), g["opponent"], e["minute"], sc, why))
    if not (isg or isa): continue
    ours, gf, ga = score_before(e, g)
    mi, dm = minute(e["minute"])
    cid = g["competitionId"]; comp = comp_of(cid, g["round"]); ko = ko_of(g); tie = tie_of(g)
    et = int(ko == 1 and tie is None and "+" not in e["minute"] and mi > 90)
    d = ldate(g); opp = g["opponent"]
    ev = GA.get((gid, e["minute"], "goal" if isg else "assist", e["scorer"]))
    if isg:
        if e["own_goal"] == "1" or not ours: sys.exit("이상한 골 " + tag)
        if ev is None: sys.exit("대조 표에 없음 " + tag)
        G_STATUS[ev["espn_result"]] += 1
        add_row("g", mi, dm, gf, ga, int(e["penalty"] == "1"), 0, tie, comp, ko, g, et)
    if isa:
        why = None
        if (gid, e["minute"]) in extra_keys:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "ESPN+FotMob"))
            add_row("a", mi, dm, gf, ga, 0, e["scorer"], tie, comp, ko, g, et); continue
        if ev is None: sys.exit("대조 표에 없음 " + tag)
        ss = SS[(gid, e["minute"], "assist")]
        if not ours: why = "상대 PK(본인 핸드볼 반칙)" if e["assist_type"] == "Handball (opponent)" else "상대 골"
        elif e["own_goal"] == "1": why = "상대 자책골에 준 도움"
        elif e["assist_type"] == "Penalty: Fouled player": why = "PK 유도"
        elif e["assist_type"] == "Shot on goal": why = "'Shot on goal'(막힌 슈팅 리바운드)"
        elif tag in EXCL_A: why = "단일 출처(확인 못 함)" if not tag.startswith("4709369") else "직접 프리킥 골"
        if why:
            EXCL_CNT[why] += 1; EXCL_LIST[why].append((d, opp, e["minute"], e["scorer"], e["assist_type"]))
            judg.append(("도움 제외", d, opp, e["minute"], e["scorer"], why, EXCL_A.get(tag, ""))); continue
        if ev["espn_result"] == "ESPN assister = SMS":
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
        elif d < GAP:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM(2014.8 전)"))
        elif ss["fotmob_pooled"].startswith("FotMob assister = SMS"):
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+FotMob"))
        elif ss["web"] and "(yes)" in ss["web"]:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+기사"))
            judg.append(("도움 포함(기사)", d, opp, e["minute"], e["scorer"], ss["web"]))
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
    print(ELO_SRC, EXCL_CNT, G_STATUS, collections.Counter(x[4] for x in A_STATUS))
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
        if os.path.basename(fn) in ("hon.js", "smk.js", "finals.js", "clubcolors.js"): continue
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
ISME = lambda s: "milinkovic" in norm(s or "")
CROSS = []
if "--cross" in sys.argv or (__name__ == "__main__" and len(sys.argv) == 1):
    ALLF = load_all()
    BYD = collections.defaultdict(list)
    for fn, ent in ALLF.items():
        for x in ent: BYD[x[9]].append((fn, x))
    gd = {g["date_local"]: g for g in GAMES}
    for fn, ent in ALLF.items():
        for x in ent:   # 다른 선수 도움 → 밀린코비치사비치 골
            if x[0] == "a" and ISME(x[13]):
                hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 3]
                CROSS.append(("도움→SMS 골", fn, x[9], x[4], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for d, g in gd.items():
        mine = [r for r in E if r[9] == d]
        ours_k = key(g["club"]); opp_k = key(g["opponent"])
        for fn, x in BYD.get(d, []):
            xk = key(x[1])
            if xk == opp_k or _sub(xk, opp_k):   # 같은 편(동료) 기록
                if mine:
                    dd = [t for t in cmp_rows(mine[0], x) if t.startswith(("대회", "Elo", "lv", "합산", "단판"))]
                    CROSS.append(("같은 편 같은 경기", fn, d, x[1], dd or "같음"))
                else:
                    CROSS.append(("같은 편 같은 경기(SMS 기록 없음)", fn, d, x[1], x[2], x[12]))
                if x[0] == "g":
                    for r in mine:
                        if r[0] == "a" and abs(r[4] - x[4]) <= 2:
                            CROSS.append(("SMS 도움→" + fn + " 골", d, r[4], r[13], cmp_rows(r, x) or "같음"))
                if x[0] == "a" and not ISME(x[13]):
                    for r in mine:
                        if r[0] == "g" and abs(r[4] - x[4]) <= 1:
                            CROSS.append(("주의: 같은 시각 다른 도움", fn, d, x[4], x[13]))
            elif xk == ours_k or _sub(xk, ours_k) or ("lazio" in xk and g["clubId"] == "398") or ("hilal" in xk and g["clubId"] == "1114") or ("genk" in xk and g["clubId"] == "1184") or ("vojvodina" in xk and g["clubId"] == "448"):
                CROSS.append(("상대 편 같은 경기", fn, d, x[0], x[4], x[5], x[6], x[3]))
    # SMS 도움인데 동료 파일 골 행이 없는 경우
    for r in E:
        if r[0] != "a": continue
        for fn, x in BYD.get(r[9], []):
            if x[0] == "g" and abs(x[4] - r[4]) <= 2 and (x[5], x[6]) == (r[5], r[6]):
                pass
if __name__ == "__main__" and "--cross" in sys.argv:
    for c in CROSS: print(c)

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("vojsmk", "2014-07-01", "보이보디나 노비사드", "2013~2014"), ("gnksmk", "2015-07-01", "헹크", "2014~2015"),
         ("lazsmk", "2023-07-12", "라치오", "2015~2023"), ("hilsmk", None, "알힐랄", "2023~")]
def club_of(d):
    for k, u, _, _ in CLUBS:
        if u is None or d < u: return k
CLUB_KO = {k: n for k, u, n, y in CLUBS}
ST = collections.OrderedDict((k, [0, 0, 0, 0]) for k, *_ in CLUBS)
for m in M: ST[club_of(m[0])][0] += 1; ST[club_of(m[0])][3] += m[3]
for r in E: ST[club_of(r[9])][1 if r[0] == "g" else 2] += 1
TMC = {"448": "vojsmk", "1184": "gnksmk", "398": "lazsmk", "1114": "hilsmk"}
for g in GAMES:
    if club_of(ldate(g)) != TMC[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])

# ---------------------------------------------------------------- 설명(NOTE)
sys.path.insert(0, HERE)
from note_milinkovic import make_note
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
N_TM_A = sum(1 for e in EVENTS if e["gameId"] in G and e["milinkovic_assist_other"] == "1")
NOTE = make_note(dict(M=M, E=E, ST=ST, CLUB_KO=CLUB_KO, NG=NG, NGo=NGo, NA=NA, NPK=NPK, MIN_TOT=MIN_TOT, NTIE=NTIE, NTIEG=NTIEG,
                      N_TM_A=N_TM_A, EXCL_CNT=EXCL_CNT, EXCL_LIST=EXCL_LIST, SRC=ELO_SRC, A_STATUS=A_STATUS, G_STATUS=G_STATUS))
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
if __name__ == "__main__" and (len(sys.argv) == 1 or sys.argv[1:] == ["--force"]):
    open(OUT_JS, "w", encoding="utf-8").write(f"const SMK_E={J(E)};\nconst SMK_M={J(M)};\nconst SMK_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "elo_log": ELO_LOG},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골({NPK} PK) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE} · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
