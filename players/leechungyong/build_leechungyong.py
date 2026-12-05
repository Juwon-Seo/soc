#!/usr/bin/env python3
"""이청용 (李靑龍, Lee Chung-yong, Transfermarkt 81801): raw/ -> leechungyong.json + players/leechungyong/lcy.js (판정 근거는 judgments.md)

  python3 players/leechungyong/build_leechungyong.py [--out <data 폴더>]   # 파일 쓰기(기본 players/leechungyong/lcy.js)
  python3 players/leechungyong/build_leechungyong.py --debug               # Elo 출처 로그
  python3 players/leechungyong/build_leechungyong.py --stat                # 요약·판정·동료 대조
  스크래치 검증: SOC_ROOT=<복사본> python3 .../build_leechungyong.py --out <복사본>/src/data

박주영 build 스크립트(build_parkchuyoung.py, 같은 수집 형식)를 바탕으로 함. 출처:
  TM   = Transfermarkt tmapi performance-game(경기·출전 분) + game/<id> JSON(골·도움·시각·PK) (raw/tm_*.csv)
  KL   = K리그 데이터 포털 공식 경기 기록(raw/kleague/): FC 서울 2006~2009·울산 2020~2025·인천 2026 K리그·리그컵·챔피언십 모든 경기
  ESPN = ESPN 경기 요약(keyEvents + Opta 문자 중계, raw/espn_*.csv): 볼턴·팰리스·보훔·AFC 대회·클럽 월드컵 325경기(볼턴 2009-10 22경기 요약 손상)
  WEB  = 경기 기사(raw/web/, raw/web_checks.csv)
순위 라벨이 있는 행의 Elo는 tools/league_rank_apply.py 의 parse()/value()(+ league_points)로 라벨에서 계산.
같은 경기가 다른 선수 자료에 있으면 그 값, 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값.
"""
import csv, json, os, re, sys, unicodedata, collections, glob, subprocess, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(HERE))
ELO = os.path.join(ROOT, "elo")
OUT_DIR = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
OUT_JS = os.path.join(OUT_DIR, "lcy.js")
OUT_JSON = os.path.join(HERE, "leechungyong.json")
ME = "81801"
ME_KO = "이청용"
PFX = "LCY"
GAP = "2014-08-01"   # 이 전 TM 도움(정상·빈칸 유형)은 반대 출처가 없으면 단일 출처 허용(선례)

def rd(n):
    with open(os.path.join(RAW, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))

GAMES = rd("tm_games.csv")                       # TM 클럽 공식 경기 611 (볼턴 2군 1경기는 tm_games_youth_reserve.csv, 제외)
G = {g["gameId"]: g for g in GAMES}
MI = {r["gameId"]: r for r in rd("tm_match_info.csv")}
EVS = collections.defaultdict(list)
for e in rd("tm_events.csv"): EVS[e["gameId"]].append(e)
MERGED = {r["tm_gameId"]: r for r in rd("lcy_games_merged.csv")}
PORTAL_OF = {k: r["kl_id"] for k, r in MERGED.items() if r["kl_id"]}
PM = {f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}': r for r in rd("kleague/portal_matches.csv")}
PG = collections.defaultdict(list)
for r in rd("kleague/portal_goals.csv"):
    if not r["abs_min"]:   # 2026 포털 '후반 45+2분' 형식은 수집 단계에서 분이 비어 있음 → 설명에서 계산(전반 45+x = 45+x, 후반 45+x = 90+x)
        mm = re.match(r"(전반|후반) 45\+(\d+)분", r["desc"])
        if not mm: sys.exit("포털 시각 해석 실패 " + r["desc"])
        r["abs_min"] = str((45 if mm.group(1) == "전반" else 90) + int(mm.group(2)))
    PG[f'{r["year"]}_{r["meetSeq"]}_{r["gameId"]}'].append(r)
TWO = {r["gameId"]: r for r in rd("tm_two_leg_ties.csv")}
RESERVE = rd("tm_games_youth_reserve.csv")

KCOMP = {"RSK1", "RSKM", "KLS1", "KREL", "KLCP"}   # K리그 포털 공식 기록이 있는 대회

# ---------------------------------------------------------------- 상대 이름(그 시즌 이름, 영어; 박주영·기성용 자료와 같은 표기)
def opp_name(oid, name, year):
    y = int(year)
    if oid == "3610": return "Seongnam Ilhwa Chunma" if y <= 2013 else "Seongnam FC"
    if oid == "19684": return "Jeju United" if y <= 2024 else "Jeju SK"
    if oid == "3535": return "Ulsan Hyundai" if y <= 2023 else "Ulsan HD FC"
    if oid == "6500": return "FC Seoul"
    if oid == "6499": return "Daejeon Citizen" if y <= 2019 else "Daejeon Hana Citizen"
    if oid == "2582": return "Busan IPark"
    if oid == "6505": return "Gwangju Sangmu" if y <= 2010 else ("Sangju Sangmu" if y <= 2020 else "Gimcheon Sangmu")
    if oid == "3182": return "Shandong Luneng Taishan" if y <= 2020 else "Shandong Taishan"
    if oid == "27190": return "Shanghai SIPG" if y <= 2020 else "Shanghai Port"
    if oid == "10948": return "Guangzhou Evergrande" if y <= 2020 else "Guangzhou FC"
    return re.sub(r"\s*\(\s*-?\s*\d{4}\s*(-\s*\d{0,4})?\s*\)", "", name).strip()
