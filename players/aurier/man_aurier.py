# 세르주 오리에 — 손으로 정한 값. build_aurier.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"FR1", "FR2", "GB1", "ES1", "TR1", "IRN1"}
COMP = {("FRC", "8강"): "dk", ("FRC", "준결승"): "dsf", ("FRC", "결승"): "df", ("FRC", "*"): "dc", ("FRL", "준결승"): "dsf", ("FRL", "결승"): "df", ("FRL", "*"): "dc", ("FRCH", "*"): "df",
        ("CGB", "8강"): "dk", ("CGB", "준결승 1차전"): "dsf", ("CGB", "준결승 2차전"): "dsf", ("CGB", "준결승(단판)"): "dsf", ("CGB", "결승"): "df", ("CGB", "*"): "dc", ("FAC", "*"): "dc",
        ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk",
        ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "*"): "clg", ("EL", "group J"): "elg", ("EL", "last 16 1st leg"): "elk", ("EL", "last 16 2nd leg"): "elk", ("ELQ", "*"): "elq"}
OPP_NAME = {"Stade Brest": "Stade Brestois 29", "Stade Laval": "Stade Lavallois", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Zob Ahan": "Zob Ahan Esfahan", "Tractor": "Tractor FC", "Esteghlal": "Esteghlal FC"}
OPP_D = {}
KEEP = {"Shams Azar"}   # 저장소에 없던 상대(이란 1부, 골·도움 없음)
MIN = {"2014-02-23": 90}
MIN_EST = {"2010-01-23"}   # 선발·교체 원문 명단을 찾지 못한 경기
KO0 = set()
# (날짜, 데이터의 분) → 추가시간 표기 또는 바로잡은 분
MINUTE = {("2014-03-01", 90): "90+2", ("2014-04-05", 90): "90+3", ("2014-11-09", 86): "86", ("2015-09-26", 90): "90", ("2018-03-11", 90): "90+1", ("2018-12-08", 45): "45+1", ("2019-11-26", 45): "45+1", ("2020-03-01", 45): "45+1",
          ("2013-11-30", 90): "90+3"}
A_NO = {("2012-09-29", 65): "경기 기사는 카푸에의 패스, 오리에로 적은 곳은 데이터셋 한 곳", ("2013-02-16", 86): "슈팅 리바운드", ("2013-11-30", 93): "상대 자책골 유도(리오넬 주마)", ("2017-03-04", 80): "페널티킥 유도"}
TIE = {"2019-02-13": [1, 1, 0, 0, 1, 1], "2022-03-16": [2, 0, 1, 1, 0, 1]}
FIN_X = {"2019-02-13": [0, 1, 0, 0]}
MAN_ELO = {}
