#!/usr/bin/env python3
"""메이슨 마운트 (Mason Mount, 데이터셋 선수 id 346483): raw/ -> mount.json + mmt.js + finals.txt (판정 근거는 judgments.md)

  python3 players/mount/build_mount.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(367경기)·all_events.csv, 두 경기 합산은 raw/two_leg_ties.csv. 상대 이름·대회 코드·Elo·라벨은 src/data 다른 선수
자료의 값을 그대로 쓰고, 없는 것만 man_mount.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_mount.py"), encoding="utf-8").read())

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
GAMES = sorted(rd("all_games.csv"), key=lambda g: g["date"]); EVENTS = rd("all_events.csv")
TIES = {t["date"]: t for t in rd("two_leg_ties.csv")}
problems = []

# ---- 다른 선수 자료
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "MMT": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
GEN = {"fc", "cf", "afc", "ac", "as", "ss", "de", "la", "real", "club", "sc", "fk", "rb", "red", "bull", "sv", "united", "city", "town", "albion", "rovers", "wander", "hotspu", "west", "boruss",
       "olympi", "manche", "county", "park", "queens", "sheffi", "bristo", "den", "ii", "sporti", "footba"}
SPECIAL = [("mun", ("Manchester United",)), ("mci", ("Manchester City",)), ("atm", ("Atlético de Madrid", "Atlético Madrid")), ("rma", ("Real Madrid",)), ("int", ("Inter Milan", "Inter")), ("milan", ("AC Milan",)),
           ("ol", ("Olympique Lyon", "Olympique Lyonnais")), ("om", ("Olympique Marseille", "Olympique de Marseille")), ("whu", ("West Ham United",)), ("wba", ("West Bromwich Albion",)), ("ath", ("Athletic Bilbao", "Athletic Club")),
           ("qpr", ("Queens Park Rangers",)), ("scp", ("Sporting CP",)), ("sw", ("Sheffield Wednesday",)), ("shu", ("Sheffield United",)), ("brc", ("Bristol City",)), ("bri", ("Bristol Rovers",)), ("rbs", ("Red Bull Salzburg", "Salzburg"))]
SP = {n: k for k, ns in SPECIAL for n in ns}
def words(n):
    if n in SP: return {SP[n]}
    n = unicodedata.normalize("NFKD", n.replace("ø", "o")).encode("ascii", "ignore").decode().lower()
    return {w[:6] for w in re.sub(r"[^a-z0-9 ]", " ", n).split()} - GEN
def same(a, b): return a == b or bool(words(a) & words(b))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)

CLUBS = [("vitmmt", "비테서", "2018-07-01"), ("dermmt", "더비 카운티", "2019-07-01"), ("chemmt", "첼시", "2023-07-05"), ("munmmt", "맨체스터 유나이티드", None)]
TEAM = {"vitmmt": "Vitesse Arnhem", "dermmt": "Derby County", "chemmt": "Chelsea FC", "munmmt": "Manchester United"}
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)
def own_comp(g):
    c, r = g["comp"], g["round"].lower()
    if c in LEAGUE: return "lg"
    if c in ("FAC", "CGB", "NLP"): return "df" if r == "final" else "dsf" if "semi" in r else "dk" if "quarter" in r else "dc"
    if c in ("GBCS", "USC"): return "df"
    if c == "KLUB": return "cwc"
    pre = {"CL": "cl", "EL": "el"}[c]
    if r == "final": return pre + "f"
    if "semi" in r: return pre + "sf"
    if "quarter" in r: return pre + "k"
    if "last 16" in r: return "cl16" if c == "CL" else "elk"
    return pre + "g"

M, META, SHARED = [], {}, 0
for g in GAMES:
    d, o0 = g["date"], OPP_NAME.get(g["opp"], g["opp"])
    if TEAM[club_of(d)] != g["team"]: problems.append(("클럽 구간", d, g["team"]))
    c = collections.Counter(r[1] for p, r in M_BY_DATE[d] if same(r[1], o0) and not same(r[1], g["team"]))
    if o0 in c: c = collections.Counter({o0: c[o0]})
    cc = collections.Counter(r[2] for p, r in M_BY_DATE[d] if r[1] in c)
    comp = own_comp(g)
    if cc and set(cc) != {comp}: problems.append(("대회 코드", d, o0, comp, dict(cc)))
    name = c.most_common(1)[0][0] if c else o0
    if not NAMES[name]: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    if not 0 < int(g["min"]) <= 120: problems.append(("분", d, g["min"]))
    M.append([d, name, comp, int(g["min"])]); META[d] = (g, name, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tie_of(d):   # [차전, 홈, 앞 경기 우리, 앞 경기 상대, 원정 다득점, 연장]
    t = TIES.get(d)
    if not t: return None
    x, y = map(int, t["other_leg_score_club_opp"].split("-"))
    et = 0 if t["comp"] == "CGB" else 1   # 리그컵 준결승은 연장 없이 승부차기
    ag = 1 if t["comp"] in ("CL", "EL") and d < "2021-07-01" or t["comp"] == "NL1PO" else 0
    return [1, int(t["ha"] == "H"), 0, 0, ag, et] if t["leg"] == "1차전" else [2, int(t["ha"] == "H"), x, y, ag, et]
E, ELO_SRC, A_STATUS, FIN = [], [], [], {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mi, dm = mins(MINFIX.get((d, ev["minute_fixed"]), ev["minute_fixed"])); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    if ev["type"] == "assist":
        why = A_NO.get((d, mi)); A_STATUS.append((d, name, dm or mi, ev["scorer"], "뺌: " + why if why else "넣음"))
        if why: continue
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and same(r[1], name) and r[3] == comp)
    src = "같은 경기 다른 선수 자료"; want = ev["opp_rank"].split(" (")[0]
    if not cand:
        key = " ".join(want.split(" ")[:-1]); src = "같은 팀·시즌 라벨의 기존 값"
        same_lab = (lambda l: l.split(" (")[0] == want) if "2026-27" not in want else (lambda l: l.startswith(key))
        cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if same_lab(r[12]) and same(r[1], name))
    if len({v for v, _ in cand}) > 1 or len({l.split(" (")[0] for _, l in cand}) > 1: problems.append(("Elo·라벨 여럿", d, name, dict(cand)))
    if d in MAN_ELO: elo, lab = MAN_ELO[d]; src = "승점 표(새 상대)"
    elif not cand: elo, lab = 1500, ev["opp_rank"]; problems.append(("Elo 없음", d, name, lab))
    else: (elo, lab), _ = cand.most_common(1)[0]
    if lab.split(" (")[0] != want: problems.append(("라벨 다름", d, name, lab, ev["opp_rank"]))
    ko = 1 if comp not in ("lg", "clg", "elg") and d not in TIES else 0
    pk = 1 if ev["type"] == "goal" and "Penalty" in ev["description"] else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, pk, d, 0, dm, lab, 0 if ev["type"] == "goal" else ev["scorer"]]
    t = tie_of(d)
    if t: row.append(t)
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(x) for x in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if t and t[0] == 1: f += [0, *map(int, TIES[d]["other_leg_score_club_opp"].split("-")), 0]
    elif d == "2025-08-27": f.append(-1)   # 승부차기 패
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
for a, b in zip(E, E[1:]):
    if a[9] == b[9] and not (b[5] >= a[5] + 1 and b[6] >= a[6]): problems.append(("같은 경기 스코어 순서", a, b))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and same(q[1], r[1]) and q[3] == r[3]:
                if (q[5], q[6]) == (r[5], r[6]):
                    CROSS += 1
                    if (q[4], q[11]) != (r[4], r[11]): problems.append(("같은 골 분 다름", p, q, r))
                elif q[4] == r[4]: problems.append(("같은 분 스코어 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))

NG, NGo, NA, NPK = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E), sum(r[8] for r in E)
MIN_TOT = sum(m[3] for m in M); NTIE = sum(len(r) > 14 for r in E)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E), sum(m[3] for m in M if club_of(m[0]) == k)) for k, n, _ in CLUBS]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
exec(open(os.path.join(HERE, "note_mount.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "mmt.js"), "w", encoding="utf-8").write(f"const MMT_E={J(E)};\nconst MMT_M={J(M)};\nconst MMT_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "mount.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"mount":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 합산 {NTIE}행 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for x in ELO_SRC: print(x)
    for x in A_STATUS: print(x)
    for m in M:
        if not any(r[1] == m[1] for _, r in M_BY_DATE[m[0]]): print("겹친 자료 없음", m)
