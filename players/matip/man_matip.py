# 조엘 마티프 — 손으로 정한 값. build_matip.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"L1", "GB1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("DFB", "8강"): "dk", ("DFB", "4강"): "dsf", ("DFB", "결승"): "df", ("DFB", "*"): "dc", ("DFL", "*"): "df",
        ("CGB", "Semi-final 1st leg"): "dsf", ("CGB", "Semi-final 2nd leg"): "dsf", ("CGB", "Final"): "df", ("CGB", "*"): "dc",
        ("FAC", "Final"): "df", ("FAC", "*"): "dc", ("GBCS", "*"): "df", ("USC", "*"): "df",
        ("CLQ", "*"): "clq", ("CL", "16강"): "cl16", ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16",
        ("CL", "8강"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "4강"): "clsf", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf",
        ("CL", "Final"): "clf", ("CL", "*"): "clg", ("ELQ", "*"): "elq",
        ("EL", "32강"): "elk", ("EL", "16강"): "elk", ("EL", "8강"): "elk", ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "*"): "elg"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Bayern Munich": "FC Bayern Munich", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "FK Spartak Moskva": "Spartak Moscow",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki",
            "A.G.S Asteras Tripolis": "Asteras Tripolis"}
OPP_D = {"2011-12-01": "Steaua Bucharest"}
MIN = {}
MIN_EST = set()
# 골 시각: 2011-08-21은 DFB 공식 기록 82분(같은 골의 라울 도움은 81분으로 수록)
EV_MIN = {("2011-08-21", "goal"): "82"}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2011-10-20", 22): "UEFA 공식 경기 기록의 도움은 저메인 존스",
        ("2014-03-28", 16): "foot-direct 문자 중계의 도움은 콜라시나츠, 다른 경기 기사에 마티프 언급 없음",
        ("2015-08-15", 34): "상대 자책골(게브레 셀라시에) 유도"}
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2011-04-05": [1, 0, 0, 0, 1, 1], "2013-03-12": [2, 1, 1, 1, 1, 1]}
# 최종 스코어 뒤에 덧붙이는 값(승부차기 / 승부차기, 2차전 우리·상대, 2차전 승부차기)
FIN_X = {"2011-04-05": [0, 2, 1, 0], "2019-08-04": [-1]}
MAN_ELO = {}
