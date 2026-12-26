#!/usr/bin/env python3
"""윌프레드 은디디 (Wilfred Ndidi, 데이터셋 선수 id 274839, ESPN 187638): raw/ -> ndidi.json + wnd.js + finals.txt (판정 근거는 judgments.md)

  python3 players/ndidi/build_ndidi.py [--out <data 폴더>]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(436경기)·all_events.csv. 상대 이름·대회 코드·Elo·라벨은 기존 자료(src/data)의 값을 쓰고,
없는 것만 man_ndidi.py에서 정한다. 두 경기 합산은 raw/two_leg_ties.csv.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_ndidi.py"), encoding="utf-8").read())   # LEAGUE · OPP_NAME · COMP · NEW_LAB · NEW_ELO · A_CHECK

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = sorted(rd("all_games.csv"), key=lambda g: g["date"])
EVENTS = rd("all_events.csv")
RANK = {r["date"]: r for r in rd("opp_ranks.csv")}
problems = []

OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "WND": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
FREQ = collections.Counter(r[1] for _, m in OTH.values() for r in m)
SAME = collections.defaultdict(list)   # 같은 경기 동료·같은 상대 선수 자료
for r in rd("other_players_same_games.csv"):
    if r["relation"].startswith("같은 상대") and r["other_date"] == r["date"]: SAME[r["date"]].append(r)

CLUBS = [("gnkwnd", "헹크", "2017-01-01"), ("leiwnd", "레스터 시티", "2025-08-01"), ("beswnd", "베식타시", None)]
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; o = OPP_NAME.get(g["opp"], g["opp"])
    ss = SAME.get(d, []); SHARED += bool(ss)
    if ss: o = max({r["other_opponent"] for r in ss}, key=lambda n: FREQ[n])
    cc = {r["other_comp"] for r in ss}
    if len(cc) > 1: problems.append(("대회 코드 여럿", d, o, cc))
    if g["comp"] in LEAGUE:
        comp = "lg"
        if cc and cc != {"lg"}: problems.append(("리그 아님?", d, o, cc))
    else: comp = next(iter(cc)) if cc else COMP[d]
    if o not in FREQ: problems.append(("새 상대 이름", d, o))
    if not 0 < int(g["min"]) <= 120: problems.append(("분", d, g["min"]))
    M.append([d, o, comp, int(g["min"])]); META[d] = (g, o, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
TIE = {"2022-02-17": [1, 1, 0, 0, 0, 1], "2022-02-24": [2, 0, 4, 1, 0, 1]}   # 컨퍼런스리그 16강 진출 플레이오프 란데르스(1차전 홈 4-1, 2차전 원정 3-1, 원정 다득점 없음·연장 있음)
LEG2 = {"2022-02-17": (3, 1)}
PENS = {"2018-12-18": -1}
ET = {"2017-02-08"}   # FA컵 32강 재경기 더비전: 94분 골은 연장
E, ELO_SRC, A_STATUS, FIN = [], [], [], {}
for ev in EVENTS:
    if ev["type"] == "own": continue
    d = ev["date"]; g, name, comp = META[d]; mi, dm = mins(ev["minute"]); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    if ev["type"] == "assist":
        ok, why = A_CHECK[(d, mi)]; A_STATUS.append((d, name, ev["minute"], ev["scorer"], "넣음" if ok else "뺌", why))
        if not ok: continue
    ls = RANK[d]["league_season"]; rk = RANK[d]["rank"].split("/")[0]
    c = collections.Counter((r[2], r[12]) for e, _ in OTH.values() for r in e if r[1] == name and r[12].startswith(ls + " "))
    if d in NEW_LAB:
        if c: problems.append(("새 라벨인데 기존 값 있음", d, name, dict(c)))
        elo, lab, src = NEW_ELO.get(d, 0), NEW_LAB[d], "새 라벨"
    elif not c: problems.append(("Elo 없음", d, name, ls)); continue
    else:
        if len({k[0] for k in c}) != 1: problems.append(("Elo 값 여럿", d, name, dict(c)))
        (elo, lab), _ = c.most_common(1)[0]; src = "기존 값"
    if not re.match(re.escape(ls) + " " + rk + "위", lab): problems.append(("순위 다름", d, name, lab, RANK[d]["rank"]))
    ko = 1 if comp not in ("lg", "elg") and d not in TIE else 0
    et = 1 if d in ET and mi > 90 else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, int(ev["pk"]), d, et, dm, lab, 0 if ev["type"] == "goal" else ev["scorer"]]
    if d in TIE: row.append(TIE[d])
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = [int(g["gf"]), int(g["ga"])]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if d in LEG2: f += [0, *LEG2[d], 0]
    if d in PENS: f += [PENS[d]]
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))

CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if q[4] == r[4] and q[0] != r[0]:
                    CROSS += 1
                    if (q[5], q[6], q[10], q[11], q[14:]) != (r[5], r[6], r[10], r[11], r[14:]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))

NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E), sum(m[3] for m in M if club_of(m[0]) == k)) for k, n, _ in CLUBS]
NTIE = sum(len(r) > 14 for r in E)
EXTRA = sum(g["in_dataset"] == "0" for g in GAMES)
exec(open(os.path.join(HERE, "note_ndidi.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "wnd.js"), "w", encoding="utf-8").write(f"const WND_E={J(E)};\nconst WND_M={J(M)};\nconst WND_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "ndidi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"ndidi":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 데이터셋 밖 {EXTRA} · 합산 {NTIE}행 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print(FINALS)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
    print(sorted({m[1] for m in M}))
