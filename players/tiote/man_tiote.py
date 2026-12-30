# 셰이크 티오테 — 손으로 정한 값. build_tiote.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r, d = g["comp"], g["round"], g["date"]
    if c in ("BE1", "NL1", "GB1", "GB2", "CN2"): return "lg"
    if c == "CL": return "clg"
    if c == "CLQ": return "clq"
    if c == "ELQ" or d in ("2008-09-18", "2008-10-02"): return "elq"   # UEFA컵 1라운드 포함
    if c in ("UC", "EL"): return "elk" if d in ELK else "elg"
    if c == "NLSC": return "df"
    return CUP.get(d, "dc")
ELK = {"2009-02-19", "2009-02-26", "2010-02-18", "2010-02-25", "2013-02-14", "2013-03-07", "2013-03-14"}
CUP = {"2008-04-27": "df", "2009-01-28": "dk", "2009-04-21": "dsf", "2009-05-17": "df", "2010-03-24": "dsf"}
def ko_of(g, comp): return 0   # 골·도움은 모두 리그 경기
TIE, FIN_FIX, SKIP_GAMES = {}, {}, set()
OPP_NAME = {"Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Metalist Kharkiv (- 2016)": "Metalist Kharkiv"}
MIN_FIX = {}
MIN_EST = {"2017-04-15", "2017-04-22", "2017-05-20", "2017-05-27", "2017-06-03"}   # 교체 근거 없음 → 90분 추정
MINUTE_FIX = {}
YES = {("2012-02-25", "6")}   # 티오테의 슛이 시세에게 맞고 그대로 이어진 골
ADD_ASSISTS = []
A_NO = {}
SCORER = {}
LAB_D = {}
MAN_ELO = {}
