# 모리타 히데마사 — 손으로 정한 값. build_morita.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"JP1", "PO1", "GB1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("JSC", "*"): "df", ("POSU", "*"): "df", ("ACL", "*"): "acl", ("CGB", "*"): "dc",
        ("JEMP", "8강"): "dk", ("JEMP", "준결승"): "dsf", ("JEMP", "결승"): "df", ("JEMP", "*"): "dc", ("JLC", "*"): "dc",
        ("POTA", "8강"): "dk", ("POTA", "준결승 1차전"): "dsf", ("POTA", "준결승 2차전"): "dsf", ("POTA", "결승"): "df", ("POTA", "*"): "dc",
        ("POCP", "Quarter-Finals"): "dk", ("POCP", "Semi-Finals"): "dsf", ("POCP", "Final"): "df", ("POCP", "*"): "dc",
        ("ECLQ", "*"): "ecq", ("EL", "Group D"): "elg", ("EL", "*"): "elk",
        ("CL", "Group D"): "clg", ("CL", "Group Stage"): "clg", ("CL", "intermediate stage 1st leg"): "cl16", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "Last 16 2nd Leg"): "cl16",
        ("CL", "Quarter-Finals 1st Leg"): "clk", ("CL", "Quarter-Finals 2nd Leg"): "clk"}
# J리그컵 8강·준결승(단계 이름이 길어 날짜로)
COMP_D = {"2019-09-04": "dk", "2019-09-08": "dk", "2019-10-09": "dsf", "2019-10-13": "dsf", "2020-09-02": "dk", "2020-10-07": "dsf"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Portimonense SC": "Portimonense SAD", "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "SCU Torreense": "SC União Torreense"}
MIN = {}
MIN_EST = set()
RANK_OK = set()
MINUTE_FIX = {("2023-12-09", "41"): "42"}   # Sporting Life·A Bola·Bola na Rede 42분(데이터셋 41)
A_NO = {}
KO1 = set()
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2019-10-09": [1, 1, 0, 0, 1, 1], "2021-08-19": [1, 1, 0, 0, 0, 1]}
# 최종 스코어 뒤에 덧붙이는 값(승부차기, 2차전 우리·상대, 2차전 승부차기)
FIN_X = {"2019-10-09": [0, 0, 0, 0], "2021-08-19": [0, 0, 2, 0]}
LAB_NAME = {}
LAB_FMT = {"세르비아 1부": "Serbian SuperLiga, 플레이오프·스플릿 뒤 최종 순위"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2018-07-18": (1569, "J1리그 2018 4위/18팀"),   # Hokkaido Consadole Sapporo
    "2019-05-07": (1448, "중국 슈퍼리그 2019 3위/16팀"),   # Shanghai SIPG
    "2021-08-19": (1538, "세르비아 1부 2021-22 2위/16팀 (Serbian SuperLiga, 플레이오프·스플릿 뒤 최종 순위)"),   # FK Partizan Belgrade
    "2026-03-22": (1605, "포르투갈 1부 2025-26 11위/18팀"),   # FC Alverca
    "2026-04-03": (1585, "포르투갈 1부 2025-26 13위/18팀"),   # CD Santa Clara
    "2026-05-04": (1635, "포르투갈 1부 2025-26 9위/18팀"),   # Vitória Guimarães SC
}
