#!/usr/bin/env python3
"""Duván Zapata(두반 사파타): raw/ -> zapata.json + players/zapata/dza.js (판정 근거는 judgments.md)

  python3 players/zapata/build_zapata.py                    # 파일 쓰기
  python3 players/zapata/build_zapata.py --debug            # Elo 출처 로그·도움 제외 목록
  python3 players/zapata/build_zapata.py --cross            # 다른 선수 자료 대조(같은 경기·서로 도움)
  python3 players/zapata/build_zapata.py --root=<복사본> ... # 그 복사본의 src/data·elo를 씀(검증용), 출력도 그 복사본 src/data/dza.js

디마르코(build_dimarco.py) 빌드를 바탕으로 함. FotMob 대신 ESPN 경기 기록(keyEvents)을 두 번째 경기별 출처로 씀.
입력: raw/tm_games.csv, raw/tm_events.csv, raw/tm_match_info.csv, raw/tm_two_leg_ties_extra.csv, raw/zapata_goal_assist_events.csv,
<root>/elo/opponent_elo_by_team_season.csv·aliases.csv, <root>/src/data/*.js, man_values.json(새 팀-시즌 값: 복사본에서 league_rank_apply로 정한 값).
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = False
if len(sys.argv) > 1 and sys.argv[1].startswith("--root="):
    ROOT = sys.argv.pop(1).split("=", 1)[1]; SCRATCH = True
ELO = os.path.join(ROOT, "elo")
OUT_JS = os.path.join(ROOT, "src", "data", "dza.js") if SCRATCH else os.path.join(HERE, "dza.js")
OUT_JSON = os.path.join(HERE, "zapata.json")
ME = "두반 사파타"

def rd(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")
# Transfermarkt가 지금 이름(또는 잘못된 이름)으로 적은 콜롬비아 팀 → 경기 당시 이름(ESPN·스페인어 위키백과 경기 일정으로 확인)
RENAME = {"17425": "CD La Equidad",                    # TM 'Internacional de Bogotá'(2025년 개명)
          "17467": "Cortuluá",                         # TM 'Internacional de Palmira'(ESPN·위키: Cortuluá)
          "20590": "Itagüí Ditaires",                  # TM 'Rionegro Águilas'(2011 아페르투라 표: Itagüí Ditaires)
          "14583": "Club Deportivo Atlético Huila"}    # TM 'Independiente Valle del Cauca'(ESPN·위키 2011.4.6 상대 = 아틀레티코 우일라)
for g in GAMES:
    g["opponent"] = RENAME.get(g["opponentId"], g["opponent"].strip())
G = {g["gameId"]: g for g in GAMES}
EVENTS = rd("tm_events.csv")
INFO = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EXTRA = {r["gameId"]: r for r in rd("tm_two_leg_ties_extra.csv")}
GA = {}
for r in rd("zapata_goal_assist_events.csv"):
    GA[(r["tm_gameId"], r["tm_minute"], r["event"], r["scorer"])] = r

# ---------------------------------------------------------------- 판정 표 (judgments.md)
# Transfermarkt 도움 중 ESPN keyEvent가 도움을 적지 않았지만 다른 출처로 확인해 넣은 것
ADD_CONFIRMED = {
    "3132936|90+3": "2019.1.14 코파 이탈리아 칼리아리전 93분 파샬리치 골: ESPN 웹 경기 기록(Assisted by Duván Zapata; API 요약에는 도움 칸 없음)·Sporting Life 문자 중계·Football Italia 기사(사파타가 버티며 파샬리치에게 내줌) — Transfermarkt 'Pass'",
    "4103660|43": "2024.1.7 나폴리전 43분 사나브리아 골: Transfermarkt·ESPN 모두 사파타 도움(ESPN 'following a set piece situation'). ESPN 기사·Sky: 일리치 프리킥이 사파타에게 맞고 사나브리아 앞으로 — 상대 굴절·리바운드가 아니라 사파타의 마지막 터치(Transfermarkt 유형 'Shot on goal')",
}
# ESPN만 적은 도움 중 다른 출처 2곳으로 확인한 것 (TM 경기 id|TM 골 분|득점자)
ESPN_ONLY_ADD = {
    "3651032|6|Remo Freuler": "2021.9.14 챔스 비야레알전 6분 프로일러 골: ESPN 경기 기록 + LaLiga 공식 경기 페이지(Assisted by Duván Zapata) + Sky Italia·Fantacalcio 기사('Zapata serve Freuler')",
}
ESPN_ONLY_EXCL = {
    "2897215|90+1|Ricardo Álvarez": "2017.9.24 밀란전 91분 알바레스 골: ESPN만 사파타 도움, Transfermarkt·삼프도리아 구단 기사·Corriere dello Sport 기록에 도움 없음",
}
# 확인 못 하거나 다른 출처와 어긋나 뺀 Transfermarkt 도움
EXCL_A = {
    "2604022|51": ("다른 출처와 어긋남", "2015.9.22 밀란전 51분 바두 골: ESPN은 디 나탈레 도움, 사파타 도움을 적은 다른 출처 없음"),
    "3291937|82": ("다른 출처와 어긋남", "2020.3.10 챔스 발렌시아전 82분 일리치치 골: ESPN은 프로일러 도움, TNT Sports 기사도 프로일러가 내줌 — 사파타 도움 출처 없음"),
    "2726760|68": ("막힌 슈팅 리바운드", "2017.3.19 팔레르모전 68분 데 파울 골: ESPN 문자 중계 — 사파타 패스를 받은 데 파울의 슈팅을 골키퍼가 막고 데 파울이 리바운드를 넣음(도움 공은 막힌 슈팅)"),
    "2252280|62": ("막힌 슈팅 리바운드", "2013.4.27 보카전 62분 누녜스 골: Diario de Cuyo·Primera Edición 기사 — 사파타 슈팅을 오리온이 쳐낸 공을 누녜스가 넣음(Transfermarkt 유형 공란)"),
    "2726772|68": ("상대 굴절", "2017.4.2 토리노전 68분 페리카 골: Transfermarkt 'Shot on goal'(골 유형 Tap-in), ESPN은 사파타 도움이지만 직전 줄이 '사파타 슈팅 막힘', Blitz Quotidiano는 수비수에게 굴절된 슈팅을 페리카가 밀어 넣었다고 적음(Corriere dello Sport는 모레티가 막기 전에 페리카가 먼저 닿았다고 적음) — 상대 굴절 쪽 출처가 둘이라 뺌"),
    "3433335|61": ("단일 출처(확인 못 함)", "2021.1.6 파르마전 61분 고젠스 골: Transfermarkt + 아탈란타 구단 경기 기사뿐, ESPN 경기 기록·문자 중계와 Mediotiempo 기록에 도움 없음 — 다른 출처 2곳 못 찾음"),
}

# ---------------------------------------------------------------- Transfermarkt에 없는 경기(경기별 출처로 확인해 넣음)
# 2008 아메리카 데 칼리: TM 경기 목록에 2008 리그 경기가 하나도 없음. ESPN 경기 기록 + 위키백과(영·스·이) 본문/결승 문서로 확인한 3경기만 넣음.
EXTRA_M = [
    # [날짜, 상대, 대회, 출전 분, 추정]
    ["2008-05-18", "Boyacá Chicó FC", "lg", 90, 1],    # 아페르투라 18라운드 보야카 치코 3-2 아메리카, 데뷔전·골(ESPN 236080 선발·교체 없음, 60분 헤더)
    ["2008-07-02", "Boyacá Chicó FC", "mlpf", 13, 1],  # 아페르투라 결승 1차전 아메리카 1-1 치코(ESPN 244666 선발, 13분 교체 아웃; 스페인어 위키 결승 문서 선발·16분 아웃)
    ["2008-07-06", "Boyacá Chicó FC", "mlpf", 9, 1],   # 결승 2차전 치코 1-1 아메리카(승부차기 치코 4-2; ESPN 244667·위키 모두 선발, 9분 교체 아웃)
]
EXTRA_E_GOALS = [
    # 2008.5.18 원정 보야카 치코전 60분 헤더, 골 전 아메리카 1-0(45분 타비마), 뒤에 카네오 3골로 3-2 패
    dict(date="2008-05-18", opp="Boyacá Chicó FC", comp="lg", mi=60, gf=1, ga=0, pk=0),
]

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"IT1", "COL1", "COLP", "ARG1", "ARGC"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid in ("CIT", "ARCA"):
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter"): return "dk"
        return "dc"      # 코파 이탈리아 1~3라운드·32강·16강, 코파 아르헨티나 64강(6라운드)·16강
    if cid == "SCI": return "df"
    if cid == "CLQ": return "clq"
    if cid == "ELQ": return "elq"
    if cid == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
    if cid == "EL":
        if r.startswith("group"): return "elg"
        if r.startswith(("last 16", "intermediate", "quarter")): return "elk"
    sys.exit("모르는 대회 " + cid + " " + rnd)

def leg_of(g):
    r = g["round"].lower()
    if "leg" not in r: return 0
    return 1 if "1st" in r else 2

def ko_of(g):
    if leg_of(g) or g["competitionId"] in LEAGUE or g["round"].lower().startswith("group"): return 0
    return 1

def tie_of(g):
    leg = leg_of(g)
    if not leg: return None
    gid = g["gameId"]; inf = INFO[gid]; cid = g["competitionId"]; d = g["date_local"]
    home = int(inf["home_id"] == g["clubId"])
    fu = ft = 0
    if inf["other_leg_id"] in INFO:
        o = INFO[inf["other_leg_id"]]
        if (o["date_utc"] < inf["date_utc"]) != (leg == 2): sys.exit("차전 순서 이상 " + gid)
        if (o["home_id"] == g["clubId"]) == bool(home): sys.exit("합산 홈 판정 이상 " + gid)
        if leg == 2:
            oh, oa = map(int, o["final"].split("-"))
            if o["home_id"] == g["clubId"]: fu, ft = oh, oa
            elif o["away_id"] == g["clubId"]: fu, ft = oa, oh
            else: sys.exit("다른 차전 팀 불일치 " + gid)
    else:   # 유로파 예선 2018: tm_two_leg_ties_extra.csv 의 다른 차전(우리-상대 스코어)
        m = re.match(r"(\d+) (\d{4}-\d\d-\d\d) ([HA]) (\d+)-(\d+) \(club-opp\)", EXTRA[gid]["other_leg"])
        if not m: sys.exit("다른 차전 없음 " + gid)
        if (m.group(2) < d) != (leg == 2): sys.exit("차전 순서 이상 " + gid)
        if (m.group(3) == "H") == bool(home): sys.exit("합산 홈 판정 이상 " + gid)
        if leg == 2: fu, ft = int(m.group(4)), int(m.group(5))
    if cid in ("CL", "EL", "CLQ", "ELQ"): ag, et = int(d < "2021-07-01"), 1
    elif cid == "CIT": ag, et = int(d < "2022-07-01"), 1
    else: sys.exit("합산 규칙 없음 " + cid)
    return [leg, home, fu, ft, ag, et]

# ---------------------------------------------------------------- 이름·Elo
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
    k = norm(n)
    return ALIAS.get(k, k)

TABLE = collections.defaultdict(list)
with open(os.path.join(ELO, "opponent_elo_by_team_season.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["선수"] == ME: continue
        for nm in [r["팀"]] + r["이름 표기"].split(" / "):
            TABLE[(key(nm), r["시즌"])].append((int(r["Elo"]), r["수준 라벨(lv)"]))

def season_eu(d):
    y, m = int(d[:4]), int(d[5:7]); s = y if m >= 8 else y - 1
    if d[:7] in ("2020-07", "2020-08"): s = 2019
    return f"{s}-{str(s + 1)[2:]}"

# 유럽 밖·통합표에 없는 팀-시즌: 순위 라벨(순위는 judgments.md의 출처로 확인). 값은 복사본에서 league_rank_apply --apply 로 정한 값(man_values.json).
# 키: (TM 경기 날짜, 상대) → 라벨
MAN = {
    # 콜롬비아 1부: 그 대회 1단계(정규 단계, 18팀 풀리그) 순위 — 스페인어 위키백과 Torneo Apertura 2010·Finalización 2010·Apertura 2011 순위표 = Transfermarkt 표(루이스 디아스 선례)
    "2008-05-18|Boyacá Chicó FC": "콜롬비아 1부 2008 아페르투라 2위/18팀 (리그 수준 추정)",
    "2010-02-28|Envigado FC": "콜롬비아 1부 2010 아페르투라 12위/18팀 (리그 수준 추정)",
    "2010-09-03|CD La Equidad": "콜롬비아 1부 2010 피날리사시온 8위/18팀 (리그 수준 추정)",
    "2011-02-13|Deportivo Pereira": "콜롬비아 1부 2011 아페르투라 18위/18팀 (리그 수준 추정)",
    "2011-02-26|Envigado FC": "콜롬비아 1부 2011 아페르투라 4위/18팀 (리그 수준 추정)",
    "2011-04-06|Club Deportivo Atlético Huila": "콜롬비아 1부 2011 아페르투라 16위/18팀 (리그 수준 추정)",
    # 아르헨티나 1부: 경기 날짜에 진행 중이던 반시즌 최종 순위(영어 위키백과 시즌 순위표 = Transfermarkt 표)
    "2011-09-25|Club Atlético Belgrano": "아르헨티나 1부 아페르투라 2011 4위/20팀",
    "2012-04-21|AMSD Atlético de Rafaela": "아르헨티나 1부 클라우수라 2012 13위/20팀",
    "2012-05-19|CA Banfield": "아르헨티나 1부 클라우수라 2012 20위/20팀",
    "2012-05-28|Arsenal FC": "아르헨티나 1부 클라우수라 2012 1위/20팀",
    "2012-06-24|CA Unión (Santa Fe)": "아르헨티나 1부 클라우수라 2012 11위/20팀",
    "2012-10-06|Quilmes AC": "아르헨티나 1부 이니시알 2012 15위/20팀",
    "2012-11-03|CA Unión (Santa Fe)": "아르헨티나 1부 이니시알 2012 20위/20팀",
    "2012-11-10|AMSD Atlético de Rafaela": "아르헨티나 1부 이니시알 2012 13위/20팀",
    "2012-11-13|AA Argentinos Juniors": "아르헨티나 1부 이니시알 2012 16위/20팀",
    "2012-11-17|CA Independiente": "아르헨티나 1부 이니시알 2012 18위/20팀",
    "2013-02-22|CA San Lorenzo de Almagro": "아르헨티나 1부 2012-13 피날 4위/20팀 (리그 수준 추정)",
    "2013-03-02|CA Colón": "아르헨티나 1부 2012-13 피날 17위/20팀 (리그 수준 추정)",
    "2013-03-09|CA Newell's Old Boys": "아르헨티나 1부 2012-13 피날 1위/20팀 (리그 수준 추정)",
    "2013-05-13|CA Unión (Santa Fe)": "아르헨티나 1부 2012-13 피날 20위/20팀 (리그 수준 추정)",
    "2013-05-18|AMSD Atlético de Rafaela": "아르헨티나 1부 2012-13 피날 11위/20팀 (리그 수준 추정)",
    "2013-06-10|CA Lanús": "아르헨티나 1부 2012-13 피날 3위/20팀 (리그 수준 추정)",
    "2013-07-23|Quilmes AC": "아르헨티나 1부 2012-13 피날 5위/20팀 (리그 수준 추정; 코파 아르헨티나 16강, 피날 2013이 끝나고 이니시알 2013 개막 전 경기라 직전 반시즌 순위)",
    "2013-08-02|Arsenal FC": "아르헨티나 1부 이니시알 2013 5위/20팀",
    "2013-05-02|Club Atlético Tucumán": "아르헨티나 2부 2012-13 9위/20팀",
    # 이스라엘: 2018-19 리그 개막(8.25) 전 예선 → 2017-18 최종 순위(챔피언십 라운드 뒤 4위, 영어 위키백과)
    "2018-08-09|Hapoel Haifa": "이스라엘 1부 2017-18 4위/14팀 (Ligat ha'Al, 스플릿 뒤 최종 순위; 2018-19 개막 전 예선이라 직전 시즌)",
    "2018-08-16|Hapoel Haifa": "이스라엘 1부 2017-18 4위/14팀 (Ligat ha'Al, 스플릿 뒤 최종 순위; 2018-19 개막 전 예선이라 직전 시즌)",
}
MAN_VAL = {}
_mv = os.path.join(HERE, "man_values.json")
if os.path.exists(_mv): MAN_VAL = json.load(open(_mv, encoding="utf-8"))

ELO_SRC = collections.Counter(); ELO_LOG = []
PREF = {"IT1": "세리에", "CIT": "세리에", "SCI": "세리에"}

def opp_elo(opp, d, cid, season):
    mk = f"{d}|{opp}"
    if mk in MAN:
        lv = MAN[mk]
        ELO_SRC["새 팀-시즌(순위 라벨)"] += 1; ELO_LOG.append((d, opp, MAN_VAL.get(lv, 0), lv, "man", []))
        return MAN_VAL.get(lv, 0), lv
    k = key(opp)
    seasons = [season]
    if cid in ("CL", "EL", "CLQ", "ELQ"): seasons += [str(int(season[:4])), str(int(season[:4]) + 1)]
    for s in seasons:
        if (k, s) in TABLE:
            cand = TABLE[(k, s)]
            pref = PREF.get(cid)
            if pref and len(set(cand)) > 1 and any(lv.startswith(pref) for _, lv in cand):
                cand = [x for x in cand if x[1].startswith(pref)]
            (e, lv), _ = collections.Counter(cand).most_common(1)[0]
            ELO_SRC["팀×시즌 통합표"] += 1; ELO_LOG.append((d, opp, e, lv, "table " + s, sorted(set(TABLE[(k, s)]))))
            return e, lv
    return None

# ---------------------------------------------------------------- 출전
M = []
for g in GAMES:
    M.append([g["date_local"], g["opponent"], comp_of(g["competitionId"], g["round"]), int(g["playedMinutes"])])
for x in EXTRA_M: M.append(list(x))
M.sort(key=lambda r: r[0])

# ---------------------------------------------------------------- 골·도움
def minute(s):
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0

rows, judg = [], []
missing_elo = set()
EXCL_CNT = collections.Counter(); EXCL_LIST = collections.defaultdict(list); UNDECIDED = []
A_STATUS = []
def add_row(typ, mi, dm, gf, ga, pk, note, tie, comp, ko, d, opp, cid, et=0):
    res = opp_elo(opp, d, cid, season_eu(d))
    if res is None: missing_elo.add((opp, season_eu(d), cid, d)); res = (0, "?")
    row = [typ, opp, res[0], comp, mi, gf, ga, ko, pk, d, et, dm, res[1], note]
    if tie: row.append(tie)
    rows.append(row)

OWN_GOALS = []
for e in EVENTS:
    gid = e["gameId"]; g = G.get(gid)
    if not g: continue
    tag = f"{gid}|{e['minute']}"
    isg, isa = e["zapata_scorer"] == "1", e["zapata_assist_other"] == "1"
    d = g["date_local"]; opp = g["opponent"]
    if e["zapata_self_assist"] == "1":
        EXCL_CNT["본인 PK 골 본인 도움"] += 1; EXCL_LIST["본인 PK 골 본인 도움"].append((d, opp, e["minute"]))
    if e["zapata_own_goal"] == "1":
        OWN_GOALS.append((d, opp, e["minute"]))
    espn_add = ESPN_ONLY_ADD.get(f"{tag}|{e['scorer']}")
    if not (isg or isa or espn_add): continue
    inf = INFO[gid]; our_home = inf["home_id"] == g["clubId"]
    h, a = map(int, e["score_home_away_after"].split("-"))
    side_home = e["side"] == "home"
    if side_home: h -= 1
    else: a -= 1
    ours = side_home == our_home
    gf, ga = (h, a) if our_home else (a, h)
    mi, dm = minute(e["minute"])
    cid = g["competitionId"]; comp = comp_of(cid, g["round"]); ko = ko_of(g); tie = tie_of(g)
    et = int(ko == 1 and tie is None and "+" not in e["minute"] and mi > 90)
    if espn_add:
        if not ours or e["own_goal"] == "1": sys.exit("ESPN 단독 도움 이상 " + tag)
        A_STATUS.append((d, opp, e["minute"], e["scorer"], "ESPN+다른 출처 2곳"))
        judg.append(("도움 포함(ESPN 단독, 다른 출처)", d, opp, e["minute"], e["scorer"], espn_add))
        add_row("a", mi, dm, gf, ga, 0, e["scorer"], tie, comp, ko, d, opp, cid, et)
        continue
    ev = GA.get((gid, e["minute"], "goal" if isg else "assist", e["scorer"]))
    if ev is None and isa: ev = GA.get((gid, e["minute"], "TM passive player on OPPONENT goal (not an assist)", e["scorer"]))
    if ev is None: sys.exit("대조 표에 없음 " + tag)
    if isg:
        if e["own_goal"] == "1" or not ours: sys.exit("이상한 골 " + tag)
        if ev["espn_result"] != "ESPN scorer = Zapata": sys.exit("ESPN 득점자 다름 " + tag)
        add_row("g", mi, dm, gf, ga, int(e["penalty"] == "1"), 0, tie, comp, ko, d, opp, cid, et)
    if isa:
        why = None
        if not ours and e["assist_type"].startswith("Handball"): why = "상대 PK 허용(핸드볼 반칙, 상대 골)"
        elif e["own_goal"] == "1" or not ours: why = "상대 자책골에 준 도움"
        elif e["assist_type"] == "Penalty: Fouled player": why = "PK 유도"
        elif tag in EXCL_A: why = EXCL_A[tag][0]
        elif e["assist_type"] == "Shot on goal" and tag not in ADD_CONFIRMED: why = "'Shot on goal'(막힌 슈팅 리바운드)"
        if why:
            EXCL_CNT[why] += 1; EXCL_LIST[why].append((d, opp, e["minute"], e["scorer"], e["assist_type"]))
            judg.append(("도움 제외", d, opp, e["minute"], e["scorer"], why, EXCL_A.get(tag, ("", ""))[1])); continue
        if ev["espn_result"] == "ESPN assister = Zapata" and tag not in ADD_CONFIRMED:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+ESPN"))
        elif tag in ADD_CONFIRMED:
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM+다른 출처"))
            judg.append(("도움 포함(다른 출처)", d, opp, e["minute"], e["scorer"], ADD_CONFIRMED[tag]))
        elif d < "2014-08-01" and e["assist_type"] in ("Pass", "Cross", "Header", "Free kick", "Corner", ""):
            A_STATUS.append((d, opp, e["minute"], e["scorer"], "TM 단독(2014.8 이전, 선례대로 유지)"))
        else:
            UNDECIDED.append((tag, d, opp, e["minute"], e["scorer"], e["assist_type"], ev["espn_result"])); continue
        add_row("a", mi, dm, gf, ga, 0, e["scorer"], tie, comp, ko, d, opp, cid, et)

for k, v in ESPN_ONLY_EXCL.items():
    EXCL_CNT["ESPN 단독(확인 못 함)"] += 1; EXCL_LIST["ESPN 단독(확인 못 함)"].append(tuple(k.split("|")))
    judg.append(("도움 제외(ESPN 단독)", k, v))
for x in EXTRA_E_GOALS:
    add_row("g", x["mi"], 0, x["gf"], x["ga"], x["pk"], 0, None, x["comp"], 0, x["date"], x["opp"], "COLP")

bad = False
for u in UNDECIDED: print("판정 필요(TM 단독 도움):", u); bad = True
for x in sorted(missing_elo, key=lambda x: x[3]): print("Elo 없음:", x); bad = True
if bad and "--force" not in sys.argv: sys.exit(1)

rows.sort(key=lambda r: (r[9], r[4], 0 if r[0] == "g" else 1))
E = rows

if __name__ == "__main__" and "--debug" in sys.argv:
    print(len(M), "경기", sum(r[0] == "g" for r in E), "골", sum(r[8] for r in E), "PK", sum(r[0] == "a" for r in E), "도움", sum(m[3] for m in M), "분")
    print(ELO_SRC, EXCL_CNT)
    for k, v in EXCL_LIST.items(): print(k, v)
    seen = set()
    for x in ELO_LOG:
        kk = (x[1], x[2], x[3])
        if kk in seen: continue
        seen.add(kk); print(x)

# ---------------------------------------------------------------- 다른 선수 자료 대조(다른 파일은 고치지 않음)
def _sub(a, b):
    A, B = set(a.split()), set(b.split())
    return bool(A) and bool(B) and (A <= B or B <= A)
def load_all():
    out = {}
    tracked = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
    for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
        if os.path.relpath(fn, ROOT) not in tracked: continue
        if os.path.basename(fn) in ("hon.js", "dza.js", "finals.js", "clubcolors.js"): continue
        s = open(fn, encoding="utf-8").read()
        m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S)
        if m: out[os.path.basename(fn)] = json.loads(m.group(2))
    return out
def cmp_rows(a, b, flip=False):
    diffs = []
    if abs(a[4] - b[4]) > 2: diffs.append(f"분 {a[4]}/{b[4]}")
    sa = (a[5], a[6]); sb = (b[6], b[5]) if flip else (b[5], b[6])
    if sa != sb: diffs.append(f"스코어 {a[5]}-{a[6]}/{b[5]}-{b[6]}")
    if a[3] != b[3]: diffs.append(f"대회 {a[3]}/{b[3]}")
    if not flip:
        if a[2] != b[2]: diffs.append(f"Elo {a[2]}/{b[2]}")
        if a[12] != b[12]: diffs.append(f"lv {a[12]}/{b[12]}")
    if a[8] != b[8]: diffs.append(f"PK {a[8]}/{b[8]}")
    ta = a[14] if len(a) > 14 else None; tb = b[14] if len(b) > 14 else None
    if a[7] != b[7]: diffs.append(f"단판 {a[7]}/{b[7]}")
    if not flip and ta != tb: diffs.append(f"합산 {ta}/{tb}")
    if a[10] != b[10]: diffs.append(f"연장 {a[10]}/{b[10]}")
    return diffs
ISME = lambda s: "zapata" in norm(s or "") and "duvan" in norm(s or "")
CROSS = []
if "--cross" in sys.argv or (__name__ == "__main__" and len(sys.argv) == 1):
    ALLF = load_all()
    BYD = collections.defaultdict(list)
    for fn, ent in ALLF.items():
        for x in ent: BYD[x[9]].append((fn, x))
    gd = {g["date_local"]: g for g in GAMES}
    mydates = {m[0] for m in M}
    for fn, ent in ALLF.items():
        for x in ent:   # 다른 선수 도움 → 사파타 골
            if x[0] == "a" and ISME(x[13]):
                hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 3]
                CROSS.append(("도움→사파타 골", fn, x[9], x[4], x[13], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for d, g in gd.items():
        mine = [r for r in E if r[9] == d]
        ours_k = key(g["club"]); opp_k = key(g["opponent"])
        for fn, x in BYD.get(d, []):
            xk = key(x[1])
            if xk == opp_k or _sub(xk, opp_k):   # 같은 편(동료) 기록
                if mine:
                    dd = [t for t in cmp_rows(mine[0], x) if t.startswith(("대회", "Elo", "lv", "합산", "단판"))]
                    CROSS.append(("같은 편 같은 경기", fn, d, x[1], dd or "같음"))
                if x[0] == "g":
                    for r in mine:
                        if r[0] == "a" and abs(r[4] - x[4]) <= 2:
                            CROSS.append(("사파타 도움→" + fn + " 골", d, r[4], r[13], cmp_rows(r, x) or "같음"))
                if x[0] == "a" and not ISME(x[13]):
                    for r in mine:
                        if r[0] == "g" and abs(r[4] - x[4]) <= 1:
                            CROSS.append(("주의: 같은 시각 다른 도움", fn, d, x[4], x[13]))
            elif xk == ours_k or _sub(xk, ours_k):
                CROSS.append(("상대 편 같은 경기", fn, d, x[0], x[4], x[5], x[6], x[3]))
    # 사파타 도움인데 동료 골 행이 없는 경우
    for r in E:
        if r[0] != "a": continue
        same = [(fn, x) for fn, x in BYD.get(r[9], []) if x[0] == "g" and abs(x[4] - r[4]) <= 2 and (key(x[1]) == key(r[1]) or _sub(key(x[1]), key(r[1])))]
        if not same: CROSS.append(("사파타 도움(동료 파일 없음)", r[9], r[4], r[13]))
if __name__ == "__main__" and "--cross" in sys.argv:
    for c in CROSS: print(c)

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("amedza", "2011-07-01", "아메리카 데 칼리", "2008~2011"), ("estdza", "2013-08-25", "에스투디안테스", "2011~2013"),
         ("napdza", "2015-07-22", "나폴리", "2013~2015"), ("udidza", "2017-08-31", "우디네세 (임대)", "2015~2017"),
         ("samdza", "2018-07-12", "삼프도리아", "2017~2018"), ("atadza", "2023-09-01", "아탈란타", "2018~2023"),
         ("tordza", None, "토리노", "2023~")]
def club_of(d):
    for k, u, _, _ in CLUBS:
        if u is None or d < u: return k
CLUB_KO = {k: n for k, u, n, y in CLUBS}
ST = collections.OrderedDict((k, [0, 0, 0, 0]) for k, *_ in CLUBS)
for m in M: ST[club_of(m[0])][0] += 1; ST[club_of(m[0])][3] += m[3]
for r in E: ST[club_of(r[9])][1 if r[0] == "g" else 2] += 1
TMC = {"2352": "amedza", "288": "estdza", "6195": "napdza", "410": "udidza", "1038": "samdza", "800": "atadza", "416": "tordza"}
for g in GAMES:
    if club_of(g["date_local"]) != TMC[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"])

# ---------------------------------------------------------------- 설명(NOTE)
sys.path.insert(0, HERE)
from note_zapata import make_note
NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14); NTIEG = len({r[9] for r in E if len(r) > 14})
N_TM_A = sum(1 for e in EVENTS if e["gameId"] in G and e["zapata_assist_other"] == "1" and not e["assist_type"].startswith("Handball"))
NOTE = make_note(dict(M=M, E=E, ST=ST, CLUB_KO=CLUB_KO, NG=NG, NGo=NGo, NA=NA, NPK=NPK, MIN_TOT=MIN_TOT, NTIE=NTIE, NTIEG=NTIEG,
                      N_TM_A=N_TM_A, EXCL_CNT=EXCL_CNT, EXCL_LIST=EXCL_LIST, SRC=ELO_SRC, A_STATUS=A_STATUS, OWN=OWN_GOALS))
for badw in ["dc", "dk", "dsf", "ko", "OTHER_LEG", "seasonOf", "v1.", "SELFA", "GAP", "TM "]:
    if re.search(r"(?<![A-Za-z])" + re.escape(badw) + r"(?![A-Za-z])", NOTE): sys.exit("설명에 작업용 표현: " + badw)

# ---------------------------------------------------------------- 일관성 점검(§16)
problems = []; seen = set()
for r in E:
    k = (r[0], r[9], r[4], r[5], r[6])
    if k in seen: problems.append(("중복", r))
    seen.add(k)
by = collections.defaultdict(list)
for r in E: by[r[9]].append(r)
mdates = collections.Counter(m[0] for m in M)
for d, rs in by.items():
    gs = sorted({(r[5], r[6], r[4]) for r in rs}, key=lambda x: (x[0] + x[1], x[2]))
    for a, b in zip(gs, gs[1:]):
        if b[0] < a[0] or b[1] < a[1]: problems.append(("스코어 역순", d, a, b))
    if d not in mdates: problems.append(("출전 없음", d))
for d, c in mdates.items():
    if c > 1: problems.append(("같은 날 출전 2개", d))
for r in E:
    if r[4] > 125 or r[4] < 1: problems.append(("분 범위", r))
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if r[2] < 900 and SCRATCH: problems.append(("Elo 이상", r))
for m in M:
    if m[3] < 1 or m[3] > 120: problems.append(("출전 분 범위", m))
if problems:
    for p in problems: print("점검:", p)
    if "--force" not in sys.argv: sys.exit(1)

# ---------------------------------------------------------------- 출력
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__" and (len(sys.argv) == 1 or sys.argv[1:] == ["--force"]):
    open(OUT_JS, "w", encoding="utf-8").write(f"const DZA_E={J(E)};\nconst DZA_M={J(M)};\nconst DZA_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "elo_sources": ELO_SRC, "elo_log": ELO_LOG},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골({NPK} PK) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE} · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
