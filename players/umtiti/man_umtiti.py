# 사뮈엘 움티티 — 손으로 정한 값. build_umtiti.py가 exec로 읽음. 근거는 judgments.md
FRC = {"32e de finale": "dc", "16e de finale": "dc", "16강": "dc", "8강": "dk", "준결승(단판)": "dsf", "결승": "df"}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "ES1", "IT1"): return "lg"
    if c in ("FRC", "FRL"): return FRC[r]
    if c == "FRCH": return "df"
    if c in ("SUC", "CDR"):
        if r.lower().startswith("semi"): return "dsf"
        if r.lower().startswith("final"): return "df"
        if r.startswith("Quarter"): return "dk"
        if r.startswith(("intermediate", "last 16")): return "dc"
    if c in ("CLQ", "ELQ", "ECLQ"): return {"CLQ": "clq", "ELQ": "elq", "ECLQ": "ecq"}[c]
    if c == "CL":
        if r.startswith("Group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("Quarter"): return "clk"
    if c in ("EL", "UCOL"):
        p = {"EL": "el", "UCOL": "ec"}[c]
        if r.lower().startswith("group"): return p + "g"
        if r.startswith(("intermediate", "Second Round", "last 16", "Quarter")): return p + "k"
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"AC Sparta Prague": "AC Sparta Praha", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Associazione Sportiva Roma": "AS Roma", "Bologna Football Club 1909": "Bologna FC 1909", "Limoges FC": "Limoges Football", "Luçon VF": "Vendée Luçon Football",
    "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Società Sportiva Lazio S.p.A.": "SS Lazio"}
SCORER = {}
MIN = {}; MIN_OK = {}; RANK_OK = set(); MINUTE_FIX = {}
A_NO = {("2018-09-15", 63): "골키퍼가 쳐 낸 공을 다투다 튄 공(의도한 패스로 확인되지 않음)"}
KO1 = set(); KO0 = set()
TIE = {"2014-07-31": [1, 0, 0, 0, 1, 1]}   # 유로파리그 3차 예선 1차전(원정)
FIN_X = {"2014-07-31": [0, 2, 1, 0]}
MAN_ELO = {}
