# 요시다 마야 — 손으로 정한 값. build_yoshida.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"JP1", "NL1", "NLPO", "GB1", "IT1", "L1", "MLS1"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("JEMP", "준준결승"): "dk", ("JEMP", "준결승"): "dsf", ("JEMP", "결승"): "df", ("JEMP", "*"): "dc",
        ("JLC", "準々決勝 第２戦"): "dk", ("JLC", "準決勝 第２戦"): "dsf", ("JLC", "*"): "dc",
        ("ACL", "준준결승 1차전"): "aclk", ("ACL", "준준결승 2차전"): "aclk", ("ACL", "준결승 1차전"): "aclsf", ("ACL", "준결승 2차전"): "aclsf", ("ACL", "*"): "acl",
        ("NLP", "*"): "dc", ("CIT", "*"): "dc", ("DFB", "*"): "dc", ("FAC", "Semi-Finals"): "dsf", ("FAC", "*"): "dc",
        ("CGB", "준준결승"): "dk", ("CGB", "준결승 1차전"): "dsf", ("CGB", "준결승 2차전"): "dsf", ("CGB", "결승"): "df", ("CGB", "*"): "dc",
        ("ELQ", "*"): "elq", ("EL", "*"): "elg",
        ("MLSPO", "conferenceFinal"): "mlpsf", ("MLSPO", "Final"): "mlpf", ("MLSPO", "*"): "mlp",
        ("LGC", "Group Stage"): "lcg", ("LGC", "*"): "lck", ("CMPC", "*"): "df", ("CCC", "Quarterfinals"): "ccck", ("CCC", "*"): "ccc"}
COMP_D = {"2026-04-08": "ccck", "2026-04-15": "ccck"}   # 챔피언스컵 8강 톨루카전(단계 이름이 차전뿐이라 날짜로)
# 원자료 상대 이름 → 저장소 표기(같은 경기 다른 선수 자료가 없을 때만 필요한 것)
OPP_NAME = {"Newcastle Jets": "Newcastle United Jets", "Al-Ittihad": "Al-Ittihad Club", "Willem II": "Willem II Tilburg", "De Graafschap": "De Graafschap Doetinchem", "SC Cambuur": "SC Cambuur Leeuwarden",
            "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Bologna Football Club 1909": "Bologna FC 1909",
            "St. Louis City SC": "St. Louis CITY SC", "New York City Football Club": "New York City FC", "Honda Lock SC": "Honda Lock", "Orlando City": "Orlando City SC", "AC Sparta Prague": "AC Sparta Praha"}
MIN = {}
MIN_EST = {"2007-11-04", "2007-12-08", "2008-11-02", "2008-11-15", "2008-12-25"}   # 일왕배: 출전만 확인, 교체 자료 없음
MINUTE_FIX = {}
RANK_OK = set()
# 수집표에 후보로만 있던 도움(판정에서 넣음)
EXTRA_EVENTS = [{"date": "2023-08-26", "comp": "MLS1", "opp": "Chicago Fire FC", "type": "assist", "minute": "29", "minute_fixed": "29", "gf_before": "0", "ga_before": "0", "scorer": "Tyler Boyd"}]
EXTRA_RANKS = {("2023-08-26", "Chicago Fire FC"): ("MLS 2023", "24/29")}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2023-09-20", 63): "헤더가 수비수에게 막힌 뒤 샤프에게 흐름"}
KO1 = {"2009-06-24", "2025-08-07"}   # 단판: ACL 16강, 리그스컵 조별(승부차기로 승부를 가림)
KO0 = {"2009-07-29"}   # 두 경기 합산은 아래 TIE로 계산
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2009-07-29": [2, 1, 1, 5, 1, 1], "2009-09-30": [2, 1, 1, 2, 1, 1]}
FIN_X = {}
LAB_NAME = {"리가MX 2025-26 Apertura": "리가MX 2025-26"}
LAB_FMT = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2009-04-26": (1601, "J1리그 2009 10위/18팀"),   # Yokohama F. Marinos
    "2009-10-17": (1601, "J1리그 2009 10위/18팀"),
    "2020-07-12": (1682, "세리에A 2019-20 13위"),   # Udinese Calcio
    "2024-04-21": (1423, "MLS 2024 29위/29팀"),   # San Jose Earthquakes
}
