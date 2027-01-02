# 다요 우파메카노 — 손으로 정한 값. build_upamecano.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"A2", "A1", "L1"}
COMP = {("ACUP", "*"): "dc", ("CLQ", "*"): "clq",
        ("DFB", "Quarter-Finals"): "dk", ("DFB", "Semi-Finals"): "dsf", ("DFB", "Final"): "df", ("DFB", "*"): "dc", ("DFL", "*"): "df", ("KLUB", "*"): "cwc",
        ("EL", "Group B"): "elg", ("EL", "group I"): "elg", ("EL", "*"): "elk",
        ("CL", "Semi-Finals"): "clsf", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "*"): "clg"}
for _r in ("Quarter-Finals", "Quarter-Finals 1st leg", "Quarter-Finals 2nd leg", "Quarter-Finals 1st Leg", "Quarter-Finals 2nd Leg"): COMP[("CL", _r)] = "clk"
for _r in ("last 16 1st leg", "last 16 2nd leg", "Last 16 1st Leg", "Last 16 2nd Leg", "intermediate stage 1st leg", "intermediate stage 2nd leg"): COMP[("CL", _r)] = "cl16"
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Kapfenberger SV": "SV Kapfenberg", "Bayern Munich": "FC Bayern Munich", "Clube de Regatas do Flamengo": "CR Flamengo"}
OPP_D = {}
KEEP = {"FK Liepaja"}                                # 저장소에 없던 상대
MIN, MIN_EST, KO0 = {}, set(), set()
DATE = {"2025-06-21": "2025-06-20"}           # 현지 날짜(마이애미 저녁 경기)
G_NO = {("2026-12-01", 67): "공식 기록(분데스리가·DFB)은 비쇼프 골"}
A_NO = {("2021-10-23", 82): "상대(크라마리치)가 찬 공이 등에 맞고 흐름", ("2023-04-01", 13): "상대 자책골 유도(코벨)"}
TIE = {"2025-02-12": [1, 0, 0, 0, 0, 1], "2026-03-10": [1, 0, 0, 0, 0, 1], "2026-04-15": [2, 1, 2, 1, 0, 1], "2026-04-28": [1, 0, 0, 0, 0, 1]}
FIN_X = {"2025-02-12": [0, 1, 1, 0], "2026-03-10": [0, 4, 1, 0], "2026-04-28": [0, 1, 1, 0]}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). 값은 순위 도구로 맞춤
MAN_ELO = {"2016-07-23": (1565, "오스트리아 분데스리가 2016-17 3위/10팀")}
