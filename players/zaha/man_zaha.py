# 윌프리드 자하 — 손으로 정한 값. build_zaha.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"GB1", "GB2", "GB2PO", "TR1", "FR1", "MLS1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("GBCS", "*"): "df", ("CGB", "준준결승"): "dk", ("CGB", "준결승 1차전"): "dsf", ("CGB", "준결승 2차전"): "dsf", ("CGB", "*"): "dc",
        ("FAC", "Sixth Round"): "dk", ("FAC", "Quarter-Finals"): "dk", ("FAC", "Semi-Finals"): "dsf", ("FAC", "Final"): "df", ("FAC", "*"): "dc",
        ("CLQ", "*"): "clq", ("CL", "*"): "clg", ("EL", "Group Stage"): "elg", ("EL", "*"): "elk",
        ("TRC", "준준결승"): "dk", ("TRC", "*"): "dc", ("TRS", "*"): "df", ("MLSPO", "*"): "mlp", ("LGC", "*"): "lcg"}
COMP_D = {}
# 원자료 상대 이름 → 저장소 표기(같은 경기 다른 선수 자료가 없을 때만 필요한 것)
OPP_NAME = {"Barnsley": "Barnsley FC", "Blackpool": "Blackpool FC", "Burnley": "Burnley FC", "Middlesbrough": "Middlesbrough FC", "Millwall": "Millwall FC", "Portsmouth": "Portsmouth FC", "Reading": "Reading FC",
            "Southampton": "Southampton FC", "Watford": "Watford FC", "AC Sparta Prague": "AC Sparta Praha", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "St. Louis City SC": "St. Louis CITY SC"}
MIN = {"2019-01-30": 87}   # 두 번째 경고 퇴장: soccerbase·voetbalkrant 87분(데이터셋 89분)
MIN_EST = set()
MINUTE_FIX = {}
RANK_OK = set()
PK_NO = {("2022-08-20", 58)}   # PK가 막힌 뒤 리바운드로 넣은 골
EXTRA_EVENTS = []
EXTRA_RANKS = {}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2011-02-01", 40): "Holmesdale 경기 보고는 댄스가 준 공", ("2025-08-03", 11): "멕시코 매체는 세풀베다 자책골, 자하의 도움은 MLS 공식 자료 한 곳뿐",
        ("2026-03-07", 29): "오스틴 구단 보고는 굴절된 크로스·도움 없음"}
KO1, KO0 = set(), set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2013-05-13": [2, 0, 0, 0, 0, 1]}
FIN_X = {}
LAB_NAME, LAB_FMT = {}, {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2010-10-02": (1639, "챔피언십 2010-11 1위/24팀"),   # Queens Park Rangers
    "2010-11-09": (1534, "챔피언십 2010-11 14위/24팀"),   # Watford FC
    "2011-08-23": (1277, "잉글랜드 4부 2011-12 3위/24팀 (Football League Two, 리그 수준 추정)"),   # Crawley Town
    "2011-10-01": (1624, "챔피언십 2011-12 3위/24팀"),   # West Ham United
    "2012-02-14": (1470, "챔피언십 2011-12 21위/24팀 (감점 전 순위)"),   # Bristol City
    "2012-04-21": (1629, "챔피언십 2011-12 1위/24팀"),   # Reading FC
    "2012-08-14": (1201, "잉글랜드 4부 2012-13 10위/24팀 (Football League Two, 리그 수준 추정)"),   # Exeter City
}
