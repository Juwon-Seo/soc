#!/usr/bin/env python3
"""스티븐 아피아 (Stephen Appiah, 선수 id 5975): raw/ -> appiah.json + sap.js + finals.txt (판정 근거는 judgments.md)

  python3 players/appiah/build_appiah.py [--out <data 폴더>] [--debug] [--drop 날짜:분,…] [--add …]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(299)+ADD_GAMES·all_events.csv, 상대 순위는 raw/opp_ranks.csv(경기별). 상대 이름·Elo·라벨은 src/data 다른 선수 자료의 값을
그대로 쓰고, 없는 것만 man_appiah.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_appiah.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
GAMES = rd("all_games.csv") + ADD_GAMES
RANKS = {r["date"]: r["league_label"] for r in rd("opp_ranks.csv")}
EVENTS = [e for e in rd("all_events.csv") if e["type"] in ("goal", "assist") or (e["date"], e["minute"]) in YES]
for e in EVENTS:
    if e["type"] != "goal": e["type"] = "assist"
for e in EVENTS:
    if (e["date"], e["minute"]) in SCORE_FIX: e["gf_before"], e["ga_before"] = SCORE_FIX[(e["date"], e["minute"])]
for d, o, mt, gf, ga, sc in ADD_ASSISTS:
    EVENTS.append({"date": d, "opp": o, "type": "assist", "minute": mt, "gf_before": gf, "ga_before": ga, "scorer": sc, "flags": "", "description": ""})
EVENTS = [e for e in EVENTS if (e["date"], e["minute"]) not in NOT_GOAL]
DROP = set(sys.argv[sys.argv.index("--drop") + 1].split(",")) if "--drop" in sys.argv else set()   # 측정용: 날짜:분
FORCE = set(sys.argv[sys.argv.index("--add") + 1].split(",")) if "--add" in sys.argv else set()
EVENTS = [e for e in EVENTS if e["type"] == "goal" or e["date"] + ":" + e["minute"] not in DROP]
for x in RANKS_DATE: RANKS.setdefault(x, RANKS.get(RANKS_DATE[x], ""))
for g in GAMES + EVENTS: g["date"] = DATE_FIX.get(g["date"], g["date"])
GAMES.sort(key=lambda g: g["date"])
problems = []
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "SAP": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
TEAMS = {"udisap": ["Udinese Calcio"], "parsap": ["Parma Calcio 1913"], "bresap": ["Brescia Calcio"], "juvsap": ["Juventus"], "fensap": ["Fenerbahçe"], "bolsap": ["Bologna FC 1909"], "cessap": ["AC Cesena"], "vojsap": ["FK Vojvodina"]}
CLUBS = [(c["key"], c["name"], c["until"], TEAMS[c["key"]]) for c in json.load(open(os.path.join(HERE, "integration.json"), encoding="utf-8"))["clubs"]]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])

M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = OPP_NAME.get(g["opp"], g["opp"])
    if g["team"] not in club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] == name}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if not NAMES[name] or NAMES[name] < 5: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = MIN_FIX.get(d) or int(g["min"] or (90 if d in MIN_EST else 0))
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    if d in META: sys.exit("같은 날짜 두 경기 " + d)
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+? \d{4}(?:-\d\d)?(?: 합산| 연간)?) (\d+)위"
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, r[12])
        if q: LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1
E, EXCL, ELO_SRC, FIN, NOLAB = [], [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mt = MINUTE_FIX.get((d, ev["minute"])) or (ev.get("minute_note", "") if re.fullmatch(r"\d+\+\d+", ev.get("minute_note", "")) else ev.get("minute_fixed") or ev["minute"]); mi, dm = mins(mt)
    gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    goal = ev["type"] == "goal"; why = None if goal else (None if f"{d}:{mi}" in FORCE else A_NO.get((d, mi)))
    if not goal and ev["type"] != "assist" and not why : problems.append(("판정 없음", d, mi, ev["type"]))
    rl = LAB_D.get(d) or RANKS.get(d, "")
    q = re.match(RX, rl) or re.match(r"(.+?) (순)위 없음", rl)
    key = (q.group(1), int(q.group(2)), name) if q and q.group(2).isdigit() else None
    same = collections.Counter((r[2], r[12]) for e, _ in OTH.values() for r in e if r[9] == d and r[1] == name and r[12])   # 같은 경기 행이 먼저
    cand = same or LAB.get(key, {})
    if not key and not cand:   # 순위 없음 라벨
        cand = collections.Counter((r[2], r[12]) for e, _ in OTH.values() for r in e if r[1] == name and r[12] and r[12].split(" (")[0] == rl.split(" (")[0])
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        elo, lab, src = MAN_ELO.get(d, 1500), rl, "순위표 + 순위 도구"
        if d not in MAN_ELO: NOLAB[d] = (name, rl)
    et = int(comp != "lg" and 90 < mi and not dm)
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko_of(g, comp), int(goal and ev.get("pk_word") == "1"), d, et, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])] + ([TIE[d]] if d in TIE else [])
    if why: EXCL.append(row + [why]); continue
    if (row[7] == 0 and comp not in ("lg", "clg", "elg")) != (d in TIE and comp != "lg"): problems.append(("합산 정보", d))
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(g["gf"]), int(g["ga"])]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = FIN_FIX.get(d, f)
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if abs(q[4] - r[4]) <= 1 and q[5] == r[5] and (q[0] == r[0] == "a" or r[0] == "g" and q[0] == "a" and "Appiah" in str(q[13]) or r[0] == "a" and q[0] == "g"):
                    CROSS += 1
                    if (q[4], q[5], q[6], q[11]) != (r[4], r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if (q[14:] or [0]) != (r[14:] or [0]) or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n in dict((c[0], c[1]) for c in CLUBS).items()]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"] or 0): problems.append(("골 수", g["date"], g["goals"]))
exec(open(os.path.join(HERE, "note_appiah.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "sap.js"), "w", encoding="utf-8").write(f"const SAP_E={J(E)};\nconst SAP_M={J(M)};\nconst SAP_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "appiah.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"appiah":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
