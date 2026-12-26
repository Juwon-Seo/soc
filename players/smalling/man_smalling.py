# 크리스 스몰링 — 손으로 정한 값. build_smalling.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "IT1", "SA1"): return "lg"
    if c in ("FAC", "CGB", "CIT", "SAKC", "POCP", "POPO"):
        if r.startswith("Semi-Finals"): return "dsf"
        if r == "Final": return "df"
        if r in ("Quarter-Finals", "Sixth Round", "6th round deciders"): return "dk"
        if r.split()[0] in ("First", "Second", "Third", "Fourth", "Fifth", "Round", "4th"): return "dc"
    if c in ("GBCS", "USC"): return "df"
    if c == "CLQ": return "clq"
    if c == "CL":
        if r.startswith("Group"): return "clg"
        if r.lower().startswith("last 16"): return "cl16"
        if r.startswith("Quarter"): return "clk"
        if r.startswith("Semi"): return "clsf"
    if c in ("EL", "UCOL"):
        p = {"EL": "el", "UCOL": "ec"}[c]
        if r.lower().startswith("group"): return p + "g"
        if r == "Final": return p + "f"
        if r.startswith("Semi-Finals"): return p + "sf"
        if r.lower().startswith(("intermediate", "second round", "last 16", "quarter")): return p + "k"
    raise KeyError((c, r))
COMP_D = {"2017-12-20": "dk"}   # 리그컵 브리스틀 시티 원정은 8강(원자료 라운드 표기 오기)
OPP_NAME = {"Académico Viseu": "Académico Viseu FC", "Al-Ahli Saudi Football Club": "Al-Ahli SFC", "Al-Batin": "Al-Batin FC", "Al-Ettifaq Football Club": "Al-Ettifaq FC",
    "Al-Fateh Club": "Al-Fateh SC", "Al-Hazem Sport Club": "Al-Hazem SC", "Al-Hilal Saudi Football Club": "Al-Hilal SFC", "Al-Ittihad Football Club": "Al-Ittihad Club",
    "Al-Khaleej Club (Saihat)": "Al-Khaleej FC", "Al-Najma Sport Club": "Al-Najma SC", "Al-Nassr Football Club": "Al-Nassr FC", "Al-Qadsiah Saudi Football Club": "Al-Qadsiah FC",
    "Al-Riyadh Saudi Club": "Al-Riyadh SC", "Al-Shabab Club": "Al-Shabab FC", "Al-Taawoun Football Club": "Al-Taawoun FC", "Al-Zulfi": "Al-Zulfi SFC", "Bologna Football Club 1909": "Bologna FC 1909",
    "Damac Football Club": "Damac FC", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "FK Rostov": "FC Rostov", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Neom Sports Club": "NEOM SC",
    "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "PFK CSKA Moskva": "CSKA Moscow", "Società Sportiva Lazio S.p.A.": "SS Lazio", "União de Leiria": "UD Leiria"}
SCORER = {}
MIN = {}; MIN_OK = {}; RANK_OK = set(); MINUTE_FIX = {("2015-02-11", "48"): "45+3", ("2017-11-18", "46"): "45+1", ("2025-03-15", "46"): "45+1", ("2023-03-12", "94"): "90+4"}
A_NO = {("2021-09-16", 82): "골대 맞고 나온 스몰링 슛의 리바운드"}
KO1 = {"2017-05-24"}; KO0 = set()
TIE = {}
FIN_X = {}
MAN_ELO = {}