def opp(g): return opp_name(g["opponentId"], g["opponent"], g["date_local"][:4])

# ---------------------------------------------------------------- 대회 코드
LEAGUE = {"RSK1", "RSKM", "KLS1", "GB1", "GB2", "L2"}
CUPS = {"KLCP", "RKPO", "CGB", "FAC", "DFB"}
def comp_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return "lg"
    if cid == "KREL":   # K리그 챔피언십: 이동국·기성용 선례 — 6강·준PO mlp, PO mlpsf, 챔피언결정전 mlpf
        if r.startswith("final"): return "mlpf"
        if r.startswith("semi"): return "mlpsf"
        return "mlp"
    if cid in CUPS:   # 리그컵·한국 FA컵(코리아컵)·잉글랜드 리그컵·FA컵·DFB 포칼: 16강까지 dc, 8강(FA컵 6라운드) dk, 준결승 dsf, 결승 df
        if r.startswith("final"): return "df"
        if r.startswith("semi"): return "dsf"
        if r.startswith("quarter") or r.startswith("sixth"): return "dk"
        return "dc"
    if cid == "AFCL":
        if r.startswith("quarter"): return "aclk"
        if r.startswith("semi"): return "aclsf"
        if r.startswith("final"): return "aclf"
        return "acl"
    if cid == "ACLE": return "acl"   # AFC 챔스 엘리트 리그 단계(기성용·마네·호날두 선례)
    if cid == "KLUB": return "cwc"   # 클럽 월드컵 2025 조별(리그식)
    sys.exit("모르는 대회 " + cid + " " + rnd)

def ko_of(cid, rnd):
    r = rnd.lower()
    if cid in LEAGUE: return 0
    if r.startswith("group") or r == "": return 0
    return 1

# ---------------------------------------------------------------- 두 경기 합산(이청용 골·도움이 있는 합산 경기는 없음 — 규칙이 필요하면 멈춤)
def tie_rule(cid, d):
    sys.exit("합산 규칙 없음 " + cid + " " + d)
def side_of(gid):
    g, m = G[gid], MI[gid]
    if m["home_id"] == g["clubId"]: return "h"
    if m["away_id"] == g["clubId"]: return "a"
    sys.exit("편 판정 실패 " + gid)
def tie_of(gid):
    g = G[gid]; rnd = g["round"].lower()
    if "leg" not in rnd: return None
    s = side_of(gid); ag, et = tie_rule(g["competitionId"], g["date_local"])
    if "1st" in rnd: return [1, 1 if s == "h" else 0, 0, 0, ag, et]
    a, b = map(int, TWO[gid]["other_leg_score"].split("-"))
    ours, theirs = (b, a) if s == "h" else (a, b)
    return [2, 1 if s == "h" else 0, ours, theirs, ag, et]

# ---------------------------------------------------------------- 출전(M)
M = []
for g in sorted(GAMES, key=lambda g: (g["date_local"], g["gameId"])):
    M.append([g["date_local"], opp(g), comp_of(g["competitionId"], g["round"]), int(g["playedMinutes"])])

# ---------------------------------------------------------------- 골·도움
def mins(s):
    s = s.strip()
    if "+" in s:
        a, b = s.split("+"); return int(a) + int(b), s
    return int(s), 0
def is_og(e): return e["own_goal"] == "1"

