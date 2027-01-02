# 알레산드로 바스토니 — 손으로 정한 값. build_bastoni.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"IT1"}
COMP = {("CIT", "Quarter-Finals"): "dk", ("CIT", "Semi-Finals 1st Leg"): "dsf", ("CIT", "Semi-Finals 2nd Leg"): "dsf", ("CIT", "Final"): "df", ("CIT", "*"): "dc",
        ("SCI", "Semi-Finals"): "dsf", ("SCI", "Final"): "df", ("KLUB", "*"): "cwc",
        ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "intermediate stage 1st leg"): "cl16", ("CL", "intermediate stage 2nd leg"): "cl16",
        ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "Final"): "clf", ("CL", "*"): "clg",
        ("EL", "Semi-Finals"): "elsf", ("EL", "Final"): "elf", ("EL", "*"): "elk"}
COMP_D = {}
# 현지 날짜·중단된 날짜로 맞춤
DATE_FIX = {"2025-06-18": "2025-06-17", "2025-06-26": "2025-06-25", "2025-02-06": "2024-12-01"}
OPP_NAME = {"AC Sparta Prague": "AC Sparta Praha", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Club Atlético River Plate": "CA River Plate",
            "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "Fluminense Football Club": "Fluminense FC"}
KEEP = set()
MIN = {}
MIN_EST = set()
RANK_OK = set()
MINUTE_FIX = {("2024-02-10", "93"): "90+3", ("2025-06-25", "93"): "90+3", ("2026-01-23", "47"): "45+2"}
A_NO = {}
KO1 = {"2020-08-05"}   # 단판 16강
KO0 = {"2025-06-25"}   # 클럽 월드컵 조별
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2023-04-11": [1, 0, 0, 0, 0, 1], "2026-02-24": [2, 1, 1, 3, 0, 1]}
FIN_X = {"2023-04-11": [0, 3, 3, 0], "2025-12-19": [-1]}   # 1차전은 2차전 결과, 승부차기 패는 -1
LAB_NAME = {}
LAB_FMT = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {"2025-06-25": (1687, "아르헨티나 1부 아페르투라 2025 통합 4위/30팀 (2025 연간 통합 순위)")}
