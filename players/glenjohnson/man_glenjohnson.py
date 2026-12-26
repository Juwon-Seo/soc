# 글렌 존슨 — 손으로 정한 값. build_glenjohnson.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"GB1", "GB2"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("GBCS", "*"): "df", ("CGB", "Quarter-Finals"): "dk", ("CGB", "Semi-Finals 1st Leg"): "dsf", ("CGB", "Semi-Finals 2nd Leg"): "dsf", ("CGB", "Final"): "df", ("CGB", "*"): "dc",
        ("FAC", "Sixth Round"): "dk", ("FAC", "6th round deciders"): "dk", ("FAC", "Semi-Finals"): "dsf", ("FAC", "Final"): "df", ("FAC", "*"): "dc",
        ("CLQ", "*"): "clq", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "Last 16 2nd Leg"): "cl16", ("CL", "Quarter-Finals 1st Leg"): "clk", ("CL", "Semi-Finals 1st Leg"): "clsf", ("CL", "Semi-Finals 2nd Leg"): "clsf", ("CL", "*"): "clg",
        ("UEFA", "Group E"): "elg", ("UEFA", "*"): "elq", ("ELQ", "*"): "elq", ("EL", "Group A"): "elg", ("EL", "Group K"): "elg", ("EL", "Semi-Finals 1st Leg"): "elsf", ("EL", "Semi-Finals 2nd Leg"): "elsf", ("EL", "*"): "elk"}
COMP_D = {}
OPP_NAME = {}
MIN = {"2012-09-29": 74}   # 캐러거와 교체: soccerbase 74분·lfchistory 73분, 캐러거 자료 16분(데이터셋 77분)
MIN_EST = set()
MINUTE_FIX = {("2007-01-06", "92"): "90+2", ("2007-10-31", "93"): "90", ("2007-10-31", "90+3"): "90"}
RANK_OK = set()
PK_NO = set()
EXTRA_EVENTS, EXTRA_RANKS = [], {}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2007-01-06", 64): "도움자가 출처마다 다름(존슨·숀 데이비스)", ("2008-09-13", 86): "상대 다우닝에게 맞고 나온 공이라는 보도, StatMuse 도움 없음",
        ("2008-01-26", 45): "수비수에게 맞고 되돌아온 공", ("2012-09-23", 46): "상대 스콜스가 건드려 방향이 바뀐 공"}
KO1, KO0 = set(), set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2003-08-26": [2, 1, 2, 0, 1, 1], "2008-10-02": [2, 0, 2, 0, 1, 1], "2012-01-25": [2, 1, 1, 0, 1, 1], "2012-08-09": [2, 1, 1, 0, 1, 1]}
FIN_X = {}
LAB_NAME, LAB_FMT = {}, {}
MAN_ELO = {}
ET = {"2005-02-27"}   # 연장 골인데 존슨의 출전 분이 90분 이하인 경기(결승 81분 투입)
