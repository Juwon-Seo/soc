#!/usr/bin/env python3
"""하칸 쉬퀴르 (Hakan Şükür, Transfermarkt 선수 id 3363, 공개 데이터셋에 없음): raw/ -> sukur.json + hsu.js + finals.txt (판정 근거는 judgments.md)

  python3 players/sukur/build_sukur.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·Elo·라벨은 src/data 다른 선수 자료의 값을 그대로 쓰고, 없는 것만 man_sukur.py에서 정한다.
SET 환경 변수(예 "+2000-01-13,-1995-10-05")로 쟁점 도움을 넣거나 빼고 재어 볼 수 있다.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_sukur.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
for t in filter(None, os.environ.get("SET", "").split(",")):
    k = [x for x in list(A_NO) + list(A_YES) if x[0] == t[1:]]
    for x in k or [(t[1:].split(":")[0], int(t.split(":")[1]))]:
        if t[0] == "+": A_NO.pop(x, None)
        else: A_YES.discard(x); A_NO[x] = "시험"
if os.environ.get("G91"): FROM = "1990-07-01"      # 1990-91 시즌을 경기만 넣어 재어 볼 때
GAMES = [g for g in rd("all_games.csv") if g["date"] >= FROM and g["date"] not in UNCONF]
for d, team, opp, comp, rnd, ha, gf, ga, mi in ADD_GAMES:
    GAMES.append({"date": d, "team": team, "opp": opp, "comp": comp, "round": rnd, "ha": ha, "gf": gf, "ga": ga, "min": mi, "sub_in": "", "sub_out": "", "goals": "0", "score_real_club_opp": f"{gf}-{ga}"})
LEG2 = {}
RANKS = {r["date"]: r for r in rd("opp_ranks.csv")}
TIE = {}      # 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
for r in rd("two_leg_ties.csv"):
    (h1, s1), l2 = r["leg1"].split(" ", 1), r["leg2"]
    TIE[r["leg1_date"]] = [1, int(h1 == "H"), 0, 0, 1, 1]
    if re.fullmatch(r"\d+-\d+", s1): TIE[r["leg2_date"]] = [2, int(l2[0] == "H")] + [int(x) for x in s1.split("-")] + [1, 1]
    LEG2[r["leg1_date"]] = [int(x) for x in re.search(r"(\d+)-(\d+)", l2).groups()]
EVENTS = [e for e in rd("all_events.csv") if e["date"] >= FROM and e["type"] in ("goal", "assist", "assist_candidate")]
for e in EVENTS:
    if e["date"] in GOAL_FIX: e["minute"], e["gf_before"], e["ga_before"] = GOAL_FIX[e["date"]]; e["minute_fixed"] = e["minute"]
GAMES.sort(key=lambda g: g["date"])
problems = []
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "HSU": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
CLUBS = [("burhsu", "부르사스포르", "1992-07-01", ("Bursaspor",)), ("galhsu", "갈라타사라이", "1995-07-01", ("Galatasaray",)), ("torhsu", "토리노", "1995-10-15", ("Torino",)), ("galhsu", "갈라타사라이", "2000-07-01", ("Galatasaray",)),
         ("inthsu", "인테르", "2002-01-10", ("Inter",)), ("parhsu", "파르마", "2002-07-01", ("Parma",)), ("blbhsu", "블랙번 로버스", "2003-07-01", ("Blackburn Rovers",)), ("galhsu", "갈라타사라이", None, ("Galatasaray",))]
def season(d): return int(d[:4]) - (d[5:7] < "07")
SEAS = collections.defaultdict(collections.Counter)
for p, (e, m) in OTH.items():
    for r in m: SEAS[season(r[0])][r[1]] += 1
CANON = {"Ankaraspor": "Ankaraspor"}
def name_of(d, o):   # 상대마다 이름 하나: 같은 날짜 다른 선수 자료에 가장 많이 쓰인 표기
    if o not in CANON:
        c = OPP_NAME.get(o, o).split("|"); n = collections.Counter()
        for g in GAMES:
            if g["opp"] == o: n.update(r[1] for p, r in M_BY_DATE[g["date"]] if r[1] in c)
        CANON[o] = n.most_common(1)[0][0] if n else c[0]
    return CANON[o]
def alts(n): return {n} | {x for v in OPP_NAME.values() for x in v.split("|") if n in v.split("|")}
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])

M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = name_of(d, g["opp"])
    if g["team"] not in club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] in alts(name)}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if not NAMES[name] or NAMES[name] < 5: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = int(g["min"] or 0)
    if g["sub_out"] == "46": mi = 45      # 하프타임 교체는 45분(기존 선수와 같게)
    if g["sub_in"] == "46": mi += 1
    mi = MIN_FIX.get(d, mi)
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    if d in META: sys.exit("같은 날짜 두 경기 " + d)
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+? \d{4}(?:-\d\d)?) (\d+)위"
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, r[12])
        if q: LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1
E, EXCL, ELO_SRC, FIN, NOLAB = [], [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mt = ev["minute"] if "+" in ev["minute"] else (ev["minute_fixed"] or ev["minute"]); mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = SCORE_FIX.get((d, mi), (int(ev["gf_before"]), int(ev["ga_before"])))
    goal = ev["type"] == "goal"; why = None if goal else A_NO.get((d, mi))
    if ev["type"] == "assist_candidate" and not why and (d, mi) not in A_YES: problems.append(("판정 안 한 도움 후보", d, mi))
    R = RANKS.get(d); rl = LAB_D.get(d) or f'{R["league_season"]} {R["rank"]}위' + ("" if re.match("프리미어|리그1|세리에A|라리가|분데스리가", R["league_season"]) else "/" + re.search(r"(\d+)팀", R["note"]).group(1) + "팀")
    q = re.match(RX, rl); key = (q.group(1), int(q.group(2)), name)
    cand = sum((LAB.get((key[0], key[1], x), collections.Counter()) for x in alts(name)), collections.Counter())
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        elo, lab, src = MAN_ELO.get(d, 1500), rl, "순위표 + 순위 도구"
        if d not in MAN_ELO: NOLAB[d] = (name, rl)
    if re.match("라리가|세리에A|리그1|쉬페르리그", lab): lab = re.match(RX, lab).group(0)
    ko = ko_of(g, comp)
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko, int(goal and ev["pk_word"] == "1" and d not in PK_NO), d, 0, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])] + ([TIE[d]] if d in TIE else [])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(v) for v in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = f + ([PEN.get(d, 0)] + LEG2[d] + [PEN.get("2:" + d, 0)] if row[14:] and row[14][0] == 1 else [PEN[d]] if d in PEN else [])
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
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n in dict((c[0], c[1]) for c in CLUBS).items()]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
exec(open(os.path.join(HERE, "note_sukur.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "hsu.js"), "w", encoding="utf-8").write(f"const HSU_E={J(E)};\nconst HSU_M={J(M)};\nconst HSU_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "sukur.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"sukur":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
