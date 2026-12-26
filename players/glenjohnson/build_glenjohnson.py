#!/usr/bin/env python3
"""글렌 존슨 (Glen Johnson, 데이터셋 선수 id 3881): raw/ -> glenjohnson.json + gjn.js + finals.txt (판정 근거는 judgments.md)

  python3 players/glenjohnson/build_glenjohnson.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(460경기)·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·대회 코드·Elo·라벨은 src/data 다른 선수 자료의 값을
그대로 쓰고, 없는 것만 man_glenjohnson.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_glenjohnson.py"), encoding="utf-8").read())

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))
GAMES = rd("all_games.csv"); EVENTS = rd("all_events.csv"); RANKS = {(r["date"], r["opponent"]): r for r in rd("opp_ranks.csv")}
EVENTS = [e for e in EVENTS + EXTRA_EVENTS if e["type"] in ("goal", "assist")]   # 본인 자책골·핸드볼(상대 PK) 표시는 기록 아님
RANKS.update({k: {"league_season": v[0], "rank": v[1]} for k, v in EXTRA_RANKS.items()})
for x in GAMES + EVENTS: x["d"] = x["date"]
for g in GAMES: g["f"] = [int(v) for v in g["score_real_club_opp"].split("-")]
GAMES.sort(key=lambda g: g["d"])
problems = []

OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "GJN": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
def words(n):
    n = unicodedata.normalize("NFKD", n.replace("ß", "ss").replace("ø", "o")).encode("ascii", "ignore").decode().lower()
    return {w[:6] for w in re.sub(r"[^a-z ]", " ", n).split()} - {"fc", "sc", "sv", "vfb", "vfl", "tsg", "bk", "sk", "cp", "united", "city", "boruss", "bsc", "de", "real", "osaka", "union", "utd", "ii", "fk", "olympi", "rb", "sydney", "melbou", "stade", "al", "tokyo", "red", "rb", "west", "yokoha", "shangh", "marino", "de", "futebo", "clube", "club", "e", "sport", "associ", "s"}
def same(a, b): return a == b or bool(words(a) & words(b))
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)

CLUBS = [("mwlgjn", "밀월", "2003-01-01"), ("whugjn", "웨스트햄 유나이티드", "2003-07-15"), ("chegjn", "첼시", "2006-07-12"), ("porgjn", "포츠머스", "2007-07-01"), ("chegjn", "첼시", "2007-08-31"), ("porgjn", "포츠머스", "2009-06-26"), ("livgjn", "리버풀", "2015-07-12"), ("stkgjn", "스토크 시티", None)]
TEAM = {"mwlgjn": "Millwall FC", "whugjn": "West Ham United", "chegjn": "Chelsea FC", "porgjn": "Portsmouth FC", "livgjn": "Liverpool FC", "stkgjn": "Stoke City"}
def club_of(d): return next(k for k, _, u in CLUBS if u is None or d < u)

M, META, SHARED, RENAMED = [], {}, 0, collections.defaultdict(list)
for g in GAMES:
    d, o0 = g["d"], OPP_NAME.get(g["opp"], g["opp"])
    if TEAM[club_of(d)] != g["team"]: problems.append(("클럽 구간", d, g["team"]))
    c = collections.Counter(r[1] for p, r in M_BY_DATE[d] if same(r[1], o0) and r[1] != g["team"])
    if o0 in c: c = collections.Counter({o0: c[o0]})
    cc = collections.Counter(r[2] for p, r in M_BY_DATE[d] if r[1] in c)
    comp = "lg" if g["comp"] in LEAGUE else COMP_D.get(d) or COMP.get((g["comp"], g["round"])) or COMP[(g["comp"], "*")]
    if cc and set(cc) != {comp}: problems.append(("대회 코드", d, o0, comp, dict(cc)))
    name = o0 if NAMES[o0] or not c else c.most_common(1)[0][0]
    if not NAMES[name]: problems.append(("새 이름", d, name))
    if name != g["opp"]: RENAMED[(g["opp"], name)].append(d)
    SHARED += bool(cc)
    mi = MIN.get(d) or int(g["min"])
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)
if len(META) != len(M): sys.exit("같은 날짜 두 경기")

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
LAB = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(r"(J1 백년구상 리그 \d{4} [동서]부|.+? \d{4}(?:-\d\d)?)(?: 연간)? (\d+)위", r[12])
        if q: LAB[(q.group(1), int(q.group(2)))][(r[2], r[12], r[1])] += 1
E, EXCL, ELO_SRC, A_STATUS, FIN = [], [], [], [], {}
def mklab(R):   # 기존 라벨이 없는 상대의 라벨(형식은 순위 도구 기준)
    ls, rk = R["league_season"], R["rank"]
    if not rk: return LAB_FMT[ls]
    m = re.match(r"(.+?\d{4}(?:-\d\d)?(?: [동서]부)?)(?: \((.+)\))?$", ls); a, b = rk.split("/"); base = LAB_NAME.get(m.group(1), m.group(1)); return f"{base} {a}위/{b}팀" + next((f" ({t})" for p, t in LAB_FMT.items() if base.startswith(p)), "")
for ev in EVENTS:
    d = ev["d"]; g, name, comp = META[d]; mt = ev["minute_fixed"] or ev["minute"]; mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    why = None
    if ev["type"] == "assist":
        why = A_NO.get((d, mi)); A_STATUS.append((d, name, dm or mi, ev["scorer"], "뺌: " + why if why else "넣음"))
    R = RANKS[(ev["date"], ev["opp"])]; key = (re.match(r"(?:J1 백년구상 리그 \d{4} [동서]부|.+? \d{4}(?:-\d\d)?|.+)", R["league_season"]).group(0), int((R["rank"] or "0").split("/")[0]))
    cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[9] == d and r[1] == name)
    src = "같은 경기 다른 선수 자료"
    if not cand and "2026-27" in key[0]:   # 진행 중 시즌은 같은 팀의 기존 라벨
        cand = collections.Counter((r[2], r[12]) for p, (e, _) in OTH.items() for r in e if r[12].startswith(key[0]) and r[1] == name); src = "같은 팀·시즌 라벨의 기존 값"
    if not cand:
        cand = collections.Counter()
        for (v, l, n), k in LAB[key].items():
            if same(n, name): cand[(v, l)] += k
        src = "같은 팀·시즌 라벨의 기존 값"
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if d in MAN_ELO or not cand: 
        if d not in MAN_ELO: problems.append(("라벨 없음", d, name, R["league_season"], R["rank"], [x for x in LAB[key]][:3])); elo, lab = 1500, mklab(R)
        else: elo, lab = MAN_ELO[d]
        src = "순위표 + 순위 도구"
    else: elo, lab = cand.most_common(1)[0][0]
    if "2026-27" not in key[0] and key[1] and not re.search(r" %d위" % key[1], lab) and d not in RANK_OK: problems.append(("순위 다름", d, lab, R["rank"]))
    ko = 1 if (comp in ("dc", "dk", "dsf", "df", "cwc", "mlp", "mlpsf", "mlpf") or d in KO1) and d not in KO0 and d not in TIE else 0
    row = ["g" if ev["type"] == "goal" else "a", name, elo, comp, mi, gf, ga, ko, 0 if (d, mi) in PK_NO else int(ev.get("pk_word") or 0), d, 1 if mi > 95 and int(g["min"]) > 90 or d in ET else 0, dm, lab, 0 if ev["type"] == "goal" else ev["scorer"]]
    if d in TIE: row.append(TIE[d])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = list(g["f"])
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    f += FIN_X.get(d, [])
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
    if sum(r[0] == "g" and r[9] == g["d"] for r in E) != int(g["goals"]): problems.append(("골 수", g["d"]))
exec(open(os.path.join(HERE, "note_glenjohnson.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "gjn.js"), "w", encoding="utf-8").write(f"const GJN_E={J(E)};\nconst GJN_M={J(M)};\nconst GJN_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "assist_status": A_STATUS, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "glenjohnson.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"glenjohnson":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for x in ELO_SRC: print(x)
    for x in A_STATUS: print(x)
    for k, v in RENAMED.items(): print(k, v)
