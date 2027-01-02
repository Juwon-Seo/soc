# 이스마일라 사르 — 손으로 정한 값. build_ismailasarr.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"FR1", "GB1", "GB2"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("GBCS", "*"): "df", ("CGB", "준준결승"): "dk", ("CGB", "*"): "dc", ("FRL", "준준결승"): "dk", ("FRL", "준결승"): "dsf", ("FRL", "*"): "dc",
        ("FRC", "준준결승"): "dk", ("FRC", "준결승"): "dsf", ("FRC", "결승"): "df", ("FRC", "*"): "dc",
        ("FAC", "Quarter-Finals"): "dk", ("FAC", "Semi-Finals"): "dsf", ("FAC", "Final"): "df", ("FAC", "*"): "dc",
        ("CLQ", "*"): "clq", ("ECLQ", "*"): "ecq", ("CAFCC", "*"): "cfc",
        ("EL", "group K"): "elg", ("EL", "Group B"): "elg", ("EL", "리그 페이즈 1"): "elg", ("EL", "리그 페이즈 2"): "elg", ("EL", "리그 페이즈 3"): "elg",
        ("EL", "Semi-Finals 1st Leg"): "elsf", ("EL", "Semi-Finals 2nd Leg"): "elsf", ("EL", "*"): "elk",
        ("ECL", "리그 페이즈 1"): "ecg", ("ECL", "리그 페이즈 2"): "ecg", ("ECL", "리그 페이즈 3"): "ecg", ("ECL", "리그 페이즈 4"): "ecg",
        ("ECL", "준결승 1차전"): "ecsf", ("ECL", "준결승 2차전"): "ecsf", ("ECL", "결승"): "ecf", ("ECL", "*"): "eck"}
COMP_D = {}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Barnsley": "Barnsley FC", "Blackpool": "Blackpool FC", "Burnley": "Burnley FC", "Middlesbrough": "Middlesbrough FC", "Millwall": "Millwall FC", "Reading": "Reading FC", "Zrinjski Mostar": "HSK Zrinjski Mostar", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens", "Fredrikstad Fotballklubb": "Fredrikstad FK"}
MIN = {"2016-02-27": 90}   # 원자료의 88분은 교체가 아니라 경고 표시(Global Sports Archive 경기 기록의 Yellow Card, 교체는 61·69·76분 다른 선수 셋)
MIN_EST = set()
MINUTE_FIX = {}
RANK_OK = set()
PK_NO = {("2018-12-13", 68)}   # PK가 막힌 뒤 리바운드로 넣은 골
EXTRA_EVENTS = []
EXTRA_RANKS = {}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2018-02-17", 21): "경기 기록 사이트 한 계열(Opta)뿐, 사르 패스를 적은 기사 없음", ("2018-12-05", 41): "벤 아르파의 단독 돌파 중거리 골, 사르 패스를 적은 기사 없음",
        ("2022-08-27", 50): "디키가 끊다 흘린 공(기사 두 곳), 사르 언급 없음", ("2024-12-15", 27): "코너킥이 판헤커와 사르에게 맞고 흐른 공"}
KO1, KO0 = set(), set()
ET = {"2026-03-19"}   # 연장 골이 있는 경기
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2019-02-21": [2, 0, 3, 3, 1, 1], "2019-03-07": [1, 1, 0, 0, 1, 1], "2023-08-15": [2, 1, 0, 1, 0, 1], "2024-02-22": [2, 1, 2, 2, 0, 1],
       "2026-02-19": [1, 0, 0, 0, 0, 1], "2026-03-19": [2, 0, 0, 0, 0, 1], "2026-04-09": [1, 1, 0, 0, 0, 1], "2026-04-16": [2, 0, 3, 0, 0, 1],
       "2026-04-30": [1, 0, 0, 0, 0, 1], "2026-05-07": [2, 1, 3, 1, 0, 1]}
# 최종 스코어 뒤에 붙이는 값: 승부차기(1 이김, -1 짐), 1차전이면 [0, 2차전 우리, 2차전 상대, 2차전 승부차기]
FIN_X = {"2019-01-06": [1], "2023-08-15": [-1], "2025-08-10": [1], "2019-03-07": [0, 0, 3, 0], "2026-02-19": [0, 2, 0, 0], "2026-04-09": [0, 1, 2, 0], "2026-04-30": [0, 2, 1, 0]}
LAB_NAME, LAB_FMT = {}, {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2019-08-27": (1473, "잉글랜드 3부 2019-20 1위/23팀 (EFL League One, 리그 수준 추정)"),   # Coventry City
    "2023-11-09": (1729, "그리스 1부 2023-24 2위/14팀 (Super League Greece, 플레이오프·스플릿 뒤 최종 순위)"),   # AEK Athens
    "2026-02-19": (1442, "보스니아 헤르체고비나 1부 2025-26 2위/10팀 (Premier League of Bosnia and Herzegovina)"),   # HSK Zrinjski Mostar
}
SCORER = {"Jordan": "Jordan Siebatcheu"}
