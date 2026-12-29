#!/usr/bin/env python3
"""마르셀로 살라스 (Marcelo Salas, Transfermarkt 선수 id 3415, 공개 데이터셋에 없음): raw/ -> salas.json + msl.js + finals.txt (판정 근거는 judgments.md)

  python3 players/salas/build_salas.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  PAN=A(기본) 경기 단위 근거가 있는 것 전부 / PAN=B 1998년 라치오부터만 / PAN=C 리버 1기(1996~98)만 뺌
  SET="-2005-05-26:11,+1999-09-19:45,-M2005-10-23,PK-2006-06-22:34" 로 쟁점 골·도움·출전을 넣거나 빼고 재어 볼 수 있다(파일은 --out이 있을 때 그 폴더에만 씀).
Elo는 src/data 다른 선수 자료의 같은 팀·시즌 값을 그대로 쓰고, 없는 것은 man_elo.json(순위 도구가 정한 값).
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
exec(open(os.path.join(HERE, "man_salas.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
MAN_ELO = json.load(open(os.path.join(HERE, "man_elo.json"))) if os.path.exists(os.path.join(HERE, "man_elo.json")) else {}
DROP_EV, DROP_M, PK_OFF = set(), set(), set()
for t in SET:
    if t.startswith("-M"): DROP_M.add(t[2:]); continue
    k = t[3:] if t.startswith("PK-") else t[1:]; k = (k.split(":")[0], int(k.split(":")[1]))
    if t.startswith("PK-"): PK_OFF.add(k)
    elif t[0] == "-": DROP_EV.add(k)
    else: A_NO.pop(k); A_YES.add(k)
def in_pan(d): return not (PAN == "B" and d < "1998-07-01") and not (PAN == "C" and "1996-09-01" <= d < "1998-07-01")

# 경기: 수집 표 + 리버 1기(라 이스토리아 리버) + 연감에서 확인한 U칠레 경기
G = {}
for g in rd("all_games.csv"):
    d = "1997-09-04" if g["date"] == "1997-09-03" else g["date"]
    G[d] = dict(g, date=d, min=g["min"], est=0 if g["min"] else 1)
EVENTS = [dict(e, date="1997-09-04" if e["date"] == "1997-09-03" else e["date"]) for e in rd("all_events.csv") if e["type"] in ("goal", "assist", "assist_candidate", "excluded_assist")]
RIV = rd("river_1996_98_lahistoriariver.csv")
EVENTS = [e for e in EVENTS if not (e["type"] == "goal" and e["date"] in {r["date"] for r in RIV})]   # 이 날짜들의 골은 아래 자료로 바꿈
for r in RIV:
    o = G.get(r["date"], {}); rnd = r["round"] or ("Apertura" if r["date"] < "1997-02" or "1997-08-20" < r["date"] < "1998-01" else "Clausura")
    if o and [o["gf"], o["ga"]] != [r["gf"], r["ga"]]: sys.exit("스코어 다름 " + r["date"])
    n = [x for x in r["goals"].split(";") if x]
    G[r["date"]] = {"date": r["date"], "comp": r["comp"], "round": rnd, "ha": r["ha"], "team": "River Plate", "opp": r["opp"], "gf": r["gf"], "ga": r["ga"], "min": r["min"], "sub_in": "", "sub_out": "", "goals": len(n), "est": 0}
    for x in n:
        m, s = x.split(":"); EVENTS.append({"date": r["date"], "opp": r["opp"], "type": "goal", "minute": m, "minute_fixed": m, "gf_before": s.split("-")[0], "ga_before": s.split("-")[1], "pk_word": "1" if (r["date"], m) == ("1998-03-01", "49") else "0", "scorer": "Marcelo Salas"})
for r in rd("uchile_added_chuncho.csv"):
    if r["date"] in G: sys.exit("이미 있는 경기 " + r["date"])
    G[r["date"]] = dict(r, team="Universidad de Chile", min=r["min"] or "90", sub_in="", sub_out="", goals=0, est=int(r["est"]))
for d, ty, m, a, b, s in EV_ADD:
    EVENTS.append({"date": d, "opp": G[d]["opp"], "type": ty, "minute": m, "minute_fixed": m, "gf_before": a, "ga_before": b, "pk_word": "0", "scorer": s})
    if ty == "goal": G[d]["goals"] = int(G[d]["goals"]) + 1
GAMES = [G[d] for d in sorted(G) if d not in DROP_M and in_pan(d)]
OKD = {g["date"] for g in GAMES}
EVENTS = [e for e in EVENTS if e["date"] in OKD]
# 시각을 모르는 골: 두 팀 골을 각각 90분에 고르게 나눔(우리 i번째 골 = 90·i/(n+1)분), 골 전 상대 득점 = 그보다 먼저 나온 상대 골
EST, k = [], collections.Counter()
for e in EVENTS:
    if e["type"] != "goal" or e["minute"]: continue
    d = e["date"]; g = G[d]; EST.append(d)
    if d in EST_FIX: e["minute"], e["gf_before"], e["ga_before"] = EST_FIX[d]
    else:
        o = ORDER[d]; n, m = int(g["gf"]), int(g["ga"]); assert len(o) == n and o.count("S") == int(g["goals"]), d
        i = [j for j, c in enumerate(o) if c == "S"][k[d]]; k[d] += 1; t = 90 * (i + 1) / (n + 1)
        e["minute"], e["gf_before"], e["ga_before"] = str(round(t)), i, sum(90 * (j + 1) / (m + 1) < t for j in range(m))
    e["minute_fixed"] = e["minute"]; e["est"] = 1
RANKS = {r["date"]: r for r in rd("opp_ranks.csv")}
problems, OTH = [], {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "MSL": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
CLUBS = [("ucmsl", "우니베르시다드 데 칠레", "1996-09-01", "Universidad de Chile"), ("rivmsl", "리버 플레이트", "1998-07-01", "River Plate"), ("lazmsl", "라치오", "2001-07-01", "Lazio"), ("juvmsl", "유벤투스", "2003-07-01", "Juventus"),
         ("rivmsl", "리버 플레이트", "2005-08-01", "River Plate"), ("ucmsl", "우니베르시다드 데 칠레", None, "Universidad de Chile")]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])
def alts(n): return {n} | {x for v in OPP_NAME.values() for x in v.split("|") if n in v.split("|")}
def name_of(d, o):
    c = OPP_NAME.get(o, o).split("|"); n = collections.Counter(r[1] for p, r in M_BY_DATE[d] if r[1] in c)
    if n: return n.most_common(1)[0][0]
    s = collections.Counter(r[1] for dd, v in M_BY_DATE.items() if abs(int(dd[:4]) - int(d[:4])) <= 1 for p, r in v if r[1] in c)
    return s.most_common(1)[0][0] if s else c[0]

CANON = {}
for g in GAMES: CANON.setdefault((g["opp"], g["date"][:4] if "|" in OPP_NAME.get(g["opp"], "") else ""), name_of(g["date"], g["opp"]))
M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = CANON[(g["opp"], d[:4] if "|" in OPP_NAME.get(g["opp"], "") else "")]
    if g["team"] != club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] in alts(name)}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if NAMES[name] < 3: problems.append(("새 이름", d, name, NAMES[name]))
    SHARED += bool(cc)
    mi = int(g["min"] or 90)
    if g["sub_out"] == "46": mi = 45      # 하프타임 교체는 45분(기존 선수와 같게)
    mi = MIN_FIX.get(d, mi); est = g["est"] and d not in MIN_SURE
    if d == "1997-10-30": mi = 68
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    if d in META: sys.exit("같은 날짜 두 경기 " + d)
    M.append([d, name, comp, mi] + ([1] if est else [])); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+?) (\d+)위"
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, r[12].split(" (")[0])
        if q: LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1
def raw_label(d, g):
    if d in LAB_D: return LAB_D[d]
    if g["comp"] == "AR1" and d < "1998-07": s = arg_stage(d); return f"아르헨티나 1부 {s} {AR_RANK[s][g['opp']]}위/20팀"
    R = RANKS[d]; ls = R["league_season"].replace(" (아페르투라)", "")
    if "위" in ls: return ls.split(" (")[0]
    if not re.search(r"\d$|합산$|연간$|클라우수라$|아페르투라$", ls): problems.append(("시즌 표기", d, ls))
    return f'{ls} {R["rank"]}위' + next((v for k, v in sorted(SUF.items(), key=lambda x: -len(x[0])) if ls.startswith(k)), "")
E, EXCL, ELO_SRC, FIN, NOLAB = [], [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mt = str(ev["minute"] if "+" in str(ev["minute"]) else (ev["minute_fixed"] or ev["minute"]))
    mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = SCORE_FIX.get((d, mi), (int(ev["gf_before"]), int(ev["ga_before"])))
    goal = ev["type"] == "goal"; why = None if goal else A_NO.get((d, mi))
    if (d, mi) in DROP_EV: g["goals"] = int(g["goals"]) - goal; continue
    if ev["type"] in ("assist_candidate", "excluded_assist") and not why and (d, mi) not in A_YES: problems.append(("판정 안 한 도움 후보", d, mi))
    rl = raw_label(d, g); q = re.match(RX, rl.split(" (")[0]); cand = collections.Counter()
    if q:
        for x in alts(name): cand += LAB.get((q.group(1), int(q.group(2)), x), collections.Counter())
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        lab = rl; elo = MAN_ELO.get(name + "|" + lab, 1500); src = "순위표 + 순위 도구"
        if name + "|" + lab not in MAN_ELO: NOLAB[name + "|" + lab] = d
    if re.match("라리가|세리에A|리그1", lab): lab = re.match(RX, lab).group(0)
    if " — " in lab or "추정, 다른" in lab: lab = re.split(r" — | \(추정", lab)[0]
    pk = int(goal and (ev["pk_word"] == "1" or (d, mi) in PK_YES) and (d, mi) not in PK_OFF)
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko_of(g, comp), pk, d, 0, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])] + ([TIE[d]] if d in TIE else [])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(g["gf"]), int(g["ga"])]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] in alts(r[1]) and q[3] == r[3]:
                if abs(q[4] - r[4]) <= 1:
                    CROSS += 1
                    if (q[4], q[5], q[6], q[11]) != (r[4], r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT, NEST = sum(m[3] for m in M), sum(len(m) > 4 for m in M)
PER = [("ucmsl", "우니베르시다드 데 칠레", "1994~1996, 2005~2008"), ("rivmsl", "리버 플레이트", "1996~1998, 2003~2005"), ("lazmsl", "라치오", "1998~2001"), ("juvmsl", "유벤투스", "2001~2003")]
ST = [(n, y, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n, y in PER]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"], g["goals"]))
exec(open(os.path.join(HERE, "note_salas.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "msl.js"), "w", encoding="utf-8").write(f"const MSL_E={J(E)};\nconst MSL_M={J(M)};\nconst MSL_NOTE={J(NOTE)};\n")
if not TEST:
    json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "salas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "finals.txt"), "w").write(f'"salas":"{FINALS}"\n')
print(f"판 {PAN} {NG}경기 {NGo}골 {NA}도움 PK{sum(r[8] for r in E)} {MIN_TOT}분(추정 {NEST}경기) 시각 추정 골 {len(EST)} · 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", len(NOLAB), NOLAB if "--debug" in sys.argv else ""); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
