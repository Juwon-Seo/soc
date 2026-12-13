#!/usr/bin/env python3
"""알렉스 산드루 (Alex Sandro Lobo Silva, Transfermarkt 79960): raw/ -> alexsandro.json + players/alexsandro/als.js (판정 근거는 judgments.md)

  python3 players/alexsandro/build_alexsandro.py [--out <data 폴더>]   # 스크래치 검증: SOC_ROOT=<복사본> … --out <복사본>/src/data
  python3 players/alexsandro/build_alexsandro.py --debug | --stat | --ties | --map

카세미루·카일 워커 build(같은 수집기 raw 형식, 같은 Elo 방식: 같은 경기 → 팀×시즌 통합표 → 직접 라벨)를 알렉스 산드루에 맞춘 것.
라운드는 Transfermarkt 경기 JSON의 competitionGroupId(raw/tm_rounds.csv: AF 16강·VF 8강·HF 준결승·FF 결승, H/R 1·2차전, 문자·숫자 조).
Transfermarkt에 없는 캄페오나투 파라나엔시 2009·2010 경기(raw/athletico_paranaense_2009_2010_state.csv)와 2026.5.7 리베르타도레스 메데인 원정(5분 중단·몰수)을 더함.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "als.js")
OUT_JSON = os.path.join(HERE, "alexsandro.json")
ME = "79960"
ME_KO = "알렉스 산드루"
CUTOFF = "2026-12-13"
GAP = "2014-08-01"

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = [g for g in rd("tm_games.csv") if g["team_level"] == "senior"]
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
RND = {r["gameId"]: r["competitionGroupId"] for r in rd("tm_rounds.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
TIES_X = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
SEC = {(r["date_local"], r["tm_minute"], r["tm_scorer"]): r for r in rd("assists_second_sources.csv")}

# ---------------------------------------------------------------- 날짜·출전 분
DATE_FIX = {"4160852": "2010-07-28", "4160853": "2010-08-04"}   # 코파 두 브라질 2010 결승 1·2차전: TM 시각 없음·7.29/8.5 → 실제 7.28·8.4(영어 위키백과 2010 산투스 시즌, 네이마르 자료)
MIN_FIX = {"2426579": 90}   # 2014.4.27 타사 다 리가 준결승 벤피카전: TM 120 / 연장 없이 바로 승부차기(대회 규정, 위키백과 경기 상자 aet 빈칸) → 90
def ldate(g): return DATE_FIX.get(g["gameId"], g["date_local"])
def opp_raw(n): return re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{4})?\s*\)", "", n).strip()
def opp(g): return opp_raw(g["opponent"])

# ---------------------------------------------------------------- 라운드(Transfermarkt competitionGroupId)
def rnd_of(g):
    c = RND.get(g["gameId"], ""); cid = g["competitionId"]
    if cid in ("BRA1", "IT1", "PO1"): return "league"
    leg = " 1st leg" if c.endswith("H") and len(c) == 3 else (" 2nd leg" if c.endswith("R") and len(c) == 3 else "")
    b = c[:2]
    if b == "AF": return "last 16" + leg
    if b == "VF": return "quarter-finals" + leg
    if b == "HF": return "semi-finals" + leg
    if b == "FF": return "final" + leg
    if b in ("ZR", "2R") and cid == "EL": return "intermediate stage" + leg     # 유로파 32강(2011-12·2013-14)·녹아웃 플레이오프(2022-23)
    if b == "QR": return "qualifying" + leg
    if b == "5R": return "fifth round" + leg                                      # 코파 두 브라질 2026 5라운드(1부 팀 첫 라운드)
    if cid == "FIC1" and c in ("2R", "3R"): return "intercontinental " + c        # 인터콘티넨털컵 2025 '아메리카 더비'·'챌린저컵'
    if cid == "POPO" and c in ("3R", "4R"): return "round " + c[0]
    if re.fullmatch(r"[A-H]|\d", c) or c == "": return "group"                   # 조별(챔스·리베르타도레스·타사 다 리가·클럽 월드컵), 주 리그 리그 단계
    sys.exit("라운드 모름 " + g["gameId"] + " " + cid + " " + c)

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"BRA1", "IT1", "PO1"}
STATE = {"BCP1", "BCPF", "BRCG", "BRPR"}           # 주 선수권(파울리스타·카리오카·파라나엔시): 단계와 관계없이 국내컵 낮은 비중(아드리아누·카세미루·네이마르 선례)
SUPER = {"SCI", "POSU", "SCBR", "RECO"}             # 수페르코파 이탈리아나·수페르타사·수페르코파 두 브라지우·레코파 = 국내컵 결승 비중
CUPS = {"CIT", "BRC", "POPO", "POCP"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in STATE: return "dc"
    if cid in SUPER: return "df"
    if cid in CUPS:
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"
    if cid == "CLQ": return "clq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r.startswith("final"): return "clf"
    if cid == "EL":
        if r.startswith("semi"): return "elsf"
        if r.startswith("final"): return "elf"
        return "elk"
    if cid == "CLI":
        if r.startswith("quarter"): return "libk"
        if r.startswith("semi"): return "libsf"
        if r.startswith("final"): return "libf"
        return "lib"
    if cid in ("KLUB", "FIC1"): return "cwc"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if "leg" in r: return 0
    if cid in LEAGUE: return 0
    if r.startswith("group"): return 0                 # 조별·주 리그 리그 단계·클럽 월드컵 2025 조별(리그식)
    return 1

def tie_rule(cid, d, rnd):
    """(원정 다득점, 연장)"""
    r = rnd.lower()
    if cid in ("CL", "EL", "CLQ"): return (1, 1) if d < "2021-07-01" else (0, 1)
    if cid == "CIT": return (1, 1) if d < "2022-07-01" else (0, 1)
    if cid == "BRC": return (1, 0) if d < "2018-01-01" else (0, 0)    # 코파 두 브라질: 2017까지 원정 다득점·연장 없음, 2018~ 둘 다 없음
    if cid in STATE: return (0, 0)                                       # 주 선수권 두 경기 라운드: 원정 다득점·연장 없음
    if cid in ("CLI", "RECO"):
        if d >= "2022-01-01": return (0, 0)
        if r.startswith("final"): return (0, 1) if d >= "2008-01-01" else (0, 0)
        return (1, 0)
    sys.exit("합산 규칙 없음 " + cid)

def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)

def other_leg(gid):
    x = TIES_X.get(gid)
    if x:
        m = re.search(r" (\d+)-(\d+) \(club-opp\)", x["other_leg"])
        if m: return (int(m.group(1)), int(m.group(2)))
    sys.exit("다른 차전 없음 " + gid)

def tie_of(gid):
    g = G[gid]; rnd = rnd_of(g).lower()
    if "leg" not in rnd: return None
    s = side_of(gid)
    ag, et = tie_rule(g["competitionId"], ldate(g), rnd)
    leg = 1 if "1st" in rnd else 2
    if leg == 1: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    ours, theirs = other_leg(gid)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 클럽·시즌
# 아틀레치쿠 파라나엔시(2008.10 1군 첫 경기 → 2010.2 이적) → 산투스(2010.3~2011.8) → 포르투(2011.8~2015.8) → 유벤투스(2015.8~2024.6) → 플라멩구(2024.9~)
CLUBS = [("capals", "2010-03-01"), ("sanals", "2011-08-01"), ("porals", "2015-09-01"), ("juvals", "2024-09-01"), ("flaals", None)]
TM_CLUB = {"679": "capals", "221": "sanals", "720": "porals", "506": "juvals", "614": "flaals"}
CAL = {"capals", "sanals", "flaals"}
def club_of(d):
    for k, u in CLUBS:
        if u is None or d < u: return k
def eu(d):
    y = int(d[:4]); m = int(d[5:7]); s_ = y if m >= 8 else y - 1
    if d.startswith("2020-08"): s_ = 2019
    return f"{s_}-{str(s_ + 1)[2:]}"
def season_of(d):
    if club_of(d) in CAL: return d[:4]
    return eu(d)

# ---------------------------------------------------------------- 출전
M = []
for g in sorted(GAMES, key=lambda g: (ldate(g), g["gameId"])):
    M.append([ldate(g), opp(g), comp_of(g["competitionId"], rnd_of(g)), MIN_FIX.get(g["gameId"], int(g["playedMinutes"]))])
# Transfermarkt에 없는 경기(judgments.md 2절). 분: 기록표·기사로 확인되면 그 값, 아니면 선발 90분·교체 32분 추정(카푸 선례)
EST_SUB = 32
STATE_ADD = [   # (날짜, 상대, 분, 추정 여부, 근거)
    ("2009-01-25", "Rio Branco SC (PR)", EST_SUB, 1, "후반 교체 투입(Gazeta do Povo·Tribuna PR), 88분 골"),
    ("2009-01-29", "Foz do Iguaçu FC", 90, 0, "선발·교체 없음(Gazeta do Povo 기록표)"),
    ("2009-02-01", "Coritiba FBC", EST_SUB, 1, "교체 투입(Gazeta do Povo 경기 기사)"),
    ("2009-02-04", "J. Malucelli", 45, 0, "하프타임 교체 투입(Gazeta do Povo 기록표·Jornal de Brasília)"),
    ("2009-02-07", "Cascavel CR", 90, 1, "선발(Tribuna PR 경기 기사, 기록표 없음)"),
    ("2009-02-11", "Toledo Colônia Work", 90, 0, "선발·교체 없음(Gazeta do Povo 기록표)"),
    ("2009-02-14", "Nacional AC (PR)", EST_SUB, 1, "교체 투입(Gazeta do Povo 기록표)"),
    ("2009-05-03", "Cianorte FC", 90, 1, "선발(Gazeta do Povo·Jornal de Brasília), 2단계 7라운드 우승 확정 경기"),
    ("2010-01-27", "Cascavel CR", 90, 1, "선발 뒤 교체(Gazeta do Povo 기록표, 교체 시각 없음)"),
    ("2010-01-30", "Corinthians Paranaense", 90, 1, "선발 추정(Gazeta do Povo 경기 기사: 17분 슈팅, 기록표 없음)"),
    ("2010-02-03", "Cianorte FC", 90, 1, "선발 뒤 교체(Gazeta do Povo 기록표, 교체 시각 없음)"),
]
NO_ADD = set(a for a in sys.argv if a.startswith("--no-"))
for d, o, mn, est, why in STATE_ADD:
    if "--no-state2010" in NO_ADD and d.startswith("2010"): continue
    if "--no-0130" in NO_ADD and d == "2010-01-30": continue
    M.append([d, o, "dc", mn] + ([1] if est else []))
FORFEIT = ("2026-05-07", "Independiente Medellín", "lib", 5)   # 리베르타도레스 조별 원정: 5분 관중 소요로 중단, 플라멩구 3-0 몰수승. ESPN 선발·위키백과 출전, TM 명단 외 → 실제 뛴 5분(그라스호퍼·로마 몰수 경기 선례)
if "--no-forfeit" not in NO_ADD: M.append(list(FORFEIT))
M.sort(key=lambda m: m[0])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def tm_min(e):
    m = e["minute"].strip()
    if e.get("addedTime") and e["addedTime"] not in ("", "0") and "+" not in m: m = f"{m}+{e['addedTime']}"
    return m
def is_og(e): return e["own_goal"] == "1" or e["goal_desc"] in ("Own-goal", "Own goal") or e["api_actionId"] == "206"
def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(n.split())

A_CHECK = {   # 개별 판정(judgments.md 4절): "gameId|분" -> (넣음, 근거)
 "2464768|11": (False, "2014.8 이후 Transfermarkt 단독: 2014.8.15 마리티무전 11분 후벵 네베스 골 — 경기 기사는 코너킥 뒤 흘러나온 공으로 적고 알렉스 산드루 크로스는 팬 블로그뿐"),
 "2526214|45": (True, "2015.4.11 히우 아브 원정 다닐루 골: Público 경기 기사(알렉스 산드루가 공을 지킨 뒤 가운데 다닐루에게 줌). JUP는 다닐루 단독 돌파로 적음 — Transfermarkt+Público 2곳"),
 "2526262|44": (True, "2015.5.17 벨레넨스스 원정 잭슨 마르티네스 헤더: SAPO 문자 중계(왼쪽 크로스, 가까운 포스트 헤더). Maisfutebol 문자 중계는 상대 자책골 가능성을 적었으나 공식 기록·Transfermarkt는 잭슨 골"),
 "2586586|8": (True, "2015.8.15 비토리아 기마랑이스전 아부바카르 골: Sports Mole('알렉스 산드루의 크로스를 아부바카르가 밀어 넣음')·Maisfutebol·SAPO(수비수 맞고 굴절 언급) — Transfermarkt 유형 '크로스', 패스 자체가 굴절돼 간 것이 아님"),
 "2845364|25": (True, "2017.5.17 코파 이탈리아 결승 보누치 골: 디발라 코너킥을 알렉스 산드루가 머리로 의도적으로 떨궈 줌(Juventus.com·PA 경기 기사) — Transfermarkt 유형 '헤더'"),
 "3081301|11": (True, "2019.3.8 우디네세전 킨 골: ESPN 득점 기록엔 도움자 없음. Juventus.com 경기 기사('낮은 크로스를 킨이 연결')·Sports Illustrated('알렉스 산드루의 크로스를 밀어 넣음') — 다른 출처 2곳"),
}
A_STATUS = []
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty"): return "PK 유도('Penalty: Fouled player')"
    if t.startswith("Handball"): return "상대 핸드볼 PK"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t == "Deflected": return "굴절"
    k = f"{gid}|{mins(tm_min(e))[0]}"
    if k in A_CHECK:
        ok, why = A_CHECK[k]
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    s = SEC.get((d, tm_min(e), e["scorer"])) or SEC.get((e["date_local"], e["minute"], e["scorer"])) or {}
    if d < GAP:
        sec = "영어 위키백과 경기 상자" if s.get("enwiki_box_names_alexsandro") == "1" else (s.get("web_source_text") or "")[:70] if "partial" not in s.get("exclusion_flags", "") else ""
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "2014.8 이전 TM(유형 " + (t or "빈칸") + ")" + (" + " + sec if sec else ", 다른 경기 단위 출처 없음")))
        return None
    if s.get("espn_keyevent_names_alexsandro") == "1" and "Assisted by Alex Sandro" in (s.get("espn_keyevent_text") or ""):
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+ESPN 득점 기록 도움자")); return None
    if s.get("enwiki_box_names_alexsandro") == "1":
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+영어 위키백과 경기 상자")); return None
    if s.get("web_source_text"):
        A_STATUS.append((d, gid, tm_min(e), e["scorer"], "TM+경기 기사: " + s["web_source_text"][:80])); return None
    sys.exit("2014.8 이후 판정 없는 도움 " + k + " " + e["scorer"])

GOAL_NOTE = {"3800178|50": "2022.5.11 코파 이탈리아 결승 인테르전 50분: Transfermarkt '굴절된 슈팅'(도움 없음), 영어 위키백과 경기 상자·ESPN 득점자 알렉스 산드루 — 본인 골"}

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
        if e["scorer_id"] == ME and is_og(e): judg.append(("본인 자책골(골 아님)", ldate(g), opp(g), tm_min(e)))
        if e["assist_id"] == ME and e["scorer_id"] == ME: judg.append(("본인 골의 본인 도움(도움 아님)", ldate(g), opp(g), tm_min(e), e["assist_type"]))
        if not (is_g or is_a): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mi, dm = mins(tm_min(e))
        if is_a:
            if sd != side:
                judg.append(("상대 골 도움 칸(도움 아님)", ldate(g), opp(g), tm_min(e), e["scorer"], e["assist_type"])); continue
            why = assist_reason(e, ldate(g), gid)
            if why:
                judg.append(("도움 제외", ldate(g), opp(g), tm_min(e), e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, " ".join(e["scorer"].split())))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if (e["penalty"] == "1" or e["api_actionId"] == "204") and e["api_actionId"] != "205" else 0
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0))
cnt_ = collections.Counter()
for r in raw_rows: cnt_[(r[1], r[0])] += 1
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
    if int(g["penGoals"] or 0) != sum(r[6] for r in raw_rows if r[1] == gid and r[0] == "g"): sys.exit("PK 수 불일치 " + gid)
# Transfermarkt에 없는 파라나엔시 기록
STATE_GOALS = [("g", "2009-01-25", "Rio Branco SC (PR)", 88, 2, 0)]   # 후반 43분(88분) 단독 돌파 골, 2-0 → 3-0 (Gazeta do Povo·Tribuna PR)
STATE_A_OUT = [("2009-01-29", "Foz do Iguaçu FC", "18", "Júlio César", "Tribuna PR 경기 기사 한 곳만 알렉스 산드루 패스로 적음(Gazeta do Povo 기록표·기사는 패스한 선수 없이 골키퍼 실수로 설명) — 단일 출처"),
               ("2009-02-07", "Cascavel CR", "47", "Rafael Moura", "Tribuna PR 기사 두 건(같은 매체)만 알렉스 산드루 크로스로 적음(Gazeta do Povo는 패스한 선수를 적지 않음) — 단일 출처")]
for x in STATE_A_OUT: judg.append(("파라나엔시 단일 출처 도움 제외",) + x)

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
TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
    mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "penrank.js", "als.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn)
    OTHERS[b] = (oe, om)
PAR = {}   # 이번 회차 병렬 판정(읽기만)
for slug in ("deschamps", "marquinhos", "lichtsteiner", "azpilicueta"):
    for pth in glob.glob(os.path.join(os.path.dirname(HERE), slug, "*.js")):
        try: P, oe, om = load_js(pth)
        except Exception: continue
        PAR["players/" + slug + "/" + os.path.basename(pth)] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "de", "the", "afc", "calcio", "sport", "cd", "ud", "rcd", "sv", "as", "ss", "us", "vfl", "vfb", "tsg",
        "real", "borussia", "bayer", "eintracht", "olympique", "atletico", "athletic", "fk", "sk", "bv", "1899", "1909", "1907", "1913", "1893", "1936",
        "1846", "05", "04", "96", "1919", "clube", "futebol", "esporte", "associacao", "regatas", "do", "da", "e", "sociedade", "esportiva", "ec", "ca", "cr"}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t) > 2}
SAME_FALLBACK = []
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

MAN = []   # 직접 정한 상대 라벨: (key, 날짜 시작, 날짜 끝, lv)
def man(o, d, lv, d2=None): MAN.append((key(o), d, d2 or d, lv))
def man_get(o, d):
    for k_, a_, b_, lv_ in MAN:
        if k_ == key(o) and a_ <= d <= b_: return lv_
    return None
exec(open(os.path.join(HERE, "man_alexsandro.py"), encoding="utf-8").read())

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def table_hit(o, ks):
    for s in ks:
        if (key(o), s) in TABLE:
            return collections.Counter(TABLE[(key(o), s)]).most_common(1)[0][0], s
    return None
def opp_elo(o, d, cid):
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1 and len({e for e, _ in vals}) == 1:
        e, lv = collections.Counter((x[2], x[12]) for b, x in cand).most_common(1)[0][0]; ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    lv = man_get(o, d)
    if lv:
        e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1
        ELO_LOG[(o, d)] = ("man", e, lv); NEW_TS[(o, season_of(d))] = (e, lv); return e, lv
    cy = [str(int(d[:4]) - 1)] if d[5:7] <= "02" else [d[:4]]
    if club_of(d) in CAL: h = table_hit(o, [d[:4], eu(d)])
    else: h = table_hit(o, [eu(d)]) or (table_hit(o, cy) if cid in ("CL", "EL", "CLQ", "KLUB", "FIC1") else None)
    if h:
        (e, lv), s = h
        ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
        p = _LRA["parse"](lv, d)
        if p and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
        return e, lv
    MISS.append((o, d, cid, season_of(d))); return 0, "?"

E = []
for typ, gid, mi, dm, gf, ga, pk, note in raw_rows:
    g = G[gid]; d = ldate(g); cid, rnd = g["competitionId"], rnd_of(g)
    comp = comp_of(cid, rnd); ko = ko_of(cid, rnd)
    elo, lv = opp_elo(opp(g), d, cid)
    et = 1 if (g["gameState"] in ("extra_time", "penalty_shootout") and mi > 90 and not (dm and str(dm).startswith("90+"))) else 0
    row = [typ, opp(g), elo, comp, mi, gf, ga, ko, pk, d, et, dm, lv, note]
    t = tie_of(gid)
    if t: row.append(t)
    E.append(row)
for typ, d, o, mi, gf, ga in STATE_GOALS:
    elo, lv = opp_elo(o, d, "BRPR")
    E.append([typ, o, elo, "dc", mi, gf, ga, 0, 0, d, 0, 0, lv, 0])
E.sort(key=lambda r: (r[9], r[4] if not (r[11] and str(r[11]).startswith("45+")) else 45.5, 0 if r[0] == "g" else 1))

# ---------------------------------------------------------------- 승점 표 map 줄(elo/league_points_other.json)
def tnorm(x): return norm(re.sub(r"\(.*?\)", " ", x))
def row_of(rows, o, rk):
    def sc(i):
        a, b = set(tnorm(o).split()) - STOP, set(tnorm(rows[i][0]).split()) - STOP
        if b and b <= a | {"fc"}: return 1.0
        return PTS.sim(tnorm(o), tnorm(rows[i][0]))
    if 0 < rk <= len(rows) and sc(rk - 1) >= 0.5: return sc(rk - 1), rk - 1
    return max((sc(i), i) for i in range(len(rows)))
MAP_LINES = {}
for r in E:
    lv, o = r[12], r[1]
    head = lv.split(" (")[0]; mm = re.match(r"^(.*?) (\d+)위", head)
    if not mm: continue
    ent = PTS.O["seasons"].get(mm.group(1))
    if not ent or "skip" in ent or ent.get("ongoing"): continue
    if PTS.other_score(lv, o) is not None: continue
    if ELO_LOG.get((o, r[9]), ("?",))[0] in ("table", "same"): continue
    rk = int(mm.group(2)); tabs = ent["tables"]
    sc_, ri, ti = max((row_of(t["rows"], o, rk) + (ti,)) for ti, t in enumerate(tabs))
    MAP_LINES[(mm.group(1), o)] = (tabs[ti]["rows"][ri][0], [ti, ri], rk, round(sc_, 2), "표 순위 다름" if ri + 1 != rk else "")
if "--map" in sys.argv:
    for (h, k), v in sorted(MAP_LINES.items()): print(f"{h} | {k} | {v[0]} | {v[1]} {v[4]} sim={v[3]}")
    sys.exit(0)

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
    print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SAME_FALLBACK", SAME_FALLBACK)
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
CROSS = []
VRE = re.compile(r"Alex Sandro|알렉스 산드루")
G_DATES = {m[0] for m in M}
DATE_NEAR = []
E_BY = collections.defaultdict(list)
for r in E: E_BY[r[9]].append(r)
M_BY = {m[0]: m for m in M}
M_KEYS = {(m[0][:7], key(m[1])): m for m in M}
def same_team(a, b, d):
    if key(a) == key(b): return True
    return bool(toks(a)) and toks(a) == toks(b) and not distinct(a, b, d)
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for x in oe:
        if x[9] not in G_DATES: continue
        if not same_team(x[1], M_BY[x[9]][1], x[9]): continue
        rs = E_BY[x[9]]
        if x[0] == "a" and VRE.search(str(x[13] or "")):
            hit = [r for r in rs if r[0] == "g" and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(알렉스 산드루 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
        if x[0] == "g":
            for r in rs:
                if r[0] == "a" and abs(x[4] - r[4]) <= 2: CROSS.append(("알렉스 산드루 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, x) or "같음"))
            for j in judg:
                if j[0] == "도움 제외" and j[1] == x[9] and abs(mins(j[3])[0] - x[4]) <= 2:
                    CROSS.append(("알렉스 산드루 도움을 뺀 타인 골", b, x[9], x[4], j[4], j[5][:50]))
        if x[0] == "a" and not VRE.search(str(x[13] or "")):
            for r in rs:
                if r[0] == "g" and abs(r[4] - x[4]) <= 1: CROSS.append(("주의: 알렉스 산드루 골에 다른 도움자", b, x[9], x[4], x[13]))
        if rs:
            dd = [t for t in cmp_rows(rs[0], x) if t.startswith(("Elo", "lv", "대회", "단판"))]
            if dd: CROSS.append(("같은 경기 Elo/lv/대회 다름", b, x[9], x[1], dd))
    for mm in om:
        m = M_BY.get(mm[0])
        if m and same_team(mm[1], m[1], m[0]) and mm[2] != m[2]:
            CROSS.append(("같은 경기 출전 행 대회 코드 다름", b, m[0], m[1], mm[2], m[2]))
        if not m:
            m2 = M_KEYS.get((mm[0][:7], key(mm[1])))
            if m2 and abs(int(mm[0][8:]) - int(m2[0][8:])) == 1: DATE_NEAR.append((b, m2[0], mm[0], m2[1]))
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]
SHARED = collections.Counter()
for b, (oe, om) in list(OTHERS.items()) + list(PAR.items()):
    for mm in om:
        m = M_BY.get(mm[0])
        if m and same_team(mm[1], m[1], m[0]): SHARED[b] += 1

for g in GAMES:
    if club_of(ldate(g)) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"])
    s = season_of(ldate(g)); tms = g["season"]
    if len(s) == 4:
        if s != tms and not (g["competitionId"] == "FIC1" and tms == "25/26"): sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
    elif s[2:4] + "/" + s[5:7] != tms: sys.exit("시즌 불일치 " + g["gameId"] + " " + tms + " " + s)
CLUB_KO = {"capals": ("아틀레치쿠 파라나엔시", "2008~2010"), "sanals": ("산투스", "2010~2011"), "porals": ("FC 포르투", "2011~2015"),
           "juvals": ("유벤투스", "2015~2024"), "flaals": ("플라멩구", "2024~")}
def per(k_):
    inr = lambda d: club_of(d) == k_
    return [sum(1 for m in M if inr(m[0])), sum(1 for r in E if r[0] == "g" and inr(r[9])),
            sum(1 for r in E if r[0] == "a" and inr(r[9])), sum(m[3] for m in M if inr(m[0]))]
ST = [(CLUB_KO[k_][0], CLUB_KO[k_][1], per(k_)) for k_, _ in CLUBS]
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g")
MIN_TOT = sum(m[3] for m in M)
NEST = sum(1 for m in M if len(m) > 4)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
def d_(x): y, m, d = x.split("-"); return f"{int(y)}.{int(m)}.{int(d)}"
TM_A = sum(1 for gid in EVS if gid in G for e in EVS[gid] if e["assist_id"] == ME and e["scorer_id"] != ME and e["side"][0] == side_of(gid))
if "--stat" in sys.argv:
    for v in ST: print(v)
    print(NG, NGo, NA, NPK, MIN_TOT, len(E), NTIE, NTIEG, dict(ELO_SRC), "TM_A", TM_A, "NEST", NEST)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    print("DATE_NEAR", DATE_NEAR)
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("SAME_FALLBACK", SAME_FALLBACK); print("TABLE_DIFF", TABLE_DIFF); print("MAPNEED", sorted(set(MAPNEED))); print("SHARED", SHARED.most_common())
    sys.exit(0)

# ---------------------------------------------------------------- 설명 본문
exec(open(os.path.join(HERE, "note_alexsandro.py"), encoding="utf-8").read())
NOTE_LINES = note_lines()
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "elk", "elq", "elsf", "elf", "clg", "cl16", "clk", "lib", "libk", "libf", "cwc", "TM ", "BRCG", "BRPR", "FIC1"]:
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
    if r[9] > CUTOFF: problems.append(("기준일 뒤", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const ALS_E={J(E)};\nconst ALS_M={J(M)};\nconst ALS_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "date_near": DATE_NEAR, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "map_need": sorted(set(MAPNEED)),
               "table_label_diffs": TABLE_DIFF, "map_lines": [[h, k, v[0], v[1]] for (h, k), v in sorted(MAP_LINES.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행/{NTIEG}경기 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for v in ST: print(" ", v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
