# 도안 리쓰 — 손으로 정한 값. build_doan.py가 exec로 읽음.
LEAGUE = {"JP1", "NL1", "L1", "NLPO"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("ACL", "*"): "acl", ("JLC", "준준결승 1차전"): "dk", ("JEMP", "4회전"): "dc", ("CL", "Group Stage"): "clg",
        ("NLP", "Quarter-Finals"): "dk", ("NLP", "Semi-Finals"): "dsf", ("NLP", "Final"): "df", ("NLP", "*"): "dc",
        ("DFB", "Quarter-Finals"): "dk", ("DFB", "Semi-Finals"): "dsf", ("DFB", "*"): "dc",
        ("EL", "last 16 1st leg"): "elk", ("EL", "last 16 2nd leg"): "elk", ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "*"): "elg",
        ("UECL", "*"): "eck"}
# 원자료 상대 이름 → 저장소 표기(같은 경기 자료가 있으면 그 표기가 먼저)
OPP_NAME = {"Bayern Munich": "FC Bayern Munich", "Fortuna Sittardia Combinatie": "Fortuna Sittard", "Sportklub Puntigamer Sturm Graz": "SK Sturm Graz",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "1. Fußballclub Heidenheim 1846": "1.FC Heidenheim 1846", "Rosenborg Ballklub": "Rosenborg BK"}
# 날짜: 2019-04-24 시작, 57분 중단, 04-29 재개 — 도움이 나온 날(04-24)로 한 경기만 적음
DATE = {"2019-04-29": "2019-04-24"}
# 출전 분 고침: (분, 추정 표시)
MIN = {"2016-05-03": 45,   # 46분 투입(Soccerway 라인업, 우치다 다쓰야 대신)
       "2017-04-25": 90,   # 90분 파비우와 교체(JFA 일본어 보고 '90분에는 DF 파비우를 넣어', 영어 보고 'in added time')
       "2019-05-15": 90,   # 문자 중계의 교체 3장에 도안 없음
       "2017-02-22": 22, "2017-03-15": 22}   # 후반 교체 투입(시각 자료 없음): 46~90분의 가운데 68분 투입으로 추정
MIN_EST = {"2017-02-22", "2017-03-15"}
# 골 시각은 all_events.csv 그대로. 도움 판정 (날짜, 분) → (넣음, 근거)
A_NO = {
    ("2017-09-24", 51): "도안 슈팅이 수비수에게 막혀 뜬 공을 이드리시가 헤더(풋볼채널 기사 두 건) — 슈팅 리바운드",
    ("2017-10-15", 53): "PK 유도", ("2022-11-13", 20): "PK 유도", ("2023-02-11", 84): "PK 유도", ("2023-09-21", 52): "PK 유도", ("2023-12-20", 64): "PK 유도",
    ("2021-01-20", 47): "상대 자책골 유도(켐프)", ("2024-04-27", 42): "상대 자책골 유도(보르나우)", ("2025-09-18", 37): "상대 자책골 유도(산체스)",
}
# 같은 팀·시즌 기존 라벨이 없는 상대: (날짜) → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2017-04-25": (1252, "호주 A리그 2016-17 9위/10팀"),
    "2017-09-21": (756, "네덜란드 4부 2017-18 9위/18팀 (Derde Divisie 토요일 리그, 리그 수준 추정)"),
    "2019-11-24": (1532, "에레디비시 2019-20 11위"),
    "2022-07-31": (1497, "2. 분데스리가 2022-23 9위"),
    "2022-09-08": (1549, "아제르바이잔 1부 2022-23 1위/10팀 (Azerbaijan Premier League)"),
    "2024-12-03": (1475, "독일 3부 2024-25 1위/20팀 (3. Liga, 리그 수준 추정)"),
    "2025-08-17": (1071, "독일 5부 2025-26 5위/18팀 (Oberliga Rheinland-Pfalz/Saar, 리그 수준 추정)"),
}
