# 이스마엘 베나세르 — 손으로 정한 값. build_bennacer.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"FR2", "IT2", "IT1", "FR1", "KR1", "QSL"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("FRC", "64강"): "dc", ("CGB", "*"): "dc", ("CIT", "Third Round"): "dc", ("CIT", "Round of 16"): "dc", ("CIT", "Quarter-Finals"): "dk",
        ("CIT", "Semi-Finals 1st Leg"): "dsf", ("CIT", "Semi-Finals 2nd Leg"): "dsf", ("SCI", "Semi-Finals"): "dsf", ("SCI", "Final"): "df",
        ("ELQ", "*"): "elq", ("EL", "Group H"): "elg", ("EL", "*"): "elk",
        ("CL", "Group B"): "clg", ("CL", "Group E"): "clg", ("CL", "Group Stage"): "clg", ("CL", "last 16 2nd leg"): "cl16",
        ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "Semi-Finals 1st Leg"): "clsf",
        ("KRP", "결승"): "df", ("ACLE", "*"): "acl", ("QSLC", "*"): "dc", ("UQSC", "*"): "df"}
COMP_D = {}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Bologna Football Club 1909": "Bologna FC 1909", "AC Sparta Prague": "AC Sparta Praha", "Società Sportiva Lazio S.p.A.": "SS Lazio",
            "Associazione Sportiva Roma": "AS Roma", "Slaven Belupo": "Slaven Belupo Koprivnica", "Novara Calcio": "Novara Calcio 1908",
            "Stade Brest": "Stade Brestois 29", "Stade Laval": "Stade Lavallois", "Al-Jazira (Abu Dhabi)": "Al-Jazira Club",
            "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "Mesaimeer SC": "Al-Mesaimeer SC",
            "Al-Ahli SC (Doha)": "Al-Ahli SC", "SSC Bari": "FC Bari 1908"}
MIN = {}
MIN_EST = {"2026-10-01"}   # QSL컵 메사이미르전: 선발은 확인, 교체 정보 없음 → 90분 추정
RANK_OK = {"2018-02-24"}   # 치타델라: 저장소의 기존 '감점 전' 라벨 7위
MINUTE_FIX = {("2023-03-13", "46"): "45+1"}   # 전반 추가시간 골
# 도움에서 빼는 것(날짜, 분) → 이유
A_NO = {
    ("2017-02-17", 7): "출처 한 곳(기록 사이트), 부앙가의 가로채기라는 기사",
    ("2017-04-28", 91): "기록 사이트 한 묶음뿐, 경기 기사에 도움자 없음",
    ("2017-12-02", 78): "기록 사이트 한 묶음뿐, 문자 중계·경기 기사에 도움자 없음",
    ("2020-09-21", 51): "페널티킥 유도",
}
KO1 = {"2020-09-24"}          # 2020-21 유로파리그 예선은 단판
KO0 = {"2026-10-01"}          # QSL컵 조별 라운드는 리그식
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2023-04-12": [1, 1, 0, 0, 0, 1]}
FIN_X = {"2023-04-12": [0, 1, 1, 0]}
LAB_NAME = {}
LAB_FMT = {}
MAN_ELO = {
    "2018-02-24": (1498, "세리에B 2017-18 7위/22팀 (감점 전 순위)"),   # AS Cittadella, 저장소 기존 라벨
    "2015-01-03": (1370, "프랑스 3부 2014-15 1위/18팀 (Championnat National, 리그 수준 추정)"),   # Red Star FC
    "2025-10-18": (1354, "크로아티아 1부 2025-26 9위/10팀 (Croatian Football League (HNL))"),   # NK Osijek
    "2025-11-01": (1477, "크로아티아 1부 2025-26 4위/10팀 (Croatian Football League (HNL))"),   # HNK Rijeka
    "2025-12-14": (1389, "크로아티아 1부 2025-26 8위/10팀 (Croatian Football League (HNL))"),   # Slaven Belupo
    "2026-10-01": (1019, "카타르 2부 2026-27 11위/12팀 (Qatari Second Division (QSL 2), 2026년 12월 15일 현재 순위)"),   # Al-Mesaimeer
    "2018-03-17": (1502, "세리에B 2017-18 5위/22팀 (감점 전 순위)"),   # Venezia FC
}
