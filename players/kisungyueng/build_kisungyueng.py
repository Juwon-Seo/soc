#!/usr/bin/env python3
"""기성용 (奇誠庸, Ki Sung-yueng, Transfermarkt 81796): raw/ -> kisungyueng.json + players/kisungyueng/ksy.js (판정 근거는 judgments.md)

  python3 players/kisungyueng/build_kisungyueng.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/kisungyueng/build_kisungyueng.py --debug | --stat

이동국 build 스크립트(같은 K리그 포털 수집 형식)를 바탕으로 유럽 구간(ESPN 대조·UEFA·잉글랜드·스코틀랜드 컵)을 더함. 출처:
  TM  = Transfermarkt tmapi performance-game(경기·출전 분) + game/<id> JSON(골·도움·시각·PK) (raw/tm_*.csv)
  KL  = K리그 데이터 포털 공식 경기 기록(raw/kleague/): FC 서울 2007~2009·2020~2025, 포항 2025~2026 K리그·리그컵·챔피언십 전 경기
  ESPN= ESPN 경기 요약(raw/espn_*.csv): 한국 국내 경기 밖 322경기
  CW  = thecelticwiki.com(BBC 문자 중계·신문 기사 발췌, raw/web/celticwiki/)
순위 라벨이 있는 행의 Elo는 tools/league_rank_apply.py 의 parse()/value()(+ league_points)로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "ksy.js")
OUT_JSON = os.path.join(HERE, "kisungyueng.json")
ME = "81796"
ME_KO = "기성용"
PFX = "KSY"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]   # 596 (스완지 U21 2경기는 별도 파일, 제외)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
PORTAL_OF = {r["tm_gameId"]: r["portal_key"] for r in rd("kleague_tm_map.csv") if r["portal_key"]}
PM = {f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}': r for r in rd("kleague/portal_matches.csv")}
PG = collections.defaultdict(list)
for r in rd("kleague/portal_goals.csv"): PG[f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}'].append(r)
ESPNE = collections.defaultdict(list)
for r in rd("espn_events.csv"): ESPNE[r["tm_gameId"]].append(r)
TWO = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
KCOMP = {"RSK1", "RSKA", "KREL", "KLCP"}   # K리그 포털 공식 기록이 있는 대회

# ---------------------------------------------------------------- 상대 이름(그 시즌 이름, 영어)
def opp_name(oid, name, y):
    y = int(y)
    if oid == "3535": return "Ulsan Hyundai" if y <= 2023 else "Ulsan HD FC"
    if oid == "6505": return "Gwangju Sangmu" if y <= 2010 else ("Sangju Sangmu" if y <= 2020 else "Gimcheon Sangmu")
    if oid == "6499": return "Daejeon Citizen" if y <= 2019 else "Daejeon Hana Citizen"
    if oid == "19684": return "Jeju United" if y <= 2024 else "Jeju SK"
    return re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", name).strip()
def opp(g): return opp_name(g["opponentId"], g["opponent"], g["date_local"][:4])

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"RSK1", "RSKA", "SC1", "GB1", "ES1"}
CUP = {"KLCP", "RKPO", "SCP", "SFA", "CGB", "FAC"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid == "KREL":   # K리그 챔피언십(플레이오프) = 이동국 선례: 6강 PO mlp, PO(준결승) mlpsf, 챔피언결정전 mlpf
        if r.startswith("final"): return "mlpf"
        if r.startswith("semi"): return "mlpsf"
        return "mlp"
    if cid in CUP:   # 리그컵·FA컵·스코틀랜드 리그컵·스코틀랜드컵·잉글랜드 리그컵·FA컵: 16강까지 dc, 8강(FA컵 6라운드) dk, 준결승 dsf, 결승 df
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth"): return "dk"
        return "dc"
    if cid == "AFCL":
        if r.startswith("quarter"): return "aclk"
        return "acl"
    if cid == "ACLE": return "acl"     # AFC 챔스 엘리트 리그 단계(마네·호날두 선례)
    if cid == "ACL2":
        if r.startswith("quarter"): return "ac2k"
        return "ac2"
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"
    if cid == "EL": return "elg" if r.startswith("group") else "elk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return 0
    if r.startswith("group") or r == "": return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산
def tie_rule(cid, d):
    if cid in ("AFCL", "CLQ", "ELQ", "CGB"): return (1, 1)   # AFC 챔스(2022까지)·UEFA 예선·잉글랜드 리그컵 준결승: 원정 다득점·연장
    if cid == "ACL2": return (0, 1)                            # AFC 챔스 투: 원정 다득점 없음
    if cid == "KREL": return (0, 1) if d >= "2009-01-01" else (0, 0)   # 2008 챔피언결정전: 원정 다득점·연장 없이 승부차기(엑스포츠뉴스), 2009는 이동국 선례
    if cid == "KLCP": return (0, 0)                            # 2009 피스컵 코리아: 8강 0-0·1-1 뒤 연장 없이 승부차기(공식 기록 '전·후반만', 원정 다득점 미적용)
    if cid == "RKPO": return (1, 1)                            # 2022 FA컵 결승: 원정 다득점 적용(골닷컴 코리아)
    sys.exit("합산 규칙 없음 " + cid)
def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)
def tie_of(gid):
    g = G[gid]; rnd = g["round"].lower()
    if "leg" not in rnd or g["competitionId"] in ("CLQ", "ELQ") and "leg" not in rnd: return None
    s = side_of(gid); ag, et = tie_rule(g["competitionId"], g["date_local"])
    if "1st" in rnd: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    t = TWO[gid]; a, b = map(int, t["other_leg_score"].split("-"))
    ours, theirs = (b, a) if s == "h" else (a, b)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전(M)
MIN_FIX = {"3296168": (90, "2009.7.22 피스컵 코리아 8강 2차전 인천전: TM 120분(승부차기 경기), K리그 공식 기록은 전·후반만 진행 후 승부차기('PSO 경기') → 90분")}
M = []
for g in sorted(GAMES, key=lambda g: (g["date_local"], g["gameId"])):
    mn = MIN_FIX[g["gameId"]][0] if g["gameId"] in MIN_FIX else int(g["playedMinutes"])
    M.append([g["date_local"], opp(g), comp_of(g["competitionId"], g["round"]), mn])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip().rstrip("'")
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1"

def portal_ki(gid, kind):
    pid = PORTAL_OF.get(gid)
    if not pid or pid not in PM: return None
    out = []
    for r in PG.get(pid, []):
        if kind == "g" and r["ki_scorer"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
        if kind == "a" and r["ki_assist"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
    return out

# TM 도움 판정 (gameId|TM 분) -> (넣음?, 근거)  — K리그 공식 기록 범위 밖, 정상 유형(패스·크로스·코너·프리킥·빈칸)
A_CHECK = {
    "1018784|90": (True, "2014.8 전 TM 단독(정상 유형 'Cross'), ESPN 2009 경기는 도움자 자체를 적지 않음, 반대 출처 없음"),
    "985020|67": (True, "2014.8 전 TM 단독('Pass'), BBC 문자 중계(셀틱위키)는 도움자를 적지 않음(반대 출처 아님)"),
    "985032|72": (True, "TM + BBC 문자 중계 'Assist on the goal came from Sung-Yong Ki' + 기사"),
    "1054112|45+1": (True, "TM + BBC 문자 중계 'Assist by Sung-Yong Ki'"),
    "1055794|8": (False, "기사 2곳(가디언 'St Johnstone defending knocked a Ki Sung-yueng cross back into his path', 'Ki's cross was not cleared') = 상대 수비가 건드린 공 — 상대 맞고 굴절된 공은 도움 아님, 문자 중계도 도움자 없음"),
    "1055794|12": (False, "TM 'Shot on goal' — 기성용 프리킥을 골키퍼가 쳐낸 리바운드(기사 'Smith could only parry Ki's free-kick')"),
    "1054113|89": (False, "BBC 문자 중계 '88:45 Assist on the goal came from Du-Ri Cha' — 다른 도움자(TM과 어긋남)"),
    "1064258|84": (True, "TM + BBC 문자 중계·기사(프리킥 → 로녜 헤딩)"),
    "1093413|49": (True, "TM + BBC 문자 중계 'The assist for the goal came from Sung-Yeung Ki'"),
    "1121829|41": (True, "TM + BBC 문자 중계 'Assist by Sung-Yeung Ki'"),
    "1121830|28": (False, "BBC 문자 중계: 레들리 골 도움 = 카얄, 포레스트 골(33분) 도움 = 기성용, 스코츠먼 기사 'Forrest raced through the middle on to a Ki pass' → TM이 두 도움자를 바꿔 적음: 레들리 골 도움 빼고 포레스트 골 도움으로 옮김"),
    "1136017|76": (True, "TM + BBC 문자 중계 'Assist by Sung-Yeung Ki'"),
    "1136020|72": (True, "TM + BBC 문자 중계"),
    "1159726|64": (True, "TM + BBC 문자 중계·기사(코너킥 → 스톡스 헤딩)"),
    "1158995|32": (True, "TM + BBC 문자 중계"),
    "1159016|8": (True, "TM + BBC 문자 중계·기사(코너킥 → 멀그루 헤딩)"),
    "2285329|87": (True, "TM + 스완지 시티 구단 기사 'Ki Sung-Yueng set up Danny Graham'"),
    "2258991|49": (True, "TM + 구단 기사 목록 'Ben Davies 49. (Sung-yueng Ki)'·경기 기사 'Ki's pass reached Davies'; ESPN의 'Pablo Hernández'는 다른 장면(데 구즈만 슈팅) 문구가 붙은 것"),
    "2225715|71": (True, "TM + ESPN"),
    "2332207|69": (True, "TM + ESPN"),
    "2387198|119": (True, "2014.8 전 TM 단독('Pass'), 반대 출처 없음(ESPN은 이 경기 도움자를 적지 않음) — 확인 후보"),
    "2486664|90+2": (True, "TM + ESPN"),
    "2578105|27": (True, "TM + ESPN"),
    "2698386|45+2": (True, "TM + ESPN"),
    "2990426|45": (True, "TM + ESPN"),
    "2872370|53": (True, "TM + ESPN"),
    "2872402|32": (True, "TM + ESPN"),
    "3050274|65": (True, "TM + ESPN"),
    "3937511|69": (False, "2014.8 이후 TM 단독(FA컵: 공식 기록·ESPN 없음), 기사(서울신문·골닷컴 코리아)는 도움자를 적지 않음 — 다른 출처 2곳 없음"),
}
# 다른 득점에 붙일 도움(TM 도움자와 다름): gameId -> [(분 문자열, 득점자, 근거)]
A_MOVE = {"1121830": [("33", "James Forrest", "BBC 문자 중계 '32:02 Assist by Sung-Yeung Ki' + 스코츠먼 기사")]}
# K리그 공식 기록에만 있는 도움(규칙: 리그 공식 기록 도움은 유지)
PORTAL_ONLY_A = {"4263101": "Willyan"}
# 골 시각·순서 수정 (K리그 공식 기록)
G_FIX = {("3235410", "62"): ("58", "2008.10.4 인천전: TM 62분(2-2 동점골로 적음), K리그 공식 기록 후반 13분(58분) 기성용 골 1-1 → 2-1, 인천 동점골은 후반 17분 → 58분, 골 전 1-1"),
         ("3235410", "58"): ("62", "같은 경기 인천 보르코 골: TM 58분, 공식 기록 후반 17분(62분) — 순서 정렬용")}

judg, raw_rows, A_STATUS = [], [], []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도('Shot on goal' 뒤 자책골)"
    if t.startswith("Penalty"): return "PK 유도"
    if t.startswith("Handball"): return "PK 허용(상대 핸드볼 — 기성용 핸드볼로 상대 PK, TM API 도움 수에도 없음)"
    k = f'{gid}|{e["minute"]}'
    if G[gid]["competitionId"] in KCOMP:
        pl = portal_ki(gid, "a")
        if pl is None: sys.exit("공식 기록 없음 " + gid)
        if any(abs(m - mins(e["minute"])[0]) <= 3 for m, _, _, _ in pl):
            if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
            A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+K리그 공식 기록")); return None
        return "K리그 공식 기록과 어긋남(공식 기록: 이 골은 상대 자책골 등, 도움자 없음)"
    if k in A_CHECK:
        ok, why = A_CHECK[k]; A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음")); return "판정 없음"

for gid in sorted(EVS, key=lambda k: (G[k]["date_local"] if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}; d = g["date_local"]
    evs = list(EVS[gid])
    if gid == "3235410":   # 공식 기록 순서: 서울 11' · 인천 44' PK · 기성용 58' · 인천 62'
        evs.sort(key=lambda e: mins(G_FIX.get((gid, e["minute"]), (e["minute"],))[0])[0])
    for e in evs:
        if e["penalty"] == "1" and e.get("api_actionId") == "PSO": continue
        sd = e["side"][0]; before = (cnt["h"], cnt["a"]); cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and e["assist_id"] == ME: judg.append(("도움 아님(본인 PK 골의 본인 도움 표기)", d, opp(g), e["minute"]))
        if e["scorer_id"] == ME and is_og(e): judg.append(("자책골(기록 아님)", d, opp(g), e["minute"]))
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        for mstr, scorer, why in A_MOVE.get(gid, []):
            if e["minute"] == mstr and e["scorer"] == scorer:
                mi, dm = mins(mstr); raw_rows.append(("a", gid, mi, dm, gf, ga, 0, scorer, "moved"))
                A_STATUS.append((d, gid, mstr, scorer, "넣음(도움자 옮김): " + why))
        if not (is_g or is_a): continue
        mstr = e["minute"]
        if (gid, mstr) in G_FIX:
            judg.append(("시각 수정", d, opp(g), mstr, G_FIX[(gid, mstr)][1])); mstr = G_FIX[(gid, mstr)][0]
        mi, dm = mins(mstr)
        if is_a:
            why = assist_reason(e, d, gid)
            if why:
                judg.append(("도움 제외", d, opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], e["assist_type"]))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["penalty"] == "1" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))

# 공식 기록 단독 도움(점수는 공식 기록 득점 순서)
for gid, scorer_en in PORTAL_ONLY_A.items():
    g = G[gid]; pid = PORTAL_OF[gid]; side = side_of(gid)
    ourk = "서울" if g["clubId"] == "6500" else "포항"
    gf = ga = 0
    for r in sorted(PG[pid], key=lambda r: int(r["abs_min"])):
        if r["ki_assist"] == "1":
            raw_rows.append(("a", gid, int(r["abs_min"]), 0, gf, ga, 0, scorer_en, "portal"))
            A_STATUS.append((g["date_local"], gid, r["abs_min"], scorer_en, "넣음: K리그 공식 기록 단독 도움(" + r["desc"] + ")"))
        if r["team"] == ourk: gf += 1
        else: ga += 1

# 대조: TM 골 수 = 경기별 골 수
cnt_ = collections.Counter((r[1], r[0]) for r in raw_rows)
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
# 대조: K리그 공식 기록 골(경기별 수·시각·PK)
KL_G_DIFF = []
for gid, g in G.items():
    if g["competitionId"] not in KCOMP: continue
    pg = portal_ki(gid, "g")
    tg = sorted([r for r in raw_rows if r[1] == gid and r[0] == "g"], key=lambda r: r[2])
    pg = sorted(pg or [])
    if len(tg) != len(pg): KL_G_DIFF.append(("골 수", gid, g["date_local"], len(tg), len(pg))); continue
    for t, p in zip(tg, pg):
        if abs(t[2] - p[0]) > 2 or t[6] != p[1]: KL_G_DIFF.append(("골", gid, g["date_local"], t[2], t[6], p[0], p[1]))
# 대조: ESPN 골(이 선수 골 수·시각)
ESPN_G_DIFF = []
def is_ki(n): return bool(re.search(r"Ki Sung|Sung-?Yueng Ki", n or "", re.I))
for gid in G:
    if gid not in ESPNE: continue
    eg = sorted(mins(r["minute"].replace("'", ""))[0] for r in ESPNE[gid] if is_ki(r["scorer"]) and r["own_goal"] != "1" and "Own" not in r["type"])
    tg = sorted(r[2] for r in raw_rows if r[1] == gid and r[0] == "g")
    if len(eg) != len(tg) or any(abs(a - b) > 2 for a, b in zip(eg, tg)): ESPN_G_DIFF.append((gid, G[gid]["date_local"], tg, eg))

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
    if b in ("hon.js", "clubcolors.js", "finals.js", "ksy.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn); OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "the", "afc", "football", "united", "city", "real", "sv", "as", "ss", "athletic", "town", "county",
        "rovers", "albion", "wanderers", "al", "hyundai", "samsung", "motors", "ilhwa", "chunma", "sangmu", "citizen", "dragons", "steelers", "bluewings",
        "red", "osaka", "fk", "calcio", "west", "new", "aston", "villa", "manchester", "hotspur", "park", "queens", "rangers", "st", "hearts", "heart", "midlothian", "dundee"}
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

# K리그 최종 순위(영어 위키백과 시즌 문서·순위표 틀): 2007~2009 = 챔피언십 플레이오프 반영 최종 순위(이동국 자료와 같은 원자료),
# 2021·2024·2025 = elo/league_points_other.json 표(위키백과), 2022·2023·2026 = Template:<연도>_K_League_1_table team_order(2026은 12월 1일 무렵 현재)
# (TM 스플릿 표를 12팀으로 이어 붙인 raw/ranks.txt 값은 2021~2024 일부 순서가 위키백과와 달라 쓰지 않음 — judgments.md)
KR = {
    2007: ["Pohang Steelers", "Seongnam Ilhwa Chunma", "Suwon Samsung Bluewings", "Ulsan Hyundai", "Gyeongnam FC", "Daejeon Citizen", "FC Seoul",
           "Jeonbuk Hyundai Motors", "Incheon United", "Jeonnam Dragons", "Jeju United", "Daegu FC", "Busan IPark", "Gwangju Sangmu"],
    2008: ["Suwon Samsung Bluewings", "FC Seoul", "Ulsan Hyundai", "Jeonbuk Hyundai Motors", "Seongnam Ilhwa Chunma", "Pohang Steelers", "Incheon United",
           "Gyeongnam FC", "Jeonnam Dragons", "Jeju United", "Daegu FC", "Busan IPark", "Daejeon Citizen", "Gwangju Sangmu"],
    2009: ["Jeonbuk Hyundai Motors", "Seongnam Ilhwa Chunma", "Pohang Steelers", "Jeonnam Dragons", "FC Seoul", "Incheon United", "Gyeongnam FC",
           "Ulsan Hyundai", "Daejeon Citizen", "Suwon Samsung Bluewings", "Gwangju Sangmu", "Busan IPark", "Gangwon FC", "Jeju United", "Daegu FC"],
    2021: ["Jeonbuk Hyundai Motors", "Ulsan Hyundai", "Daegu FC", "Jeju United", "Suwon FC", "Suwon Samsung Bluewings", "FC Seoul", "Incheon United",
           "Pohang Steelers", "Seongnam FC", "Gangwon FC", "Gwangju FC"],
    2022: ["Ulsan Hyundai", "Jeonbuk Hyundai Motors", "Pohang Steelers", "Incheon United", "Jeju United", "Gangwon FC", "Suwon FC", "Daegu FC",
           "FC Seoul", "Suwon Samsung Bluewings", "Gimcheon Sangmu", "Seongnam FC"],
    2023: ["Ulsan Hyundai", "Pohang Steelers", "Gwangju FC", "Jeonbuk Hyundai Motors", "Incheon United", "Daegu FC", "FC Seoul", "Daejeon Hana Citizen",
           "Jeju United", "Gangwon FC", "Suwon FC", "Suwon Samsung Bluewings"],
    2024: ["Ulsan HD FC", "Gangwon FC", "Gimcheon Sangmu", "FC Seoul", "Suwon FC", "Pohang Steelers", "Jeju United", "Daejeon Hana Citizen",
           "Gwangju FC", "Jeonbuk Hyundai Motors", "Daegu FC", "Incheon United"],
    2025: ["Jeonbuk Hyundai Motors", "Daejeon Hana Citizen", "Gimcheon Sangmu", "Pohang Steelers", "Gangwon FC", "FC Seoul", "Gwangju FC", "FC Anyang",
           "Ulsan HD FC", "Suwon FC", "Jeju SK", "Daegu FC"],
    2026: ["FC Seoul", "Ulsan HD FC", "Daejeon Hana Citizen", "Gangwon FC", "Jeonbuk Hyundai Motors", "Incheon United", "Jeju SK", "FC Anyang",
           "Pohang Steelers", "Gimcheon Sangmu", "Bucheon FC 1995", "Gwangju FC"],
}
def kl_label(o, y):
    L = KR.get(y)
    if not L: return None
    cand = [i for i, n in enumerate(L) if key(n) == key(o)]
    if len(cand) != 1: return None
    r, n = cand[0] + 1, len(L)
    if y <= 2011: return f"K리그1 {y} {r}위/{n}팀 (K리그, 챔피언십 플레이오프 반영 최종 순위)"
    if y == 2026: return f"K리그1 {y} {r}위/{n}팀 (K League 1, 2026년 12월 1일 현재 순위)"
    return f"K리그1 {y} {r}위/{n}팀 (K League 1, 플레이오프·스플릿 뒤 최종 순위)"

# 그 밖 순위표(raw/ranks.txt: TM 표) — 스코틀랜드 1부(스플릿 뒤 최종)
RANKS = collections.defaultdict(dict)
for line in open(os.path.join(RAW, "ranks.txt"), encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) < 5 or p[0] == "league": continue
    RANKS[(p[0], p[1].split(" ")[0])][key(p[4])] = (int(p[2]), int(p[3]))
def other_label(o, d, s_):
    eu = f"{s_}-{str(s_ + 1)[2:]}"
    E_ = PTS.O["seasons"].get(f"스코틀랜드 1부 {eu}")   # 스코틀랜드 1부: 위키백과 최종표(TM 표는 스플릿 뒤 순서가 위키와 달라 쓰지 않음)
    if E_ and "tables" in E_:
        R = E_["tables"][0]["rows"]
        hit = [i for i, row in enumerate(R) if key(row[0]) == key(re.sub(r"\bFC\b|\.", "", o))]
        if len(hit) == 1: return f"스코틀랜드 1부 {eu} {hit[0] + 1}위/{len(R)}팀 (Scottish Premier League, 스플릿 뒤 최종 순위)"
    t = RANKS.get(("GB4", eu), {})
    if key(o) in t:
        r, n = t[key(o)]; return f"잉글랜드 4부 {eu} {r}위/{n}팀 (Football League Two, 리그 수준 추정)"
    return None

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, g):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o); y, mo = int(d[:4]), int(d[5:7]); s_ = y if mo >= 8 else y - 1
    if g["competitionId"] == "SC1" and mo == 7: s_ = y   # 2011.7.24 히버니언전: 2011-12 스코틀랜드 리그 개막(7.23) 뒤 경기 → 상대 수준은 2011-12
    kor = g["competitionId"] in ("RSK1", "RSKA", "KREL", "KLCP", "RKPO") or o in ("FC Seoul", "Pohang Steelers")
    seasons = [str(y)] if kor or o in ("Gamba Osaka", "Kashima Antlers") else [f"{s_}-{str(s_ + 1)[2:]}"]
    for s in seasons:
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            if _LRA["parse"](lv, d) and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o); return e, lv
    lv = kl_label(o, y) if kor else other_label(o, d, s_)
    if lv:
        e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["순위표 → 라벨"] += 1
        ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, seasons[0])] = (e, lv); return e, lv
    MISS.append((o, d, g["competitionId"], tuple(seasons))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note, desc in raw_rows:
    g = G[gid]; d = g["date_local"]; cid, rnd = g["competitionId"], g["round"]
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
KRE = re.compile(r"Sung-?yueng Ki|Ki Sung|기성용", re.I)
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "a" and KRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(기성용 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("기성용 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
        if r[0] == "g":
            hit = [x for x in oe if x[0] == "a" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("타인 도움 행(같은 시각) ↔ 기성용 골", b, r[9], r[4], hit[0][13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("기성용 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("seoksy", "2010-01-01"), ("celksy", "2012-08-24"), ("swaksy", "2013-09-01"), ("sunksy", "2014-07-01"),
         ("swaksy", "2018-07-01"), ("ncuksy", "2020-02-01"), ("mllksy", "2020-07-01"), ("seoksy", "2025-07-01"), ("pohksy", None)]
TM_CLUB = {"6500": "seoksy", "371": "celksy", "2288": "swaksy", "289": "sunksy", "762": "ncuksy", "237": "mllksy", "311": "pohksy"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(g["date_local"]) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"] + " " + g["date_local"])
CAL = {"seoksy", "pohksy"}
def season_of(d, club):
    y, m = int(d[:4]), int(d[5:7])
    if club in CAL: return str(y)
    s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
CLUBNAME = {"seoksy": "FC 서울", "celksy": "셀틱", "swaksy": "스완지 시티", "sunksy": "선덜랜드(임대)", "ncuksy": "뉴캐슬 유나이티드", "mllksy": "마요르카", "pohksy": "포항 스틸러스"}
ST = collections.OrderedDict((n, [0, 0, 0, 0]) for n in CLUBNAME.values())
for m in M: n = CLUBNAME[club_of(m[0])]; ST[n][0] += 1; ST[n][3] += m[3]
for r in E: n = CLUBNAME[club_of(r[9])]; ST[n][1 if r[0] == "g" else 2] += 1
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g"); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14)

if "--stat" in sys.argv:
    for k, v in ST.items(): print(k, v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, dict(ELO_SRC))
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("KL_G_DIFF", KL_G_DIFF); print("ESPN_G_DIFF", ESPN_G_DIFF)
    print(collections.Counter(season_of(m[0], club_of(m[0])) for m in M))
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_kisungyueng.py"), encoding="utf-8").read())   # NOTE_LINES
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "cwc", "acl", "mlp", "lg", "ac2", "clq", "elq", "elg"]:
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
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))
# 같은 경기 안 골 전 스코어 순서
byg = collections.defaultdict(list)
for r in E: byg[r[9]].append(r)
for d, rs in byg.items():
    rs = sorted(rs, key=lambda r: r[4])
    for a, b in zip(rs, rs[1:]):
        if (b[5], b[6]) < (a[5], a[6]) and not (b[5] >= a[5] and b[6] >= a[6]): problems.append(("스코어 순서", d))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const {PFX}_E={J(E)};\nconst {PFX}_M={J(M)};\nconst {PFX}_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "kleague_goal_diffs": KL_G_DIFF, "espn_goal_diffs": ESPN_G_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "table_label_diffs": TABLE_DIFF,
               "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
