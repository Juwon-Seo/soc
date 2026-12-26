#!/usr/bin/env python3
"""라자 나잉골란 (Radja Nainggolan, 데이터셋 선수 id 41982): raw/ -> nainggolan.json + RNG(rng.js) + finals.txt (판정 근거는 judgments.md)

  python3 players/nainggolan/build_nainggolan.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv·all_events.csv에 man_nainggolan.py에서 정한 것을 더한 것, 상대 순위는 raw/opp_ranks.csv.
상대 이름·대회 코드·Elo·라벨은 src/data 다른 선수 자료의 값을 그대로 쓰고, 없는 것만 man_nainggolan.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_nainggolan.py"), encoding="utf-8").read())

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = rd("all_games.csv") + EXTRA_GAMES
RANKS = {(r["date"], r["opponent"]): r for r in rd("opp_ranks.csv")}
def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
EVENTS = [e for e in rd("all_events.csv") + EXTRA_EVENTS if e["type"] in ("goal", "assist") or (e["date"], int(e["minute"])) in A_CAND_OK]
for x in GAMES + EVENTS: x["d"] = x["date"]
for g in GAMES: g["f"] = [int(v) for v in g["score_real_club_opp"].split("-")]
GAMES.sort(key=lambda g: g["d"])
problems = []

OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "RNG": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
STOP = {"fc", "sc", "sv", "vfb", "vfl", "tsg", "bk", "sk", "cp", "united", "city", "boruss", "bsc", "de", "real", "union", "utd", "ii", "fk", "rb", "kv", "rs", "sporti", "sport", "associ", "societ", "royal", "s", "e", "ac", "as", "us", "ss", "uc", "acf", "ssc", "calcio", "club", "p", "a", "footba", "racing", "jong", "k", "ksc", "patro", "maasme"}
def words(n):
    n = unicodedata.normalize("NFKD", n.replace("ß", "ss").replace("ø", "o")).encode("ascii", "ignore").decode().lower()
    return {w[:6] for w in re.sub(r"[^a-z ]", " ", n).split()} - STOP
def same(a, b): return a == b or bool(words(a) & words(b))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)

CLUBS = [("pianai", "피아첸차", "2010-02-01"), ("cagnai", "칼리아리", "2014-01-07"), ("romnai", "로마", "2018-07-01"), ("intnai", "인테르", "2019-08-01"), ("cagnai", "칼리아리", "2020-09-01"),
         ("intnai", "인테르", "2021-01-01"), ("cagnai", "칼리아리", "2021-07-01"), ("antnai", "앤트워프", "2023-01-20"), ("spanai", "SPAL", "2023-12-01"), ("bhanai", "바양카라", "2025-01-01"),
         ("loknai", "로케런", "2026-01-01"), ("patnai", "파트로 에이스던", None)]
TEAM = {"pianai": "Piacenza FC", "cagnai": "Cagliari Calcio", "romnai": "Associazione Sportiva Roma", "intnai": "Inter Milan", "antnai": "Royal Antwerp FC", "spanai": "SPAL",
        "bhanai": "Bhayangkara Presisi Indonesia FC", "loknai": "KSC Lokeren", "patnai": "Patro Eisden Maasmechelen"}
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

M, META, SHARED, RENAMED = [], {}, 0, collections.defaultdict(list)
for g in GAMES:
    d, o0 = g["d"], OPP_NAME.get(g["opp"], g["opp"])
    if TEAM[club_of(d)] != g["team"]: problems.append(("클럽 구간", d, g["team"]))
    c = collections.Counter(r[1] for p, r in M_BY_DATE[d] if same(r[1], o0) and not same(r[1], g["team"]))
    if NAMES[o0]: c = collections.Counter({o0: c[o0]}) if o0 in c else collections.Counter()
    cc = collections.Counter(r[2] for p, r in M_BY_DATE[d] if r[1] in c)
    comp = comp_of(g)
    if cc and set(cc) != {comp}: problems.append(("대회 코드", d, o0, comp, dict(cc)))
    name = c.most_common(1)[0][0] if c else o0
    if not NAMES[name]: problems.append(("새 이름", d, name))
    if name != g["opp"]: RENAMED[(g["opp"], name)].append(d)
    SHARED += bool(cc)
    mi = MIN.get(d) or int(g["min"] or 90)
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    M.append([d, name, comp, mi] + ([1] if d in MIN or not g["min"] else [])); META[d] = (g, name, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(r"(.+? \d{4}(?:-\d\d)?) (\d+)위", r[12])
        if q: LAB[(q.group(1), int(q.group(2)))][(r[2], r[12], r[1])] += 1
E, EXCL, ELO_SRC, A_STATUS, FIN = [], [], [], [], {}
NOLAB = {}
def mklab(R):   # 기존 라벨이 없는 상대의 라벨(형식은 순위 도구 기준)
    ls, rk = R["league_season"], R["rank"]
    a, b = rk.split("/"); fx = RANK_FIX.get((ls, R["opponent"])); t = next((t for p, t in LAB_FMT.items() if ls.startswith(p)), "")
    if fx: a = str(fx); t = "감점 전 순위" + (", " + t if t else "")
    big = re.match(r"(세리에A|세리에B|라리가|프리미어리그|분데스리가|리그1) ", ls)
    return f"{ls} {a}위" + ("" if big and not ls.startswith("세리에B") else f"/{b}팀") + (f" ({t})" if t else "")
for ev in EVENTS:
    d = ev["d"]; g, name, comp = META[d]; mt = ev["minute_fixed"] or ev["minute"]
    mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = int(ev["gf_before"]), int(ev["ga_before"]); why = None
    if ev["type"] != "goal":
        why = A_NO.get((d, mi)); A_STATUS.append((d, name, dm or mi, ev["scorer"], "뺌: " + why if why else "넣음"))
    R = RANKS.get((d, ev["opp"])) or RANKS.get((d, name)); key = (R["league_season"], RANK_FIX.get((R["league_season"], R["opponent"])) or int(R["rank"].split("/")[0]))
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and r[1] == name)
    src = "같은 경기 다른 선수 자료"
    if not cand:
        cand = collections.Counter()
        for (v, l, n), k in LAB[key].items():
            if same(n, name): cand[(v, l)] += k
        src = "같은 팀·시즌 라벨의 기존 값"
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = cand.most_common(1)[0][0]
    else:
        lab = mklab(R); src = "순위표 + 순위 도구"
        if (name, lab) in MAN_ELO: elo = MAN_ELO[(name, lab)]
        else: elo = 1500; NOLAB[(name, lab)] = d
    if not re.search(r" %d위" % key[1], lab) and d not in RANK_OK: problems.append(("순위 다름", d, name, lab, R["rank"]))
    ko = 1 if comp in ("dc", "dk", "dsf", "df") and d not in TIE else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, int(ev["pk_word"] or 0), d, 0, dm, lab, 0 if ev["type"] == "goal" else SCORER.get(ev["scorer"], ev["scorer"])]
    if d in TIE: row.append(TIE[d])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = list(g["f"])
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    FIN[d] = f + FIN_X.get(d, [])
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[1] == r[1] and q[3] == r[3]:
                if abs(q[4] - r[4]) <= 1 and (q[5], q[6]) == (r[5], r[6]):
                    CROSS += 1
                    if (q[4], q[11]) != (r[4], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
                if q[4] == r[4] and (q[5], q[6]) != (r[5], r[6]): problems.append(("같은 분 스코어 다름", p, q, r))

NG, NGo, NA, NPK = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E), sum(r[8] for r in E)
MIN_TOT = sum(m[3] for m in M)
ST = [(n, sum(club_of(m[0]) == k for m in M), sum(r[0] == "g" and club_of(r[9]) == k for r in E), sum(r[0] == "a" and club_of(r[9]) == k for r in E)) for k, n in dict((k, n) for k, n, _ in CLUBS).items()]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["d"] for r in E) != int(g["goals"]): problems.append(("골 수", g["d"]))
exec(open(os.path.join(HERE, "note_nainggolan.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "rng.js"), "w", encoding="utf-8").write(f"const RNG_E={J(E)};\nconst RNG_M={J(M)};\nconst RNG_NOTE={J(NOTE)};\n")
if "--out" not in sys.argv:
    json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "nainggolan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "finals.txt"), "w").write(f'"nainggolan":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("Elo 미정", len(NOLAB), NOLAB); print("새 이름", sorted({p[2] for p in problems if p[0] == "새 이름"})); problems = [p for p in problems if p[0] != "새 이름"]
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for x in ELO_SRC: print(x)
    for x in A_STATUS: print(x)
    for k, v in RENAMED.items(): print(k, v)
