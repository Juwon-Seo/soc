#!/usr/bin/env python3
"""이반 코르도바 (Iván Córdoba, Transfermarkt 선수 id 5772, 공개 데이터셋에 없음): raw/ -> ivancordoba.json + ico.js + finals.txt (판정 근거는 judgments.md)

  python3 players/ivancordoba/build_ivancordoba.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  PAN=A(기본) 산로렌소 + 인테르 / PAN=B 인테르만 / PAN=C 처음 수집분(산로렌소 46경기 8골)
  SET="-2000-02-09:90,-1998-09-27:83,PK-1999-11-18:57" 로 쟁점을 빼고 재어 볼 수 있다(파일은 --out 폴더에만 씀).
상대 이름·Elo·라벨·대회 코드는 src/data 다른 선수 자료의 같은 경기·같은 팀·시즌 값을 그대로 쓴다. 없는 Elo는 man_ivancordoba.py의 MAN_ELO(순위 도구가 정한 값).
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
PAN = os.environ.get("PAN", "A")
SET = [t for t in os.environ.get("SET", "").split(",") if t]
TEST = PAN != "A" or bool(SET)
if TEST and OUT_DIR == HERE: sys.exit("시험(PAN·SET)은 --out으로 다른 폴더에만 씀")
exec(open(os.path.join(HERE, "man_ivancordoba.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
key = lambda t: (t.split(":")[0], int(t.split(":")[1]))
DROP_EV = {key(t[1:]) for t in SET if t[0] == "-"}; PK_OFF = {key(t[3:]) for t in SET if t.startswith("PK-")}

G = {DATE_FIX.get(g["date"], g["date"]): dict(g, date=DATE_FIX.get(g["date"], g["date"])) for g in rd("all_games.csv") if g["team"] != "Atlético Nacional"}
EVENTS = [dict(e, date=DATE_FIX.get(e["date"], e["date"])) for e in rd("all_events.csv") if e["type"] in ("goal", "pk_goal", "assist")]
RANKS = {DATE_FIX.get(r["date"], r["date"]): r for r in rd("opp_ranks.csv")}
CASLA = {r["date"]: r for r in rd("sanlorenzo_estadisticascasla.csv")}
if PAN != "C":
    for d, r in CASLA.items():   # 산로렌소: 경기별 기록 사이트의 출전 74경기로 채움
        if d not in G: G[d] = {"date": d, "comp": r["comp"], "round": "4강 2차" if d == "1999-12-07" else "", "ha": r["ha"], "team": "San Lorenzo", "opp": r["opp"], "gf": r["gf"], "ga": r["ga"], "min": r["min_match_page"], "sub_out": "", "sub_in": "", "goals": 0}
    for d, m, a, b in EV_ADD:
        EVENTS.append({"date": d, "type": "goal", "minute": m, "gf_before": a, "ga_before": b, "pk_word": "0", "scorer": ""}); G[d]["goals"] = int(G[d]["goals"]) + 1
if PAN == "B": G = {d: g for d, g in G.items() if d >= "2000"}
EVENTS = [e for e in EVENTS if e["date"] in G]
GAMES = [G[d] for d in sorted(G)]

problems, OTH = [], {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "ICO": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
MATES = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["relation"].startswith("동료"): MATES[r["other_file"][:-3].upper()].add(r["other_opponent"])
SAME = collections.defaultdict(set)          # 원자료 이름 -> 동료 자료가 쓴 이름들
for r in rd("other_players_same_games.csv"):
    if r["relation"].startswith("동료"): SAME[r["opp"]].add(r["other_opponent"])
CLUBS = [("sloico", "산로렌소", "2000-01-01", "San Lorenzo"), ("intico", "인테르", None, "Inter Milan")]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])
def cands(o): return {OPP_NAME.get(o, o)} | SAME[o]
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
CANON = {}
for o in {g["opp"] for g in GAMES}:          # 상대마다 이름 하나: 같은 날짜 동료 자료에 가장 많이 쓰인 표기
    n = collections.Counter()
    for g in GAMES:
        if g["opp"] == o: n.update(r[1] for p, r in M_BY_DATE[g["date"]] if r[1] in cands(o))
    CANON[o] = OPP_NAME.get(o) or (n.most_common(1)[0][0] if n else o)

M, META, SHARED = [], {}, 0
for g in GAMES:
    d, name = g["date"], CANON[g["opp"]]; C = cands(g["opp"])
    if g["team"] != club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    cc = collections.Counter(r[2] for p, r in M_BY_DATE[d] if r[1] in C)
    if len(cc) > 1: problems.append(("대회 코드 여럿", d, name, dict(cc)))
    try: own = comp_of(g)
    except KeyError: own = None
    comp = COMP_D.get(d) or (cc.most_common(1)[0][0] if cc else own)
    if not comp: sys.exit(f"대회 코드 없음 {d} {name} {g['comp']} {g['round']}")
    if own and own != comp: problems.append(("대회 코드", d, name, own, comp))
    if NAMES[name] < 3: problems.append(("새 이름", d, name, NAMES[name]))
    SHARED += bool(cc)
    mi = MIN_FIX.get(d, int(g["min"] or 0)) if club_of(d)[0] != "sloico" or g["min"] or d in MIN_FIX else 0
    if g["sub_out"] == "46": mi = 45
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    M.append([d, name, comp, mi]); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+?) (\d+)위"
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, str(r[12]).split(" (")[0])
        if q: LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1
def raw_label(d):
    if d in LAB_D: return LAB_D[d]
    R = RANKS[d]; ls = R["league_season"]
    if "위" in ls: return ls
    k, n = R["rank"].split("/"); return f"{ls} {k}위/{n}팀" + (" (감점 전 순위)" if ls.endswith("클라우수라 1999") and 7 < int(k) < 13 else "")
E, ELO_SRC, FIN, NOLAB = [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mi, dm = mins(str(ev["minute"])); gf, ga = int(ev["gf_before"]), int(ev["ga_before"]); goal = ev["type"] != "assist"
    if (d, mi) in DROP_EV: g["goals"] = int(g["goals"]) - goal; continue
    rl = raw_label(d); q = re.match(RX, rl.split(" (")[0]); cand = collections.Counter()
    for x in cands(g["opp"]) | {name}: cand += LAB.get((q.group(1), int(q.group(2)), x), collections.Counter())
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        lab = rl; elo = MAN_ELO.get(name + "|" + lab, 1500); src = "순위표 + 순위 도구"
        if name + "|" + lab not in MAN_ELO: NOLAB[name + "|" + lab] = d
    lab = re.split(r" \(추정", lab)[0]
    tie = TIE.get(d); pk = int(ev["type"] == "pk_goal" and (d, mi) not in PK_OFF)
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, int(comp not in ("lg", "clg", "elg", "csa") and not tie), pk, d, 0, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])] + ([tie] if tie else [])
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(g["gf"]), int(g["ga"])]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    C = cands(META[r[9]][0]["opp"])
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] in C:
                if abs(q[4] - r[4]) <= 1 and q[0] != r[0]:
                    CROSS += 1
                    if (q[2], q[4], q[5], q[6], q[11]) != (r[2], r[4], r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7] or q[3] != r[3]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
PER = [("sloico", "산로렌소", "1998~1999"), ("intico", "인테르", "2000~2012")]
ST = [(n, y, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n, y in PER]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"], g["goals"]))
exec(open(os.path.join(HERE, "note_ivancordoba.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "ico.js"), "w", encoding="utf-8").write(f"const ICO_E={J(E)};\nconst ICO_M={J(M)};\nconst ICO_NOTE={J(NOTE)};\n")
if not TEST:
    json.dump({"E": E, "M": M, "note": NOTE, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "ivancordoba.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "finals.txt"), "w").write(f'"ivancordoba":"{FINALS}"\n')
print(f"판 {PAN} {NG}경기 {NGo}골 {NA}도움 PK{sum(r[8] for r in E)} {MIN_TOT}분 · 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", len(NOLAB), NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
