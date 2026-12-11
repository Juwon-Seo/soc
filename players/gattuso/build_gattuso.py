#!/usr/bin/env python3
"""젠나로 가투소 (Gennaro Gattuso, Transfermarkt 5813): raw/ -> gattuso.json + players/gattuso/gtu.js (판정 근거는 judgments.md)

  python3 players/gattuso/build_gattuso.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/gattuso/build_gattuso.py --debug | --stat | --ties

비디치 build 스크립트를 가투소 수집 raw 형식(라운드 이름 없음·골 분과 추가시간 칸 분리)에 맞춰 고친 것.
골은 영어 위키백과 시즌 경기 상자·fitbastats(레인저스)·RSSSF(유럽 대회)·calcio-seriea.net(시즌 골 수)·같은 경기 다른 선수 ESPN 기록과 대조,
도움은 Transfermarkt 경기 기록(2014.8 이전 선례). 레인저스 1998.8.18 리그컵 알로아전(Transfermarkt에 없음)은 fitbastats 라인업으로 추가(90분 추정).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "gtu.js")
OUT_JSON = os.path.join(HERE, "gattuso.json")
ME = "5813"
ME_KO = "젠나로 가투소"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)

# ---------------------------------------------------------------- 날짜·출전 분
# Transfermarkt 날짜가 다른 레인저스 경기: fitbastats 경기 쪽·영어 위키백과 시즌 문서 날짜
DATE_FIX = {"4168362": "1997-10-25",   # 던디 유나이티드 원정 1-2(TM 10.28 — 그날은 경기 없음; fitbastats·영어 위키 10.25 토요일)
            "2266703": "1998-10-01"}   # UEFA컵 1라운드 2차전 베이타르 예루살렘 홈 4-2(TM 9.29; fitbastats·영어 위키·RSSSF 10.1 목요일)
MIN_FIX = {}   # 출전 분은 Transfermarkt 그대로(퇴장·연장 반영)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
# 수집 raw에는 라운드 이름이 없어 대회·시즌·gameDay와 날짜로 라운드를 정함(같은 경기 다른 선수 자료의 대회 코드와 대조, judgments.md 6절).
LEAGUE = {"IT1", "IT2", "SC1", "C1"}   # 세리에A·세리에B·스코틀랜드 프리미어 디비전·스위스 슈퍼리그
CUP_CODE = {   # 국내컵(gameId → 코드)
    # 스코틀랜드 리그컵 1997-98: 2라운드·3라운드(16강) = 국내컵, 8강(연장 0-1 패) = 단계별
    "4510876": "dc", "4510875": "dc", "4256805": "dk",
    # 스코틀랜드컵 1997-98: 4라운드(16강) 마더웰 원정, 8강 재경기 던디 원정, 준결승 셀틱(햄던), 결승 하츠(셀틱 파크)
    "4256582": "dc", "4256571": "dk", "4072632": "dsf", "2372141": "df",
    # 코파 이탈리아(같은 경기 다른 밀란 선수 자료의 코드)
    "2428137": "dk",                     # 1999-00 8강 2차전 인테르
    "2428025": "dk", "2428030": "dk",    # 2000-01 8강 아탈란타
    "2427653": "dc", "2427655": "dc",    # 2001-02 16강 페루자(1차전은 다른 선수 자료 없음 — 2차전과 같은 라운드)
    "2427668": "dk",                     # 2001-02 8강 2차전 라치오
    "2427670": "dsf", "2427672": "dsf",  # 2001-02 준결승 유벤투스
    "2427640": "dk",                     # 2002-03 8강 2차전 키에보
    "2427644": "dsf",                    # 2002-03 준결승 2차전 페루자
    "2265593": "df",                     # 2002-03 결승 2차전 로마
    "2427454": "dk", "2427457": "dsf",   # 2003-04 8강 로마·준결승 라치오
    "2427410": "dc", "2427418": "dc",    # 2004-05 16강 팔레르모
    "2427375": "dc", "2427385": "dc",    # 2005-06 16강 브레시아
    "2427393": "dk",                     # 2005-06 8강 1차전 팔레르모
    "2366694": "dk", "2366255": "dk",    # 2006-07 8강 아레초(2차전은 다른 선수 자료 없음 — 1차전과 같은 라운드)
    "2366251": "dsf", "2366248": "dsf",  # 2006-07 준결승 로마
    "927209": "dc",                      # 2007-08 16강 2차전 카타니아
    "992177": "dk",                      # 2009-10 8강 우디네세
    "1067571": "dc",                     # 2010-11 16강 바리
    "1076007": "dsf",                    # 2010-11 준결승 1차전 팔레르모
    # 스위스컵 2012-13: 1·2·3라운드(16강) = 국내컵, 8강 로잔, 준결승 바젤
    "2256247": "dc", "2265353": "dc", "2275707": "dc", "2289367": "dk", "2299190": "dsf",
}
def cl_round(season, gd):
    """챔스 본선 gameDay → 코드. 2002-03까지 2단계 조별(1~12), 2003-04부터 조별(1~6)·16강(7·8)"""
    gd = int(gd); y = int(season[:2]); y = 1900 + y if y >= 90 else 2000 + y
    if y <= 2002:
        if gd <= 12: return "clg"
        return {13: "clk", 14: "clk", 15: "clsf", 16: "clsf", 17: "clf"}[gd]
    if gd <= 6: return "clg"
    return {7: "cl16", 8: "cl16", 9: "clk", 10: "clk", 11: "clsf", 12: "clsf", 13: "clf"}[gd]
def uefa_round(g):
    """UEFA컵(2009년 이전): 1라운드 = 유로파 예선, 2008-09 조별, 그 밖 2라운드~8강 = 유로파 토너먼트, 준결승"""
    s, gd = g["season"], int(g["gameDay"])
    if s in ("97/98", "98/99"): return "elq"                      # 레인저스 1라운드(스트라스부르·베이타르)
    if s == "01/02": return "elq" if gd <= 2 else ("elsf" if gd >= 11 else "elk")
    if s == "08/09": return "elq" if gd <= 2 else "elg"          # 1라운드 취리히, 조별
    sys.exit("UEFA 라운드 모름 " + g["gameId"])
def comp_of(g):
    cid = g["competitionId"]
    if cid in LEAGUE: return "lg"
    if cid in ("SCI", "USC"): return "df"                         # 수페르코파 이탈리아나·UEFA 슈퍼컵 = 국내컵 결승 비중
    if cid in ("KLUB", "WEPO"): return "cwc"                      # 클럽 월드컵 2007·인터콘티넨털컵 2003
    if cid in ("SCP", "SFA", "CIT", "SCC"): return CUP_CODE[g["gameId"]]
    if cid == "UEQ": return "elq"                                 # UEFA컵 예선(셸본·PAOK)
    if cid == "UEFA": return uefa_round(g)
    if cid == "CLQ": return "clq"                                 # 챔스 3차 예선
    if cid == "CL": return cl_round(g["season"], g["gameDay"])
    sys.exit("모르는 대회 " + cid)

# 골·도움 기록이 있는 두 경기 합산 경기: [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장](UEFA 대회 2020-21까지 원정 다득점·연장)
TIE = {"2267014": [2, 1, 1, 2, 1, 1],   # 1997.9.30 UEFA컵 1라운드 2차전 스트라스부르 홈(1차전 원정 1-2)
       "2266703": [2, 1, 1, 1, 1, 1],   # 1998.10.1 UEFA컵 1라운드 2차전 베이타르 홈(1차전 원정 1-1)
       "279":     [2, 1, 0, 0, 1, 1],   # 2004.3.10 챔스 16강 2차전 스파르타 프라하 홈(1차전 원정 0-0)
       "63795":   [2, 0, 1, 0, 1, 1]}   # 2006.8.22 챔스 3차 예선 2차전 츠르베나 즈베즈다 원정(1차전 홈 1-0)
TWO_LEG = {"clq", "cl16", "clk", "clsf", "elq", "elk", "elsf"}
def ko_of(code, gid):
    if code in ("lg", "clg", "elg"): return 0
    if gid in TIE: return 0
    return 1

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

# ---------------------------------------------------------------- 클럽·시즌
# 페루자(유스 출신) → 1997.7 레인저스 → 1998.10 살레르니타나 → 1999.7 밀란 → 2012.6.15 시옹(2013.2.25~5.13 감독 겸 선수)
CLUBS = [("pergt", "1997-07-01"), ("rangt", "1998-10-15"), ("salgt", "1999-07-01"), ("acmgt", "2012-06-15"), ("siogt", None)]
TM_CLUB = {"839": "pergt", "124": "rangt", "380": "salgt", "5": "acmgt", "321": "siogt"}
CAL = set()
JUL10 = {"rangt", "siogt"}   # 레인저스(1998.7.22 UEFA컵 예선 = 1998-99)·시옹(2012.7.15 개막전 = 2012-13): 7월 10일 기준
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    if club_of(d) in JUL10:
        y = int(d[:4]); s_ = y if d[5:] >= "07-10" else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# Transfermarkt에 없는 레인저스 경기: 경기 단위 출전 근거(라인업)가 있는 경기만, 출전 분 90분 추정(다섯째 값 1). 근거 raw/rangers_domestic.csv
ADD_M = [
 ["1998-08-18", "Alloa Athletic FC", "dc", 90, 1],   # 리그컵 3라운드 홈 4-0, fitbastats 라인업 선발(교체 아웃 기록 없음), 영어 위키 1998-99 시즌 통계 리그컵 1경기
]
M += ADD_M
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = str(s).strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def ev_minute(e):
    a = int(e["addedTime"] or 0)
    return f"{e['minute']}+{a}" if a else e["minute"]
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] == "Own-goal" or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

EV_MIN_FIX = {}   # 골 시각: Transfermarkt 그대로(judgments.md 3절)
G_DROP = {}       # TM 골 중 빼는 것 없음(2008.1.23 아탈란타전 16분 'Deflected shot on goal'은 다른 출처 모두 가투소 골)

SECOND_A = {(r["date_local"], r["tm_minute"]): r for r in rd("assists_second_sources.csv")}
A_CHECK = {}      # 개별 판정으로 넣거나 뺀 Transfermarkt 도움(키: 'gameId|분')
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{gid}|{mins(ev_minute(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, ev_minute(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if t == "Handball (opponent)": return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드·굴절('Shot on goal')"
    if t == "Deflected": return "굴절"
    s2 = SECOND_A.get((d, ev_minute(e)))
    if s2 and s2["second_source_assister"].startswith("Gattuso"):
        A_STATUS.append((d, gid, ev_minute(e), e["scorer"], "TM + " + s2["status"])); return None
    if d < GAP:
        A_STATUS.append((d, gid, ev_minute(e), e["scorer"], "2014.8 이전 TM 단독(유형 " + (t or "빈칸") + ") 선례대로 넣음")); return None
    sys.exit("2014.8 이후 판정 없는 도움 " + k)

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid)
    for e in EVS[gid]:
        sd = e["side"][0]
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        before = (ah - 1, aa) if sd == "h" else (ah, aa - 1)
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), ev_minute(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), ev_minute(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, ev_minute(e), e["scorer_id"]), ev_minute(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), ev_minute(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), ev_minute(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            if f"{gid}|{mi}" in G_DROP:
                judg.append(("골 제외", ldate(g), opp(g), ev_minute(e), G_DROP[f"{gid}|{mi}"])); continue
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))

cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)

# ---------------------------------------------------------------- 이름·기존 자료
ALIAS = {}
with open(os.path.join(ELO, "aliases.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if not row or row[0].startswith("팀"): continue
        for part in row[1].split(" / "):
            ALIAS[norm(part.rsplit(":", 1)[0])] = norm(row[0])
@functools.lru_cache(maxsize=None)
def key(n):
    k = norm(n)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME_KO: continue   # 이 선수만 쓴 팀-시즌만 건너뜀
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

KNOWN = {k for (k, s) in TABLE}
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "gtu.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(정본 data에 아직 없는 players/*/*.js, 읽기만)
for pth in sorted(glob.glob(os.path.join(os.path.dirname(HERE), "*", "*.js"))):
    b = os.path.basename(pth)
    if "src/data/" + b in TRACKED or os.path.dirname(pth) == HERE: continue
    try: P, oe, om = load_js(pth)
    except Exception: continue
    PAR["players/" + os.path.basename(os.path.dirname(pth)) + "/" + b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie", "1913", "1909", "1919", "1893", "1879", "1914", "1915"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN and toks(a) != toks(b): return False   # 서로 다른 두 팀
    return bool(toks(a)) and bool(toks(b)) and (toks(a) <= toks(b) or toks(b) <= toks(a))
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
def lv_value(lv, d, o=None):
    mm = re.match(r"^(\S+) (\d)부 (\d{4})(?:-(\d{2}))? 순위 없음", lv)
    if mm:
        cal = mm.group(4) is None; y = int(mm.group(3)) + (0 if cal else 1)
        return int(round(_LRA["base"](_LRA["KO"][mm.group(1)], int(mm.group(2)), y, cal)))
    p = _LRA["parse"](lv, d)
    if not p: sys.exit("라벨 해석 실패 " + lv)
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

MAN = {}   # 순위표 밖 상대: (key, 시즌) -> lv
def man(o, s, lv): MAN[(key(o), s)] = lv
exec(open(os.path.join(HERE, "man_gattuso.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(d):
    out = [season_of(d), eu(d), d[:4]]
    return list(dict.fromkeys(out))
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, season_of(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g)
    comp = comp_of(g); ko = ko_of(comp, gid)
    if comp in TWO_LEG and gid not in TIE: sys.exit("합산 정보 없음 " + gid)
    elo, lv = opp_elo(opp(g), d)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    if gid in TIE: row.append(TIE[gid])
    E.append(row)
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

if MISS:
    for x in sorted(set(MISS), key=lambda x: x[1]): print("Elo 없음:", x)
    if "--force" not in sys.argv: sys.exit(1)
if "--debug" in sys.argv:
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

# ---------------------------------------------------------------- 골 출처 대조(gattuso_goal_assist_events.csv)
GCHK = [r for r in rd("gattuso_goal_assist_events.csv") if r["role"] == "goal"]
GOAL_SRC = collections.Counter()
for r in GCHK:
    srcs = [n for n, c in (("위키", r["enwiki_matchbox_minute"] or r["enwiki_rangers_scorers"]), ("fitbastats", r["fitbastats"]), ("RSSSF", r["rsssf"]),
                           ("calcio-seriea", r["calcioseriea_goals_that_game"] not in ("", "-")), ("ESPN/FotMob", r["teammate_files_espn_fotmob"])) if c]
    GOAL_SRC[len(srcs)] += 1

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
    return d
CROSS = []
VRE = re.compile(r"Gattuso|가투소")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(가투소 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("가투소 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
            ha = [x for x in OED.get(r[9], []) if x[0] == "a" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if ha: CROSS.append(("같은 골에 다른 도움자", b, r[9], r[4], r[13], [x[13] for x in ha]))
        if r[0] == "g":
            hg = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 1 and same_team(x[1], r[1])]
            if hg: CROSS.append(("같은 골을 다른 선수도 득점", b, r[9], r[4], [x[4] for x in hg]))
    for r in E:
        for x in OED.get(r[9], []):
            if same_team(x[1], r[1]):
                dd = [t for t in cmp_rows(r, x) if t.startswith(("Elo", "lv", "대회", "단판"))]
                if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, r[9], r[1], x[1], dd))
                break
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        for mm in OMD.get(m[0], []):
            if same_team(mm[1], m[1]) and mm[2] != m[2]:
                CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
    for x in oe:
        if x[0] == "g":
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2 and same_team(x[1], j[2]):
                    CROSS.append(("TM 가투소 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60], x[13]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)
    for m in M:
        if any(same_team(mm[1], m[1]) for mm in OMD.get(m[0], [])): SHARED[b] += 1
DATE_DIFF = []
import datetime as _dt
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] != m[0] and mm[0][:4] == m[0][:4] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
MIN_DIFF = []   # 같은 경기 출전 분이 크게 다른 경우(연장 경기 등) — 보고만
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for m in M:
        for mm in om:
            if mm[0] == m[0] and same_team(mm[1], m[1]) and ((mm[3] > 90) != (m[3] > 90)) and max(mm[3], m[3]) > 90 and abs(mm[3] - m[3]) <= 3:
                MIN_DIFF.append((b, m[0], m[1], m[3], mm[3]))

# ---------------------------------------------------------------- 클럽·시즌 점검
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    if "/" in g["season"] and club_of(ldate(g)) not in CAL and season_of(ldate(g))[2:4] + "/" + season_of(ldate(g))[5:7] != g["season"]:
        sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g))
CLUB_KO = {"pergt": ("페루자", "1995~1997"), "rangt": ("레인저스", "1997~1998"), "salgt": ("살레르니타나", "1998~1999"),
           "acmgt": ("AC 밀란", "1999~2012"), "siogt": ("시옹", "2012~2013")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
_order = []
for m in M:
    if club_of(m[0]) not in _order: _order.append(club_of(m[0]))
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_ in _order]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME)
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "GOAL_SRC", dict(GOAL_SRC))
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("MIN_DIFF", MIN_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_gattuso.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "cwc", "clg", "cl16", "clq"]:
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const GTU_E={J(E)};\nconst GTU_M={J(M)};\nconst GTU_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "goal_sources": GOAL_SRC, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF, "minute_diffs": MIN_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
