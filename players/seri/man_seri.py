# 장 미셸 세리 — 손으로 정한 값. build_seri.py가 exec로 읽음. 근거는 judgments.md
_AB = "https://news.abidjan.net/articles/"
# ASEC 미모사: 경기 단위 출전 근거(교체 투입 기록이나 그 경기의 골·도움 기사)가 있는 경기만. ev = (종류, 분, 골 전 우리, 골 전 상대, 득점자)
ASEC = [
    dict(d="2011-10-22", comp="CIC", round="결승", opp="ASI Abengourou", score="1-1", src=[_AB + "414594", _AB + "414628"], ev=[]),
    dict(d="2012-02-26", comp="CISC", round="단판", opp="Africa Sports", score="2-1", src=[_AB + "427504"], ev=[("goal", 37, 0, 0, "")]),
    dict(d="2012-03-10", comp="CI1", round="1단계 B조 2차전", opp="ES Bingerville", score="1-0", src=[_AB + "428812"], ev=[("goal", 20, 0, 0, "")]),
    dict(d="2012-03-24", comp="CFC", round="1라운드 1차전", opp="Étoile Filante Ouagadougou", score="2-2", src=[_AB + "429976", _AB + "429992"], ev=[("goal", 21, 0, 0, ""), ("assist", 64, 1, 2, "Samba Diabaté")]),
    dict(d="2012-04-06", comp="CFC", round="1라운드 2차전", opp="Étoile Filante Ouagadougou", score="2-0", src=[_AB + "431105"], ev=[("goal", 35, 0, 0, ""), ("goal", 43, 1, 0, "")]),
    dict(d="2012-08-22", comp="CI1", round="챔피언십 그룹 8차전", opp="AFAD Djékanou", score="1-0", src=[_AB + "439326"], ev=[("goal", 28, 0, 0, "")]),
    dict(d="2012-08-26", comp="CI1", round="챔피언십 그룹 9차전", opp="Séwé Sport", score="1-1", src=[_AB + "439547"], ev=[("assist", 68, 0, 0, "Iddi Abdul Ganiyu")]),
]
# 원자료(all_games.csv)에 없던 파수스 포르투갈컵 두 경기(골·도움 없음). 출전 분은 voetbalkrant, 아베스전은 RTP 명단도 교체 없음
EXTRA = [
    dict(d="2013-11-17", team="FC Paços de Ferreira", comp="POCP", round="4라운드", opp="CD Tondela", score="1-0", min="90"),
    dict(d="2014-01-05", team="FC Paços de Ferreira", comp="POCP", round="16강", opp="CD Aves", score="1-2", min="90"),
]
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("PO1", "FR1", "GB1", "GB2", "TR1", "SL1", "SA1", "CI1", "POPO"): return "lg"   # 승강 플레이오프 = 리그 비중 + 두 경기 합산(기존 관례)
    if c in ("FRL", "TRP"): return "dk" if r.startswith("8강") else "dc"
    if c in ("POCP", "FRC", "CGB", "FAC", "SACP", "SLP"): return "dc"
    if c in ("TRSC", "CISC", "CIC"): return "df"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg"
    if c == "EL": return "elk" if "intermediate" in r else "elg"
    if c == "CFC": return "cfc"
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"Fußballclub Red Bull Salzburg": "Red Bull Salzburg", 'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "Riachense": "CA Riachense"}
EXACT = {"SLP"}
SCORER = {}
# 분 추정(다섯째 값 1): ASEC 선발 여부·교체를 모르는 경기 90분, 컵 결승은 67분 무렵 교체 투입 뒤 연장 끝까지, 승강 플레이오프 두 경기 90분
MIN = {"2011-10-22": 53, "2012-02-26": 90, "2012-03-10": 90, "2012-03-24": 90, "2012-04-06": 90, "2012-08-22": 90, "2012-08-26": 90, "2014-05-16": 90, "2014-05-21": 90}
# 연장까지 뛴 경기(교체 없음, 승부차기 킥) — 벤 아르파 자료도 두 경기 모두 연장 120분
MIN_OK = {"2015-12-15": 120, "2016-01-04": 120}
RANK_OK = {"2017-07-26", "2017-08-02"}
MINUTE_FIX = {}
A_NO = {("2023-09-02", 15): "출처 한 곳(세리 이름은 도움 기록 한 계열뿐, 직접 연 기사는 패스한 선수를 적지 않음)", ("2014-11-23", 17): "출처 한 곳", ("2014-12-01", 73): "출처 한 곳", ("2015-03-02", 32): "골키퍼가 걷어낸 공이 득점자에게 맞고 굴절",
        ("2016-04-02", 18): "출처 한 곳(데이터셋은 도움 없음)", ("2017-12-20", 38): "출처 한 곳(데이터셋은 도움 없음)"}
KO1 = set(); KO0 = set()
# 두 경기 합산: [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2012-03-24": [1, 0, 0, 0, 1, 0], "2012-04-06": [2, 1, 2, 2, 1, 0], "2014-05-21": [2, 1, 0, 0, 1, 1], "2017-07-26": [1, 1, 0, 0, 1, 1], "2017-08-02": [2, 0, 1, 1, 1, 1]}
FIN_X = {"2012-03-24": [0, 2, 0, 0], "2017-07-26": [0, 2, 2, 0]}
LAB_NAME = {}
LAB_FMT = {}
_CI = " (Ligue 1, 챔피언십 그룹 뒤 최종 순위, 리그 수준 추정)"; _C1 = " (Ligue 1, 1단계 뒤 탈락 팀은 1단계 승점 순, 리그 수준 추정)"; _BF = "부르키나파소 1부 2011-12 6위/20팀 (Burkinabé Premier League, 상위 단계 뒤 최종 순위, 리그 수준 추정)"
LAB_D = {"2012-02-26": "코트디부아르 1부 2012 7위/14팀" + _C1, "2012-03-10": "코트디부아르 1부 2012 10위/14팀" + _C1, "2012-08-22": "코트디부아르 1부 2012 2위/14팀" + _CI,
         "2012-08-26": "코트디부아르 1부 2012 1위/14팀" + _CI, "2012-03-24": _BF, "2012-04-06": _BF}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
_AJ = "에레디비시 2016-17 2위 (추정: 모형값)"
MAN_ELO = {"2017-08-02": (1666, _AJ), "2014-05-21": (1467, "포르투갈 2부 2013-14 4위/22팀"), "2015-03-08": (1573, "포르투갈 1부 2014-15 9위/18팀"),
           "2012-02-26": (1203, LAB_D["2012-02-26"]), "2012-03-10": (1179, LAB_D["2012-03-10"]), "2012-08-22": (1295, LAB_D["2012-08-22"]), "2012-08-26": (1361, LAB_D["2012-08-26"]),
           "2012-03-24": (1217, _BF), "2012-04-06": (1217, _BF)}
