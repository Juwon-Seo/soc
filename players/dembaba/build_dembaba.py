#!/usr/bin/env python3
"""뎀바 바 (Demba Ba, 데이터셋 선수 id 40205): raw/ -> dembaba.json + dbb.js + finals.txt (판정 근거는 judgments.md)

  python3 players/dembaba/build_dembaba.py [--out <data 폴더>] [--debug]   # 복사본 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data

경기·골·도움은 raw/all_games.csv(471경기)·all_events.csv, 상대 순위는 raw/opp_ranks.csv. 상대 이름·Elo·라벨은 src/data 다른 선수 자료의 값을 그대로 쓰고, 없는 것만 man_dembaba.py에서 정한다.
"""
import csv, json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
exec(open(os.path.join(HERE, "man_dembaba.py"), encoding="utf-8").read())
def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f: return list(csv.DictReader(f))
GAMES = rd("all_games.csv"); RANKS = {r["date"]: r for r in rd("opp_ranks.csv")}
EVENTS = [e for e in rd("all_events.csv") if e["type"] in ("goal", "assist")]
GAMES.sort(key=lambda g: g["date"])
problems = []
OTH = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src/data/*.js"))):
    s = open(fn, encoding="utf-8").read()
    a = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); b = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    if a and b and a.group(1) != "DBB": OTH[a.group(1)] = (json.loads(a.group(2)), json.loads(b.group(1)))
NAMES = collections.Counter(r[1] for e, m in OTH.values() for r in m)
M_BY_DATE = collections.defaultdict(list)
for p, (e, m) in OTH.items():
    for r in m: M_BY_DATE[r[0]].append((p, r))
CLUBS = [("roudbb", "루앙", "2006-07-01", "FC Rouen"), ("moudbb", "무스크롱", "2007-08-30", "Royal Excel Mouscron"), ("hofdbb", "TSG 호펜하임", "2011-01-14", "TSG 1899 Hoffenheim"),
         ("whudbb", "웨스트햄 유나이티드", "2011-06-17", "West Ham United"), ("newdbb", "뉴캐슬 유나이티드", "2013-01-04", "Newcastle United"), ("chedbb", "첼시", "2014-07-01", "Chelsea"),
         ("besdbb", "베식타스", "2015-07-01", "Beşiktaş"), ("shsdbb", "상하이 선화", "2017-01-26", "Shanghai Shenhua"), ("besdbb", "베식타스", "2017-07-01", "Beşiktaş"), ("gozdbb", "괴즈테페", "2018-06-15", "Göztepe"),
         ("shsdbb", "상하이 선화", "2019-01-01", "Shanghai Shenhua"), ("ibbdbb", "이스탄불 바샥셰히르", "2021-07-01", "İstanbul Başakşehir"), ("lugdbb", "루가노", None, "FC Lugano")]
def club_of(d): return next(c for c in CLUBS if c[2] is None or d < c[2])

RK_DIFF = {}
M, META, SHARED = [], {}, 0
for g in GAMES:
    d = g["date"]; name = OPP_NAME.get(g["opp"], g["opp"])
    if club_of(d)[3] != g["team"]: problems.append(("클럽 구간", d, g["team"]))
    comp = comp_of(g); cc = {r[2] for p, r in M_BY_DATE[d] if r[1] == name}
    if cc and cc != {comp}: problems.append(("대회 코드", d, name, comp, cc))
    if not NAMES[name] and name not in NEW_OK: problems.append(("새 이름", d, name))
    SHARED += bool(cc)
    mi = MIN_FIX.get(d) or max(1, int(g["min"] or 0))   # 추가시간에 들어간 경기(0분)는 기존 선수처럼 1분
    if not 0 < mi <= 120: problems.append(("분", d, mi))
    if d in META: sys.exit("같은 날짜 두 경기 " + d)
    M.append([d, name, comp, mi] + ([1] if d in MIN_EST else [])); META[d] = (g, name, comp)

def mins(s):
    if "+" in s: a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
RX = r"(.+? \d{4}(?:-\d\d)?) (\d+)위(/\d+팀)?(.*)"
TEAM = collections.defaultdict(collections.Counter); LAB = collections.defaultdict(collections.Counter); ANY = collections.defaultdict(set); FORM = collections.defaultdict(collections.Counter)
for p, (e, _) in OTH.items():
    for r in e:
        q = re.match(RX, r[12])
        if q:
            TEAM[(q.group(1), r[1])][(int(q.group(2)), q.group(3) or "", q.group(4))] += 1
            LAB[(q.group(1), int(q.group(2)), r[1])][(r[2], r[12])] += 1; ANY[(q.group(1), int(q.group(2)))].add((r[2], r[12], r[1])); FORM[q.group(1)][(q.group(3) or "", q.group(4))] += 1
E, EXCL, ELO_SRC, FIN, NOLAB = [], [], [], {}, {}
for ev in EVENTS:
    d = ev["date"]; g, name, comp = META[d]; mt = ev["minute_fixed"] or ev["minute"]; mi, dm = mins(MINUTE_FIX.get((d, mt), mt)); base = int(ev["minute"].split("+")[0])
    if base in (45, 90) and mi > base: dm = f"{base}+{mi - base}"
    gf, ga = int(ev["gf_before"]), int(ev["ga_before"])
    goal = ev["type"] == "goal"; why = None if goal else A_NO.get((d, mi))
    rr = RANKS[d]; rl = LAB_D.get(d)
    if not rl:
        if not rr["rank"]: problems.append(("순위 없음", d, name, rr["league_season"])); rl = rr["league_season"] + " 순위 없음"
        else:
            n, m = rr["rank"].split("/"); ls = rr["league_season"]
            tm = TEAM.get((ls, name)) or TEAM.get((ls, SAME.get(name)))   # 같은 팀·시즌이 다른 선수 자료에 있으면 그 순위(승점 동률의 최종 순위 규칙)
            if tm:
                if len({k[0] for k in tm}) > 1: problems.append(("순위 여럿", d, name, dict(tm)))
                n0, n = n, str(tm.most_common(1)[0][0][0])
                if n0 != n: RK_DIFF.setdefault((ls, name), (n0, n))
            f = FORM.get(ls); suf = f.most_common(1)[0][0] if f else (f"/{m}팀", "")
            rl = f"{ls} {n}위" + (f"/{m}팀" if suf[0] else "") + ("" if "감점" in suf[1] else suf[1])
            if ls == "프랑스 4부 2005-06": rl = _F4 + n + _F4S
    q = re.match(RX, rl); cand = LAB.get((q.group(1), int(q.group(2)), name), {}) if q else {}
    if len({v for v, _ in cand}) > 1: problems.append(("Elo 값 여럿", d, name, dict(cand)))
    if cand: elo, lab = max(cand, key=cand.get); src = "같은 팀·시즌 다른 선수 자료"
    else:
        o = ANY.get((q.group(1), int(q.group(2)))) if q else None
        elo, lab, src = MAN_ELO.get(d, 0), rl, "순위표 + 순위 도구"
        if not elo and o and len({x[0] for x in o}) == 1: elo = next(iter(o))[0]; src = "같은 순위 다른 표기: " + "·".join(sorted({x[2] for x in o})); ELO_ALT = problems.append(("같은 순위 다른 이름", d, name, src)) if "--debug" in sys.argv else None
        if not elo: elo = 1500; NOLAB[d] = (name, rl)
    ko = 1 if comp in ("dc", "dk", "dsf", "df") and d not in TIE and g["round"] != "조별리그 F조" else 0
    row = ["g" if goal else "a", name, elo, comp, mi, gf, ga, ko, 1 if goal and ev["pk_word"] not in ("", "0") else 0, d, 0, dm, lab, 0 if goal else SCORER.get(ev["scorer"], ev["scorer"])]
    if d in TIE: row.append(TIE[d])
    if why: EXCL.append(row + [why]); continue
    E.append(row); ELO_SRC.append((d, name, elo, lab, src))
    f = FIN_FIX.get(d) or [int(v) for v in g["score_real_club_opp"].split("-")]
    if f[0] < gf + 1 or f[1] < ga: problems.append(("스코어 모순", d, f, gf, ga))
    if d in TIE_L2: f = f + [0] + TIE_L2[d]
    FIN[d] = f
if len(EXCL) != len(A_NO): problems.append(("제외 수", len(EXCL), len(A_NO)))
E.sort(key=lambda r: (r[9], r[4]))
FINALS = ";".join(",".join([d[2:4] + d[5:7] + d[8:]] + [str(x) for x in FIN[d]]) for d in sorted(FIN))
CROSS = 0; NM = lambda n: n.split(" ")[0]
for r in E:
    for p, (e, _) in OTH.items():
        for q in e:
            if q[9] == r[9] and q[3] == r[3] and (q[1] == r[1] or NM(q[1]) == NM(r[1])):
                if abs(q[4] - r[4]) <= 1:
                    CROSS += 1
                    if (q[2], q[4], q[5], q[6], q[8], q[11]) != (r[2], r[4], r[5], r[6], r[8], r[11]): problems.append(("같은 골 값 다름", p, q, r))
                if q[14:] != r[14:] or q[7] != r[7]: problems.append(("합산·단판 다름", p, q, r))
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
MIN_TOT = sum(m[3] for m in M)
KN = list(dict.fromkeys((k, n) for k, n, _, _ in CLUBS))
ST = [(n, sum(club_of(m[0])[0] == k for m in M), sum(r[0] == "g" and club_of(r[9])[0] == k for r in E), sum(r[0] == "a" and club_of(r[9])[0] == k for r in E)) for k, n in KN]
for g in GAMES:
    if sum(r[0] == "g" and r[9] == g["date"] for r in E) != int(g["goals"] or 0): problems.append(("골 수", g["date"]))
exec(open(os.path.join(HERE, "note_dembaba.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT_DIR, "dbb.js"), "w", encoding="utf-8").write(f"const DBB_E={J(E)};\nconst DBB_M={J(M)};\nconst DBB_NOTE={J(NOTE)};\n")
json.dump({"E": E, "M": M, "note": NOTE, "excluded": EXCL, "elo_sources": ELO_SRC, "finals": FINALS}, open(os.path.join(HERE, "dembaba.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "finals.txt"), "w").write(f'"dembaba":"{FINALS}"\n')
print(f"{NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분 PK {sum(r[8] for r in E)} · 다른 선수 자료와 겹친 경기 {SHARED} · 같은 골 대조 {CROSS}", ST)
print("순위 바꿈(승점 재계산 → 최종 순위)", RK_DIFF); print("Elo 미정", NOLAB); print("문제", len(problems)); [print("  ", p) for p in problems]
if "--debug" in sys.argv:
    for r in E: print(r)
