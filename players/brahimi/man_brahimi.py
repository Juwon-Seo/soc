# 야신 브라히미 — 손으로 정한 값. build_brahimi.py가 exec로 읽음. 근거는 judgments.md
QCOMP = {"QSL", "QSLC", "QEC1", "QSCP", "ACL", "ACLQ", "ACLE", "UQSC", "FRC"}
def GROUP(g):   # 컵 대회 가운데 조별·리그식 경기(무승부 1점)
    return g["comp"] in ("POCP", "QSLC") and g["round"].startswith(("조별", "Group", "Round"))
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "FR2", "ES1", "PO1", "QSL"): return "lg"
    if c in ("POSU", "UQSC"): return "df"
    if c in ("ACL", "ACLQ", "ACLE"): return "acl"
    if c in ("CLQ", "ELQ"): return c.lower()
    if c in ("FRC", "FRL", "CDR", "POPO", "POCP", "QSLC", "QEC1", "QSCP"):
        if GROUP(g) or c in ("FRL", "CDR"): return "dc"
        if r.startswith("결승") or r == "Final": return "df"
        if r.startswith(("4강", "준결승", "Semi")): return "dsf"
        if r.startswith("8강"): return "dk"
        if r.startswith(("16강", "32강", "64강", "3차")): return "dc"
    if c == "CL":
        if r.startswith(("16강", "last 16")): return "cl16"
        if r.startswith(("8강", "Quarter")): return "clk"
        return "clg"
    if c == "EL": return "elk" if r.startswith("intermediate") else "elg"
    raise KeyError((c, r))
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Al-Ahli SC (QAT)": "Al-Ahli SC", "Portimonense SC": "Portimonense SAD", "Associazione Sportiva Roma": "AS Roma", "CS Sedan Ardennes": "CS Sedan-Ardennes", "La Berrichonne de Châteauroux": "LB Châteauroux",
 "RC Strasbourg": "RC Strasbourg Alsace", "LOSC Lille Métropole": "LOSC Lille", "Paris Saint-Germain FC": "Paris Saint-Germain", "Racing Club de Lens": "RC Lens", "Olympique Lyonnais": "Olympique Lyon", "Olympique de Marseille": "Olympique Marseille", "FC Girondins de Bordeaux": "FC Girondins Bordeaux", "Évian Thonon Gaillard FC": "FC Évian Thonon Gaillard", "Toulouse FC": "FC Toulouse", "FK Shakhtar Donetsk": "Shakhtar Donetsk", "FC Bayern München": "FC Bayern Munich", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Lusitano GC (Évora)": "Lusitano GC", "Atlético de Madrid": "Atlético Madrid"}
