# 사카이 히로키 — 손으로 정한 값. build_hsakai.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"JP1", "JP2", "L1", "FR1", "AUS1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("JEMP", "8강"): "dk", ("JEMP", "준결승"): "dsf", ("JEMP", "결승"): "df", ("JEMP", "*"): "dc", ("JSC", "*"): "df",
        ("CWC", "*"): "cwc", ("FIC", "*"): "cwc",
        ("ACL", "Quarter-final"): "aclk", ("ACL", "Semi-final"): "aclsf", ("ACL", "Final 1st leg"): "aclf", ("ACL", "Final 2nd leg"): "aclf", ("ACL", "*"): "acl", ("ACLQ", "*"): "acl",
        ("ELQ", "*"): "elq", ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "last 16 1st leg"): "elk", ("EL", "last 16 2nd leg"): "elk",
        ("EL", "Quarter-Finals 1st leg"): "elk", ("EL", "Quarter-Finals 2nd leg"): "elk", ("EL", "*"): "elg", ("CL", "Group C"): "clg",
        ("DFB", "*"): "dc", ("CDL", "*"): "dc", ("FRC", "1/4"): "dk", ("FRC", "*"): "dc", ("FRCH", "Final"): "df",
        ("AUSF", "*"): "mlp", ("AUSC", "Quarter-final"): "dk", ("AUSC", "Semi-final"): "dsf", ("AUSC", "*"): "dc", ("JLC", "*"): "dc"}
# J리그컵(단계 이름이 길어 날짜로)
COMP_D = {"2022-08-10": "dk", "2023-09-06": "dk", "2023-10-11": "dsf", "2023-11-04": "df"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Buriram PEA": "Buriram United", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Bayern Munich": "FC Bayern Munich", "Clermont Foot": "Clermont Foot 63", "FC Sochaux": "FC Sochaux-Montbéliard",
            "Stade Rennais": "Stade Rennais FC", "Valenciennes": "Valenciennes FC", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus",
            "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Canet Roussillon": "Canet Roussillon FC", "Kyoto Sanga": "Kyoto Sanga FC", "Auckland City": "Auckland City FC",
            "Al-Sadd": "Al-Sadd SC", "Al-Hilal": "Al-Hilal SFC", "Al Ahly": "Al Ahly FC", "Club León": "Club León FC", "Al Ahli": "Al-Ahli SFC",
            "Melbourne City": "Melbourne City FC", "Newcastle Jets": "Newcastle United Jets", "Western United": "Western United FC", "South Melbourne": "South Melbourne FC",
            "Consadole Sapporo": "Hokkaido Consadole Sapporo"}
# 출전 분: 2010 일왕배 3경기는 가시와 구단 공식 기록의 교체 시각
MIN = {"2010-09-05": 22,   # 68분 투입
       "2010-10-11": 56,   # 64분 투입, 연장 120분까지
       "2010-11-17": 98}   # 선발, 연장 98분 교체 아웃
MIN_EST = {"2025-07-29", "2025-08-13", "2025-08-30"}   # 선발만 확인 → 90분 추정
# 수집표에 후보로만 있던 도움(판정에서 넣음)
def _x(date, comp, opp, minute, gf, ga, scorer):
    return {"date": date, "comp": comp, "opp": opp, "type": "assist", "minute": minute, "minute_fixed": minute, "gf_before": gf, "ga_before": ga, "scorer": scorer}
EXTRA_EVENTS = [_x("2010-07-25", "JP2", "JEF United Chiba", "71", 1, 1, "Junya Tanaka"),
                _x("2011-05-14", "JP1", "Albirex Niigata", "81", 2, 0, "Masato Kudo"),
                _x("2012-03-11", "JP1", "Yokohama F. Marinos", "64", 2, 2, "Leandro Domingues"),
                _x("2026-02-07", "AUS1", "Sydney FC", "20", 0, 0, "Sam Cosgrove")]
EXTRA_RANKS = {("2010-07-25", "JEF United Chiba"): ("J2리그 2010", "4/19"), ("2011-05-14", "Albirex Niigata"): ("J1리그 2011", "14/18"),
               ("2026-02-07", "Sydney FC"): ("호주 A리그 2025-26", "5/12"), ("2025-07-29", "Gold Coast Knights"): ("호주 2부 2025", "0/0")}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2016-01-23", 10): "사카이의 크로스를 살러이가 뒤로 흘린 뒤(빗맞음) 알메이다가 넣음 — 마지막 패스는 살러이"}
KO1 = {"2022-08-25", "2023-08-22"}   # 단판(ACL 준결승·플레이오프)
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2012-08-30": [2, 1, 5, 3, 1, 1], "2018-02-15": [1, 1, 0, 0, 1, 1], "2018-04-12": [2, 1, 0, 1, 1, 1]}
# 최종 스코어 뒤에 덧붙이는 값(승부차기 / 승부차기, 2차전 우리·상대, 2차전 승부차기)
FIN_X = {"2011-12-21": [-1], "2022-08-25": [1], "2018-02-15": [0, 0, 1, 0]}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2010-07-25": (1310, "J2리그 2010 4위/19팀"),
    "2011-05-07": (1521, "J1리그 2011 15위/18팀"),
    "2011-06-11": (1621, "J1리그 2011 5위/18팀"),
    "2011-08-20": (1420, "J1리그 2011 17위/18팀"),
    "2012-03-11": (1638, "J1리그 2012 4위/18팀"),
    "2012-05-19": (1531, "J1리그 2012 14위/18팀"),
    "2012-08-30": (1494, "엑스트라클라사 2012-13 3위/16팀"),
    "2021-11-03": (1743, "J1리그 2021 1위/20팀"),
    "2022-02-12": (1645, "J1리그 2022 2위/18팀"),
    "2022-04-15": (1075, "싱가포르 1부 2022 2위/8팀 (Singapore Premier League, 리그 수준 추정)"),
    "2023-03-18": (1509, "J1리그 2023 10위/18팀"),
    "2023-05-31": (1586, "J1리그 2023 3위/18팀"),
    "2023-08-22": (1021, "홍콩 1부 2022-23 2위/10팀 (Hong Kong Premier League)"),
    "2024-04-03": (1538, "J1리그 2024 7위/20팀"),
    "2024-12-07": (1214, "호주 A리그 2024-25 11위/13팀 (A-League Men)"),
    "2025-07-29": (1013, "호주 2부 2025 순위 없음 (NPL 퀸즐랜드, 리그 수준 추정)"),
    "2026-10-30": (1281, "호주 A리그 2026-27 5위/12팀 (A-League Men, 2026년 12월 21일 현재 순위)"),
    "2026-11-28": (1216, "호주 A리그 2026-27 10위/12팀 (A-League Men, 2026년 12월 21일 현재 순위)"),
}