def portal_me(gid, kind):
    """K리그 공식 기록의 이청용 득점(kind='g')/도움('a') [(분, pk, 득점자, 설명)] (공식 기록이 없으면 None)"""
    pid = PORTAL_OF.get(gid)
    if not pid or pid not in PG and pid not in PM: return None
    out = []
    for r in PG.get(pid, []):
        if r["own_goal"] == "1": continue
        if kind == "g" and r["lcy_scorer"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
        if kind == "a" and r["lcy_assist"] == "1": out.append((int(r["abs_min"]), int(r["pk"]), r["scorer"], r["desc"]))
    return out

# K리그 공식 기록 범위 밖 Transfermarkt 도움 판정 (gameId|TM 분) -> (넣음?, 근거)
A_CHECK = {
    # ---- 2014.8 전: 정상·빈칸 유형 TM 도움은 반대 출처가 없으면 유지(선례)
    "1018784|53": (True, "TM 'Pass' + 엑스포츠뉴스(이청용의 크로스 → 정조국 동점골)"),
    "971267|119": (True, "TM 'Cross' + 웨스트햄 구단 경기 기사(WebSearch 요약: 'Elmander slid home Lee's centre')"),
    "961006|11": (True, "TM 빈칸 — 맨시티 구단 기사 '이청용 크로스 뒤 클라스니치', 아이리시 타임스 '이청용 슈팅을 클라스니치가 밀어 넣음'(동료가 슈팅 방향만 바꾼 골 → 사용자 규칙 a로도 도움). 다른 도움자를 적은 출처 없음"),
    "993202|84": (True, "TM 'Pass' + RTE('Elmander latched onto Lee's scooped pass')"),
    "961126|46": (True, "TM 'Pass' + Shropshire Star(이청용이 쫓아가 살린 공 → 나이트)"),
    "961141|10": (True, "TM 'Cross' + Sky Sports·Irish Examiner('powering Lee Chung-Yong's cross')"),
    "961146|53": (True, "TM 빈칸 — BBC(WebSearch 요약) 'Lee found Muamba', Sky·Irish Examiner는 도움자 없음. 반대 출처 없음"),
    "1028936|68": (True, "TM 'Cross' + ESPN Opta 문자 중계"),
    "1029363|44": (True, "TM 'Cross' + ESPN Opta 문자 중계"),
    "1029462|67": (True, "TM 'Pass' + ESPN Opta 문자 중계"),
    "1029534|40": (True, "TM 'Pass' + ESPN Opta 문자 중계"),
    "1029613|67": (True, "TM 'Header' — 아이리시 타임스 '이청용이 베인스와 공중볼 경합, 흐른 공이 스터리지에게', 알자지라(통신) '이청용의 스루 패스'. 다른 도움자 없음(확인 후보)"),
    "1029712|53": (True, "TM 'Cross' + ESPN Opta 문자 중계"),
    "2226239|66": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용 크로스 → 크레이그 데이비스 헤딩)"),
    "2226192|2": (True, "TM 'Cross' + 볼턴 구단 경기 기사(이청용 크로스 → 프랫리 다이빙 헤딩)"),
    "2226192|5": (False, "TM 'Pass' — 볼턴 구단 경기 기사: 헐 홉스의 걷어낸 공이 마크 데이비스에게 바로 감(이청용 없음) → 다른 빌드업"),
    "2226220|20": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용이 오른쪽에서 왼쪽 알론소에게 전환 패스, 알론소 단독 전진 25m 슛) — 마지막 패스는 이청용"),
    "2226335|50": (True, "TM 빈칸 — 볼턴 구단 기사는 이글스 개인 돌파 뒤 크로스가 골로(이청용 언급 없음). 다른 도움자를 적은 출처 없음(2014.8 전 선례대로 유지, 확인 후보)"),
    "2332939|5": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용 패스 → 바티스트)"),
    "2333299|37": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용 스루 패스 → 은고그)"),
    "2333251|5": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용 컷백 → 홀)"),
    "2333147|15": (True, "TM 'Cross' + 볼턴 구단 경기 기사(이청용 낮은 크로스 → 모리츠)"),
    "2333115|85": (True, "TM 빈칸 + 볼턴 구단 경기 기사('some good work from Lee' 뒤 스피어링 슛; 한 요약은 굴절 언급 — 확인 후보)"),
    "2333356|92": (True, "TM 'Cross' + 볼턴 구단 기사·Huddersfield Examiner(이청용 코너킥 → 메이슨 발리)"),
    # ---- 2014.8 이후: TM + ESPN, 또는 기사 출처(사용자 규칙 b)
    "2485824|107": (True, "TM 'Pass' + 볼턴 구단 경기 기사('following Lee Chung-Yong's sublime pass') — 기사 출처(사용자 규칙 b)"),
    "2498676|9": (True, "TM 'Cross' + 카디프 구단 기사·Sky Sports(이청용 낮은 크로스 → 피니)"),
    "2509867|50": (True, "TM 'Pass' + 볼턴 구단 경기 기사(이청용 스루 패스 → 클레이턴) — 기사 출처(사용자 규칙 b)"),
    "2509976|68": (True, "TM 빈칸 + 볼턴 구단 경기 기사(이청용 스루 패스 → 프랫리) — 기사 출처(사용자 규칙 b)"),
    "2617971|86": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "2698111|94": (True, "TM 'Free kick' + ESPN 키 이벤트·문자 중계"),
    "3058848|46": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3058848|54": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3058848|65": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3058863|37": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3059038|13": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3059038|53": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3577826|47": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "3577857|86": (True, "TM + ESPN 키 이벤트·문자 중계"),
    "4487329|38": (True, "TM 'Cross' + 뉴시스·마이데일리(이청용 크로스 → 주민규 헤더)"),
}
# Transfermarkt에 없는 도움(다른 출처): (gameId, 득점 TM 분, 근거)
EXTRA_A = [("3769202", "57", "ESPN 키 이벤트·Opta 문자 중계 'Assisted by Lee Chung-Yong' + 오마이뉴스('후반 12분 이청용이 내준 크로스를 … 발리슛', '이명재-이청용을 거친 패스') + 골닷컴 코리아(WebSearch 요약 '이청용의 크로스') — 사용자 규칙 b")]
PK_FIX = {("4330416", "42"): "코리아 중앙일보(Yahoo 게재) 'Lee Chung-yong took the spot kick and scored … in the 42nd minute'(경남 이민기 핸드볼 퇴장 뒤 PK; 일간스포츠도 41분 이민기 퇴장) — TM은 PK 표시 없음"}
MIN_FIX = {}

