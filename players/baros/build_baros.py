#!/usr/bin/env python3
"""밀란 바로시 (Milan Baroš, 선수 id 3216): raw/ -> baros.json + mbk.js + finals.txt (판정 근거는 judgments.md)

  python3 players/baros/build_baros.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(551경기 + 손으로 더한 1경기)·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·Elo·라벨은 src/data 다른 선수 자료의 값을 그대로 쓰고,
없는 것만 man_baros.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_baros.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
GAMES = rd("all_games.csv")
for g in GAMES: g["date"] = DATE_FIX.get(g["date"], g["date"])
RANKS = {r["date"]: r for r in rd("opp_ranks.csv")}
EVENTS = [e for e in rd("all_events.csv") if e["type"] in ("goal", "assist") and e["minute"]]
for d, c, rn, ha, tm, o, gf, ga, mi in ADD_GAMES:
    GAMES.append({"date": d, "comp": c, "round": rn, "ha": ha, "team": tm, "opp": o, "score_real_club_opp": f"{gf}-{ga}", "gf": gf, "ga": ga, "min": mi, "goals": 0})
for d, o, mt, gf, ga, sc in ADD_ASSISTS:
    EVENTS.append({"date": d, "opp": o, "type": "assist", "minute": mt, "minute_fixed": mt, "gf_before": gf, "ga_before": ga, "scorer": sc})
for d, o, mt, gf, ga, pw in ADD_GOALS:
    EVENTS.append({"date": d, "opp": o, "type": "goal", "minute": mt, "minute_fixed": mt, "gf_before": gf, "ga_before": ga, "scorer": "Milan Baroš", "pk_word": pw})
    g = next(g for g in GAMES if g["date"] == d); g["goals"] = int(g["goals"]) + 1
GAMES.sort(key=lambda g: g["date"])
problems = []
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "MBK": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
CLUBS = [("banmbk", "바니크 오스트라바", "2002-01-15", ("FC Baník Ostrava",)), ("livmbk", "리버풀", "2005-08-25", ("Liverpool FC",)), ("avlmbk", "애스턴 빌라", "2007-01-22", ("Aston Villa",)),
         ("lyombk", "리옹", "2008-01-27", ("Olympique Lyon",)), ("pormbk", "포츠머스", "2008-07-01", ("Portsmouth FC",)), ("lyombk", "리옹", "2008-08-26", ("Olympique Lyon",)),
         ("galmbk", "갈라타사라이", "2013-02-01", ("Galatasaray",)), ("banmbk", "바니크 오스트라바", "2013-07-01", ("FC Baník Ostrava",)), ("antmbk", "안탈리아스포르", "2014-07-01", ("Antalyaspor",)),
         ("banmbk", "바니크 오스트라바", "2015-07-01", ("FC Baník Ostrava",)), ("mlbmbk", "믈라다 볼레슬라프", "2016-07-01", ("FK Mladá Boleslav",)), ("libmbk", "슬로반 리베레츠", "2017-07-01", ("FC Slovan Liberec",)),
         ("banmbk", "바니크 오스트라바", None, ("FC Baník Ostrava",))]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])

M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = OPP_NAME.get(g["opp"], g["opp"])
    if g["team"] not in club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] == name}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if not NAMES[name] or NAMES[name] < 5: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = MIN_FIX.get(d) or int(g["min"] or 90)
    if not 0 < mi <= 120 or (not g["min"] and d not in MIN_EST): problems.append(("분", d, mi))
    if d in META: sys.exit("같은 날짜 두 경기 " + d)
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+? \d{4}(?:-\d\d)?(?: 연간)?) (\d+)위"
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, r[12])
        if q: LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1
E, EXCL, ELO_SRC, FIN, NOLAB = [], [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mt = ev["minute"] if "+" in ev["minute"] else (ev["minute_fixed"] or ev["minute"]); mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    goal = ev["type"] == "goal"; why = None if goal else A_NO.get((d, mi))
    et = int(comp not in ("lg",) and 90 < mi and not dm or comp == "lg" and mi > 90 and not dm)
    R = RANKS.get(d) or RANK_ADD[d]; rk, _, tot = R["rank"].partition("/"); ls = R["league_season"]
    rl = LAB_D.get(d) or f"{ls} {rk}위" + ("" if re.match("분데스리가|프리미어|리그1|라리가|세리에", ls) else f"/{tot}팀") + TAIL(ls)
    q = re.match(RX, rl); key = (q.group(1), int(q.group(2)), name)
    cand = LAB.get(key, {})
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        elo, lab, src = MAN_ELO.get(d, 1500), rl, "순위표 + 순위 도구"
        if d not in MAN_ELO: NOLAB[d] = (name, rl)
    ko = ko_of(g, comp)
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko, int(goal and ev["pk_word"] == "1"), d, et, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])] + ([TIE[d]] if d in TIE else [])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(v) for v in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = FIN_FIX.get(d, f)
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if abs(q[4] - r[4]) <= 1:
                    CROSS += 1
                    if (q[4], q[5], q[6], q[11]) != (r[4], r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n in dict((c[0], c[1]) for c in CLUBS).items()]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
exec(open(os.path.join(HERE, "note_baros.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "mbk.js"), "w", encoding="utf-8").write(f"const MBK_E={J(E)};\nconst MBK_M={J(M)};\nconst MBK_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "baros.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"baros":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
