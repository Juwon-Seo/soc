#!/usr/bin/env python3
"""밀란 슈크리니아르 (Milan Škriniar, 데이터셋 선수 id 204069): raw/ -> skriniar.json + msk.js + finals.txt (판정 근거는 judgments.md)

  python3 players/skriniar/build_skriniar.py [--out <data 폴더>]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(515경기)·all_events.csv. 상대 이름·대회 코드·Elo·라벨은 같은 경기 동료 자료(src/data)의 값을 그대로 쓰고,
없는 것만 man_skriniar.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_skriniar.py"), encoding="utf-8").read())   # OPP_NAME · LEAGUE · MAN_ELO · A_CHECK

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = sorted(rd("all_games.csv"), key=lambda g: g["date"])
EVENTS = rd("all_events.csv")
TIES = {"2025-02-20": [2, 0, 3, 0, 0, 1]}   # 골·도움이 있는 두 경기 합산: 유로파 2024-25 16강 플레이오프 안데를레흐트 2차전(1차전 홈 3-0)
RANK = {}
for r in rd("opp_ranks.csv"):   # '<리그 시즌>', '<순위>/<팀 수>' → 라벨 앞부분
    a, n = r["rank"].split("/"); s0 = r["league_season"].split(" (")[0]
    RANK[(r["date"], r["type"])] = f"{s0} {a}위" + ("" if re.match("세리에A|분데스리가|리그1", s0) else f"/{n}팀")
problems = []

# ---- 다른 선수 자료
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "MSK": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
GEN = {"fc", "cf", "afc", "ac", "as", "ss", "de", "la", "real", "club", "sc", "fk", "rb", "sv", "united", "city", "town", "albion", "rovers", "wander", "athlet", "hotspu", "west", "boruss", "olympi", "sportc", "inter", "milan", "manche", "county", "park", "queens", "red", "sheffi", "1893", "bristo", "sparta", "slovan", "bratis"}
SPECIAL = [("slovbra", ("Slovan Bratislava",)), ("manunited", ("Manchester United",)), ("mancity", ("Manchester City",)), ("atm", ("Atlético de Madrid", "Atlético Madrid", "Club Atlético de Madrid")), ("rma", ("Real Madrid",)), ("int", ("Inter Milan", "Inter")), ("milan", ("AC Milan",)),
           ("om", ("Olympique Marseille", "Olympique de Marseille")), ("ol", ("Olympique Lyon", "Olympique Lyonnais")), ("oly", ("Olympiacos Piraeus", "Olympiakos Piraeus", "Olympiacos")), ("whu", ("West Ham United",)), ("wba", ("West Bromwich Albion",)),
           ("qpr", ("Queens Park Rangers",)), ("rsb", ("Red Star Belgrade",)), ("scp", ("Sporting CP",)), ("swfc", ("Sheffield Wednesday",)), ("shu", ("Sheffield United",)), ("brc", ("Bristol City",)), ("fcsb", ("FCSB", "Steaua Bucharest", "FC Steaua Bucharest")), ("psg", ("Paris Saint-Germain", "Paris Saint-Germain FC"))]
SP = {n: k for k, ns in SPECIAL for n in ns}
def words(n):
    if n in SP: return {SP[n]}
    n = unicodedata.normalize("NFKD", n.replace("ø", "o")).encode("ascii", "ignore").decode().lower()
    return {w[:6] for w in re.sub(r"[^a-z0-9 ]", " ", n).split()} - GEN
def same(a, b): return a == b or bool(words(a) & words(b))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))

# ---- 클럽
CLUBS = [("zilmsk", "질리나", "2013-02-15"), ("zlamsk", "즐라테 모라브체", "2013-07-01"), ("zilmsk", "질리나", "2016-01-29"), ("sammsk", "삼프도리아", "2017-07-07"),
         ("intmsk", "인테르", "2023-07-01"), ("psgmsk", "파리 생제르맹", "2025-01-30"), ("fenmsk", "페네르바흐체", None)]
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

def own_comp(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("CIT", "FRC", "TRC", "TRS"): return "df" if r == "final" else "dsf" if "semi" in r else "dk" if "quarter" in r else "dc"
    if c == "SKP": return "dsf" if "semi" in r else "dk" if "štvrť" in r else "dc"
    if c in ("SCI", "FRCH"): return "df"
    if c in ("CLQ", "ELQ"): return c.lower()
    pre = {"CL": "cl", "EL": "el"}[c]
    if "quarter" in r: return pre + "k"
    if "last 16" in r or "intermediate" in r: return "cl16" if c == "CL" else "elk"
    return pre + "g"
# ---- 출전
M, META = [], {}
SHARED = 0
for g in GAMES:
    d, o0 = g["date"], OPP_NAME.get(g["opp"], g["opp"])
    c = collections.Counter(); cc = collections.Counter()
    if 1:
        for p, r in M_BY_DATE[d]:
            if same(r[1], o0): c[r[1]] += 1
        if o0 in c: c = collections.Counter({o0: c[o0]})   # 같은 날 비슷한 이름의 다른 팀 거름
        for p, r in M_BY_DATE[d]:
            if r[1] in c: cc[r[2]] += 1
    comp = "lg" if g["comp"] in LEAGUE else None
    if cc and len(cc) > 1: problems.append(("대회 코드 여럿", d, o0, dict(cc)))
    if comp is None: comp = own_comp(g)
    if cc and comp not in cc: problems.append(("대회 코드 다름", d, o0, comp, dict(cc)))
    name = c.most_common(1)[0][0] if c else o0
    SHARED += bool(cc)
    if not 0 < int(g["min"]) <= 120: problems.append(("분", d, g["min"]))
    M.append([d, name, comp, int(g["min"])]); META[d] = (g, name, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

# ---- 골·도움
def tie_of(d, g): return TIES.get(d)
E, ELO_SRC, A_STATUS, FIN = [], [], [], {}
for ev in EVENTS:
    if ev["type"] == "own_goal": continue
    d = ev["date"]; g, name, comp = META[d]; mi, dm = int(ev["minute_fixed"]), 0; gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    lab0 = RANK[(d, "goal" if ev["type"] == "goal" else "assist")]
    if ev["type"] == "assist":
        ok, why = A_CHECK[(d, mi)]; A_STATUS.append((d, name, ev["minute"], ev["scorer"], why))
        if not ok: continue
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and same(r[1], name) and r[3] == comp)
    src = "같은 경기 다른 선수 자료"
    if not cand:
        lab = lab0; src = "같은 팀·시즌 라벨의 기존 값"
        cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if same(r[1], name) and r[12].split(" (")[0] == lab0)
        if " 2026-27 " in lab0:   # 진행 중 시즌: 저장소의 같은 팀 라벨(2026.12.15 현재 순위)
            cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if same(r[1], name) and lab0.split("위")[0].rsplit(" ", 1)[0] + " " in r[12])
    if len({x[0] for x in cand}) > 1 or len({x[1].split(" (")[0] for x in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if d in MAN_ELO and not cand: cand = collections.Counter([MAN_ELO[d]]); src = "승점 표(새 상대)"
    if not cand: problems.append(("Elo 없음", d, name, lab0)); cand[(0, lab0)] = 1
    (elo, lab), _ = cand.most_common(1)[0]
    if lab.split(" (")[0] != lab0.split(" (")[0] and " 2026-27 " not in lab0: problems.append(("라벨 다름", d, lab, lab0))
    ko = 1 if comp != "lg" and d not in TIES and comp not in ("clg", "elg", "cwc") else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, int(ev["type"] == "goal" and ev["pk_word"] == "1"), d, 0, dm, lab, 0 if ev["type"] == "goal" else ev["scorer"]]
    t = tie_of(d, g)
    if t: row.append(t)
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(x) for x in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))

# 같은 골의 다른 선수 행과 시각·스코어·합산 대조
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and same(q[1], r[1]) and q[3] == r[3]:
                if q[4] == r[4] and q[0] != r[0]:
                    CROSS += 1
                    if (q[5], q[6], q[11], q[14:]) != (r[5], r[6], r[11], r[14:]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))

NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E)) for k, n in dict((k, n) for k, n, _ in CLUBS).items()]
NPK = sum(r[8] for r in E)
NTIE = sum(len(r) > 14 for r in E)
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
    if sum(x[0] == g["date"] for x in A_STATUS) != int(g["assists"]) and g["date"] != "2014-03-01": problems.append(("도움 수", g["date"]))   # 2014-03-01 도움은 구단 보고에서만(협회 기록에 도움 항목 없음)
exec(open(os.path.join(HERE, "note_skriniar.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "msk.js"), "w", encoding="utf-8").write(f"const MSK_E={J(E)};\nconst MSK_M={J(M)};\nconst MSK_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "skriniar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"skriniar":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 합산 {NTIE}행 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print(FINALS)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
    print(sorted({(m[1]) for m in M}))
    for m in M:
        g = META[m[0]][0]
        if not any(same(r[1], m[1]) for _, r in M_BY_DATE[m[0]]): print("겹친 자료 없음", m, g["comp"], g["round"])
if "--names" in sys.argv: print(sorted({(META[m[0]][0]["opp"], m[1]) for m in M if META[m[0]][0]["opp"] != m[1]}))
