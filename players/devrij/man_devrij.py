# 스테판 더프레이 — 손으로 정한 값. build_devrij.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"NL1", "IT1", "GR1"}
COMP = {("NLP", "8강"): "dk", ("NLP", "Quarter-Finals"): "dk", ("NLP", "준결승"): "dsf", ("NLP", "결승 1차전"): "df", ("NLP", "결승 2차전"): "df", ("NLP", "*"): "dc",
        ("CIT", "Quarter-Finals"): "dk", ("CIT", "Semi-Finals 1st Leg"): "dsf", ("CIT", "Semi-Finals 2nd Leg"): "dsf", ("CIT", "Final"): "df", ("CIT", "*"): "dc",
        ("SCI", "Semi-Finals"): "dsf", ("SCI", "Final"): "df", ("GRP", "*"): "dc", ("KLUB", "*"): "cwc",
        ("CLQ", "*"): "clq", ("ELQ", "*"): "elq", ("ECLQ", "*"): "ecq", ("UCOL", "*"): "ecg",
        ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "*"): "clg",
        ("EL", "group K"): "elg", ("EL", "Semi-Finals"): "elsf", ("EL", "Final"): "elf", ("EL", "*"): "elk"}
COMP_D = {}
# 현지 날짜·중단된 날짜로 맞춤
DATE_FIX = {"2025-06-26": "2025-06-25", "2025-02-06": "2024-12-01"}
OPP_NAME = {"Harkemase Boys": "VV Harkemase Boys", "Willem II": "Willem II Tilburg", "PSV": "PSV Eindhoven", "AZ": "AZ Alkmaar", "Roda JC": "Roda JC Kerkrade", "NEC": "NEC Nijmegen", "sc Heerenveen": "SC Heerenveen",
            "De Graafschap": "De Graafschap Doetinchem", "Vitesse": "Vitesse Arnhem", "FC Twente": "FC Twente Enschede", "AC Sparta Prague": "AC Sparta Praha", "Kuban Krasnodar (-2018)": "Kuban Krasnodar",
            "Associazione Sportiva Roma": "AS Roma", "Bologna Football Club 1909": "Bologna FC 1909", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Società Sportiva Lazio S.p.A.": "SS Lazio",
            "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Club Atlético River Plate": "CA River Plate", "FC Hradec Králové": "FC Hradec Kralove", "PAOK": "PAOK Thessaloniki", "AE Kifisias": "Kifisia FC", "Kalamata": "Kalamata FC",
            "Borac Banja Luka": "FK Borac Banja Luka", "Volos NPS": "Volos NFC", "Iraklis": "Iraklis Thessaloniki", "Atromitos": "Atromitos Athens", "Asteras Tripolis": "Asteras Aktor", "Olympiacos": "Olympiacos Piraeus"}
KEEP = {"XerxesDZB", "CSKA 1948 Sofia"}   # 저장소에 없던 상대(골·도움 없음)
MIN = {}
MIN_EST = set()
RANK_OK = set()
MINUTE_FIX = {("2013-08-04", "86"): "87", ("2018-09-18", "92"): "90+2", ("2025-02-02", "93"): "90+3"}
A_NO = {("2010-08-08", 52): "상대 자책골 유도(알리어 스휘트)", ("2012-12-16", 86): "상대 자책골 유도(차론 체리)", ("2022-05-11", 99): "페널티킥 유도",
        ("2011-10-27", 88): "위키백과 한 곳뿐, 경기 기사는 카브랄의 크로스 뒤 혼전", ("2015-08-18", 77): "데이터셋 한 곳뿐, 경기 기사는 파파도풀로스의 실수로 흐른 공을 케이타가 직접 잡아 단독 돌파"}
KO1 = {"2020-08-17"}   # 단판 준결승
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2018-03-15": [2, 0, 2, 2, 1, 1], "2026-07-30": [2, 1, 2, 1, 0, 1]}
FIN_X = {}
LAB_NAME = {}
LAB_FMT = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2026-07-30": (1477, "헝가리 1부 2026-27 4위/12팀 (Nemzeti Bajnokság I, 2026년 12월 20일 현재 순위)"),
    "2026-10-18": (1466, "그리스 1부 2026-27 12위/14팀 (Super League Greece, 2026년 12월 23일 현재 순위)"),
    "2026-11-29": (1448, "그리스 1부 2026-27 13위/14팀 (Super League Greece, 2026년 12월 23일 현재 순위)"),
}