# 원자료의 상대가 틀린 경기: 2011-01-23은 불로뉴가 아니라 볼랑블랭(경기 기사 두 곳)
OPP_FIX = {"2011-01-23": "FC Vaulx-en-Velin"}
# 원자료는 PK지만 리그 공식 기사와 경기 기록이 볼리의 패스를 받은 골로 적음
PK_NO = {("2020-10-25", "42")}
# 후보에서 도움으로 올린 것
ADD = {("2011-01-23", "50")}
# 출전 분 확정: 2022-03-05는 연장(위키백과 a.e.t.), 2021-10-22는 연장 없이 승부차기(문자 중계)
MIN = {"2022-03-05": 120, "2021-10-22": 90, "2017-10-13": 46, "2026-10-01": 90}
MIN_EST = {"2017-10-13", "2026-10-01"}
MIN_TXT = {("2016-10-22", "90"): "90+1", ("2017-03-04", "45"): "45+1", ("2017-12-06", "45"): "45+1", ("2012-02-07", "67"): "68", ("2022-02-24", "39"): "38"}
# 뺀 도움: (날짜, 분) → 까닭
_1 = "2014년 8월 이후인데 경기 기록 한 곳뿐"
A_NO = {
 ("2013-05-18", 80): "PK 유도", ("2014-09-14", 61): "PK 유도", ("2014-12-19", 93): "PK 유도", ("2015-04-06", 52): "PK 유도", ("2016-04-30", 35): "PK 유도", ("2019-04-05", 41): "PK 유도",
 ("2015-09-29", 39): "막힌 슛 리바운드", ("2016-03-19", 45): "막힌 슛 리바운드", ("2016-05-22", 61): "막힌 슛 리바운드", ("2024-09-22", 10): "막힌 슛 리바운드",
 ("2021-03-02", 83): _1, ("2022-08-31", 85): "경기 기록 한 곳뿐, 리그 공식 기사는 문전 혼전에서 흐른 공으로 묘사", ("2023-03-17", 57): _1, ("2023-04-09", 83): _1,
 ("2023-04-14", 62): _1, ("2026-01-06", 79): _1, ("2026-12-20", 62): _1,
}
# 두 경기 합산: [차전, 홈 1/원정 0, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2014-08-26": [2, 1, 1, 0, 1, 1], "2015-03-10": [2, 1, 1, 1, 1, 1], "2019-02-26": [1, 1, 0, 0, 1, 1]}
TIE_L2 = {"2019-02-26": [1, 1, 0]}
PENS = {"2021-10-22": -1, "2022-03-05": -1, "2023-04-09": -1, "2024-05-19": -1, "2025-05-14": 1}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
 "2011-01-09": (1309, "프랑스 3부 2010-11 5위/21팀 (Championnat National, 리그 수준 추정)"),
 "2011-01-23": (883, "프랑스 6부 2010-11 순위 없음 (Division d'Honneur (Rhône-Alpes); 리그 수준 추정)"),
 "2019-09-21": (1233, "카타르 1부 2019-20 11위/12팀 (Qatar Stars League)"),
 "2019-10-19": (1243, "카타르 1부 2019-20 8위/12팀 (Qatar Stars League)"),
 "2020-07-24": (1243, "카타르 1부 2019-20 8위/12팀 (Qatar Stars League)"),
 "2019-10-25": (1266, "카타르 1부 2019-20 7위/12팀 (Qatar Stars League)"),
 "2020-01-03": (1229, "카타르 1부 2019-20 10위/12팀 (Qatar Stars League)"),
 "2020-01-23": (1298, "카타르 1부 2019-20 4위/12팀 (Qatar Stars League)"),
 "2020-02-01": (1357, "카타르 1부 2019-20 1위/12팀 (Qatar Stars League)"),
 "2020-08-14": (1223, "카타르 1부 2019-20 12위/12팀 (Qatar Stars League)"),
 "2021-10-22": (1405, "카타르 1부 2021-22 1위/12팀 (Qatar Stars League)"),
 "2022-08-23": (1319, "카타르 1부 2022-23 3위/12팀 (Qatar Stars League)"),
 "2023-02-15": (1319, "카타르 1부 2022-23 3위/12팀 (Qatar Stars League)"),
 "2023-10-28": (1363, "카타르 1부 2023-24 2위/12팀 (Qatar Stars League)"),
 "2024-03-17": (1363, "카타르 1부 2023-24 2위/12팀 (Qatar Stars League)"),
 "2024-03-06": (1385, "카타르 1부 2023-24 1위/12팀 (Qatar Stars League)"),
 "2022-04-08": (1303, "타지키스탄 1부 2022 1위/10팀 (Tajikistan Higher League, 리그 수준 추정)"),
 "2022-04-19": (1470, "UAE 프로리그 2021-22 2위/14팀 (UAE Pro League)"),
 "2024-10-01": (1441, "UAE 프로리그 2024-25 5위/14팀 (UAE Pro League)"),
 "2025-02-04": (1339, "우즈베키스탄 1부 2025 2위/16팀 (Uzbekistan Super League)"),
 "2025-09-15": (1359, "UAE 프로리그 2025-26 8위/14팀 (UAE Pro League)"),
 "2026-02-14": (1137, "카타르 2부 2025-26 2위/8팀 (Qatari Second Division (QSL 2))"),
}
