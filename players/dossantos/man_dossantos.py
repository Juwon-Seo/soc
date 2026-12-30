# 지오바니 도스산토스 — 손으로 정한 값. build_dossantos.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 컵·유럽·북중미 대회 단계(적지 않은 경기: 챔스 조별 clg · UEFA컵·유로파 조별 elg · 국내컵 16강까지 dc · 북중미 챔스 조별·16강 ccc)
CUP = {"2008-01-24": "dk", "2008-04-01": "clk", "2008-04-09": "clk", "2008-09-18": "elq", "2009-02-19": "elk", "2009-02-26": "elk", "2010-02-03": "dk", "2010-02-10": "dk",
       "2010-02-18": "elk", "2010-02-25": "elk", "2014-08-21": "elq", "2015-01-21": "dk", "2015-01-29": "dk", "2015-02-11": "dsf", "2015-03-04": "dsf",
       "2015-02-19": "elk", "2015-02-26": "elk", "2015-03-19": "elk", "2016-02-24": "ccck", "2016-03-01": "ccck", "2020-03-11": "ccck",
       "2016-07-20": "dk", "2016-08-10": "dsf", "2017-07-10": "dk", "2019-07-24": "lck",
       "2019-11-28": "mlp", "2019-12-01": "mlp", "2019-12-05": "mlpsf", "2019-12-29": "mlpf", "2020-11-25": "mlp", "2020-11-28": "mlp"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in CUP: return CUP[d]
    if c in ("ES1", "GB1", "GB2", "TR1", "MLS1", "MEX1"): return "lg"
    return {"CLQ": "clq", "CL": "clg", "UEFA": "elg", "EL": "elg", "CCL": "ccc", "POUS": "mlp"}.get(c, "dc")
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg", "ccc") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2009-02-26": [2, 1, 0, 2, 1, 1], "2013-12-06": [1, 1, 0, 0, 1, 1], "2014-08-21": [1, 0, 0, 0, 1, 1], "2015-01-14": [2, 0, 1, 0, 1, 1], "2015-02-26": [2, 0, 2, 1, 1, 1],
       "2015-03-19": [2, 0, 1, 3, 1, 1], "2016-10-30": [1, 1, 0, 0, 1, 1], "2019-12-01": [2, 0, 1, 2, 0, 0]}
OPP_NAME = {"Atlas FC": "Atlas Guadalajara", "Atlético San Luis": "Atlético de San Luis", "Besiktas JK": "Beşiktaş JK", "CA Monarcas Morelia": "Monarcas Morelia", "CD Guadalajara": "Deportivo Guadalajara",
 "CD Tiburones Rojos de Veracruz": "Tiburones Rojos de Veracruz", "CSD Comunicaciones": "Comunicaciones FC", "Chicago Fire SC": "Chicago Fire", "Club Puebla": "Puebla FC", "Club Santos Laguna": "Santos Laguna",
 "Colorado Rapids SC": "Colorado Rapids", "Columbus Crew SC": "Columbus Crew", "Cruz Azul FC": "CD Cruz Azul", "D.C. United SC": "D.C. United", "Deportivo A Coruña": "Deportivo de La Coruña", "Deportivo Toluca FC": "Deportivo Toluca",
 "Montreal Impact FC": "Montreal Impact", "Pumas de la UNAM": "UNAM Pumas", "Real Salt Lake": "Real Salt Lake City", "Tigres de la UANL": "Tigres UANL"}
NAME_D = {}
ADD_GAMES, ADD_GOALS = [], []
ADD_ASSISTS = [("2009-04-19", "Norwich City", "24", 0, 1, "Alan Quinn"), ("2014-02-24", "RCD Espanyol Barcelona", "51", 1, 0, "Jérémy Perbet")]
MIN_FIX, MIN_EST = {}, set()
MINUTE_FIX = {("2009-04-13", "90"): "90+4", ("2013-03-03", "89"): "90+4"}
FIN_FIX = {"2013-12-06": [2, 2, 0, 1, 0, 0], "2014-08-21": [3, 0, 0, 4, 0, 0], "2016-10-30": [1, 0, 0, 0, 1, -1]}   # 1차전 + 2차전 결과(2016년은 승부차기 패)
A_NO = {("2014-08-21", 84): "본인 슛이 막힌 뒤 이어진 골", ("2014-02-24", 51): "허용된 출처에서 확인되지 않음",
        ("2014-10-05", 33): "독립된 두 번째 출처를 찾지 못함(2014년 8월 이후)"}
SCORER = {}
LAB_D = {"2009-04-13": "챔피언십 2008-09 10위/24팀", "2014-08-21": "카자흐스탄 1부 2014 1위/12팀 (Kazakhstan Premier League, 플레이오프·스플릿 뒤 최종 순위)",
         "2015-08-06": "트리니다드 토바고 1부 2015-16 1위/10팀 (TT Pro League, 리그 수준 추정)", "2019-08-03": "리가MX 2019-20 누적 13위/19팀", "2019-12-01": "리가MX 2019-20 누적 4위/19팀", "2020-01-18": "리가MX 2019-20 누적 4위/19팀"}
MAN_ELO = {"2009-04-13": 1555, "2014-08-21": 1539, "2015-08-06": 1072, "2017-09-27": 1546, "2019-08-03": 1501, "2019-12-01": 1613, "2020-01-18": 1613}   # 순위 도구가 정한 값
