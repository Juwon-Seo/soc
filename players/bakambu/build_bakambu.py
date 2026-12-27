#!/usr/bin/env python3
"""세드리크 바캄부 (Cédric Bakambu, 데이터셋 선수 id 127048): raw/ -> bakambu.json + bkb.js + finals.txt (판정 근거는 judgments.md)

  python3 players/bakambu/build_bakambu.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(499경기)·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·대회 코드·Elo·라벨은 src/data 다른 선수 자료의 값을
그대로 쓰고, 없는 것만 man_bakambu.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_bakambu.py"), encoding="utf-8").read())

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = rd("all_games.csv"); EVENTS = rd("all_events.csv"); RANKS = {(r["date"], r["opponent"]): r for r in rd("opp_ranks.csv")}
for x in GAMES + EVENTS: x["d"] = x["date"]
for e in EVENTS:   # 표시할 시각: 추가시간은 45+x·90+x
    q = re.search(r"추가시간 (\d+\+\d+)", e["minute_note"])
    e["minute_fixed"] = MIN_TXT.get((e["d"], e["minute"])) or (e["minute"] if "+" in e["minute"] else q.group(1) if q else e["minute"])
for g in GAMES: g["f"] = [int(v) for v in g["score_real_club_opp"].split("-")]
for e in EVENTS:
    if e["type"] == "cand_goal" and (e["d"], e["minute"]) in GOAL_OK: e["type"] = "goal"
EVENTS = [e for e in EVENTS if not e["type"].startswith("cand")]
GAMES.sort(key=lambda g: g["d"])
problems = []
M_AMBIG = set()

OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "BKB": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
def words(n):
    n = unicodedata.normalize("NFKD", n.replace("ß", "ss").replace("ø", "o")).encode("ascii", "ignore").decode().lower()
    return {w[:6] for w in re.sub(r"[^a-z ]", " ", n).split()} - {"fc", "sc", "sv", "vfb", "vfl", "tsg", "bk", "sk", "cp", "united", "city", "boruss", "bsc", "de", "real", "osaka", "eintra", "union", "rotter", "utd", "arnhem"[:6], "den", "ii", "fk"}
def same(a, b): return a == b or bool(words(a) & words(b))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)

CLUBS = [("socbkb", "소쇼", "2014-07-01"), ("busbkb", "부르사스포르", "2015-08-15"), ("vilbkb", "비야레알", "2018-01-15"), ("bjgbkb", "베이징 궈안", "2022-01-01"), ("ombkb", "마르세유", "2022-09-02"), ("olybkb", "올림피아코스", "2023-07-15"), ("galbkb", "갈라타사라이", "2024-01-15"), ("betbkb", "베티스", "2026-07-01"), ("sdbkb", "샌디에이고 FC", None)]
TEAM = {"socbkb": "FC Sochaux-Montbéliard", "busbkb": "Bursaspor", "vilbkb": "Villarreal CF", "bjgbkb": "Beijing Guoan", "ombkb": "Olympique Marseille", "olybkb": "Olympiakos Syndesmos Filathlon Peiraios", "galbkb": "Galatasaray", "betbkb": "Real Betis Balompié", "sdbkb": "San Diego FC"}
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

M, META, SHARED = [], {}, 0
for g in GAMES:
    d, o0 = g["d"], OPP_D.get(g["d"]) or OPP_NAME.get(g["opp"], g["opp"])
    if TEAM[club_of(d)] != g["team"]: problems.append(("클럽 구간", d, g["team"]))
    c = collections.Counter(r[1] for p, r in M_BY_DATE[d] if r[1] == o0)
    if o0 in c or g["comp"] in QCOMP: c = collections.Counter({o0: c[o0]} if c[o0] else {})
    c = collections.Counter({k: v for k, v in c.items() if k not in M_AMBIG})
    cc = collections.Counter(r[2] for p, r in M_BY_DATE[d] if r[1] in c)
    comp = comp_of(g)
    if cc and set(cc) != {comp}: problems.append(("대회 코드", d, o0, comp, dict(cc)))
    name = c.most_common(1)[0][0] if c else o0
    if not NAMES[name]: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = int(g["min"])
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(r"(.+? \d{4}(?:-\d\d)?)(?: 연간)? (\d+)위", r[12])
        if q: LAB[(q.group(1), int(q.group(2)))][(r[2], r[12], r[1])] += 1
E, ELO_SRC, A_STATUS, FIN = [], [], [], {}
for ev in EVENTS:
    d = ev["d"]; g, name, comp = META[d]; mi, dm = mins(ev["minute_fixed"] or ev["minute"]); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    if ev["type"] == "assist":
        why = A_NO.get((d, mi)); A_STATUS.append((d, name, dm or mi, ev["scorer"], "뺌: " + why if why else "넣음"))
        if why: continue
    R = RANKS.get((ev["date"], ev["opp"]), {"league_season": "", "rank": ""}); key = ((re.match(r".+? \d{4}(?:-\d\d)?", R["league_season"]) or re.match("", "")).group(0), int((re.match(r"\d+", R["rank"]) or re.match("0", "0")).group(0)))
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and r[1] == name)
    src = "같은 경기 다른 선수 자료"
    if not cand and key[0]:   # 같은 팀·시즌의 기존 라벨
        cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[12].startswith(key[0] + " ") and r[1] == name); src = "같은 팀·시즌 라벨의 기존 값"
    if not cand:
        cand = collections.Counter()
        for (v, l, n), k in LAB[key].items():
            if n == name or (g["comp"] not in QCOMP and same(n, name)): cand[(v, l)] += k
        src = "같은 팀·시즌 라벨의 기존 값"
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if d in MAN_ELO or not cand: 
        if d not in MAN_ELO: problems.append(("라벨 없음", d, name, R["league_season"], R["rank"], [x for x in LAB[key]][:3])); elo, lab = 1500, R["league_season"] + " " + R["rank"]
        else: elo, lab = MAN_ELO[d]
        src = "순위표 + 순위 도구"
    else: elo, lab = cand.most_common(1)[0][0]
    if d not in MAN_ELO and "2026-27" not in key[0] and not re.search(r" %d위" % key[1], lab): problems.append(("순위 다름", d, lab, R["rank"]))
    ko = 1 if d not in TIE and (comp in ("dc", "dk", "dsf", "df") and not GROUP(g)) else 0; pk = int(ev["pk_word"] if ev["type"] == "goal" else 0)
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, pk, d, 1 if mi > 90 and not dm else 0, dm, lab, 0 if ev["type"] == "goal" else SCORER.get(ev["scorer"], ev["scorer"])]
    if d in TIE: row.append(TIE[d])
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = list(g["f"])
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if d in TIE_L2: f += [0] + TIE_L2[d]
    if d in PENS: f += [PENS[d]]
    FIN[d] = f
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if q[4] == r[4]:
                    CROSS += 1
                    if (q[5], q[6], q[11]) != (r[5], r[6], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))

NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E)) for k, n in dict((k, n) for k, n, _ in CLUBS).items()]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["d"] for r in E) != int(g["goals"]) + (g["d"] == "2017-03-04"): problems.append(("골 수", g["d"]))
exec(open(os.path.join(HERE, "note_bakambu.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "bkb.js"), "w", encoding="utf-8").write(f"const BKB_E={J(E)};\nconst BKB_M={J(M)};\nconst BKB_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "bakambu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"bakambu":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for x in ELO_SRC: print(x)
    for x in A_STATUS: print(x)