judg, raw_rows, A_STATUS = [], [], []
def akey(e): return f'{e["gameId"]}|{mins(e["minute"])[0]}'
def assist_reason(e, d, gid):
    t = e["assist_type"]
    if is_og(e): return "상대 자책골 유도"
    if t.startswith("Penalty") or t.startswith("Handball"): return "PK 유도"
    if t == "Shot on goal": return "슈팅 리바운드('Shot on goal')"
    if t.startswith("Deflect"): return "굴절"
    pl = portal_me(gid, "a") if G[gid]["competitionId"] in KCOMP else None
    if pl is not None:
        if any(abs(m - mins(e["minute"])[0]) <= 3 for m, _, _, _ in pl):
            A_STATUS.append((d, gid, e["minute"], e["scorer"], "TM+K리그 공식 기록")); return None
        return "K리그 공식 기록에 이 골 도움자 없음(TM 단독, 공식 기록과 어긋남)"
    k = akey(e)
    if k in A_CHECK:
        ok, why = A_CHECK[k]; A_STATUS.append((d, gid, e["minute"], e["scorer"], ("넣음: " if ok else "뺌: ") + why))
        return None if ok else why
    A_STATUS.append((d, gid, e["minute"], e["scorer"], "판정 없음")); return "판정 없음"

SCORE_MISMATCH = []; OWN_GOALS = []; USED_CHECK = set()
for gid in sorted(EVS, key=lambda k: (G[k]["date_local"] if k in G else "", k)):
    if gid not in G: continue
    g = G[gid]; side = side_of(gid); cnt = {"h": 0, "a": 0}; d = g["date_local"]
    for e in EVS[gid]:
        sd = e["side"][0]; before = (cnt["h"], cnt["a"]); cnt[sd] += 1
        is_g = e["scorer_id"] == ME and not is_og(e)
        is_a = e["assist_id"] == ME and e["scorer_id"] != ME
        extra = [x for x in EXTRA_A if x[0] == gid and x[1] == e["minute"]]
        if e["scorer_id"] == ME and e["assist_id"] == ME:
            judg.append(("도움 아님(본인 골의 본인 도움 표기)", d, opp(g), e["minute"], e["assist_type"]))
        if e["scorer_id"] == ME and is_og(e):
            OWN_GOALS.append((d, opp(g), e["minute"])); judg.append(("이청용 자책골(골 아님)", d, opp(g), e["minute"])); continue
        if not (is_g or is_a or extra): continue
        gf, ga = (before[0], before[1]) if side == "h" else (before[1], before[0])
        mstr = e["minute"]
        mi, dm = mins(mstr)
        if is_a:
            USED_CHECK.add(akey(e))
            why = assist_reason(e, d, gid)
            if why:
                judg.append(("도움 제외", d, opp(g), e["minute"], e["scorer"], why)); continue
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], e["assist_type"]))
        if extra:
            if sd != side or e["assist_id"]: sys.exit("추가 도움 이상 " + gid)
            A_STATUS.append((d, gid, e["minute"], e["scorer"], "넣음(TM에 없음): " + extra[0][2]))
            judg.append(("도움 추가(TM에 없음)", d, opp(g), e["minute"], e["scorer"], extra[0][2]))
            raw_rows.append(("a", gid, mi, dm, gf, ga, 0, e["scorer"], "extra"))
        if is_g:
            if sd != side: sys.exit("득점 편 이상 " + gid)
            pk = 1 if e["penalty"] == "1" else 0
            if (gid, e["minute"]) in PK_FIX:
                pk = 1; judg.append(("PK로 수정", d, opp(g), e["minute"], PK_FIX[(gid, e["minute"])]))
            raw_rows.append(("g", gid, mi, dm, gf, ga, pk, 0, e["goal_desc"]))
    h = cnt["h"]; a = cnt["a"]
    fh, fa = map(int, MI[gid]["final"].split("-")) if MI[gid]["final"] else (h, a)
    if (h, a) != (fh, fa) and g["gameState"] != "penalty_shootout": SCORE_MISMATCH.append((gid, d, (h, a), (fh, fa)))
