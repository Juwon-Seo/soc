# 케빈프린스 보아텡 — 손으로 정한 값. build_kpboateng.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 컵·유럽 대회 단계(적지 않은 경기: 챔스 조별 clg · UEFA컵 조별 elg · 국내컵 16강까지 dc)
CUP = {"2006-02-15": "elk", "2006-09-14": "elq", "2006-09-28": "elq", "2007-10-04": "elq",
       "2007-12-18": "dk", "2008-01-09": "dsf", "2008-01-22": "dsf", "2010-04-11": "dsf", "2010-05-15": "df", "2011-04-20": "dsf", "2013-01-09": "dk",
       "2016-01-13": "dk", "2016-01-26": "dsf", "2016-03-01": "dsf", "2018-02-07": "dk", "2018-04-18": "dsf", "2018-05-19": "df", "2019-01-23": "dk",
       "2011-03-09": "cl16", "2012-02-15": "cl16", "2012-03-28": "clk", "2012-04-03": "clk", "2013-02-20": "cl16", "2013-03-12": "cl16", "2014-02-26": "cl16", "2015-02-18": "cl16"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if c in ("L1", "GB1", "IT1", "ES1", "TR1", "IT2", "IT2P", "RELE"): return "lg"   # 승격·승강 플레이오프도 리그
    if c == "SCI": return "df"                        # 수페르코파 이탈리아나
    if c == "CLQ": return "clq"
    return CUP.get(d) or {"CL": "clg", "UEFA": "elg"}.get(c, "dc")
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2006-09-14": [1, 1, 0, 0, 1, 1], "2012-02-15": [1, 1, 0, 0, 1, 1], "2013-02-20": [1, 1, 0, 0, 1, 1], "2013-08-28": [2, 1, 1, 1, 1, 1]}
OPP_NAME = {"1. Fußballclub Heidenheim 1846": "1.FC Heidenheim 1846", "AC Carpi": "Carpi FC 1909", "AC Chievo Verona": "Chievo Verona", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Associazione Sportiva Roma": "AS Roma",
 "Bayern Munich": "FC Bayern Munich", "Bologna Football Club 1909": "Bologna FC 1909", "Catania FC": "Calcio Catania", "Empoli FC": "FC Empoli", "Energie Cottbus": "FC Energie Cottbus", "Siena FC": "AC Siena",
 "Società Sportiva Lazio S.p.A.": "SS Lazio", "Palermo FC": "US Palermo", "Novara FC": "Novara Calcio 1908", "Pescara Calcio": "Delfino Pescara 1936"}
NAME_D = {d: "Parma FC" for d in ("2010-10-02", "2011-10-26", "2012-09-29", "2013-02-15")}   # 2015년 이전 파르마
ADD_GAMES, ADD_GOALS, ADD_ASSISTS = [], [], []
MIN_FIX, MIN_EST = {}, set()
MINUTE_FIX = {("2010-01-02", "45"): "45+1", ("2018-08-26", "99"): "90+9"}
FIN_FIX = {"2006-09-14": [2, 2, 0, 0, 1, 0], "2012-02-15": [4, 0, 0, 0, 3, 0], "2013-02-20": [2, 0, 0, 0, 4, 0]}   # 1차전 + 2차전 결과
A_NO = {}
SCORER = {}
LAB_D = {"2007-05-19": "분데스리가 2006-07 14위", "2015-02-06": "분데스리가 2014-15 3위", "2020-07-06": "쉬페르리그 2019-20 18위/18팀", "2011-10-19": "벨라루스 1부 2011 1위/12팀 (Belarusian Premier League)"}
MAN_ELO = {"2020-12-15": 1354, "2020-12-22": 1443}   # 순위 도구가 정한 값
