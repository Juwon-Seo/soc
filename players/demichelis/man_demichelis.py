# 마르틴 데미첼리스 — 손으로 정한 값. build_demichelis.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("ARG1", "ARGC", "L1", "ES1", "GB1"): return "lg"
    if c in ("CMER", "CSUD"): return "csa"                         # 메르코수르 조별, 수다메리카나 16강
    if c == "CLI": return "libk" if r.startswith("cuartos") else "lib"   # 16강까지는 조별과 같은 비중(기존 선수와 같게)
    if c == "DFL": return "df"
    if c == "LPO": return "df" if r == "final" else "dsf" if r.startswith("semi") or g["date"] == "2004-07-28" else "dk"   # 2004년은 준결승부터
    if c in ("DFB", "CDR", "CGB", "FAC"):
        return "df" if r == "final" else "dsf" if r.startswith("semi") else "dk" if r.startswith(("quarter", "sixth")) else "dc"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg" if r.startswith("group") or not r else "cl16" if r.startswith("last 16") else "clk" if r.startswith("quarter") else "clsf" if r.startswith("semi") else "clf"
    if c == "UEFA": return "elq" if r.startswith("first") else "elg" if r.startswith("group") else "elsf" if r.startswith("semi") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or re.search("leg|1차전|2차전|grupo|ida|vuelta", g["round"].lower()) else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2003-05-14": [2, 0, 2, 1, 0, 0], "2012-01-03": [1, 0, 0, 0, 1, 1], "2012-08-22": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "PFK CSKA Moskva": "CSKA Moscow", "Associazione Sportiva Roma": "AS Roma", "Panathinaikos Athlitikos Omilos": "Panathinaikos", "Bayern Munich": "FC Bayern Munich"}
ADD_GAMES, ADD_ASSISTS, ADD_GOALS = [], [], []
MIN_FIX = {}
MIN_OK = set()
MIN_GUESS = {}
MINUTE_FIX = {}
SCORE_FIX = {}
PK_NO, A_YES = set(), set()
A_NO = {("2013-12-21", 43): "본인 헤더 슛을 골키퍼가 막은 뒤 튀어나온 공을 콤파니가 넣음(Sports Mole)"}
SCORER = {}
LAB_D = {"2005-09-27": "벨기에 1부 2005-06 3위/18팀", "2012-08-22": "그리스 1부 2012-13 6위/16팀", "2013-12-14": "프리미어리그 2013-14 4위", "2002-03-21": "콜롬비아 1부 2002 아페르투라 15위/18팀 (Torneo Apertura 2002 1단계, 경기 날짜에 진행 중이던 단계 순위)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2006-10-25": 1522}