UNUSED = sorted(set(A_CHECK) - USED_CHECK)
if UNUSED: sys.exit("쓰이지 않은 판정 키 " + str(UNUSED))

# K리그 공식 기록에만 있는 도움: 없음(확인)
KL_ONLY_A = []
for gid, g in G.items():
    if g["competitionId"] not in KCOMP: continue
    for m, _, scorer, desc in (portal_me(gid, "a") or []):
        if not any(r[1] == gid and r[0] == "a" and abs(r[2] - m) <= 3 for r in raw_rows): KL_ONLY_A.append((g["date_local"], gid, m, scorer))
if KL_ONLY_A: sys.exit("공식 기록 단독 도움 처리 필요 " + str(KL_ONLY_A))

# 추가시간 표기: TM이 45·90분으로만 적은 골·도움을 공식 기록 전·후반 추가시간으로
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
                ADDED_FIX.append((g["date_local"], r[0], r[2], dm)); r = (r[0], r[1], m, dm) + tuple(r[4:])
        out.append(r)
    return out
raw_rows = _addfix(raw_rows)

# 대조: TM 골 수 = 경기 골 수, K리그 공식 기록 골(경기별 수·시각·PK)
cnt_ = collections.Counter((r[1], r[0]) for r in raw_rows)
for gid, g in G.items():
    if cnt_[(gid, "g")] != int(g["goals"] or 0): sys.exit("골 수 불일치 " + gid)
KL_G_DIFF = []
for gid, g in G.items():
    if g["competitionId"] not in KCOMP: continue
    pg = portal_me(gid, "g")
    if pg is None: KL_G_DIFF.append(("공식 기록 없음", gid, g["date_local"])); continue
    tg = sorted([r for r in raw_rows if r[1] == gid and r[0] == "g"], key=lambda r: r[2])
    pg = sorted(pg)
    if len(tg) != len(pg): KL_G_DIFF.append(("골 수", gid, g["date_local"], len(tg), len(pg))); continue
    for t, p in zip(tg, pg):
        if abs(t[2] - p[0]) > 2 or t[6] != p[1]: KL_G_DIFF.append(("골", gid, g["date_local"], t[2], t[6], p[0], p[1]))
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

TRACKED = set(subprocess.run(["git", "-C", "/home/user/soc", "ls-files", "src/data"], capture_output=True, text=True).stdout.split())
def load_js(fn):
    s = open(fn, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); mm = re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S)
    return m.group(1), json.loads(m.group(2)), json.loads(mm.group(1))
OTHERS = {}
for fn in sorted(glob.glob(os.path.join(ROOT, "src", "data", "*.js"))):
    b = os.path.basename(fn)
    if b in ("hon.js", "clubcolors.js", "finals.js", "lcy.js") or "src/data/" + b not in TRACKED: continue
    P, oe, om = load_js(fn); OTHERS[b] = (oe, om)
BYDATE = collections.defaultdict(list)
for b, (oe, om) in OTHERS.items():
    for x in oe: BYDATE[x[9]].append((b, x))
STOP = {"fc", "cf", "ac", "sc", "club", "the", "afc", "football", "united", "city", "real", "sv", "as", "ss", "athletic", "town", "county",
        "rovers", "albion", "wanderers", "al", "hyundai", "samsung", "motors", "ilhwa", "chunma", "sangmu", "citizen", "dragons", "steelers", "bluewings",
        "red", "osaka", "fk", "vfl", "bv", "borussia", "werder", "bayer", "eintracht", "hertha", "manchester", "west", "new", "aston", "villa",
        "olympique", "stade", "ogc", "rc", "de", "cd", "ud", "rcd", "sfc", "ipark", "victory", "port"}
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

# 순위표: raw/ranks.txt (K League 1 = 영어 위키백과 시즌 문서 최종표(플레이오프·스플릿 반영), RSK1 2024 = TM 표 두 그룹 합친 최종 순위)
RANKS = collections.defaultdict(dict)
for line in open(os.path.join(RAW, "ranks.txt"), encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) < 6 or p[0] == "league" or not p[2].isdigit() or not p[3].isdigit(): continue
    lg, se = p[0], p[1]
    if lg.startswith("20") and "_" in lg:   # 위키 모듈: '2016_J1_League' + 'Overall table / …'
        if "Overall" not in se: continue
        lg, se = lg[5:], lg[:4]
    se = se.split(" ")[0]
    nm = p[4].replace("&nbsp;", " ")
    if lg == "K League 1": nm = {"Ulsan Hyundai Horang-i": "Ulsan Hyundai", "Gwangju Sangmu Bulsajo": "Gwangju Sangmu", "Sangju Sangmu Phoenix": "Sangju Sangmu"}.get(nm, nm)
    RANKS[(lg, se)][key(nm)] = (int(p[2]), int(p[3]), p[4], p[5])
