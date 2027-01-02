# 매튜 레키 — 손으로 정한 값. build_leckie.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "L2", "AL"): return "lg"
    if c == "DFB": return "dc"
    if c in ("FFA", "AUC"): return "dk" if g["date"] == "2022-01-05" else "dc"
    if c == "EL": return "elg"
    if c in ("ACL", "ACLE"): return "acl"
    if c == "ALF": return "mlpf" if "Grand" in r else "mlpsf" if "Semi-final" in r else "mlp"   # A리그 파이널 시리즈는 MLS 플레이오프와 같은 비중(기존 호주 경력 선수와 같음)
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"FC Bayern Munich": "Bayern Munich"}
EXACT = {"AL", "ALF", "FFA", "AUC", "ACL", "ACLE"}
SCORER = {"Vedad Ibisevic": "Vedad Ibišević"}
# 분 추정 경기(다섯째 값 1): 교체 기록을 직접 못 본 두 경기는 90분, 포항전은 "한 시간 무렵 투입, 30분 출전" 기사
MIN = {"2010-03-24": 90, "2010-04-27": 90, "2010-04-13": 30}
# 교체 분이 공식 기록으로 확인된 경기(추정 아님)
MIN_OK = {"2010-03-30": 59, "2011-10-25": 30}
RANK_OK = set()
MINUTE_FIX = {}
A_NO = {("2017-02-18", 69): "PK 유도", ("2019-05-04", 40): "골키퍼가 막은 리바운드", ("2014-02-15", 86): "레키의 슛에서 나온 공", ("2023-08-27", 76): "출처 한 곳"}
KO1 = {"2011-02-27"}   # 단판 파이널(마이너 준결승)
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2023-05-12": [1, 0, 0, 0, 0, 1], "2025-05-16": [1, 0, 0, 0, 0, 1]}
FIN_X = {"2023-05-12": [0, 4, 0, 0], "2025-05-16": [0, 1, 1, 0]}
LAB_NAME = {}
LAB_FMT = {"독일 4부 2012-13": "Regionalliga Südwest, 리그 수준 추정", "독일 4부 2013-14": "Regionalliga Nordost, 리그 수준 추정", "호주 2부 2021": "NPL 빅토리아, 코로나로 중단된 시점의 순위, 리그 수준 추정",
           "호주 A리그 2009": "A-League, 정규 리그 최종 순위", "호주 A리그 2010": "A-League, 정규 리그 최종 순위", "호주 A리그": "A-League Men"}
