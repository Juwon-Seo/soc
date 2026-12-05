#!/usr/bin/env python3
"""구자철 (Koo Ja-cheol, Transfermarkt 91841): raw/ -> koojacheol.json + players/koojacheol/kjc.js (판정 근거는 judgments.md)

  python3 players/koojacheol/build_koojacheol.py [--out <data 폴더>]   # 파일 쓰기(기본 players/koojacheol/kjc.js)
  python3 players/koojacheol/build_koojacheol.py --debug               # Elo 출처 로그
  python3 players/koojacheol/build_koojacheol.py --stat                # 요약·판정·동료 대조

이동국 build 스크립트(build_leedonggook.py)를 바탕으로 함. 출처:
  TM   = Transfermarkt tmapi performance-game(경기·출전 분) + game/<id> JSON(골·도움·시각·PK) (raw/tm_*.csv)
  KL   = K리그 데이터 포털 공식 경기 기록(raw/kleague/): 제주 2007~2010·2022~2024 K리그·리그컵·챔피언십 모든 경기
  ESPN = ESPN 경기 기록(독일·유럽 대회 231경기, 도움자는 'Assisted by' 문구)
  QSL  = 카타르 스타스리그 공식 경기 보고서(qsl.qa COMET PDF, 도움 없음)
순위 라벨이 있는 행의 Elo는 tools/league_rank_apply.py 의 parse()/value()(+ league_points)로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값.
스크래치 복사본에서는 SOC_ROOT=<복사본>.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "kjc.js")
OUT_JSON = os.path.join(HERE, "koojacheol.json")
ME = "91841"
ME_KO = "구자철"
GAP = "2014-08-01"   # 이 전 도움은 단일 출처 허용(정상 유형)

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")                       # TM 클럽 공식 경기 412
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
MERGED = rd("kjc_games_merged.csv")
PORTAL_OF = {r["gameId"]: r["kleague_game"] for r in MERGED if r["kleague_game"]}
PM = {f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}': r for r in rd("kleague/portal_matches.csv")}
PG = collections.defaultdict(list)
for r in rd("kleague/portal_goals.csv"): PG[f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}'].append(r)
ESPN_CHK = rd("espn_kjc_check.csv")
TWO = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}

KCOMP = {"RSK1", "RSKM", "KREL", "KLCP"}   # K리그 포털 공식 기록이 있는 대회

# ---------------------------------------------------------------- 날짜·출전 분 수정
DATE_FIX = {"3434517": ("2020-10-18", "카타르 리그 2020-21 4라운드 알카라이티야트전: Transfermarkt 2020.10.24, 카타르 스타스리그 공식 경기 보고서·일정 2020.10.18 19:45 → 공식 날짜")}
MIN_FIX = {"2636826": (64, "2015.12.16 DFB 포칼 16강 도르트문트전: Transfermarkt 90분(교체 기록 없음), ESPN 선수 명단·Bola.com 경기 기사 모두 64분 에스바인과 교체 → 64분")}
def gdate(g): return DATE_FIX[g["gameId"]][0] if g["gameId"] in DATE_FIX else g["date_local"]

# ---------------------------------------------------------------- 상대 이름(그 시즌 이름, 영어; 다른 선수 자료 표기)
def opp_name(oid, name, year):
    y = int(year)
    if oid == "3610": return "Seongnam Ilhwa Chunma" if y <= 2013 else "Seongnam FC"
    if oid == "6502": return "Jeonbuk Hyundai Motors"
    if oid == "3535": return "Ulsan Hyundai" if y <= 2023 else "Ulsan HD FC"
    if oid == "6499": return "Daejeon Citizen" if y <= 2019 else "Daejeon Hana Citizen"
    if oid == "6505": return "Gwangju Sangmu" if y <= 2010 else ("Sangju Sangmu" if y <= 2020 else "Gimcheon Sangmu")
    if oid == "34970": return "Gangneung City"
    if oid == "35292": return "Changwon City"
    if oid == "31216": return "AGMK"
    if oid == "6676": return "Asteras Tripolis"   # 오카자키 자료 표기
    return re.sub(r"\s*\(\s*-?\s*\d{4}\s*-?\s*\d{0,4}\)", "", name).strip()
def opp(g): return opp_name(g["opponentId"], g["opponent"], gdate(g)[:4])

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"RSK1", "RSKM", "L1", "QSL"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid == "KREL":   # K리그 챔피언십(플레이오프): 이동국 선례 — 플레이오프(준결승) mlpsf, 챔피언결정전 mlpf
        if r.startswith("final"): return "mlpf"
        if r.startswith("semi"): return "mlpsf"
        return "mlp"
    if cid in ("KLCP", "RKPO", "DFB", "QSCP", "QEC1", "QFAC"):   # 리그컵·FA컵·DFB 포칼·스타스컵·에미르컵·QFA컵
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        return "elk"
    if cid == "ELQ": return "elq"
    if cid == "ACLQ": return "acl"    # AFC 챔스 예선 플레이오프(단판): 타레미 선례 — AFC 챔스 비중
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return 0
    if r.startswith("group") or "matchday" in r or re.match(r"^\d+$", r) or r == "": return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산
def tie_rule(cid, d):
    if cid == "ELQ": return (1, 1)    # UEFA 2014-15: 원정 다득점·연장
    if cid == "EL": return (1, 1)
    if cid == "KREL": return (0, 1)   # 챔피언결정전: 원정 다득점 없음, 동률이면 연장(이동국 자료 2009 선례)
    if cid == "KLCP": return (0, 1)
    sys.exit("합산 규칙 없음 " + cid)
def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)
def tie_of(gid):
    g = G[gid]; rnd = g["round"].lower()
    if "leg" not in rnd: return None
    s = side_of(gid); ag, et = tie_rule(g["competitionId"], gdate(g))
    if "1st" in rnd: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    t = TWO[gid]; a, b = map(int, t["other_leg_score"].split("-"))
    ours, theirs = (b, a) if s == "h" else (a, b)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전(M)
M = []
for g in sorted(GAMES, key=lambda g: (gdate(g), g["gameId"])):
    mn = MIN_FIX[g["gameId"]][0] if g["gameId"] in MIN_FIX else int(g["playedMinutes"])
    M.append([gdate(g), opp(g), comp_of(g["competitionId"], g["round"]), mn])
# Transfermarkt에 없는 카타르 QFA컵 2021 8강(위키백과 출전 2경기 중 경기가 확인된 1경기): Soccerway 경기 기록 46분 교체 투입 → 45분(추정 표시)
EXTRA_GAMES = [["2021-04-28", "Muaither SC", "dk", 45, 1]]
M += EXTRA_GAMES
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1"

def portal_me(gid, kind):
    pid = PORTAL_OF.get(gid)
    if not pid or pid not in PM: return None
    out = []
    for r in PG.get(pid, []):
        if kind == "g" and r["kjc_scorer"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
        if kind == "a" and r["kjc_assist"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
    return out

ESPN_A = {(r["date"], r["minute_tm"]) for r in ESPN_CHK if r["role"] == "assist" and "assister = Koo" in r["espn_status"]}
A_CHECK = {   # 개별 판정 (gameId|분) -> (넣음?, 근거)
    "1121259|90+2": (False, "Transfermarkt 'Shot on goal' — ESPN 문자 중계에서 이 골 직전 구자철 슈팅이 골키퍼에 막힘(Attempt saved) → 리바운드를 페르하흐가 넣음. 영어 위키백과 본문은 kicker 인용으로 '동점골 도움'이라 적었으나 키퍼 선방 리바운드는 도움 아님(사용자 규칙)"),
    "2581871|53": (False, "Transfermarkt 'Shot on goal' — ESPN 경기 기사: 구자철 슈팅이 자카(상대)에 막힌 뒤 카이우비가 넣음 → 상대 맞은 리바운드라 도움 아님"),
}
judg, raw_rows, A_STATUS = [], [], []
def assist_reason(e, d, gid):
    t = e["assist_type"]; k = f'{gid}|{e["minute"]}'
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도"
    if k in A_CHECK:
        ok, why = A_CHECK[k]; A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Deflect"): return "굴절"
    pl = portal_me(gid, "a") if G[gid]["competitionId"] in KCOMP else None
    if pl is not None:
        if any(abs(m - mins(e["minute"])[0]) <= 3 for m, _, _, _ in pl):
            A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+K리그 공식 기록")); return None
        return "K리그 공식 기록에 이 골 도움자 없음(TM 단독, 공식 기록과 어긋남)"
    if (d, e["minute"]) in ESPN_A:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+ESPN")); return None
    if d < GAP:
        A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM 단독(2014.8 전, 정상 유형 '%s')" % (t or "빈칸"))); return None
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음")); return "2014.8 이후 단일 출처(판정 없음)"

SCORE_MISMATCH = []
for gid in sorted(EVS, key=lambda k: (gdate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}; d = gdate(g)
    tm_a_mins = []
    for e in EVS[gid]:
        sd = e["side"][0]; before = (cnt["h"], cnt["a"]); cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and e["assist_id"] == ME:
            judg.append(("도움 아님(본인 골의 본인 도움 표기)", d, opp(g), e["minute"], e["assist_type"]))
        if e["scorer_id"] == ME and is_og(e): sys.exit("자책골 " + gid)
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(e["minute"])
        if is_a:
            tm_a_mins.append(mi)
            why = assist_reason(e, d, gid)
            if why:
                judg.append(("도움 제외", d, opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["goal_desc"] == "Penalty" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))
    if g["competitionId"] in KCOMP:
        for m, _, scorer, desc in (portal_me(gid, "a") or []):
            if not any(abs(m - x) <= 3 for x in tm_a_mins): sys.exit("공식 기록 단독 도움(처리 필요) " + gid)
    h = cnt["h"]; a = cnt["a"]
    fh, fa = map(int, MI[gid]["final"].split("-")) if MI[gid]["final"] else (h, a)
    if (h, a) != (fh, fa) and g["gameState"] != "penalty_shootout": SCORE_MISMATCH.append((gid, d, (h, a), (fh, fa)))

# 추가시간 표기: TM이 45·90분으로만 적은 K리그 골·도움을 공식 기록의 추가시간 분으로
ADDED_FIX = []
def _addfix(rows):
    out = []
    for r in rows:
        g = G[r[1]]
        if g["competitionId"] in KCOMP and not r[3] and r[2] in (45, 90):
            pl = portal_me(r[1], r[0]) or []
            cand = [m for m, *_ in pl if (r[2] == 90 and 90 < m <= 100) or (r[2] == 45 and 45 < m <= 52)]
            if len(cand) == 1 and not any(m == r[2] for m, *_ in pl):
                m = cand[0]; base = r[2]; dm = f"{base}+{m - base}"
                ADDED_FIX.append((gdate(g), r[0], r[2], dm)); r = (r[0], r[1], m, dm) + tuple(r[4:])
        out.append(r)
    return out
raw_rows = _addfix(raw_rows)

cnt_ = collections.Counter((r[1], r[0]) for r in raw_rows)
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
KL_G_DIFF = []
for gid, g in G.items():
    if g["competitionId"] not in KCOMP: continue
    pg = portal_me(gid, "g")
    if pg is None: KL_G_DIFF.append(("공식 기록 없음", gid, gdate(g))); continue
    tg = sorted([r for r in raw_rows if r[1] == gid and r[0] == "g"], key=lambda r: r[2]); pg = sorted(pg)
    if len(tg) != len(pg): KL_G_DIFF.append(("골 수", gid, gdate(g), len(tg), len(pg))); continue
    for t, p in zip(tg, pg):
        if abs(t[2] - p[0]) > 2 or t[6] != p[1]: KL_G_DIFF.append(("골", gid, gdate(g), t[2], t[6], p[0], p[1]))
PK_TM = sum(int(g["penGoals"] or 0) for g in GAMES)

# ---------------------------------------------------------------- 이름·기존 자료
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n); n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
def key(n):
    k = norm(n); return ALIAS.get(k, k)
TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"].split("·") == [ME_KO]: continue
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

TRACKED = set(subprocess.run(["git", "-C", ROOT, "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
if not TRACKED:
    TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "kjc.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn); OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "the", "afc", "football", "united", "city", "real", "sv", "as", "ss", "athletic", "town", "county",
        "rovers", "albion", "wanderers", "al", "hyundai", "samsung", "motors", "ilhwa", "chunma", "sangmu", "citizen", "dragons", "steelers", "bluewings",
        "red", "osaka", "fk", "vfl", "bv", "borussia", "werder", "bayer", "eintracht", "hertha", "manchester", "west", "new", "aston", "villa", "fsv", "tsg", "1899"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
def same_team(a, b): return key(a) == key(b) or bool(toks(a) & toks(b))
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)] or [(b, x) for b, x in BYDATE.get(d, []) if same_team(x[1], o)]
    return cand, {(x[2], x[12]) for b, x in cand}

# ---------------------------------------------------------------- 순위 라벨 → Elo
_LRA = {"__file__": os.path.join(ROOT, "tools", "league_rank_apply.py"), "__name__": "lra"}
_argv = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(_LRA["__file__"], encoding="utf-8").read().split("if __name__ == '__main__':")[0], "lra", "exec"), _LRA)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, "tools")); import league_points as PTS
def lv_value(lv, d, o=None):
    m_ = re.match(r"^(\S+) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
    if m_:
        cal = m_.group(4) is None; y = int(m_.group(3)) + (0 if cal else 1)
        return int(round(_LRA["base"](_LRA["KO"][m_.group(1)], int(m_.group(2)), y, cal)))
    p = _LRA["parse"](lv, d)
    if not p: sys.exit("라벨 해석 실패 " + lv)
    v = _LRA["value"](*p)
    if v is None: sys.exit("라벨 값 없음 " + lv)
    if o is not None:
        b_, sd_ = _LRA["base"](p[0], p[1], p[2], p[3]), _LRA["sd"](p[0], p[1])
        vp = PTS.value(lv, o, b_, sd_, _LRA["cv"]) if (p[1] == 1 and p[0] in _LRA["BIG"]) else PTS.value_other(lv, o, p[0], p[1], b_, sd_, _LRA["cv"])
        if vp is not None: v = vp
    return v
MAP_NEED = {}
def map_check(lv, o):
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: return
    E_ = PTS.O["seasons"].get(mm.group(1))
    if not E_ or "skip" in E_ or E_.get("ongoing") or "tables" not in E_: return
    if PTS.other_score(lv, o) is not None: return
    rk = int(mm.group(2)); R = E_["tables"][0]["rows"]
    MAP_NEED[(mm.group(1), o)] = (R[rk - 1][0] if rk <= len(R) else "?", rk - 1)

# K리그 2007~2010 순위: raw/ranks.txt(이동국 자료와 같은 영어 위키백과 최종 순위, 챔피언십 플레이오프 반영)
RANKS = {}
for line in open(os.path.join(RAW, "ranks.txt"), encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) < 6 or p[0] != "K League 1": continue
    for nm in (p[4], p[5].replace("TM: ", "")): RANKS[(p[1], key(nm))] = (int(p[2]), int(p[3]))
def kl_label(y, r, n):
    return f"K리그1 {y} {r}위/{n}팀 (K리그, 챔피언십 플레이오프 반영 최종 순위)" if int(y) <= 2011 else f"K리그1 {y} {r}위/{n}팀 (K League 1, 플레이오프·스플릿 뒤 최종 순위)"

MAN = {   # 순위표 밖·직접 라벨: gameId -> lv (근거는 judgments.md)
    "2699123": "독일 5부 2016-17 6위/18팀 (Oberliga Baden-Württemberg, 리그 수준 추정)",   # FV 라벤스부르크: 독일어 위키백과 2016-17 오버리가 BW 최종 6위
    "2480867": "그리스 1부 2014-15 4위/18팀 (Super League Greece)",                           # 아스테라스 2014-15 정규리그 4위(해리 케인 자료와 같은 라벨; 8월 경기라 새 시즌)
    "3280685": "카타르 1부 2019-20 6위/12팀 (Qatar Stars League)",                            # 알와크라: 영어 위키백과 2019-20 최종 6위
    "3488792": "카타르 1부 2020-21 1위/12팀 (Qatar Stars League)",                            # 알사드 2020-21 우승(스타스컵 8강)
    "3486152": "카타르 1부 2020-21 1위/12팀 (Qatar Stars League)",
    "3935107": "K리그1 2022 1위/12팀 (K League 1, 플레이오프·스플릿 뒤 최종 순위)",            # 울산 2022 우승
    "4049996": "한국 3부 2023 14위/15팀 (K3 League, 리그 수준 추정)",                          # 창원시청: 영어 위키백과 2023 K3리그 14위(잔류 플레이오프 승)
    "4035853": "K리그1 2023 5위/12팀 (K League 1, 플레이오프·스플릿 뒤 최종 순위)",            # 인천 2023 최종 5위
}

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def lg_seasons(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    return [str(y), f"{s_}-{str(s_ + 1)[2:]}"]
def opp_elo(o, d, g):
    gid = g["gameId"]
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    if gid in MAN:
        lv = MAN[gid]; k = key(o)
        for s in lg_seasons(d):
            if (k, s) in TABLE:
                (e, lv2), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
                ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv2, s); map_check(lv2, o); return e, lv2
        e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["직접 라벨"] += 1; ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, d[:7])] = (e, lv); return e, lv
    k = key(o); seasons = lg_seasons(d)
    for s in seasons:
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            if _LRA["parse"](lv, d) and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o); return e, lv
    y = d[:4]
    kk = [x for x in (k, key(g["opponent"])) if (y, x) in RANKS]
    if kk:
        r, n = RANKS[(y, kk[0])]; lv = kl_label(y, r, n); e = lv_value(lv, d, o); map_check(lv, o)
        ELO_SRC["순위표 → 라벨"] += 1; ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, y)] = (e, lv); return e, lv
    MISS.append((o, d, g["competitionId"], tuple(seasons))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = gdate(g); cid, rnd = g["competitionId"], g["round"]
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, g)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC); seen = set()
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]):
        k_ = (o, v[1], v[2])
        if k_ in seen: continue
        seen.add(k_); print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF); sys.exit(0)

# ---------------------------------------------------------------- 같은 경기 다른 선수 자료 대조
def cmp_rows(a, b):
    d = []
    if abs(a[4] - b[4]) > 2: d.append(f"분 {a[4]}/{b[4]}")
    if (a[5], a[6]) != (b[5], b[6]): d.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: d.append(f"대회 {a[3]}/{b[3]}")
    if a[2] != b[2]: d.append(f"Elo {a[2]}/{b[2]}")
    if a[12] != b[12]: d.append(f"lv {a[12]}/{b[12]}")
    if a[10] != b[10]: d.append("연장")
    return d
CROSS = []
KRE = re.compile(r"Ja-?cheol Koo|Koo Ja-?cheol|구자철", re.I)
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "a" and KRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(구자철 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("구자철 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
    for r in E:
        for x in oe:
            if x[9] == r[9] and same_team(x[1], r[1]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], dd))
                break
    for m in M:
        for mm in om:
            if mm[0] == m[0] and same_team(mm[1], m[1]) and mm[2] != m[2]:
                CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[1], mm[2], m[2]))
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0].startswith("도움 제외") and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("구자철 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
# 같은 날 같은 상대의 다른 선수 출전(날짜가 하루 다른 경우 포함)
NEAR = []
for b, (oe, om) in OTHERS.items():
    for mm in om:
        for m in M:
            if mm[0] != m[0] and abs((int(mm[0][:4]) * 400 + int(mm[0][5:7]) * 32 + int(mm[0][8:])) - (int(m[0][:4]) * 400 + int(m[0][5:7]) * 32 + int(m[0][8:]))) <= 7 and same_team(mm[1], m[1]) and m[0] >= "2019-08":
                NEAR.append((b, m[0], m[1], mm[0], mm[1]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("jejkjc", "2011-01-31"), ("wobkjc", "2012-01-31"), ("fcakjc", "2013-07-01"), ("wobkjc", "2014-01-18"),
         ("m05kjc", "2015-08-31"), ("fcakjc", "2019-08-02"), ("ghakjc", "2021-08-12"), ("khokjc", "2022-02-22"), ("jejkjc", None)]
TM_CLUB = {"19684": "jejkjc", "82": "wobkjc", "167": "fcakjc", "39": "m05kjc", "6297": "ghakjc", "5381": "khokjc"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(gdate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"] + " " + gdate(g))
def season_of(d, club):
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:])
    if club == "jejkjc": return str(y)
    if club == "m05kjc": s_ = y if (m, dd) >= (7, 10) else y - 1
    else: s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
STINT = [("제주 유나이티드", "2011-01-31"), ("VfL 볼프스부르크", "2012-01-31"), ("FC 아우크스부르크(임대)", "2013-07-01"), ("VfL 볼프스부르크", "2014-01-18"),
         ("마인츠 05", "2015-08-31"), ("FC 아우크스부르크", "2019-08-02"), ("알가라파", "2021-08-12"), ("알코르", "2022-02-22"), ("제주 유나이티드", "9999")]
def stint_of(d):
    for i, (n, u) in enumerate(STINT):
        if d < u: return i
ST = [[0, 0, 0, 0] for _ in STINT]
for m in M: i = stint_of(m[0]); ST[i][0] += 1; ST[i][3] += m[3]
for r in E: i = stint_of(r[9]); ST[i][1 if r[0] == "g" else 2] += 1
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g"); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14)

if "--stat" in sys.argv:
    for (n, u), v in zip(STINT, ST): print(n, v)
    print(NG, NGo, NA, NPK, "TM PK", PK_TM, MIN_TOT, len(E), NTIE, dict(ELO_SRC))
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for n in NEAR: print("NEAR", n)
    print("KL_G_DIFF", KL_G_DIFF); print("ADDED_FIX", ADDED_FIX)
    print("SCORE_MISMATCH", SCORE_MISMATCH)
    print(sorted(collections.Counter((club_of(m[0]), season_of(m[0], club_of(m[0]))) for m in M).items()))
    for k_, (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", k_, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_koojacheol.py"), encoding="utf-8").read())   # NOTE_LINES
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "cwc", "acl", "mlp", "lg", "elq", "elk", "elg"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []; seen = set()
for r in E:
    k_ = (r[0], r[9], r[4], r[5], r[6], r[13])
    if k_ in seen: problems.append(("중복", r))
    seen.add(k_)
mdates = collections.Counter(m[0] for m in M)
for d, c in mdates.items():
    if c > 1: problems.append(("같은 날 두 경기", d))
for r in E:
    if r[9] not in mdates: problems.append(("E 날짜가 M에 없음", r[9]))
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if not r[2] or r[12] == "?": problems.append(("Elo 없음", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
    if m and not (r[4] <= 125): problems.append(("분 범위", r))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const KJC_E={J(E)};\nconst KJC_M={J(M)};\nconst KJC_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "kleague_goal_diffs": KL_G_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "table_label_diffs": TABLE_DIFF,
               "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for (n, u), v in zip(STINT, ST): print(" ", n, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