KL_PEN = {("2016", key("FC Seoul")): 2, ("2016", key("Jeonbuk Hyundai Motors")): 1}   # 2016 전북 승점 9 감점 → 감점 전 순위(감점 시즌 규칙)
# 2024 포항: 최종 6위(수원 FC와 승점 53 동률, 다득점 수원 FC 54 > 포항 53 — 박주영 판정·영어 위키백과 2024 K League 1). TM 합친 표의 5위는 틀림
KL_FIX = {("2024", key("Pohang Steelers")): 6}
def kl_desc(y):
    y = int(y)
    if y <= 2000 or 2004 <= y <= 2011: return "K리그, 챔피언십 플레이오프 반영 최종 순위"
    if y <= 2003: return "K리그 단일 리그 최종 순위"
    if y <= 2018: return "K League Classic/K League 1, 스플릿 뒤 최종 순위"
    return "K League 1, 플레이오프·스플릿 뒤 최종 순위"
WORLD = {"JAP1": "J1리그", "CSL": "중국 슈퍼리그", "AUS1": "호주 A리그", "SA1": "사우디 프로리그"}
def make_label(lg, se, v, k):
    r, n, nm, src = v
    if lg in ("K League 1", "RSK1"):
        if (se, k) in KL_FIX: r = KL_FIX[(se, k)]
        if se == "2026": return f"K리그1 {se} {r}위/{n}팀 (K League 1, 2026년 12월 1일 현재 순위)"   # 진행 중 시즌(기성용 자료와 같은 표기)
        if (se, k) in KL_PEN: r = KL_PEN[(se, k)]; return f"K리그1 {se} {r}위/{n}팀 (감점 전 순위; {kl_desc(se)})"
        return f"K리그1 {se} {r}위/{n}팀 ({kl_desc(se)})"
    if lg == "J1_League": return f"J1리그 {se} 연간 {r}위/{n}팀"
    if lg in WORLD: return f"{WORLD[lg]} {se} {r}위/{n}팀"
    if lg == "THA1": return f"태국 1부 {se} {r}위/{n}팀 (Thai League 1)"
    if lg == "GB4": return f"잉글랜드 4부 {se} {r}위/{n}팀 (Football League Two, 리그 수준 추정)"
    if lg == "GB3": return f"잉글랜드 3부 {se} {r}위/{n}팀 (Football League One, 리그 수준 추정)"
    if lg == "GB2": return f"챔피언십 {se} {r}위/{n}팀"
    if lg == "L2": return f"2. 분데스리가 {se} {r}위/{n}팀"
    if lg == "RSK2": return f"한국 2부 {se} {r}위/{n}팀 (K League 2, 리그 수준 추정)"
    return None
CAL_LG = {"K League 1", "RSK1", "JAP1", "J1_League", "CSL", "RSK2"}   # 태국 1부 2020-21은 유럽식 시즌
def lg_cands(d):
    y, m = int(d[:4]), int(d[5:7]); s_ = y if m >= 8 else y - 1
    eu = f"{s_}-{str(s_ + 1)[2:]}"
    out = []
    for lg in ["K League 1", "RSK1", "JAP1", "J1_League", "CSL", "THA1", "AUS1", "SA1", "GB2", "GB3", "GB4", "L2", "RSK2"]:
        out.append((lg, str(y) if lg in CAL_LG else eu))
    return out, [str(y), eu]

MAN = {}   # 순위표 밖 상대: gameId -> lv
def man(gid, lv): MAN[gid] = lv
# 2021.7.8 AFC 챔스 조별(태국 집중 개최) 비엣텔: 베트남 1부 2021은 2021.5 중단 뒤 7월 취소(무효) — 경기 날짜 현재(중단 시점) 순위 2위/14팀(TM 표, 진행 중 시즌 규칙)
man("3577857", "베트남 1부 2021 2위/14팀 (V.League 1, 시즌 중단 시점 순위 — 2021.7 시즌 취소)")

ELO_SRC = collections.Counter(); ELO_LOG = {}; MISS = []; NEW_TS = {}; TABLE_DIFF = []
def opp_elo(o, d, g):
    gid = g["gameId"]
    cand, vals = same_match(o, d)
    if len(vals) == 1:
        e, lv = next(iter(vals)); ELO_SRC["같은 경기 다른 선수 자료"] += 1
        ELO_LOG[(o, d)] = ("same", e, lv, sorted({b for b, _ in cand})); return e, lv
    if len(vals) > 1: print("  [같은 경기 값 여럿]", o, d, vals)
    if gid in MAN:
        lv = MAN[gid]; e = lv_value(lv, d, o); ELO_SRC["직접 라벨"] += 1; ELO_LOG[(o, d)] = ("man", e, lv); map_check(lv, o); return e, lv
    k = key(o); cands, seasons = lg_cands(d)
    for s in seasons:
        if (k, s) in TABLE:
            (e, lv), _ = collections.Counter(TABLE[(k, s)]).most_common(1)[0]
            ELO_SRC["기존 팀×시즌 값"] += 1; ELO_LOG[(o, d)] = ("table", e, lv, s)
            if _LRA["parse"](lv, d) and lv_value(lv, d, o) != e: TABLE_DIFF.append((o, s, e, lv, lv_value(lv, d, o)))
            map_check(lv, o); return e, lv
    for lg, s in cands:
        t = RANKS.get((lg, s), {})
        if k in t:
            lv = make_label(lg, s, t[k], k)
            if lv:
                e = lv_value(lv, d, o); map_check(lv, o); ELO_SRC["순위표 → 라벨"] += 1
                ELO_LOG[(o, d)] = ("model", e, lv); NEW_TS[(o, s)] = (e, lv); return e, lv
    MISS.append((o, d, g["competitionId"], tuple(seasons), gid)); return 0, "?"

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