LAB_D = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2009-09-27": (1308, "호주 A리그 2009-10 7위/10팀 (A-League, 정규 리그 최종 순위)"),   # North Queensland Fury
    "2009-11-20": (1376, "호주 A리그 2009-10 3위/10팀 (A-League, 정규 리그 최종 순위)"),   # Gold Coast United
    "2009-12-12": (1274, "호주 A리그 2009-10 9위/10팀 (A-League, 정규 리그 최종 순위)"),   # Brisbane Roar
    "2010-02-12": (1319, "호주 A리그 2009-10 6위/10팀 (A-League, 정규 리그 최종 순위)"),   # Newcastle United Jets
    "2010-03-10": (1369, "중국 슈퍼리그 2010 1위/16팀"),   # Shandong Luneng Taishan
    "2010-08-20": (1304, "호주 A리그 2010-11 8위/11팀 (A-League, 정규 리그 최종 순위)"),   # Melbourne Heart FC
    "2010-09-11": (1311, "호주 A리그 2010-11 7위/11팀 (A-League, 정규 리그 최종 순위)"),   # Newcastle United Jets
    "2010-09-18": (1486, "호주 A리그 2010-11 1위/11팀 (A-League, 정규 리그 최종 순위)"),   # Brisbane Roar
    "2011-02-27": (1361, "호주 A리그 2010-11 4위/11팀 (A-League, 정규 리그 최종 순위)"),   # Gold Coast United
    "2012-08-12": (1641, "2. 분데스리가 2012-13 1위/18팀"),   # Hertha BSC
    "2012-08-17": (1206, "독일 4부 2012-13 4위/19팀 (Regionalliga Südwest, 리그 수준 추정)"),   # SG Sonnenhof Großaspach
    "2012-11-27": (1497, "2. 분데스리가 2012-13 14위/18팀"),   # VfL Bochum
    "2013-05-19": (1601, "2. 분데스리가 2012-13 2위/18팀"),   # Eintracht Braunschweig
    "2013-08-04": (1099, "독일 4부 2013-14 16위/16팀 (Regionalliga Nordost, 리그 수준 추정)"),   # FSV Optik Rathenow
    "2013-08-18": (1477, "2. 분데스리가 2013-14 17위/18팀"),   # SG Dynamo Dresden
    "2013-08-25": (1524, "2. 분데스리가 2013-14 9위/18팀"),   # 1.FC Union Berlin
    "2013-09-22": (1524, "2. 분데스리가 2013-14 10위/18팀"),   # FC Ingolstadt 04
    "2014-02-15": (1477, "2. 분데스리가 2013-14 17위/18팀"),   # SG Dynamo Dresden
    "2014-03-09": (1530, "2. 분데스리가 2013-14 8위/18팀"),   # FC St. Pauli
    "2014-03-14": (1524, "2. 분데스리가 2013-14 10위/18팀"),   # FC Ingolstadt 04
    "2014-05-11": (1616, "2. 분데스리가 2013-14 1위/18팀"),   # 1.FC Köln
    "2014-08-24": (1494, "2. 분데스리가 2014-15 14위/18팀"),   # SpVgg Greuther Fürth
    "2014-08-31": (1510, "2. 분데스리가 2014-15 12위/18팀"),   # SV Sandhausen
    "2014-09-12": (1480, "2. 분데스리가 2014-15 18위/18팀"),   # VfR Aalen
    "2014-12-21": (1576, "2. 분데스리가 2014-15 2위/18팀"),   # SV Darmstadt 98
    "2015-02-20": (1480, "2. 분데스리가 2014-15 18위/18팀"),   # VfR Aalen
    "2017-08-14": (1375, "독일 3부 2017-18 6위/20팀"),   # FC Hansa Rostock
    "2021-12-01": (1052, "호주 2부 2021 4위/14팀 (NPL 빅토리아, 코로나로 중단된 시점의 순위, 리그 수준 추정)"),   # Hume City FC
    "2022-01-15": (1346, "호주 A리그 2021-22 4위/12팀 (A-League Men)"),   # Adelaide United
    "2022-02-08": (1279, "호주 A리그 2021-22 9위/12팀 (A-League Men)"),   # Newcastle United Jets
    "2022-02-11": (1257, "호주 A리그 2021-22 10위/12팀 (A-League Men)"),   # Western Sydney Wanderers
    "2022-02-18": (1279, "호주 A리그 2021-22 9위/12팀 (A-League Men)"),   # Newcastle United Jets
    "2022-02-26": (1276, "호주 A리그 2021-22 8위/12팀 (A-League Men)"),   # Sydney FC
    "2022-03-02": (1199, "호주 A리그 2021-22 12위/12팀 (A-League Men)"),   # Perth Glory
    "2022-03-26": (1282, "호주 A리그 2021-22 7위/12팀 (A-League Men)"),   # Macarthur FC
    "2022-04-02": (1300, "호주 A리그 2021-22 6위/12팀 (A-League Men)"),   # Wellington Phoenix
    "2022-04-06": (1276, "호주 A리그 2021-22 8위/12팀 (A-League Men)"),   # Sydney FC
    "2022-08-17": (1296, "호주 A리그 2022-23 6위/12팀 (A-League Men)"),   # Wellington Phoenix
    "2022-10-30": (1296, "호주 A리그 2022-23 6위/12팀 (A-League Men)"),   # Wellington Phoenix
    "2022-11-05": (1264, "호주 A리그 2022-23 9위/12팀 (A-League Men)"),   # Perth Glory
    "2023-01-02": (1296, "호주 A리그 2022-23 6위/12팀 (A-League Men)"),   # Wellington Phoenix
    "2023-01-29": (1343, "호주 A리그 2022-23 3위/12팀 (A-League Men)"),   # Adelaide United
    "2023-02-04": (1242, "호주 A리그 2022-23 12위/12팀 (A-League Men)"),   # Macarthur FC
    "2023-02-11": (1264, "호주 A리그 2022-23 9위/12팀 (A-League Men)"),   # Perth Glory
    "2023-02-18": (1267, "호주 A리그 2022-23 11위/12팀 (A-League Men)"),   # Melbourne Victory
    "2023-04-22": (1273, "호주 A리그 2022-23 7위/12팀 (A-League Men)"),   # Western United FC
    "2023-04-28": (1350, "호주 A리그 2022-23 4위/12팀 (A-League Men)"),   # Western Sydney Wanderers
    "2023-08-27": (1381, "호주 A리그 2023-24 2위/12팀 (A-League Men)"),   # Wellington Phoenix
    "2023-12-08": (1202, "호주 A리그 2023-24 12위/12팀 (A-League Men)"),   # Perth Glory
    "2024-04-14": (1202, "호주 A리그 2023-24 12위/12팀 (A-League Men)"),   # Perth Glory
    "2024-04-20": (1289, "호주 A리그 2023-24 7위/12팀 (A-League Men)"),   # Western Sydney Wanderers
    "2025-05-16": (1358, "호주 A리그 2024-25 3위/13팀 (A-League Men)"),   # Western United FC
}
