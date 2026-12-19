#!/usr/bin/env python3
"""김민재 (Kim Min-jae, Transfermarkt 503482): raw/ -> kimminjae.json + players/kimminjae/kmj.js (판정 근거는 judgments.md)

  python3 players/kimminjae/build_kimminjae.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/kimminjae/build_kimminjae.py --stat | --map

벨로티 build(같은 수집기 raw 형식, 같은 Elo 방식: 같은 경기 다른 선수 자료 → 팀×시즌 통합표 → 직접 라벨)를 김민재에 맞춘 것.
골·도움은 Transfermarkt 경기 JSON(tm_events.csv), ESPN(276경기, kmj_goal_assist_events.csv), K리그 공식 경기 기록(kleague/), 경기 기사(raw/web_checks.csv, judgments.md)와 대조.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "kmj.js")
OUT_JSON = os.path.join(HERE, "kimminjae.json")
ME = "503482"
ME_KO = "김민재"
CUTOFF = "2026-12-04"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 경주 한수원(2016, 내셔널리그 = 3부 세미프로) 17경기는 tm_games_semipro.csv에만 있음 → 제외
GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
GA = {}
for r in rd("kmj_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["minute_tm"], r["event"])] = r

# ---------------------------------------------------------------- 날짜·출전 분
# 2019 FA컵(CFA Cup) 8강 산둥-베이징: TM 2019-07-23(10:00 UTC)이지만 중신망(베이징일보 기사, 2019.7.25 '어젯밤')·CGTN(2019.7.25 '수요일')이 2019.7.24 경기
DATE_FIX = {"3192147": "2019-07-24"}
MIN_FIX = {}
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
# 상대 이름: TM은 현재 이름(김천 상무·제주 SK·울산 HD 등)을 줌 → 같은 해 다른 선수 자료(이동국·이재성·오스카 등)에서 가장 많이 쓴 그 시절 이름으로
NAME_FIX = {("2017", "Gimcheon Sangmu"): "Sangju Sangmu", ("2018", "Gimcheon Sangmu"): "Sangju Sangmu", ("2017", "Jeju SK"): "Jeju United",
            ("2018", "Jeju SK"): "Jeju United", ("2017", "Ulsan HD FC"): "Ulsan Hyundai", ("2018", "Ulsan HD FC"): "Ulsan Hyundai",
            ("2020", "Ulsan HD FC"): "Ulsan Hyundai", ("2018", "Tianjin Tianhai"): "Tianjin Quanjian",
            ("2019", "Beijing Chengfeng"): "Beijing Renhe", ("2019", "Chongqing Liangjiang Athletic"): "Chongqing Dangdai Lifan",
            ("2019", "Dalian Professional"): "Dalian Yifang", ("2019", "Guangzhou City"): "Guangzhou R&F",
            ("2019", "Guangzhou FC"): "Guangzhou Evergrande Taobao", ("2019", "Hebei FC"): "Hebei China Fortune", ("2020", "Hebei FC"): "Hebei China Fortune",
            ("2019", "Henan FC"): "Henan Jianye", ("2019", "Jiangsu FC"): "Jiangsu Suning", ("2019", "Shandong Taishan"): "Shandong Luneng Taishan",
            ("2020", "Shandong Taishan"): "Shandong Luneng Taishan", ("2019", "Shanghai Shenhua"): "Shanghai Greenland Shenhua",
            ("2019", "Tianjin Jinmen Tiger"): "Tianjin Teda"}
def opp(g):
    n = re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", g["opponent"]).strip()
    return NAME_FIX.get((ldate(g)[:4], n), n)
def rnd_of(g): return g["round"] or ""

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"RSK1", "RSKM", "CSL", "TR1", "IT1", "L1"}
CUP = {"RKPO", "CHFA", "TRP", "CIT", "DFB"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in CUP:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "DFL": return "df"                            # DFL 슈퍼컵(데이비스 선례)
    if cid == "CSLC":                                      # 중국 슈퍼리그 2020 챔피언십 단계(오스카·헐크 선례: 8강·3/4위전 mlp, 준결승 mlpsf)
        return "mlpsf" if r.startswith("semi") else "mlp"
    if cid == "AFCL":
        if r.startswith("quarter"): return "aclk"
        if r.startswith("semi"): return "aclsf"
        if r.startswith("final"): return "aclf"
        return "acl"                                       # 조별·16강
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16") or r.startswith("intermediate"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        return "elk"
    if cid == "UCOL":
        if r.startswith("group"): return "ecg"
        return "eck"                                       # 녹아웃 플레이오프(2022.2 슬라비아 프라하)
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r or cid in LEAGUE or r.startswith("group"): return 0
    return 1

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

# ---------------------------------------------------------------- 클럽·시즌
# 전북(→2019.1 베이징) → 베이징 궈안(→2021.8 페네르바흐체) → 페네르바흐체(→2022.7 나폴리) → 나폴리(→2023.7 바이에른) → 바이에른
CLUBS = [("jbkmj", "2019-01-29"), ("bjkmj", "2021-08-16"), ("fenkmj", "2022-07-27"), ("napkmj", "2023-07-18"), ("baykmj", None)]
TM_CLUB = {"6502": "jbkmj", "3176": "bjkmj", "36": "fenkmj", "6195": "napkmj", "27": "baykmj"}
CAL = {"jbkmj", "bjkmj"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    y = int(d[:4]); m = int(d[5:7]); c = club_of(d)
    if c in CAL: return str(y)
    if c == "baykmj": s_ = y if d[5:] >= "07-10" else y - 1
    else: s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

# Transfermarkt 도움 6개 판정(judgments.md 4절)
A_WEB = {"4096093|55": "2023.12.17 슈투트가르트전 55분 케인 헤더 골: TM 'Header'(김민재 헤더 패스), ESPN 도움자 없음. FC 바이에른 공식 경기 중계(파블로비치 프리킥을 김민재가 머리로 넘겨 케인이 헤더)·분데스리가 공식 경기 기록(도움 김민재) — 다른 출처 2곳"}
K_PORTAL = {"2851841", "2889771", "2989817"}   # K리그 골 3개: K리그 공식 경기 기록(득점자 김민재, 분은 1분 작게 적힘)
A_STATUS = []
def assist_ok(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if t in ("Shot on goal", "Deflected"): return "리바운드·굴절"
    k = f"{gid}|{e['minute']}"
    ev = GA.get((gid, e["minute"], "assist"))
    if ev and ev["espn_keyevent"] == "assister=KMJ":
        A_STATUS.append((d, gid, e["minute"], e["scorer"], t, "TM+ESPN 일치(2곳)")); return None
    if k in A_WEB:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], t, "넣음: " + A_WEB[k])); return None
    return "2014.8 이후 TM 단독(다른 출처 2곳 못 찾음)"

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), e["minute"]))
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        # 점수 확인: tm_events의 '뒤 스코어'와 누적이 같아야 함
        if e["score_home_away_after"] != f"{cnt['h']}-{cnt['a']}": sys.exit("스코어 순서 이상 " + gid + " " + e["minute"])
        if not (is_g or is_a): continue
        if is_a:
            if sd != side: judg.append(("상대 골 도움 칸", ldate(g), opp(g), e["minute"])); continue
            why = assist_ok(e, ldate(g), gid)
            if why: judg.append(("도움 제외", ldate(g), opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            ev = GA.get((gid, e["minute"], "goal"))
            if gid in K_PORTAL:
                if not ev or ev["espn_keyevent"] != "no ESPN game": sys.exit("K리그 골 표시 다름 " + gid)
            elif not ev or ev["espn_keyevent"] != "scorer=KMJ": sys.exit("ESPN 득점자 다름 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if cnt_[(gid, "a")] != int(g["assists"] or 0): sys.exit("도움 수 불일치 " + gid)

# 도움 받은 선수 이름: 다른 선수 자료와 같은 표기
SCORER = {"Dong-gook Lee": "Dong-gook Lee", "Victor Osimhen": "Victor Osimhen", "Giovanni Di Lorenzo": "Giovanni Di Lorenzo",
          "Harry Kane": "Harry Kane", "Jamal Musiala": "Jamal Musiala"}

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
def key(n):
    k = norm(n)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", ROOT, "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
if not TRACKED:
    TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "kmj.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("vandijk", "casemiro", "essien", "lozano"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "hamburger", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913",
        "1846", "05", "04", "96", "1919"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
def same_team(a, b): return key(a) == key(b) or (bool(toks(a)) and toks(a) == toks(b))
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if same_team(x[1], o)]
    return cand, {(x[2], x[12]) for b, x in cand}

# ---------------------------------------------------------------- 순위 라벨 → Elo (tools/league_rank_apply.py)
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools"))
import league_points as PTS
MAPNEED = []
def lv_value(lv, d, o):
    p = _LRA["parse"](lv, d)
    if not p: sys.exit("라벨 해석 실패 " + lv)
    v = _LRA["value"](*p)
    b = _LRA["base"](p[0], p[1], p[2], p[3]); sdv = _LRA["sd"](p[0], p[1])
    if p[1] == 1 and p[0] in _LRA["BIG"]: vp = PTS.value(lv, o, b, sdv, _LRA["cv"])
    else:
        vp = PTS.value_other(lv, o, p[0], p[1], b, sdv, _LRA["cv"])
        hd = re.match(r"^(.*?) \d+위", lv.split(" (")[0])
        ent = PTS.O["seasons"].get(hd.group(1)) if hd else None
        if vp is None and ent and "skip" not in ent and not ent.get("ongoing"): MAPNEED.append((hd.group(1), o, lv))
    return vp if vp is not None else v

# 직접 정한 라벨(같은 경기·같은 팀×시즌 값이 없는 것). 순위 출처: raw/ranks.txt(영어 위키백과 2021-22 쉬페르리그 표, 코니아스포르 3위/20팀)
MAN = {("Konyaspor", "2022-03-20"): "쉬페르리그 2021-22 3위/20팀"}

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: sys.exit(f"같은 경기 값 여럿 {o} {d} {vals}")
    if (o, d) in MAN:
        lv = MAN[(o, d)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, eu(d))] = (e, lv); return e, lv
    ss = [d[:4]] if club_of(d) in CAL else [eu(d)]
    for s in ss:
        if (key(o), s) in TABLE:
            e, lv = collections.Counter(TABLE[(key(o), s)]).most_common(1)[0][0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s); return e, lv
    MISS.append((o, d, cid)); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    elo, lv = opp_elo(opp(g), d, cid)
    if "leg" in rnd.lower(): sys.exit("두 경기 합산 경기의 골·도움(합산 칸 필요) " + gid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp_of(cid, rnd), mi, gf, ga, ko_of(cid, rnd), pk, d, et, dm, lv, SCORER.get(note, note) if typ == "a" else 0]
    E.append(row)
E.sort(key=lambda r: (r[9], r[4], 0 if r[0] == "g" else 1))
if MISS:
    for x in MISS: print("Elo 없음:", x)
    sys.exit(1)

# 승점 표 map 줄(elo/league_points_other.json)
MAP_LINES = {("쉬페르리그 2021-22", "Konyaspor"): ("Konyaspor", [0, 2])}
if "--map" in sys.argv:
    for (h, k), v in sorted(MAP_LINES.items()): print(f"{h} | {k} | {v[0]} | {v[1]}")
    print("MAPNEED", MAPNEED); sys.exit(0)

# ---------------------------------------------------------------- 같은 경기 다른 선수 자료 대조(수정 없음)
def cmp_rows(a, b):
    d = []
    if abs(a[4] - b[4]) > 2: d.append(f"분 {a[4]}/{b[4]}")
    elif a[4] != b[4]: d.append(f"(분 차이 ±2 이내 {a[4]}/{b[4]})")
    if (a[5], a[6]) != (b[5], b[6]): d.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: d.append(f"대회 {a[3]}/{b[3]}")
    if a[2] != b[2]: d.append(f"Elo {a[2]}/{b[2]}")
    if a[12] != b[12]: d.append(f"lv {a[12]}/{b[12]}")
    return d
CROSS = []
VRE = re.compile(r"Min-?jae Kim|Kim Min-?jae|김민재", re.I)
M_BY = {m[0]: m for m in M}
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
SHARED = collections.Counter(); SHARED_ROWS = collections.defaultdict(list)
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        m = M_BY.get(x[9])
        if not m or not same_team(x[1], m[1]): continue
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E_BY[x[9]] if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(김민재 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        for r in E_BY[x[9]]:
            if x[0] == "g" and r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("김민재 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            if x[0] == "a" and r[0] == "g" and abs(r[4] - x[4]) <= 1 and not VRE.search(str(x[13] or "")): CROSS.append(("주의: 김민재 골에 다른 도움자", b, x[9], x[4], x[13]))
        if E_BY[x[9]]:
            dd = [t for t in cmp_rows(E_BY[x[9]][0], x) if t.startswith(("Elo", "lv", "대회"))]
            if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, x[9], x[1], dd))
    for mm in om:
        m = M_BY.get(mm[0])
        if m and same_team(mm[1], m[1]):
            SHARED[b] += 1
            if mm[2] != m[2]: CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])
    s = season_of(ldate(g)); tms = g["season"]
    if not (s == tms or s[2:4] + "/" + s[5:7] == tms): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)

PERIODS = [("전북 현대", "2017~2018", None, "2019-01-29"), ("베이징 궈안", "2019~2021", "2019-01-29", "2021-08-16"),
           ("페네르바흐체", "2021~2022", "2021-08-16", "2022-07-27"), ("나폴리", "2022~2023", "2022-07-27", "2023-07-18"),
           ("바이에른 뮌헨", "2023~", "2023-07-18", None)]
def per(lo, hi):
    inr = lambda d: (lo is None or d >= lo) and (hi is None or d < hi)
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per(lo, hi)) for n, y, lo, hi in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), dict(ELO_SRC))
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in NEW_TS.items(): print("NEW", o, s, e, lv)
    print("MAPNEED", MAPNEED); print("SHARED", SHARED.most_common())
    for r in E: print(r)
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
exec(open(os.path.join(HERE, "note_kimminjae.py"), encoding="utf-8").read())
NOTE = "\n".join(note_lines())
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "MAN", "elk", "elg", "eck", "clg", "cl16", "mlp", "acl", "TM "]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []
seen = set()
for r in E:
    k = (r[0], r[9], r[4], r[5], r[6], r[13])
    if k in seen: problems.append(("중복", r))
    seen.add(k)
mdates = collections.Counter(m[0] for m in M)
for d, c in mdates.items():
    if c > 1: problems.append(("같은 날 두 경기", d))
for d, rs in E_BY.items():
    if d not in mdates: problems.append(("E 날짜가 M에 없음", d))
    gl = sorted(rs, key=lambda r: (r[4], r[5] + r[6]))
    for a, b in zip(gl, gl[1:]):
        if b[5] < a[5] or b[6] < a[6]: problems.append(("스코어 역순", d, a[4], b[4]))
for r in E:
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if not r[2] or r[12] == "?": problems.append(("Elo 없음", r))
    if r[9] > CUTOFF: problems.append(("기준일 뒤", r))
    m = M_BY.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
    if m and r[4] > m[3] + (90 if m[3] < 90 else 30) : pass
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const KMJ_E={J(E)};\nconst KMJ_M={J(M)};\nconst KMJ_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "shared_games": SHARED.most_common(),
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "map_need": MAPNEED,
               "map_lines": [[h, k, v[0], v[1]] for (h, k), v in sorted(MAP_LINES.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