# ---------------------------------------------------------------- 클럽·시즌
CLUBS = [("fcslcy", "2009-08-01", "FC 서울", "서울", "2006~2009"), ("bollcy", "2015-02-02", "볼턴 원더러스", "볼턴", "2009~2015"),
         ("cpllcy", "2018-09-01", "크리스털 팰리스", "팰리스", "2015~2018"), ("boclcy", "2020-03-04", "VfL 보훔", "보훔", "2018~2020"),
         ("ulslcy", "2026-02-11", "울산 HD", "울산", "2020~2025"), ("inclcy", None, "인천 유나이티드", "인천", "2026~")]
TM_CLUB = {"6500": "fcslcy", "355": "bollcy", "873": "cpllcy", "80": "boclcy", "3535": "ulslcy", "2996": "inclcy"}
def club_of(d):
    for k, u, n, sh, y in CLUBS:
        if u is None or d < u: return k
for g in GAMES:
    if club_of(g["date_local"]) != TM_CLUB[g["clubId"]]: sys.exit("클럽 경계 불일치 " + g["gameId"] + " " + g["clubId"] + " " + g["date_local"])
CAL = {"fcslcy", "ulslcy", "inclcy"}
JUL10 = {"boclcy"}   # 2. 분데스리가 2019-20 개막(2019.7.28 레겐스부르크전)을 2019-20으로
def season_of(d, club):
    y, m = int(d[:4]), int(d[5:7])
    if club in CAL: return str(y)
    s_ = y if (m >= 8 or (club in JUL10 and (m > 7 or m == 7 and int(d[8:]) >= 10))) else y - 1
    return f"{s_}-{str(s_ + 1)[2:]}"
CLUBNAME = {k: n for k, u, n, sh, y in CLUBS}
LCY_TEAM = {"fcslcy": "FC Seoul", "bollcy": "Bolton Wanderers", "cpllcy": "Crystal Palace", "boclcy": "VfL Bochum", "ulslcy": "Ulsan Hyundai", "inclcy": "Incheon United"}
ST = collections.OrderedDict((n, [0, 0, 0, 0]) for n in CLUBNAME.values())
for m in M: n = CLUBNAME[club_of(m[0])]; ST[n][0] += 1; ST[n][3] += m[3]
for r in E: n = CLUBNAME[club_of(r[9])]; ST[n][1 if r[0] == "g" else 2] += 1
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
PRE = re.compile(r"Chung-?yong Lee|Lee Chung-?yong|이청용", re.I)
for b, (oe, om) in OTHERS.items():
    for x in oe:
        if x[0] == "a" and PRE.search(str(x[13] or "")):
            hit = [r for r in E if r[0] == "g" and r[9] == x[9] and abs(r[4] - x[4]) <= 2]
            CROSS.append(("타인 도움(이청용 골)", b, x[9], x[4], x[1], "없음" if not hit else (cmp_rows(hit[0], x) or "같음")))
    for r in E:
        if r[0] == "a":
            hit = [x for x in oe if x[0] == "g" and x[9] == r[9] and abs(x[4] - r[4]) <= 2 and same_team(x[1], r[1])]
            if hit: CROSS.append(("이청용 도움→타인 골", b, r[9], r[4], r[13], cmp_rows(r, hit[0]) or "같음"))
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
                    CROSS.append(("이청용 도움을 뺀 타인 골", b, x[9], x[4], j[5]))
# 같은 경기 출전(팀 동료·맞대결) 목록: 기성용·박주영·구자철
SHARED = collections.defaultdict(list)
for b in ("ksy.js", "pjy.js", "kjc.js"):
    if b not in OTHERS: continue
    om = OTHERS[b][1]
    for m in M:
        me_team = LCY_TEAM[club_of(m[0])]
        for mm in om:
            if mm[0] != m[0]: continue
            if same_team(mm[1], m[1]) and not same_team(mm[1], me_team): SHARED[b].append((m[0], m[1], "같은 편")); break
            if same_team(mm[1], me_team): SHARED[b].append((m[0], m[1], "맞대결")); break
