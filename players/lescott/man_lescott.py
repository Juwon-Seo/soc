# 졸리언 레스콧 — 손으로 정한 값. build_lescott.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "GB2", "GB2PO", "GR1"): return "lg"          # 승격 플레이오프는 리그 비중
    if c in ("FAC", "EFLC"):
        if r.startswith(("준결승", "Semi")): return "dsf"
        if r in ("결승", "Final"): return "df"
        return "dk" if r in ("8강", "Sixth Round") else "dc"
    if c == "GBCS": return "df"
    if c == "UEFA": return "elq" if r.startswith("1라운드") else "elg" if r == "조별리그" else "elk"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg" if r == "조별리그" else "elk"
    if c == "CL": return "cl16" if r.startswith("last 16") else "clg"
    raise KeyError((c, r))
OPP_NAME = {"Metalist Kharkiv (- 2016)": "Metalist Kharkiv", "1. FC Nürnberg": "1.FC Nuremberg", "Chester City (- 2010)": "Chester City", "Politehnica Timisoara (- 2012)": "Politehnica Timisoara", "AO Xanthi": "Skoda Xanthi", "Veria NPS": "Veria FC", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus"}
SCORER = {"Edin Džeko": "Edin Dzeko"}
# 도움 후보 가운데 뺀 것
A_NO = {
    ("2004-09-11", 91): "누가 패스했는지 적은 기사 없음",
    ("2011-04-03", 67): "콜라로프의 크로스가 몸에 맞고 굴절",
    ("2011-05-01", 10): "콜라로프의 코너킥을 상대 수비가 걷어낸 공",
}
TIE = {"2007-09-20": [1, 1, 0, 0, 1, 1], "2007-10-04": [2, 0, 1, 1, 1, 1], "2008-02-13": [1, 0, 0, 0, 1, 1]}
TIE_L2 = {"2007-09-20": [3, 2, 0], "2008-02-13": [6, 1, 0]}
LAB_X = {"2007-09-20": " (Vyshcha Liha)", "2007-10-04": " (Vyshcha Liha)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2004-09-11": 1641, "2005-04-05": 1521}
