# 파비우 코엔트랑 — 손으로 정한 값. build_coentrao.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"PO1", "PO2", "PO1P", "ES1", "FR1"}   # PO1P = 승강 플레이오프(리그 비중)
COMP = {("POSU", "*"): "df", ("SUC", "*"): "df", ("USC", "*"): "df", ("KLUB", "*"): "cwc", ("FRC", "*"): "dc",
        ("CLQ", "*"): "clq", ("ELQ", "*"): "elq", ("EL", "*"): "elk"}
for _c in ("POPO", "POCP", "CDR"):
    COMP[(_c, "*")] = "dc"
    for _r in ("Quarter-Finals", "Quarter-Finals 1st Leg", "Quarter-Finals 2nd Leg", "Quarter-Finals 1st leg", "Quarter-Finals 2nd leg", "8강"): COMP[(_c, _r)] = "dk"
    for _r in ("Semi-Finals", "Semi-Finals 1st Leg", "Semi-Finals 2nd Leg", "준결승"): COMP[(_c, _r)] = "dsf"
    for _r in ("Final", "결승"): COMP[(_c, _r)] = "df"
for _r in ("Group I", "group J"): COMP[("EL", _r)] = "elg"
for _r in ("Second Round 2nd leg", "intermediate stage 1st leg", "intermediate stage 2nd leg", "32강 1차전", "32강 2차전"): COMP[("EL", _r)] = "elk"
for _r in ("Group B", "Group D", "Group F"): COMP[("CL", _r)] = "clg"
for _r in ("Last 16 1st Leg", "last 16 1st leg", "last 16 2nd leg"): COMP[("CL", _r)] = "cl16"
for _r in ("Quarter-Finals 1st Leg", "Quarter-Finals 1st leg", "Quarter-Finals 2nd leg"): COMP[("CL", _r)] = "clk"
for _r in ("Semi-Finals 1st Leg", "Semi-Finals 2nd Leg"): COMP[("CL", _r)] = "clsf"
COMP[("CL", "Final")] = "clf"
COMP[("EL", "준결승 1차전")] = COMP[("EL", "준결승 2차전")] = "elsf"
COMP_D = {}
OPP_NAME = {"CF Estrela Amadora (- 2009)": "CF Estrela Amadora", "Portimonense SC": "Portimonense SAD", "CD Cova da Piedade": "CD Cova Piedade", "GD Monsanto": "GDR Monsanto", "Olivais e Moscavide": "CD Olivais e Moscavide", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus"}
# 경기 단위 근거가 없고 위키백과 시즌 합계에서 역산만 한 경기 → 넣지 않음
DROP = {"2007-10-20", "2009-12-17"}
DATE_FIX = {"2012-08-22": "2012-08-23"}   # 수페르코파 1차전 현지 날짜
# 출전 분: 90분보다 근거에 맞는 값이 있는 경기(나머지 빈칸은 90분 추정)
MIN = {"2007-01-14": 25, "2007-04-15": 70, "2007-10-31": 25}
MIN_EST = set()
RANK_OK = set()
MINUTE_FIX = {("2013-01-20", "35"): "36"}   # 호날두 자료·경기 기록 36분(데이터셋 35)
MIN_GUESS = {("2006-10-22", "0"): "23", ("2006-11-26", "0"): "36", ("2007-01-28", "0"): "19", ("2007-01-28", "2"): "64"}
PK_DATE = {"2009-05-08"}
ADD_EVENTS = [dict(date="2009-05-23", comp="PO1", team="Rio Ave FC", opp="CF Estrela Amadora", type="assist", minute="65", minute_fixed="65", gf_before="1", ga_before="0", pk_word="0", scorer="Livramento", flags="")]
RANK_ADD = {"2009-05-23": dict(league_season="포르투갈 1부 2008-09", rank="11/16"), "2009-10-17": dict(league_season="포르투갈 3부 2009-10", rank="16/16")}
A_NO = {("2010-10-29", 64): "PK 유도", ("2018-12-09", 22): "PK 유도", ("2018-01-03", 18): "슈팅 리바운드", ("2012-02-21", 28): "수비 머리에 스친 크로스",
        ("2009-09-13", 87): "수비에 굴절된 크로스", ("2009-09-26", 88): "마지막 크로스는 페이소투", ("2015-03-10", 52): "데이터셋 한 곳뿐"}
if "--all-assists" in sys.argv: A_NO = {}
KO1 = set()
KO0 = set()
TIE = {"2009-08-20": [1, 1, 0, 0, 1, 1], "2011-02-02": [1, 0, 0, 0, 1, 1], "2011-04-07": [1, 1, 0, 0, 1, 1], "2012-02-21": [1, 0, 0, 0, 1, 1],
       "2014-04-23": [1, 1, 0, 0, 1, 1], "2015-03-10": [2, 1, 2, 0, 1, 1], "2018-03-08": [1, 1, 0, 0, 1, 1]}
KO0 |= set(TIE)
FIN_X = {"2009-08-20": [0, 1, 2, 0], "2011-02-02": [0, 1, 3, 0], "2011-04-07": [0, 2, 2, 0], "2014-04-23": [0, 4, 0, 0], "2018-03-08": [0, 1, 2, 0]}   # 승부차기 결과(0 없음), 2차전 우리·상대, 2차전 승부차기
LAB_NAME = {}
LAB_FMT = {}
MAN_ELO = {}