_seen = set(); CROSS = [c for c in CROSS if not (str(c) in _seen or _seen.add(str(c)))]

NG, NGo, NA = len(M), sum(r[0] == "g" for r in E), sum(r[0] == "a" for r in E)
NPK = sum(r[8] for r in E if r[0] == "g"); MIN_TOT = sum(m[3] for m in M)
NTIE = sum(1 for r in E if len(r) > 14)
RES = [len(RESERVE), sum(int(x["goals"] or 0) for x in RESERVE), sum(int(x["assists"] or 0) for x in RESERVE), sum(int(x["playedMinutes"] or 0) for x in RESERVE)]
SEAS = collections.Counter((club_of(m[0]), season_of(m[0], club_of(m[0]))) for m in M)

if "--stat" in sys.argv:
    for k, v in ST.items(): print(k, v)
    print(NG, NGo, NA, NPK, "TM PK", PK_TM, MIN_TOT, len(E), NTIE, dict(ELO_SRC), "2군", RES)
    for j in judg: print(j)
    for a in A_STATUS: print(a)
    for c in CROSS: print(c)
    for b, v in SHARED.items(): print("SHARED", b, len(v), v[:3], v[-3:])
    print("KL_G_DIFF", KL_G_DIFF); print("ADDED_FIX", ADDED_FIX)
    print("SCORE_MISMATCH", SCORE_MISMATCH); print("OWN", OWN_GOALS)
    print(sorted(SEAS.items()))
    for (o, s), (e, lv) in sorted(NEW_TS.items(), key=lambda kv: kv[0][1]): print("NEW", o, s, e, lv)
    print("TABLE_DIFF", TABLE_DIFF)
    for k, v in sorted(MAP_NEED.items()): print("MAP_NEED", k, v)
    sys.exit(0)

# ---------------------------------------------------------------- 설명(NOTE)
exec(open(os.path.join(HERE, "note_leechungyong.py"), encoding="utf-8").read())   # NOTE_LINES
NOTE = "\n".join(NOTE_LINES)
for bad in ["dc", "dk", "dsf", "df", "ko", "OTHER_LEG", "seasonOf", "v1.", "GAP", "MAN", "cwc", "acl", "mlp", "lg", "PK_FIX", "EXTRA"]:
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
by = collections.defaultdict(list)
for r in E: by[r[9]].append(r)
for d, rs in by.items():
    if d not in mdates: problems.append(("E 날짜가 M에 없음", d))
for r in E:
    if r[0] == "a" and not r[13]: problems.append(("도움 득점자 없음", r))
    if not r[2] or r[12] == "?": problems.append(("Elo 없음", r))
mm_ = {m[0]: m for m in M}
for r in E:
    m = mm_.get(r[9])
    if m and (m[1] != r[1] or m[2] != r[3]): problems.append(("상대/대회 다름", r[9], r[1], m[1], r[3], m[2]))
for m in M:
    if not (0 < m[3] <= 125): problems.append(("출전 분 범위", m))
for d, rs in by.items():
    rs2 = sorted(rs, key=lambda r: r[4])
    for a_, b_ in zip(rs2, rs2[1:]):
        if (b_[5], b_[6]) < (a_[5], a_[6]) and b_[5] + b_[6] < a_[5] + a_[6]: problems.append(("스코어 순서", d))

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    open(OUT_JS, "w", encoding="utf-8").write(f"const {PFX}_E={J(E)};\nconst {PFX}_M={J(M)};\nconst {PFX}_NOTE={J(NOTE)};\n")
    keys = ["type", "opp", "elo", "comp", "min", "gf", "ga", "ko", "pk", "date", "et", "dm", "lv", "note", "tie"]
    json.dump({"E": [dict(zip(keys, r)) for r in E], "M": M, "note": NOTE, "judgments": judg, "assist_status": A_STATUS,
               "cross_check": CROSS, "shared_matches": SHARED, "kleague_goal_diffs": KL_G_DIFF, "elo_sources": ELO_SRC,
               "new_team_seasons": {f"{o}|{s}": v for (o, s), v in NEW_TS.items()}, "table_label_diffs": TABLE_DIFF,
               "points_map_needed": [f"{k[0]} | {k[1]} | {v[0]} | {v[1]}" for k, v in sorted(MAP_NEED.items())],
               "elo_log": {f"{o}|{d}": v for (o, d), v in ELO_LOG.items()}},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{NG}경기 {NGo}골(PK {NPK}) {NA}도움 {MIN_TOT}분 · 기록 {len(E)} · 합산 {NTIE}행 · Elo {dict(ELO_SRC)} → {OUT_JS}")
    for k, v in ST.items(): print(" ", k, v)
    print("점검 문제", len(problems))
    for p_ in problems: print("  ", p_)
