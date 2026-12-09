#!/usr/bin/env python3
"""카푸 (Cafu, Transfermarkt 5937): raw/ -> cafu.json + players/cafu/caf.js (판정 근거는 judgments.md)

  python3 players/cafu/build_cafu.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/cafu/build_cafu.py --debug | --stat | --ties | --map | --applymap(스크래치 전용)

티아구 실바 build(같은 Elo 방식: 같은 경기 → 팀×시즌 통합표 → 직접 라벨)를 이 수집기 raw 형식에 맞춘 것.
Transfermarkt에 없는 상파울루 경기(RSSSF-Brasil 출전 명단 + 영어 위키백과 시즌 경기 상자 날짜)와
팔메이라스 경기(구단 공식 사이트 골 목록·기사 + 영어 위키백과 경기 상자)를 더함(judgments.md 2절).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "caf.js")
OUT_JSON = os.path.join(HERE, "cafu.json")
ME_KO = "카푸"
CUTOFF = "2026-12-07"
NO_ADD = "--noadd" in sys.argv          # Transfermarkt만(더한 경기 없이) 합계 비교용

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")             # 608경기(1군 공식 경기 전부, 유소년·2군 행 없음)
TM_DUP = {"4798504": "1993.9.26 크루제이루 홈 0-0: TM이 레코파 1차전(3296953)과 전국 리그 5라운드를 따로 적었지만 한 경기(두 대회 겸용, RSSSF-Brasil 한 경기) → 레코파 행 하나만"}
GAMES = [g for g in GAMES if g["gameId"] not in TM_DUP]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVR = rd("cafu_goal_assist_events.csv")

# ---------------------------------------------------------------- 클럽·시즌
# 상파울루(1989~1994) → 사라고사(1995.1~6) → [주벤투지 1995.7: 경기 자료 없음] → 팔메이라스(1995.7~1997) → 로마(1997~2003) → 밀란(2003~2008)
CLUBS = [("saocaf", "1995-01-12"), ("zarcaf", "1995-07-06"), ("palcaf", "1997-07-01"), ("romcaf", "2003-07-01"), ("milcaf", None)]
TM_CLUB = {"Sao Paulo FC": "saocaf", "Real Zaragoza": "zarcaf", "Palmeiras": "palcaf", "AS Roma": "romcaf", "AC Milan": "milcaf"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def season_of(d):
    y = int(d[:4]); m = int(d[5:7])
    if club_of(d) in ("saocaf", "palcaf"): return str(y)
    s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"

# ---------------------------------------------------------------- 대회 코드
def comp_of(cid, grp):
    r = grp.lower()
    if cid in ("IT1", "ES1", "BRA1", "BRP7"): return "lg"        # 1990년대 브라질 리그 결선(8강~결승)도 리그(호베르투 카를로스·히바우두 선례)
    if cid == "BCPF": return "dc"                                 # 캄페오나투 파울리스타: 단계와 관계없이 국내컵 낮은 비중(카카·카세미루·네이마르 선례)
    if cid in ("CIT", "CDR"):
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid in ("SCI", "USC", "RECO"): return "df"                 # 수페르코파 이탈리아나·UEFA 슈퍼컵·헤코파 수다메리카나: 국내컵 결승 비중
    if cid in ("WEPO", "KLUB"): return "cwc"                      # 인터콘티넨털컵·클럽 월드컵
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "CLQ": return "clq"
    if cid in ("UEFA", "EPP"):                                    # UEFA컵 1라운드는 유로파 예선, 그 뒤 유로파 토너먼트; 컵위너스컵도 유로파 비중
        if r.startswith("first round"): return "elq"
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"                                              # 조별·16강
    if cid in ("SCSA", "CCON"):                                   # 수페르코파 수다메리카나(바티스투타 선례)·코파 콘메볼: 수다메리카나 비중
        if r.startswith("quarter"): return "csak"
        if r.startswith("semi"): return "csasf"
        if r.startswith("final"): return "csaf"
        return "csa"
    sys.exit("모르는 대회 " + cid + " " + grp)

def ko_of(cid, grp):
    r = grp.lower()
    if "leg" in r: return 0
    if cid in ("IT1", "ES1", "BRA1", "BRP7"): return 0
    if r.startswith("group") or r == "": return 0
    return 1

def tie_rule(cid):
    if cid in ("CL", "CLQ", "UEFA", "EPP", "CIT", "CDR"): return (1, 1)   # UEFA 대회·코파 이탈리아·코파 델 레이: 원정 다득점·연장
    if cid in ("CLI", "SCSA", "RECO", "BCPF", "CCON"): return (0, 0)       # 남미 대회(2004년까지)·파울리스타 결선: 원정 다득점·연장 없이 승부차기
    if cid == "BRC": return (1, 0)                                         # 코파 두 브라질(2017까지): 원정 다득점, 연장 없음
    sys.exit("합산 규칙 없음 " + cid)

CLUB_ID = {"Sao Paulo FC": "585", "Real Zaragoza": "142", "Palmeiras": "1023", "AS Roma": "12", "AC Milan": "5"}
def side_of(gid):
    g, m = G[gid], MI[gid]
    c = CLUB_ID[g["club"]]
    if m["homeId"] == c: return "h"
    if m["awayId"] == c: return "a"
    sys.exit("편 판정 실패 " + gid)

OTHER_SCORE = {"3295551": (0, 2), "3295561": (1, 1)}   # TM에 1차전 연결 없음: RSSSF 리베르타도레스 1993(16강 뉴웰스 원정 0-2, 8강 플라멩구 원정 1-1)
TIE_PAIR = {}
for _r in MI.values():
    if _r["otherLegId"]: TIE_PAIR[_r["otherLegId"]] = _r["gameId"]
def other_leg(gid):
    if gid in OTHER_SCORE: return OTHER_SCORE[gid]
    g = G[gid]; c = CLUB_ID[g["club"]]
    oid = MI[gid]["otherLegId"] or g["otherLegId"]
    if not oid and gid in TIE_PAIR: oid = TIE_PAIR[gid]
    if not oid:   # 같은 대회·같은 상대·1차전(선수 경기 목록 안)
        for h in GAMES:
            if h["gameId"] != gid and h["competitionId"] == g["competitionId"] and h["opponent"] == g["opponent"] and abs(int(h["date_local"][:4]) - int(g["date_local"][:4])) <= 1 \
               and MI[h["gameId"]]["group"].replace("2nd", "1st").replace("2nd", "1st") == MI[gid]["group"].replace("2nd", "1st") and "1st" in MI[h["gameId"]]["group"]:
                oid = h["gameId"]
    if not oid or oid not in MI: sys.exit("다른 차전 없음 " + gid)
    o = MI[oid]
    if o["addition"] not in ("none", ""): sys.exit("다른 차전(1차전)에 승부차기/연장 " + gid)
    fh, fa = map(int, o["score"].split("-"))
    if o["homeId"] == c: return (fh, fa)
    if o["awayId"] == c: return (fa, fh)
    sys.exit("다른 차전 스코어 없음 " + gid)

def tie_of(gid):
    g = G[gid]; grp = MI[gid]["group"].lower()
    if "leg" not in grp: return None
    ag, et = tie_rule(g["competitionId"])
    s = side_of(gid)
    leg = 1 if "1st" in grp else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

def opp_raw(n): return re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", n).strip()
OPP_NAME = {"Lokomotiv Moscow": "Lokomotiv Moskau"}  # 통합표 표기
def opp(g): n = opp_raw(g["opponent"]); return OPP_NAME.get(n, n)

# ---------------------------------------------------------------- 출전(Transfermarkt)
MIN_FIX = {"4848367": 58}     # 1990.11.24 산투스 원정: TM 선발·출전 0분(카드 기록만) → RSSSF-Brasil 58분 퇴장
EST_SUB = 32                  # 분 자료 없는 교체 출전: 그라피치 선례(같은 시기 브라질 교체 출전 평균 32분)
MIN_EST = {"4748677": EST_SUB}  # 1992.10.20 수페르코파 올림피아전: TM 출전 분 없음, RSSSF-Brasil 교체 투입(분 없음)
M = []   # [date, opp, comp, min, est?]
MSRC = {}
for g in sorted(GAMES, key=lambda g: (g["date_local"], g["gameId"])):
    gid = g["gameId"]
    if gid in MIN_EST: mn = MIN_EST[gid]
    else: mn = MIN_FIX.get(gid, int(g["playedMinutes"] or 0))
    row = [g["date_local"], opp(g), comp_of(g["competitionId"], MI[gid]["group"]), mn]
    if gid in MIN_EST: row.append(1)
    M.append(row); MSRC[(g["date_local"], row[1])] = "TM"

# ---------------------------------------------------------------- 더한 경기 1: 상파울루(RSSSF-Brasil 출전 명단, 날짜는 영어 위키백과 시즌 경기 상자)
SP_NAME = {"PONTE PRETA": "AA Ponte Preta", "JUVENTUS": "CA Juventus", "AMÉRICA": "América FC (SP)", "ITUANO": "Ituano FC",
           "CATANDUVENSE": "GE Catanduvense", "NOROESTE": "EC Noroeste", "FERROVIÁRIA": "AFE Ferroviária", "SANTO ANDRÉ": "EC Santo André",
           "SANTOS": "Santos FC", "MOGI MIRIM": "Mogi Mirim EC", "CORINTHIANS": "Sport Club Corinthians Paulista", "PALMEIRAS": "Sociedade Esportiva Palmeiras",
           "SÃO JOSÉ": "São José EC", "BRAGANTINO": "CA Bragantino", "INTERNACIO": "AA Internacional (Limeira)", "BOTAFOGO": "Botafogo FC (SP)",
           "UNIÃO BANDEIRANTE": "União Bandeirante FC", "GRÊMIO": "Grêmio Foot-Ball Porto Alegrense", "CRICIÚMA": "Criciúma EC",
           "OLÍMPIA": "Olímpia FC", "RIO BRANCO": "Rio Branco EC (SP)", "MARÍLIA": "Marília AC", "SÃOCARLENSE": "GE Sãocarlense",
           "UNIÃO SÃO JOÃO": "União São João EC (SP)", "SÃO BENTO": "EC São Bento", "GUARANI": "Guarani Futebol Clube (SP)",
           "PORTUGUESA DE DESPO": "Portuguesa", "XV de Novembro D": "EC XV de Novembro (Piracicaba)", "NOVORIZONTINO": "Grêmio Novorizontino"}
def sp_name(h):
    for k, v in sorted(SP_NAME.items(), key=lambda kv: -len(kv[0])):
        if k in h: return v
    sys.exit("RSSSF 팀 이름 " + h)
RS = {(r["year"], r["match_no"]): r for r in rd("rsssfbr_spfc_matches.csv")}
RED = {("1990", "07"): 70, ("1990", "32"): 28}    # RSSSF 퇴장 시각
RSSSF_DUP = {("1992", "27"): "1992.5.20 크리시우마 원정 1-1 = TM 리베르타도레스 8강 2차전(RSSSF 머리말은 전국 리그로 잘못 적음)",
             ("1992", "36"): "1992.6.27 산투스 1-1 = TM 전국 리그 경기"}
SP_ADD = []      # (date, opp, comp, minutes, est, status, rsssf key, goals list[(min, gf, ga)])
SKIP_SP = []
def sp_comp(r):
    c = r["competition"]
    if c == "Paulista": return "dc"
    if c == "Brasileirao": return "lg"
    if c == "Copa do Brasil": return "dc"     # 1990 코파 두 브라질 1/32·1/16·1/8 결선 = 16강 이하
    sys.exit("RSSSF 대회 " + c)
for r in rd("sp_rsssf_apps_not_in_tm.csv"):
    if NO_ADD: break
    if not r["enwiki_date"]:
        SKIP_SP.append((r["year"], r["rsssf_match_no"], r["home"][:40], r["score"], r["away"][:40])); continue
    if (r["year"], r["rsssf_match_no"]) in RSSSF_DUP: continue
    home_sp = "SÃO PAULO" in r["home"]
    o = sp_name(r["away"] if home_sp else r["home"])
    st = r["rsssf_cafu"]; k = (r["year"], r["rsssf_match_no"])
    if st == "sub_in": mn, est = EST_SUB, 1
    elif k in RED: mn, est = RED[k], 0
    else: mn, est = 90, 1                               # 선발(교체 아웃 포함): 90분 추정(크레스포·베론·고딘 선례)
    goals = []
    gtxt = r["rsssf_cafu_goals"].strip()
    if gtxt:
        for part in gtxt.split(";"):
            sc, mi = part.split("@"); h, a = map(int, sc.split(":"))
            # RSSSF 점수는 홈:원정, 골 뒤 점수
            gf, ga = (h - 1, a) if home_sp else (a - 1, h)
            goals.append((int(mi), gf, ga))
    SP_ADD.append((r["enwiki_date"], o, sp_comp(r), mn, est, st, k, goals))

# ---------------------------------------------------------------- 더한 경기 2: 팔메이라스 1996~1997(구단 공식 사이트·Gazeta Esportiva·영어 위키백과 경기 상자)
PAL_ADD = [] if NO_ADD else [
 # date, opp, comp, minutes, est, why, goals[(min, gf, ga)], tie
 ("1996-02-04", "Mogi Mirim EC", "dc", 90, 1, "파울리스타 1단계 3라운드 3-0, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1996-02-28", "CS Sergipe", "dc", 90, 1, "코파 두 브라질 1라운드 원정 8-0(2차전 없음), 골: 구단 사이트·goal.com 득점자 + 영어 위키백과 34분", [(34, 2, 0)], None),
 ("1996-03-06", "Guarani Futebol Clube (SP)", "dc", 90, 1, "파울리스타 1단계 9라운드 3-1, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1996-03-16", "Botafogo FC (SP)", "dc", 90, 1, "파울리스타 1단계 원정 8-0, 골 81분: 구단 공식 골 목록(후반 36분)·영어 위키백과 81분", [(81, 7, 0)], None),
 ("1996-03-21", "América FC (SP)", "dc", 90, 1, "파울리스타 1단계 6-0, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1996-03-24", "Santos FC", "dc", 90, 1, "파울리스타 1단계 원정 6-0, 선발(구단 기사 명단, 마르쿠 오지우와 교체), 골 59분: 구단 공식 골 목록(후반 14분; 영어 위키백과 58분)", [(59, 3, 0)], None),
 ("1996-04-16", "Clube Atlético Mineiro", "dc", 90, 1, "코파 두 브라질 16강 2차전 홈 5-0(1차전 원정 2-1), 골: 구단 사이트 득점자 + 영어 위키백과 33분", [(33, 1, 0)], [2, 1, 2, 1, 1, 0]),
 ("1996-05-07", "Paraná Clube", "dk", 90, 1, "코파 두 브라질 8강 1차전 2-0, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1996-05-14", "Paraná Clube", "dk", 90, 1, "코파 두 브라질 8강 2차전 원정 3-1, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1996-06-07", "Grêmio Foot-Ball Porto Alegrense", "dsf", 90, 1, "코파 두 브라질 준결승 1차전 원정 1-2, 영어 위키백과 경기 상자 경고(출전)", [], None),
 ("1997-05-18", "Mogi Mirim EC", "dc", 90, 1, "파울리스타 2단계 8라운드 5-0, 구단 프로필·Gazeta Esportiva: 마지막 골(골 시각 자료 없어 골은 넣지 않음)", [], None),
]
for d, o, c, mn, est, st, k, gl in SP_ADD:
    row = [d, o, c, mn] + ([1] if est else [])
    M.append(row); MSRC[(d, o)] = "RSSSF"
for d, o, c, mn, est, why, gl, t in PAL_ADD:
    M.append([d, o, c, mn] + ([1] if est else [])); MSRC[(d, o)] = "PAL"
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움(Transfermarkt 경기 기록)
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
GOAL_MIN_FIX = {   # 골 시각: TM, 다른 두 출처가 같은 다른 시각이면 그 시각
 ("4848190", "60"): (65, "1990.9.9 포르투게자 원정: TM 60분, RSSSF-Brasil·영어 위키백과 65분"),
 ("5132528", "28"): (27, "1993.6.3 파울리스타 산투스전: TM 28분, RSSSF-Brasil·영어 위키백과 27분"),
 ("4732952", "69"): (70, "1994.10.30 팔메이라스전: TM 69분, RSSSF-Brasil·영어 위키백과 70분"),
 ("4733110", "56"): (55, "1994.11.27 플루미넨시전: TM 56분, RSSSF-Brasil·영어 위키백과 55분"),
 ("1023507", "79"): (78, "2001.10.16 로코모티브 원정: TM 79분, 이탈리아어 위키백과·RSSSF 유럽 대회 기록 78분"),
}
A_DROP = {   # 도움 아님
 ("5133528", "90+3"): "1992.12.5 파울리스타 결승 1차전 팔메이라스 원정 90+3분 하이 PK 골: TM 'penalty won'(PK 유도)",
 ("4797350", "70"): "1993.9.6 인테르나시오나우전 70분 지뉴 PK 골: TM 'penalty won'(PK 유도)",
 ("4412534", "72"): "1996.8.21 바스쿠전 72분 지알미냐 PK 골: TM 'penalty won'(PK 유도)",
 ("7055", "37"): "2004.5.16 브레시아전 37분 셰우첸코 골: TM 'shot on goal'(슈팅 리바운드)",
}
GOAL_DROP = {}
judg = []
raw_rows = []   # (type, date, opp, gid|None, min, dm, gf, ga, pk, note, comp, ko, tie, src)
for e in EVR:
    gid = e["gameId"]; g = G[gid]; side = side_of(gid)
    bh, ba = map(int, e["score_before_home_away"].split("-"))
    gf, ga = (bh, ba) if side == "h" else (ba, bh)
    mi, dm = mins(e["minute"])
    k = (gid, e["minute"])
    if e["kind"] == "own goal":
        judg.append(("본인 자책골(골 아님)", g["date_local"], opp(g), e["minute"])); continue
    if e["kind"] == "goal":
        if k in GOAL_MIN_FIX:
            mi = GOAL_MIN_FIX[k][0]; judg.append(("골 시각", GOAL_MIN_FIX[k][1]))
        pk = 1 if e["goalActionId"] == "204" else 0
        raw_rows.append(("g", g["date_local"], opp(g), gid, mi, dm, gf, ga, pk, 0, "TM"))
    elif e["kind"] == "assist":
        if k in A_DROP:
            judg.append(("도움 제외", A_DROP[k])); continue
        raw_rows.append(("a", g["date_local"], opp(g), gid, mi, dm, gf, ga, 0, e["scorer"], "TM"))
# 경기 수 대조
cnt = collections.Counter((r[3], r[0]) for r in raw_rows)
for gid, g in G.items():
    if cnt[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[8] for r in raw_rows if r[3] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)
for d, o, c, mn, est, st, k, gl in SP_ADD:
    for mi, gf, ga in gl: raw_rows.append(("g", d, o, None, mi, 0, gf, ga, 0, 0, "RSSSF"))
PAL_TIE = {}
for d, o, c, mn, est, why, gl, t in PAL_ADD:
    for mi, gf, ga in gl: raw_rows.append(("g", d, o, None, mi, 0, gf, ga, 0, 0, "PAL"))
    if t: PAL_TIE[d] = t

# ---------------------------------------------------------------- 이름·기존 자료
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())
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
TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "caf.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("maldini", "puyol", "mascherano", "chiellini"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "hamburger", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913",
        "1846", "05", "04", "96", "1919", "clube", "futebol", "esporte", "associacao", "regatas", "do", "da", "e", "sociedade", "esportiva", "ca", "ec", "aa"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
SAME_FALLBACK = []
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
def distinct(a, b, d):
    ss = {d[:4], eu(d)}
    return key(a) != key(b) and any((key(a), s) in TABLE for s in ss) and any((key(b), s) in TABLE for s in ss)
def same_match(o, d):
    cand = [(b, x) for b, x in BYDATE.get(d, []) if key(x[1]) == key(o)]
    if not cand:
        cand = [(b, x) for b, x in BYDATE.get(d, []) if toks(x[1]) and toks(x[1]) == toks(o) and not distinct(x[1], o, d)]
        if cand: SAME_FALLBACK.append((o, d, sorted({x[1] for b, x in cand})))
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
def lv_value(lv, d, o=None):
    p = _LRA["parse"](lv, d)
    if not p:
        v = _LRA["norank_value"](lv)
        if v is None: sys.exit("라벨 해석 실패 " + lv)
        return v
    v = _LRA["value"](*p)
    if v is None: sys.exit("라벨 값 없음 " + lv)
    if o is not None:
        b = _LRA["base"](p[0], p[1], p[2], p[3]); sdv = _LRA["sd"](p[0], p[1])
        if p[1] == 1 and p[0] in _LRA["BIG"]:
            vp = PTS.value(lv, o, b, sdv, _LRA["cv"])
        else:
            vp = PTS.value_other(lv, o, p[0], p[1], b, sdv, _LRA["cv"])
            hd = re.match(r"^(.*?) \d+위", lv.split(" (")[0])
            ent = PTS.O["seasons"].get(hd.group(1)) if hd else None
            if vp is None and ent and "skip" not in ent and not ent.get("ongoing"):
                MAPNEED.append((hd.group(1), o, lv))
        if vp is not None: v = vp
    return v

MAN = []
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_cafu.py"), encoding="utf-8").read())

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SA = {"BRA1", "BRP7", "BCPF", "CLI", "SCSA", "RECO", "CCON", "BR"}
def table_hit(o, ks):
    for s in ks:
        if (key(o), s) in TABLE:
            return collections.Counter(TABLE[(key(o), s)]).most_common(1)[0][0], s
    return None
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1 or (len(vals) > 1 and len({e for e, _ in vals}) == 1):
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    lv = man_get(o, d)
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, d[:4] if cid in SA else eu(d))] = (e, lv); return e, lv
    if cid in SA: h = table_hit(o, [d[:4]])
    elif cid == "WEPO" and d < "1997": h = table_hit(o, [eu(d)])
    else: h = table_hit(o, [eu(d)]) or table_hit(o, [d[:4]])  # 달력 연도 리그(러시아) 상대
    if h:
        (e, lv), s = h
        ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
        p = _LRA["parse"](lv, d)
        if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
        return e, lv
    MISS.append((o, d, cid)); return 0, "?"

E = []
for typ, d, o, gid, mi, dm, gf, ga, pk, note, src in raw_rows:
    if gid:
        g = G[gid]; cid, grp = g["competitionId"], MI[gid]["group"]
        comp = comp_of(cid, grp); ko = ko_of(cid, grp); t = tie_of(gid)
        et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    else:
        mrow = [m for m in M if m[0] == d][0]
        comp = mrow[2]; cid = "BR"; ko = 0; et = 0; t = PAL_TIE.get(d)
        if comp in ("dk", "dsf") or (comp == "dc" and d == "1996-02-28"): ko = 1
        if t: ko = 0
    elo, lv = opp_elo(o, d, cid)
    row = [typ, o, elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    if t: row.append(t)
    E.append(row)
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

# ---------------------------------------------------------------- 승점 표 map 줄
def tnorm(x): return norm(re.sub(r"\(.*?\)", " ", x))
def row_of(rows, o, rk):
    def sc(i):
        a, b = set(tnorm(o).split()) - STOP, set(tnorm(rows[i][0]).split()) - STOP
        if b and b <= a | {"fc"}: return 1.0
        return PTS.sim(tnorm(o), tnorm(rows[i][0]))
    if 0 < rk <= len(rows) and sc(rk - 1) >= 0.5: return sc(rk - 1), rk - 1
    return max((sc(i), i) for i in range(len(rows)))
MAP_LINES = {}
MAP_OVERRIDE = {}
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue
    rk = int(mm.group(2)); tabs = ent["tables"]
    best = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))
    sc_, ri, ti = best
    if (mm.group(1), o) in MAP_OVERRIDE: ti, ri = MAP_OVERRIDE[(mm.group(1), o)]; sc_ = 1.0
    MAP_LINES[(mm.group(1), o)] = (tabs[ti]["rows"][ri][0], [ti, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
if "--map" in sys.argv:
    for (h, k), v in sorted(MAP_LINES.items()): print(f"{h} | {k} | {v[0]} | {v[1]} {v[4]} sim={v[3]}")
    sys.exit(0)
if "--applymap" in sys.argv:
    if os.path.realpath(ROOT) == "/home/user/soc": sys.exit("정본에는 쓰지 않음")
    fp = os.path.join(ELO, "league_points_other.json"); O_ = json.load(open(fp, encoding="utf-8"))
    for (h, k), v in MAP_LINES.items(): O_["seasons"][h].setdefault("map", {})[k] = v[1]
    json.dump(O_, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("map 줄", len(MAP_LINES)); sys.exit(0)

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    seen = set()
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]):
        k = (o, v[1], v[2])
        if k in seen: continue
        seen.add(k); print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

# ---------------------------------------------------------------- 같은 경기 다른 선수 자료 대조(수정 없음)
def cmp_rows(a, b):
    d = []
    if abs(a[4] - b[4]) > 2: d.append(f"분 {a[4]}/{b[4]}")
    if (a[5], a[6]) != (b[5], b[6]): d.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: d.append(f"대회 {a[3]}/{b[3]}")
    if a[2] != b[2]: d.append(f"Elo {a[2]}/{b[2]}")
    if a[12] != b[12]: d.append(f"lv {a[12]}/{b[12]}")
    if a[7] != b[7] or (a[14] if len(a) > 14 else None) != (b[14] if len(b) > 14 else None): d.append(f"단판/합산 {a[7]}{a[14] if len(a) > 14 else ''}/{b[7]}{b[14] if len(b) > 14 else ''}")
    if a[10] != b[10]: d.append("연장")
    if a[8] != b[8]: d.append(f"PK {a[8]}/{b[8]}")
    return d
def same_team(a, b, d):
    if key(a) == key(b): return True
    return bool(toks(a)) and toks(a) == toks(b) and not distinct(a, b, d)
CROSS = []
VRE = re.compile(r"Cafu|카푸")
G_DATES = {m[0] for m in M}
DATE_NEAR = []
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
M_BY = {m[0]: m for m in M}
M_KEYS = {(m[0][:7], key(m[1])): m for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[9] not in G_DATES: continue
        if not same_team(x[1], M_BY[x[9]][1], x[9]): continue
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in E_BY[x[9]] if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(카푸 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        rs = E_BY[x[9]]
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("카푸 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1].startswith(f"{int(x[9][:4])}.{int(x[9][5:7])}.{int(x[9][8:])} "):
                    CROSS.append(("카푸 도움을 뺀 타인 골", b, x[9], x[4], x[13] if x[0] == "a" else "", j[1][:60]))
        if x[0] == "a" and not VRE.search(str(x[13] or "")):
            for r in rs:
                if r[0] == "g" and abs(r[4] - x[4]) <= 1: CROSS.append(("주의: 카푸 골에 다른 도움자", b, x[9], x[4], x[13]))
        if rs:
            dd = [t for t in cmp_rows(rs[0], x) if t.startswith(("Elo", "lv", "대회", "단판"))]
            if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, x[9], x[1], dd))
    for mm in om:
        m = M_BY.get(mm[0])
        if m and key(mm[1]) == key(m[1]) and mm[2] != m[2]:
            CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
        if not m:
            m2 = M_KEYS.get((mm[0][:7], key(mm[1])))
            if m2 and abs(int(mm[0][8:]) - int(m2[0][8:])) == 1: DATE_NEAR.append((b, m2[0], mm[0], m2[1]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for mm in om:
        m = M_BY.get(mm[0])
        if m and key(mm[1]) == key(m[1]): SHARED[b] += 1

for g in GAMES:
    if club_of(g["date_local"]) != TM_CLUB[g["club"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["club"])
PERIODS = [("상파울루", "1989~1994", None, "1995-01-12"), ("레알 사라고사", "1995", "1995-01-12", "1995-07-06"),
           ("팔메이라스", "1995~1997", "1995-07-06", "1997-07-01"), ("AS 로마", "1997~2003", "1997-07-01", "2003-07-01"), ("AC 밀란", "2003~2008", "2003-07-01", None)]
def per(lo, hi, src=None):
    inr = lambda d: (lo is None or d >= lo) and (hi is None or d < hi)
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(n, y, per(lo, hi)) for n, y, lo, hi in PERIODS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
N_ADD_SP = len(SP_ADD); N_ADD_PAL = len(PAL_ADD)
G_ADD_SP = sum(len(x[7]) for x in SP_ADD); G_ADD_PAL = sum(len(x[6]) for x in PAL_ADD)
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "더한 경기", N_ADD_SP, G_ADD_SP, N_ADD_PAL, G_ADD_PAL, "SKIP", SKIP_SP)
    for j in judg: print(j)
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
exec(open(os.path.join(HERE, "note_cafu.py"), encoding="utf-8").read())
NOTE = "\n".join(note_lines())
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "MAN", "elk", "elq", "elsf", "elf", "clg", "cl16", "TM "]:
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
by = collections.defaultdict(list)
for r in E: by[r[9]].append(r)
for d, rs in by.items():
    if d not in mdates: problems.append(("E 날짜가 M에 없음", d))
    gl = sorted(rs, key=lambda r: (r[4], r[5] + r[6]))
    for a, b in zip(gl, gl[1:]):
        if b[5] < a[5] or b[6] < a[6]: problems.append(("스코어 역순", d, a[4], b[4]))
for r in E:
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if not r[2] or r[12] == "?": problems.append(("Elo 없음", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    if NO_ADD:
        print(f"[더한 경기 없이] {NG}경기 {NGo}골 {NA}도움 {MIN_TOT}분"); sys.exit(0)
    open(OUT_JS, "w", encoding="utf-8").write(f"const CAF_E={J(E)};\nconst CAF_M={J(M)};\nconst CAF_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg,
               "cross_check": CROSS, "date_near": DATE_NEAR, "elo_sources": ELO_SRC, "added_sp": SP_ADD, "added_pal": PAL_ADD, "skipped_sp": SKIP_SP,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "map_need": sorted(set(MAPNEED)),
               "table_label_diffs": TABLE_DIFF, "map_lines": [[h, k, v[0], v[1]] for (h, k), v in sorted(MAP_LINES.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
