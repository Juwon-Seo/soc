#!/usr/bin/env python3
"""덴젤 둠프리스 (Denzel Dumfries, 데이터셋 선수 id 321528): raw/ -> dumfries.json + ddf.js + finals.txt (판정 근거는 judgments.md)

  python3 players/dumfries/build_dumfries.py [--out <data 폴더>]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(456경기)·all_events.csv. 상대 이름·대회 코드·Elo·라벨은 같은 경기 동료 자료(src/data)의 값을 그대로 쓰고,
없는 것만 man_dumfries.py에서 정한다. 두 경기 합산은 raw/two_leg_ties.csv.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_dumfries.py"), encoding="utf-8").read())   # OPP_NAME · COMP · LEAGUE · MAN_ELO · A_CHECK

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = sorted(rd("all_games.csv"), key=lambda g: g["date"])
EVENTS = rd("all_events.csv")
for g in GAMES:   # 날짜 고침: 시애틀 현지 날짜(다른 인테르 선수 자료와 같음)
    if g["date"] == "2025-06-26" and g["comp"] == "KLUB": g["date"] = "2025-06-25"
TIES = {}   # 날짜 → (차전, 1차전 우리, 1차전 상대, 2차전 우리, 2차전 상대)
for t in rd("two_leg_ties.csv"):
    x = [re.match(r"(\S+) [HA] (\d+)-(\d+)", t[k]) for k in ("leg1", "leg2")]
    sc = tuple(int(v) for m in x for v in m.groups()[1:])
    for i, m in enumerate(x): TIES[m[1]] = (i + 1,) + sc
problems = []

# ---- 다른 선수 자료
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "DDF": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
GEN = {"fc", "cf", "afc", "ac", "as", "ss", "de", "la", "real", "club", "sc", "fk", "rb", "sv", "united", "city", "town", "albion", "rovers", "wander", "athlet", "hotspu", "west", "boruss", "olympi", "sportc", "inter", "milan", "manche", "county", "park", "queens", "red", "sheffi", "1893", "bristo"}
SPECIAL = [("manunited", ("Manchester United",)), ("mancity", ("Manchester City",)), ("atm", ("Atlético de Madrid", "Atlético Madrid", "Club Atlético de Madrid")), ("rma", ("Real Madrid",)), ("int", ("Inter Milan", "Inter")), ("milan", ("AC Milan",)),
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
CLUBS = [("spaddf", "스파르타 로테르담", "2017-07-01"), ("heeddf", "헤이렌베인", "2018-07-01"), ("psvddf", "PSV 에인트호번", "2021-08-01"), ("intddf", "인테르", "2026-07-01"), ("rmaddf", "레알 마드리드", None)]
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

def own_comp(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("NLP", "CIT", "CDR", "SCI"): return "df" if r == "final" else "dsf" if "semi" in r else "dk" if "quarter" in r or "sixth" in r else "dc"
    if c == "NLSC": return "df"
    if c in ("CLQ", "ELQ"): return c.lower()
    if c == "KLUB": return "cwc"
    pre = {"CL": "cl", "EL": "el"}[c]
    if r == "final": return pre + "f"
    if "semi" in r: return pre + "sf"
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
            if r[1] == o0: c[r[1]] += 1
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
def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tie_of(d, g):
    t = TIES.get(d)
    if not t: return None
    home, ag = 1 if g["ha"] == "H" else 0, 0 if d >= "2021-07-01" and g["comp"] in ("CL", "EL") or d >= "2022-07-01" else 1
    return [1, home, 0, 0, ag, 1] if t[0] == 1 else [2, home, t[1], t[2], ag, 1]
RANK = {}
for r in rd("opp_ranks.csv"):
    for x in r["goal_assist_dates"].split(";"): RANK[x[:10]] = (r["league_season"], r["rank_final"])
E, ELO_SRC, A_STATUS, FIN = [], [], [], {}
for ev in EVENTS:
    if ev["type"] == "own_goal": continue
    d = ev["date"]; g, name, comp = META[d]; mi, dm = mins(ev["minute"].split("(")[0]); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    if ev["type"] == "assist":
        ok, why = A_CHECK[(d, mi)]; A_STATUS.append((d, name, ev["minute"], ev["scorer"], why))
        if not ok: continue
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and r[1] == name and r[3] == comp)
    src = "같은 경기 다른 선수 자료"
    lsn, (rk, nt) = RANK[d][0], RANK[d][1].split("/")
    lsn = re.sub(r"( \d{4}-\d\d)\(.*", r"\1", lsn).strip()
    pre = lsn + " " + rk + "위"
    if not cand:
        src = "같은 팀·시즌 기존 값"
        cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[1] == name and (r[12] or "").startswith(lsn + " "))
        if not cand:
            src = "같은 순위의 기존 라벨"
            cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if (r[12] or "").startswith(pre))
    if d in MAN_ELO: cand = collections.Counter([MAN_ELO[d]]); src = "승점 표(새 상대)"
    if len({x[0] for x in cand}) > 1 or len({x[1].split(" (")[0] for x in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if not cand: problems.append(("Elo 없음", d, name, pre, nt)); cand[(1500, pre + "/" + nt + "팀")] = 1
    (elo, lab), _ = cand.most_common(1)[0]
    if not lab.startswith(pre): problems.append(("라벨 다름", d, lab, pre))
    if src == "같은 순위의 기존 라벨": problems.append(("확인: 순위만 같은 라벨", d, name, elo, lab))
    ko = 1 if comp != "lg" and d not in TIES and comp not in ("clg", "elg", "cwc") else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, int(ev["pk"] or 0), d, 0, dm, lab, 0 if ev["type"] == "goal" else ev["scorer"]]
    t = tie_of(d, g)
    if t: row.append(t)
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(g["gf"]), int(g["ga"])]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if t and t[0] == 1: f += [0, TIES[d][3], TIES[d][4], 0]
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))

# 같은 골의 다른 선수 행과 시각·스코어·합산 대조
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if q[4] == r[4] and q[0] != r[0]:
                    CROSS += 1
                    if (q[5], q[6], q[11], q[14:]) != (r[5], r[6], r[11], r[14:]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))

NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
NPK = sum(r[0] == "g" and r[8] for r in E)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E)) for k, n, _ in CLUBS]
NTIE = sum(len(r) > 14 for r in E)
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
    na = sum(r[0] == "a" and r[9] == g["date"] for r in E) + sum(1 for a in A_STATUS if a[0] == g["date"] and not A_CHECK[(a[0], mins(a[2].split("(")[0])[0])][0] and "상대 PK" not in a[4])
    if na != int(g["assists"]): problems.append(("도움 수", g["date"], na, g["assists"]))
exec(open(os.path.join(HERE, "note_dumfries.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "ddf.js"), "w", encoding="utf-8").write(f"const DDF_E={J(E)};\nconst DDF_M={J(M)};\nconst DDF_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "dumfries.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"dumfries":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 합산 {NTIE}행 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print(FINALS)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
    print(sorted({(m[1]) for m in M}))
    for m in M:
        g = META[m[0]][0]
        if not any(r[1] == m[1] for _, r in M_BY_DATE[m[0]]): print("겹친 자료 없음", m, g["comp"], g["round"])
