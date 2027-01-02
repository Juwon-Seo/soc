# 해리 매과이어 — 손으로 정한 값. build_maguire.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "GB2", "GB3", "GB2PO", "GB3PO"): return "lg"
    if c in ("FAC", "CGB"):
        if r.startswith("Semi-Finals"): return "dsf"
        if r.startswith("Final"): return "df"
        if r in ("Quarter-Finals", "Sixth Round"): return "dk"
        if r.split()[0] in ("First", "Second", "Third", "Fourth", "Fifth"): return "dc"
    if c == "EFLT": return "dc"      # 풋볼리그 트로피: 북부 8강 = 전체 16강
    if c == "GBCS": return "df"
    if c == "ELQ": return "elq"
    if c == "EL":
        if r in ("Group E", "group L", "Group Stage"): return "elg"
        if r == "Final": return "elf"
        if r.startswith("Semi-Finals"): return "elsf"
        if r.startswith(("intermediate", "last 16", "Quarter-Finals")): return "elk"
    if c == "CL": return "cl16" if r.startswith("last 16") else "clg"
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"Associazione Sportiva Roma": "AS Roma", "KSC Lokeren (- 2020)": "KSC Lokeren (-2020)"}
SCORER = {}
MIN = {}; MIN_OK = {}; RANK_OK = set(); MINUTE_FIX = {}
A_NO = {("2020-01-26", 56): "PK 유도", ("2024-04-24", 61): "PK 유도", ("2020-12-08", 82): "상대 자책골", ("2017-09-23", 48): "의도 없이 몸에 맞은 공", ("2025-09-20", 37): "의도하지 않은 터치"}
KO1 = set(); KO0 = set()
TIE = {"2025-04-17": [2, 1, 2, 2, 0, 1]}
FIN_X = {"2024-04-21": [1], "2025-08-27": [-1]}   # 승부차기 승 1 / 패 -1
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2012-02-14": (1413, "잉글랜드 3부 2011-12 4위/24팀 (Football League One, 리그 수준 추정)"),   # Huddersfield Town
    "2012-03-20": (1381, "잉글랜드 3부 2011-12 7위/24팀 (Football League One, 리그 수준 추정)"),   # Notts County
    "2012-10-17": (1351, "잉글랜드 3부 2012-13 12위/24팀 (Football League One, 리그 수준 추정)"),   # Notts County
    "2012-11-20": (1335, "잉글랜드 3부 2012-13 14위/24팀 (감점 전 순위; Football League One, 리그 수준 추정)"),   # Crewe Alexandra
    "2012-12-29": (1268, "잉글랜드 3부 2012-13 24위/24팀 (감점 전 순위; Football League One, 리그 수준 추정)"),   # Hartlepool United
    "2013-01-19": (1351, "잉글랜드 3부 2012-13 12위/24팀 (Football League One, 리그 수준 추정)"),   # Notts County
    "2015-04-10": (1454, "챔피언십 2014-15 17위/24팀"),   # Fulham FC
}
