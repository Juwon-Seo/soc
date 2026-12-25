# 가브리에우 마갈량이스 — 손으로 정한 값. build_gabrielmagalhaes.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"BRA2", "FR1", "GB1", "KR1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("PLB", "*"): "dc", ("CAT", "*"): "dc", ("BRC", "*"): "dc",
        ("FRL", "8강"): "dk", ("FRL", "준결승"): "dsf", ("FRL", "*"): "dc", ("CDF", "*"): "dc",
        ("CGB", "8강"): "dk", ("CGB", "준결승 1차전"): "dsf", ("CGB", "준결승 2차전"): "dsf", ("CGB", "Semi-Finals 1st Leg"): "dsf", ("CGB", "Semi-Finals 2nd Leg"): "dsf",
        ("CGB", "Final"): "df", ("CGB", "*"): "dc", ("FAC", "Quarter-Finals"): "dk", ("FAC", "*"): "dc", ("GBCS", "*"): "df",
        ("EL", "Group A"): "elg", ("EL", "Group B"): "elg", ("EL", "*"): "elk",
        ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "Last 16 2nd Leg"): "cl16",
        ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "Quarter-Finals 1st Leg"): "clk", ("CL", "Quarter-Finals 2nd Leg"): "clk",
        ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "결승"): "clf", ("CL", "*"): "clg"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Bayern Munich": "FC Bayern Munich", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus",
            "CRB (AL)": "Clube de Regatas Brasil (AL)", "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt"}
OPP_D = {}
# 저장소에 없던 상대(주 리그·코파 두 브라지우 1라운드)
KEEP = {"CA Metropolitano (SC)", "Camboriú FC (SC)", "Guarani de Palhoça (SC)", "Inter de Lages (SC)", "Operário FC (MT)"}
MIN = {"2016-03-05": 35}                      # 전반 부상 교체. 대신 들어간 선수가 '약 55분' 뛰었다는 감독 회견에서 90-55
MIN_EST = {"2016-03-05", "2016-02-14"}        # 추정 표시(02-14는 명단 원문이 없어 교체 여부를 직접 확인하지 못함)
KO0 = {"2016-01-28"}                          # 프리메이라 리가 두 브라질 조별
A_NO = {("2024-11-30", 50): "페널티킥 유도(파비안스키의 반칙)", ("2025-01-15", 40): "상대 자책골 유도(솔란케)"}
TIE = {"2021-03-11": [1, 0, 0, 0, 1, 1]}
FIN_X = {"2021-03-11": [0, 0, 1, 0], "2025-01-12": [-1]}
# 기존 라벨이 없거나 순위 표기가 다른 상대: 날짜 → (Elo, 라벨)
MAN_ELO = {"2016-01-28": (1642, "브라질 세리에 A 2016 8위/20팀"),   # 다른 선수 6명 자료의 같은 팀·시즌 라벨
           "2016-09-17": (1250, "브라질 세리에 B 2016 19위/20팀")}
