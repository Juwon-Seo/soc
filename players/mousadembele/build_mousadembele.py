#!/usr/bin/env python3
"""무사 뎀벨레 (Mousa Dembélé, 1987년생 벨기에, 데이터셋 선수 id 19368): raw/ -> mousadembele.json + mde.js + finals.txt (판정 근거는 judgments.md)

  python3 players/mousadembele/build_mousadembele.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(589경기)·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·Elo·라벨은 src/data 다른 선수 자료의 값을 그대로 쓰고,
없는 것만 man_mousadembele.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_mousadembele.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
GAMES = rd("all_games.csv"); RANKS = {r["date"]: r for r in rd("opp_ranks.csv")}
EVENTS = [e for e in rd("all_events.csv") if e["type"] == "goal" or (e["type"] == "assist" and e["date"] not in A_SET and e["date"] not in A_DROP)]
for d, c, rn, ha, t, o, gf, ga, mi, gl in ADD_GAMES:
    GAMES.append({"date": d, "comp": c, "round": rn, "ha": ha, "team": t, "opp": o, "score_real_club_opp": f"{gf}-{ga}", "gf": gf, "ga": ga, "min": mi, "goals": gl})
for ty, d, o, mt, gf, ga, sc in ADD_EVENTS:
    EVENTS.append({"date": d, "opp": o, "type": ty, "minute": mt, "minute_fixed": mt, "comp": "", "gf_before": gf, "ga_before": ga, "scorer": sc, "pk_word": "0"})
for d, (mt, gf, ga, sc) in A_SET.items():   # 도움 표시가 경기 단위뿐이라 골을 정해 넣은 도움
    EVENTS.append({"date": d, "opp": "", "type": "assist", "minute": mt, "minute_fixed": mt, "gf_before": gf, "ga_before": ga, "scorer": sc, "pk_word": "0"})
for e in EVENTS:
    if (e["date"], e["type"]) in SCORE_SET: e["gf_before"], e["ga_before"] = SCORE_SET[(e["date"], e["type"])]
GAMES.sort(key=lambda g: g["date"])
problems = []
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "MDE": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
CLUBS = [("germde", "제르미날 베이르스호트", "2005-07-01", ("Germinal Beerschot",)), ("wilmde", "빌럼 II", "2006-07-01", ("Willem II",)), ("azmde", "AZ", "2010-07-01", ("AZ",)), ("fulmde", "풀럼", "2012-08-30", ("Fulham FC",)),
         ("totmde", "토트넘 홋스퍼", "2019-01-20", ("Tottenham Hotspur",)), ("gzrmde", "광저우 푸리·광저우 시티", None, ("Guangzhou R&F", "Guangzhou City"))]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])

M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = OPP_D.get(d) or OPP_NAME.get(g["opp"], g["opp"])
    if g["team"] not in club_of(d)[3]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] == name}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if not NAMES[name]: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = MIN_FIX.get(d) or max(1, int(g["min"] or 90))   # 추가시간에 들어간 경기(0분)는 기존 선수처럼 1분
    if not 0 < mi <= 120 or (not g["min"] and d not in MIN_EST and d not in MIN_OK): problems.append(("분", d, mi))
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
    d = ev["date"]; g, name, comp = META[d]; mt = ev["minute_fixed"] or ev["minute"]; mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    goal = ev["type"] == "goal"; why = None if goal else A_NO.get((d, mi))
    rl = LAB_D.get(d) or f'{RANKS[d]["league_season"]} {RANKS[d]["rank"].split("/")[0]}위/{RANKS[d]["rank"].split("/")[1]}팀'
    q = re.match(RX, rl); key = (q.group(1), int(q.group(2)), name) if q else None   # 순위 없음 라벨
    cand = LAB.get(key, {})
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        elo, lab, src = MAN_ELO.get(d, 1500), rl, "순위표 + 순위 도구"
        if d not in MAN_ELO: NOLAB[d] = (name, rl)
    ko = 1 if comp in ("dc", "dk", "dsf", "df") else 0
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko, 1 if goal and ev["pk_word"] not in ("", "0") else 0, d, 1 if (d, mi) in ET else 0, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])]
    if d in TIE: row.append(TIE[d])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = FIN_FIX.get(d) or [int(v) for v in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if d in TIE_L2: f = f + [0] + TIE_L2[d]
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3] and not (r[9] == "2007-12-26" and q[8]):  # 셰우첸코 45+5분 PK 골은 다른 골
                if abs(q[4] - r[4]) <= 1:
                    CROSS += 1
                    if (q[4], q[5], q[6], q[11]) != (r[4], r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n, _, _ in CLUBS]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"]): problems.append(("골 수", g["date"]))
exec(open(os.path.join(HERE, "note_mousadembele.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "mde.js"), "w", encoding="utf-8").write(f"const MDE_E={J(E)};\nconst MDE_M={J(M)};\nconst MDE_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "mousadembele.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"mousadembele":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
