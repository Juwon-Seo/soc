#!/usr/bin/env python3
"""나가토모 유토 (長友佑都, Transfermarkt 79522, ESPN 119082, J.League 9420): raw/ -> nagatomo.json + players/nagatomo/nag.js (판정 근거는 judgments.md)

  python3 players/nagatomo/build_nagatomo.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/nagatomo/build_nagatomo.py --debug | --stat | --ties

페페(pepe_kepler) build(같은 수집기 raw 형식)를 고친 것. TM raw에 라운드 이름이 없어 대회 코드는 TM 대회 id·경기 순번(gameDay)·
J.League 공식 기록의 대회 단계(raw/tm_vs_jleague.csv jl_comp)·컵 경기별 지정으로 정하고, 같은 경기 다른 선수 자료의 대회 코드와 대조(다르면 멈춤).
골은 TM 경기 기록 + ESPN keyEvent·J.League 공식 득점 기록·영어 위키 경기 상자(raw/goals_check.csv).
도움은 2014.8 전 TM(선례, 반박 자료가 있으면 뺌), 뒤는 TM + 두 번째 출처(ESPN keyEvent 도움자·경기 기사).
J리그 시즌 구분은 가가와(세레소) 선례: 2026년 6월까지 달력 연도, 2026년 7월부터 2026-27.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib, functools

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "nag.js")
OUT_JSON = os.path.join(HERE, "nagatomo.json")
ME = "79522"
ME_KO = "나가토모 유토"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {}
for r in rd("tm_two_leg_ties_extra.csv"):
    if r["other_leg"]: TIES_X[r["gameId"]] = r
JL = {r["gameId"]: r for r in rd("tm_vs_jleague.csv")}

# ---------------------------------------------------------------- 날짜·상대·출전 분
# 날짜: TM date_local(경기장 나라 시간대). TM 시각 미정 8경기(2007~2009 일본 컵, 중부유럽 자정 자리표시)는 TM 화면 날짜 — J.League 공식·구단 날짜와 같음.
# 위키 경기 상자와 다른 2경기(2012-11-03 유벤투스 원정, 2016-05-14 사수올로전)는 TM·ESPN·같은 경기 다른 선수 자료 날짜 그대로(judgments.md 2절).
DATE_FIX = {}
# 상대 이름: TM이 2019-20 튀르키예컵 5라운드 두 경기 상대를 Beykoz Anadolu Spor로 적었으나 실제 상대는 Tuzlaspor
#  (영어 위키 2019-20 갈라타사라이 시즌 경기 상자·TFF 경기 기록 링크(macId 218530·218546), 상대 득점자 사드크 바시·우무트 쇤메즈, 2차전 경기장 투즐라 —
#   같은 경기 벨한다·팔카오 자료도 Tuzlaspor)
OPP_FIX = {"3279514": "Tuzlaspor", "3283450": "Tuzlaspor"}
MIN_FIX = {}   # 출전 분: TM 그대로(J.League 공식과 1분 차이 3경기도 TM, judgments.md 2절)
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp(g):
    if g["gameId"] in OPP_FIX: return OPP_FIX[g["gameId"]]
    o = re.sub(r"\s*\(\s*-\s*\d{4}\)", "", g["opponent"]).strip()
    o = re.sub(r"\s*\(\s*\d{4}\s*-\s*\d{4}\)", "", o).strip()
    return o

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"JAP1", "IT1", "TR1", "FR1", "J1YV"}
SUPER = {"TRS", "FRCH"}   # 튀르키예 슈퍼컵·트로페 데 샹피옹 = 국내컵 결승 비중
CUP_CODE = {
    # 천황배: 2008 4라운드 센다이·8강 시미즈·준결승 가시와 / 2009 4라운드 센다이 / 2022 3라운드 나가사키 / 2023 3라운드 도쿄 베르디·16강 구마모토 /
    #  2024 3라운드 지바 / 2025 2라운드 가나자와·8강 우라와·준결승 마치다 / 2026 2라운드 나가노
    "3134047": "dc", "3134034": "dk", "3134031": "dsf", "3136214": "dc", "3832802": "dc", "4086167": "dc", "4115083": "dc",
    "4359391": "dc", "4608092": "dc", "4699856": "dk", "4699859": "dsf", "4985788": "dc",
    # 코파 이탈리아(인테르): 2010-11 준결승 로마 두 경기·결승 팔레르모 / 2011-12 16강 제노아 / 2012-13 16강 베로나·준결승 1차전 로마 /
    #  2013-14 3라운드 치타델라·16강 우디네세 / 2014-15 8강 나폴리 / 2015-16 16강 칼리아리·8강 나폴리·준결승 유벤투스 두 경기 / 2017-18 16강 포르데노네·8강 밀란
    "1076008": "dsf", "1097272": "dsf", "1101473": "df", "1168803": "dc", "2283361": "dc", "2287214": "dsf",
    "2361140": "dc", "2383889": "dc", "2529662": "dk", "2642872": "dc", "2646685": "dk", "2657264": "dsf", "2657265": "dsf",
    "2976451": "dc", "2982752": "dk",
    # 튀르키예컵(갈라타사라이): 2017-18 8강 2차전 코니아스포르 / 2019-20 5라운드 투즐라스포르 두 경기
    "2994090": "dk", "3279514": "dc", "3283450": "dc",
    # 쿠프 드 프랑스(마르세유) 2020-21 32강 카네 루시용
    "3525111": "dc",
}
def japc_stage(g):
    s = JL[g["gameId"]]["jl_comp"]
    if "予選" in s or "グループ" in s: return "group"
    if "準々決勝" in s: return "qf"
    if "決勝" in s and "準" not in s and "トーナメント 決勝" in s: return "final"
    if "1stラウンド" in s: return "r"
    sys.exit("모르는 리그컵 단계 " + s)
def comp_of(g):
    cid, gd = g["competitionId"], int(g["gameDay"])
    if cid in LEAGUE: return "lg"
    if cid in SUPER: return "df"
    if cid in ("JEMP", "CIT", "TRP", "FRC"): return CUP_CODE[g["gameId"]]
    if cid == "JAPC":
        st = japc_stage(g)
        return {"group": "dc", "r": "dc", "qf": "dk", "final": "df"}[st]
    if cid == "ELQ": return "elq"                           # 2012-13 3라운드 하이두크·플레이오프 바슬루이, 2014-15 플레이오프 스티아르난
    if cid == "EL": return "elg" if int(ldate(g)[5:7]) >= 9 else "elk"   # 9~12월 조별, 2월부터 32강·16강
    if cid == "CL":
        if gd <= 6: return "clg"
        if gd <= 8: return "cl16"
        if gd <= 10: return "clk"
    sys.exit("모르는 대회 " + cid + " " + str(gd))

def is_leg(g):
    c = comp_of(g)
    if c in ("lg", "clg", "elg"): return False
    if g["competitionId"] == "JAPC" and japc_stage(g) == "group": return False
    m = MI[g["gameId"]]
    return bool(m["firstLegScore"] or m["secondLegScore"]) or g["gameId"] in TIES_X or g["competitionId"] == "ELQ"

def ko_of(g):
    if g["competitionId"] == "J1YV": return 1   # 90분 무승부 없이 승부차기(가가와 선례: 무승부 기대 승점 1.5)
    if g["competitionId"] in LEAGUE: return 0
    if is_leg(g): return 0
    if comp_of(g) in ("clg", "elg"): return 0
    if g["competitionId"] == "JAPC" and japc_stage(g) == "group": return 0
    return 1

def tie_rule(cid, d):
    """(원정 다득점, 연장)"""
    if cid in ("CL", "ELQ", "EL"): return (1 if d < "2021-07-01" else 0, 1)
    if cid == "TRP": return (1 if d < "2021-08-01" else 0, 1)   # 튀르키예컵 두 경기: 2020-21까지 원정 다득점·연장(같은 경기 벨한다·팔카오 자료와 같음)
    if cid == "JAPC": return (1, 1)                              # 2009 나비스코컵 8강: 원정 다득점·연장(같은 라운드 오카자키 자료와 같음)
    if cid == "CIT": return (1, 1)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    x = TIES_X.get(gid)
    if x:
        m = re.match(r"(\d+) (\d{4}-\d{2}-\d{2}) \S+ \S+ (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return m.group(2), (int(m.group(3)), int(m.group(4)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]
    if not is_leg(g): return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g))
    od, (ours, theirs) = other_leg(gid)
    if ldate(g) < od: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

_OC = collections.defaultdict(set)
for r in rd("other_players_same_games.csv"):
    if r["other_date"] == r["nagatomo_date"]: _OC[r["nagatomo_gameId"]].add(r["other_comp"])
COMP_CHECK = [0, 0]
for gid, g in G.items():
    if gid in _OC:
        if _OC[gid] != {comp_of(g)}: sys.exit(f"대회 코드가 다른 선수 자료와 다름 {gid} {ldate(g)} {comp_of(g)} {_OC[gid]}")
        COMP_CHECK[0] += 1
    else: COMP_CHECK[1] += 1

# ---------------------------------------------------------------- 클럽·시즌
# FC 도쿄(2007 특별지정선수·2008 ~ 2010.5) → 2010.7 체세나 → 2011.1.31 인테르 → 2018.1 갈라타사라이 → 2020.9 마르세유 → 2021.9 FC 도쿄(같은 키)
CLUBS = [("toknag", "2010-07-01"), ("cesnag", "2011-01-31"), ("intnag", "2018-01-31"), ("galnag", "2020-09-01"), ("omnag", "2021-09-01"), ("toknag", None)]
TM_CLUB = {"6631": "toknag", "1429": "cesnag", "46": "intnag", "141": "galnag", "244": "omnag"}
CAL = {"toknag"}   # 달력 연도, 단 2026-07-01부터 7월 기준(2026-27) — 화면 seasonOf에 세레소(cerkg) 분기처럼 손으로 추가
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if y == 2020 and m == 8: s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_j(d):
    if d >= "2026-07-01":
        y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 7 else y - 1
        return f"{s_}-{str(s_ + 1)[2:]}"
    return d[:4]
def season_of(d):
    if club_of(d) in CAL: return season_j(d)
    return eu(d)
JCOMP = {"JAP1", "JAPC", "JEMP", "J1YV"}

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
@functools.lru_cache(maxsize=None)
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m

# 골 시각: TM 그대로(1분 차이는 TM: 2011-12-13 제노아 원정 68분·ESPN 67, 2013-09-01 카타니아 원정 57분·ESPN 56 등)
EV_MIN_FIX = {}

A_CHECK = {      # 개별 판정(judgments.md 4절): key "날짜|분" -> (넣음 여부, 근거)
    "2012-09-26|43": (False, "슈팅 리바운드 — ESPN(Opta) 문자 중계 '나가토모 오른발 슛 막힘' 직후 페레이라 골(도움자 없음), Sky Sports '나가토모의 슛이 수비에 맞고 페레이라에게'. 구단 경기 센터만 낮은 크로스로 적음"),
    "2014-08-28|47": (True, "2014.8 이후 Transfermarkt + FourFourTwo('또 한 번 정확한 나가토모 크로스를 오스발도가 헤더')·Forza Italian Football('나가토모 크로스를 머리로') 경기 기사"),
    "2014-08-28|51": (True, "2014.8 이후 Transfermarkt + FourFourTwo('51분 왼쪽을 돌파한 나가토모가 코바치치에게')·Forza Italian Football('박스 앞에서 나가토모 패스를 받아') 경기 기사"),
    "2018-03-03|18": (True, "2014.8 이후 Transfermarkt + Milliyet 경기 요약(왼쪽 나가토모 크로스를 고미스가 마무리)"),
    "2018-03-11|86": (True, "2014.8 이후 Transfermarkt + Yeni Şafak('86분 나가토모의 크로스에 시난 귀뮈시 발리')"),
    "2018-04-29|23": (True, "2014.8 이후 Transfermarkt + Daily Sabah·FourFourTwo(나가토모 낮은 크로스를 페르난두 마무리)"),
    "2018-08-05|79": (True, "2014.8 이후 Transfermarkt + Cumhuriyet·aspor('왼쪽 공격에서 나가토모가 박스 안 에렌 데르디요크에게')"),
    "2018-12-08|58": (True, "2014.8 이후 Transfermarkt + T24·BirGün 경기 기사(왼쪽 끝선에서 나가토모 크로스를 에렌 헤더)"),
    "2019-02-10|45": (False, "굴절·자책골 — Transfermarkt 골 유형 '굴절 슛', Fanatik 경기 요약은 벨한다 중거리 슛이 수비에 맞고 굴절, 다른 문장은 상대 휘세인 튀르크멘 자책골로 적음"),
    "2019-02-14|54": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움 나가토모"),
    "2021-02-20|69": (True, "2014.8 이후 Transfermarkt + ESPN keyEvent 도움 나가토모"),
    "2023-03-12|62": (True, "2014.8 이후 Transfermarkt + 게키사카 경기 기사(나가토모 정확한 크로스를 디에구 올리베이라 헤더)"),
    "2023-10-01|78": (False, "2014.8 이후 Transfermarkt 단독 — 게키사카 경기 기사는 다와라즈미다가 왼쪽에서 두 명을 개인기로 제치고 슈팅한 골로 적고 패스한 선수가 없음"),
    "2024-05-15|78": (True, "2014.8 이후 Transfermarkt + 게키사카 경기 기사('오른쪽 스로인 흐름에서 나가토모가 버텨 올린 크로스를 아라키가')"),
    "2025-04-16|56": (True, "2014.8 이후 Transfermarkt + 게키사카 경기 기사('세 번째 움직임으로 올라온 나가토모가 문전으로 다이렉트 크로스, 히안이 밀어 넣음')"),
    "2025-07-19|6": (True, "2014.8 이후 Transfermarkt + 게키사카 경기 기사(제목 '대표팀에서 돌아온 나가토모 2도움' — 이 경기 도움 2개)"),
    "2025-07-19|67": (True, "2014.8 이후 Transfermarkt + 게키사카 경기 기사(오른쪽 나가토모 크로스를 히안이 왼발 골, 제목 2도움)"),
}
SEC = {}
for r in rd("assists_second_sources.csv"): SEC[(r["date_local"], r["tm_minute"])] = r
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    k = f"{d}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Penalty"): return "PK 유도('" + t + "')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if is_og(e): return "상대 자책골 유도"
    if t == "Deflected" or "Deflected" in e["goal_desc"]: return "굴절"
    if d >= GAP: sys.exit("2014.8 이후 판정 없는 도움 " + k)
    s = SEC.get((d, tm_min(e))) or {}
    A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + "), 두 번째 출처: " + (s.get("second_source", "")[:160] or "?"))); return None

raw_rows, judg = [], []
for gid in sorted(EVS, key=lambda k: (ldate(G[k]) if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}
    for e in EVS[gid]:
        sd = e["side"][0]
        before = (cnt["h"], cnt["a"])
        cnt[sd] += 1
        ah, aa = map(int, e["score_home_away_after"].split("-"))
        if (ah, aa) != (cnt["h"], cnt["a"]): sys.exit(f"골 뒤 스코어 불일치 {gid} {tm_min(e)} {cnt} {e['score_home_away_after']}")
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(EV_MIN_FIX.get((gid, tm_min(e), e["scorer_id"]), tm_min(e)))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["penalty"] == "1" else 0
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
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "nag.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만): src/data에 아직 없는 players/*/*.js
for pth in glob.glob(os.path.join(os.path.dirname(HERE), "*", "*.js")):
    b = os.path.basename(pth)
    if os.path.dirname(pth) == HERE or "src/data/" + b in TRACKED: continue
    try: P, oe, om = load_js(pth)
    except Exception: continue
    PAR[os.path.relpath(pth, os.path.dirname(os.path.dirname(HERE)))] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg", "sd", "ca",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "united", "city", "deportivo", "balompie"}
@functools.lru_cache(maxsize=None)
def toks(n): return frozenset({t for t in norm(n).split() if t not in STOP and len(t) > 2})
@functools.lru_cache(maxsize=None)
def same_team(a, b):
    if key(a) == key(b): return True
    if key(a) in KNOWN and key(b) in KNOWN: return False   # 서로 다른 두 팀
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
exec(open(os.path.join(HERE, "man_nagatomo.py"), encoding="utf-8").read())   # 직접 라벨(출처는 judgments.md 5절)

def seasons_for(cid, d):
    if cid in JCOMP: return [season_j(d)]
    return [eu(d), d[:4]]
ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
SAME_BAD = set()
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d) if (o, d) not in SAME_BAD else ([], set())
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    k = key(o)
    for s in seasons_for(cid, d):
        if (k, s) in MAN:
            lv = MAN[(k, s)]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨(순위표 밖)"] += 1
            ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            p = _LRA["parse"](lv, d)
            if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            return e, lv
    MISS.append((o, d, cid, eu(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid = g["competitionId"]
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d, cid)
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
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid = g["competitionId"]
    comp = comp_of(g); ko = ko_of(g)
    elo, lv = opp_elo(opp(g), d, cid)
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
    print(ELO_SRC)
    for (o, d), v in sorted(ELO_LOG.items(), key=lambda kv: kv[0][1]): print(d, o, v)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    sys.exit(0)
if "--ties" in sys.argv:
    for r in E:
        if len(r) > 14 or r[7] or r[10]: print(r[:2], r[3], r[9], r[0], r[4], r[5], r[6], r[7], r[10], r[11], r[14] if len(r) > 14 else "")
    sys.exit(0)

# ---------------------------------------------------------------- 골 대조(ESPN·J.League 공식·영어 위키 경기 상자)
GC = [r for r in rd("goals_check.csv") if r["role"] == "goal"]
ESPN_N = sum(1 for r in GC if r["espn_nagatomo_events"].strip())
JL_N = sum(1 for r in GC if r["jleague_official"].strip())
WIKI_N = sum(1 for r in GC if r["enwiki_box"].strip())
GC2_N = sum(1 for r in GC if int(r["n_confirming_sources"]) >= 1)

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
VRE = re.compile(r"Nagatomo|나가토모")
G_DATES = {m[0] for m in M}
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[0] == "a" and VRE.search(str(x[13] or "")) and x[9] in G_DATES:
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(나가토모 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    OED = collections.defaultdict(list)
    for x in oe: OED[x[9]].append(x)
    for r in E:
        if r[0] == "a":
            hit = [x for x in OED.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("나가토모 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("TM 나가토모 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:60]))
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
            if mm[0] != m[0] and mm[2] == m[2] and same_team(mm[1], m[1]) and abs((_dt.date.fromisoformat(mm[0]) - _dt.date.fromisoformat(m[0])).days) == 1:
                DATE_DIFF.append((b, m[0], mm[0], m[1]))
MIN_DIFF = []
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    OMD = collections.defaultdict(list)
    for mm in om: OMD[mm[0]].append(mm)

# ---------------------------------------------------------------- 클럽·시즌 점검
SEASON_TM_EXC = {"4985788"}   # 2026-08-26 천황배 2라운드 나가노: TM 시즌 '2026', 여기서는 2026-27(가가와 선례: 2026.7부터 2026-27, 일본어 위키도 2026-27)
for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s = season_of(ldate(g))
    tms = s if club_of(ldate(g)) in CAL and "-" not in s else s[2:4] + "/" + s[5:7]
    if g["gameId"] in SEASON_TM_EXC: continue
    if tms != g["season"]: sys.exit("시즌 불일치 " + g["gameId"] + " " + g["season"] + " " + ldate(g) + " " + s)
CLUB_KO = {"toknag": "FC 도쿄", "cesnag": "체세나", "intnag": "인테르", "galnag": "갈라타사라이", "omnag": "마르세유"}
SPELLS = []
_st = "0000"
for k_, u in CLUBS:
    SPELLS.append((k_, _st, u or "9999")); _st = u or "9999"
def per(sp):
    k_, a_, b_ = sp
    inr = lambda d: a_ <= d < b_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
def yrs(sp):
    ds = [m[0] for m in M if sp[1] <= m[0] < sp[2]]
    a_, b_ = ds[0][:4], ds[-1][:4]
    if sp[2] == "9999": return a_ + "~"
    return a_ if a_ == b_ else a_ + "~" + b_
ST = [(CLUB_KO[sp[0]], yrs(sp), per(sp)) for sp in SPELLS if per(sp)[0]]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("GOAL 2nd", GC2_N, "ESPN", ESPN_N, "JL", JL_N, "WIKI", WIKI_N, "COMP_CHECK", COMP_CHECK)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    print("MAPNEED", sorted(set(MAPNEED)))
    print("DATE_DIFF", DATE_DIFF)
    print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_nagatomo.py"), encoding="utf-8").read())
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elg", "clg", "cl16", "clk", "lg",
            "JAP1", "JAPC", "JEMP", "J1YV", "IT1", "CIT", "TR1", "TRP", "TRS", "FR1", "FRC", "FRCH", "ELQ", "CL", "EL",
            "toknag", "cesnag", "intnag", "galnag", "omnag", "cerkg"]:
    if re.search(r"(?<![A-Za-z])" + re.escape(bad) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + bad)

# ---------------------------------------------------------------- 일관성 점검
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
    open(OUT_JS, "w", encoding="utf-8").write(f"const NAG_E={J(E)};\nconst NAG_M={J(M)};\nconst NAG_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()},
               "table_label_diffs": TABLE_DIFF, "points_map_needed": sorted(set(MAPNEED)), "date_diffs": DATE_DIFF,
               "shared_games": dict(SHARED), "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
