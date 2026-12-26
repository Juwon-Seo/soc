# 다빈손 산체스 — 손으로 정한 값. build_davinsonsanchez.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"COL1", "NL1", "GB1", "TR1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("COLC", "*"): "dc", ("COLS", "*"): "df",
        ("LIB", "8강 1차전"): "libk", ("LIB", "8강 2차전"): "libk", ("LIB", "4강 1차전"): "libsf", ("LIB", "4강 2차전"): "libsf", ("LIB", "결승 1차전"): "libf", ("LIB", "결승 2차전"): "libf", ("LIB", "*"): "lib",
        ("CLQ", "*"): "clq", ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "intermediate stage 1st leg"): "cl16", ("CL", "intermediate stage 2nd leg"): "cl16",
        ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "*"): "clg",
        ("ELQ", "*"): "elq", ("EL", "Group Stage"): "elg", ("EL", "Semi-Finals 1st Leg"): "elsf", ("EL", "Semi-Finals 2nd Leg"): "elsf", ("EL", "Final"): "elf",
        ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "last 16 1st leg"): "elk", ("EL", "last 16 2nd leg"): "elk", ("EL", "Quarter-Finals 1st leg"): "elk", ("EL", "Quarter-Finals 2nd leg"): "elk", ("EL", "*"): "elg",
        ("ECL", "*"): "ecg", ("CGB", "*"): "dc", ("LC", "8강"): "dk", ("LC", "준결승 1차전"): "dsf", ("LC", "준결승 2차전"): "dsf", ("LC", "준결승(단판)"): "dsf", ("LC", "*"): "dc",
        ("FAC", "Sixth Round"): "dk", ("FAC", "Semi-Finals"): "dsf", ("FAC", "*"): "dc",
        ("TK", "8강"): "dk", ("TK", "4강"): "dsf", ("TK", "결승"): "df", ("TK", "*"): "dc", ("TSC", "2025 4강"): "dsf", ("TSC", "2025 결승"): "df"}
# 콜롬비아 1부 결선 녹아웃(8강·준결승)은 리그 결선 단계(루이스 디아스·바카 선례), 4팀 리그는 리그
COMP_D = {"2016-06-01": "mlp", "2016-06-04": "mlp", "2016-06-08": "mlpsf", "2016-06-11": "mlpsf"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Boyacá Chicó": "Boyacá Chicó FC", "Deportivo Pasto": "Asociación Deportivo Pasto", "Águilas Doradas": "Rionegro Águilas", "La Equidad": "CD La Equidad", "Fortaleza": "Fortaleza CEIF", "Sporting Cristal": "Club Sporting Cristal",
            "Rosario Central": "CA Rosario Central", "São Paulo FC": "São Paulo Futebol Clube", "FK Rostov": "FC Rostov", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki",
            "Panathinaikos Athlitikos Omilos": "Panathinaikos", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "AC Sparta Prague": "AC Sparta Praha", "Idrottsföreningen Elfsborg": "IF Elfsborg", "Malmö Fotbollförening": "Malmö FF",
            "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Genclerbirligi": "Genclerbirligi Ankara", "Çorum FK": "Corum FK", "Amed SFK": "Amed SK"}
MIN = {"2025-12-18": 45}   # 구단 보고·A스포르 칼럼 두 편: 후반 시작 때 투입(협회·Global Sports Archive의 4분은 오기로 봄)
MIN_EST = set()
MINUTE_FIX = {}
RANK_OK = {"2024-02-06"}   # opp_ranks.csv의 8위는 결과표 오기(샨르우르파–겐츨레르비를리이 1-1 → 실제 1-2)에서 계산한 값, 최종 9위
PK_NO = set()
EXTRA_EVENTS = []
EXTRA_RANKS = {}
A_NO = {}   # not_assist로 표시된 2024-02-22·2025-04-02는 처음부터 읽지 않음
KO1, KO0 = set(), set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2017-08-02": [2, 1, 1, 1, 1, 1], "2026-02-17": [1, 1, 0, 0, 0, 1]}
FIN_X = {"2026-02-17": [0, 2, 3, 0]}
LAB_NAME, LAB_FMT = {}, {}
MAN_ELO = {"2016-03-01": (1629, "페루 1부 2016 종합 1위/16팀"), "2024-02-06": (1215, "튀르키예 2부 2023-24 9위/18팀")}
