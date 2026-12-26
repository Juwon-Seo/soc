# 누사이르 마즈라위 — 손으로 정한 값. build_mazraoui.py가 exec로 읽음.
LEAGUE = {"NL1", "L1", "GB1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("CLQ", "*"): "clq", ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Quarter-Finals 2nd leg"): "clk",
        ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "*"): "clg",
        ("EL", "Group Stage"): "elg", ("EL", "Semi-Finals 1st Leg"): "elsf", ("EL", "Semi-Finals 2nd Leg"): "elsf", ("EL", "Final"): "elf", ("EL", "*"): "elk",
        ("NLP", "Quarter-Finals"): "dk", ("NLP", "Semi-Finals"): "dsf", ("NLP", "Final"): "df", ("NLP", "*"): "dc",
        ("NLSC", "Final"): "df", ("DFL", "Final"): "df", ("DFB", "*"): "dc", ("FAC", "*"): "dc", ("CGB", "8강"): "dk", ("CGB", "*"): "dc"}
# 원자료 상대 이름 → 저장소 표기(같은 경기 자료가 있으면 그 표기가 먼저)
OPP_NAME = {"Bayern Munich": "FC Bayern Munich", "Fortuna Sittardia Combinatie": "Fortuna Sittard", "Sportklub Puntigamer Sturm Graz": "SK Sturm Graz",
            "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki",
            "Società Sportiva Lazio S.p.A.": "SS Lazio", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens"}
# 도움에서 뺀 것 (날짜, 분) → 이유
A_NO = {("2024-11-10", 38): "상대 자책골 유도(크리스티안센)"}
# 손으로 정한 상대 값: 날짜 → (Elo, 라벨)
MAN_ELO = {
    "2018-07-25": (1478, "오스트리아 분데스리가 2018-19 5위/12팀 (Austrian Bundesliga)"),   # 2차전(2018-08-01) 다른 선수 자료와 같은 시즌 라벨
    "2021-08-29": (1673, "에레디비시 2021-22 6위"),   # 같은 팀·시즌 기존 값(라벨 괄호의 옛 문구만 뺌)
    "2024-11-28": (1644, "노르웨이 1부 2024 1위/16팀 (Eliteserien)"),   # 순위 도구가 정한 값
}
