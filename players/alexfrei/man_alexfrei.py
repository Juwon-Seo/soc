# 알렉산더 프라이 — 손으로 정한 값. build_alexfrei.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
GOAL_FIX = {}
COMP_D = {}
for _d in "2000-04-12 2003-03-15 2004-03-17 2008-02-26 2009-12-12 2011-03-03 2012-03-21 2013-02-27".split(): COMP_D[_d] = "dk"   # 국내컵 8강
for _d in "2000-05-04 2001-05-03 2003-04-26 2008-03-18 2012-04-15".split(): COMP_D[_d] = "dsf"
for _d in "2001-06-10 2008-04-19 2010-05-09 2012-05-16".split(): COMP_D[_d] = "df"
for _d in "2002-09-19 2002-10-01 2005-09-15 2005-09-29 2008-09-18 2008-10-02".split(): COMP_D[_d] = "elq"   # UEFA컵 1라운드
for _d in "2001-11-22 2001-12-06 2002-02-28 2011-02-17 2011-02-24 2013-03-07 2013-04-11".split(): COMP_D[_d] = "elk"
for _d in "2012-02-22 2012-03-13".split(): COMP_D[_d] = "cl16"
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"스위스 1부": "lg", "스위스 2부": "lg", "스위스 승강 라운드": "lg", "리그1": "lg", "분데스리가": "lg", "스위스컵": "dc", "프랑스컵": "dc", "프랑스 리그컵": "dc", "DFB포칼": "dc",
            "UEFA컵": "elg", "유로파리그": "elg", "UEFA컵 예선": "elq", "유로파리그 예선": "elq", "챔피언스리그": "clg", "챔피언스리그 예선": "clq"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2001-12-06": [2, 0, 0, 0, 1, 1], "2002-02-28": [2, 1, 0, 3, 1, 1], "2002-08-29": [2, 1, 2, 0, 1, 1], "2002-09-19": [1, 1, 0, 0, 1, 1], "2002-10-01": [2, 0, 2, 3, 1, 1],
       "2005-09-15": [1, 1, 0, 0, 1, 1], "2009-07-30": [1, 0, 0, 0, 1, 1], "2009-08-06": [2, 1, 2, 2, 1, 1], "2009-08-20": [1, 0, 0, 0, 1, 1], "2009-08-27": [2, 1, 3, 1, 1, 1],
       "2010-08-24": [2, 0, 1, 0, 1, 1], "2011-02-17": [1, 1, 0, 0, 1, 1], "2012-07-17": [1, 0, 0, 0, 1, 1], "2013-03-07": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"FC St.Gallen": "FC St. Gallen 1879", "Étoile Carouge": "Etoile Carouge FC", "Croix de Savoie": "Olympique Croix de Savoie 74", "Istres": "FC Istres Ville Nouvelle|FC Istres Ouest Provence|Istres Football Club", "1. FC Nürnberg": "1.FC Nuremberg",
 "FC Le Mont": "FC Le Mont LS", "Neuchâtel Xamax": "Neuchâtel Xamax", "Otelul Galati": "Otelul Galati|SC Otelul Galati", "FC Biel-Bienne 1896": "FC Biel-Bienne 1896|FC Biel-Bienne"}
NAME_D = {}
DROP_GAMES = set()
ADD_GAMES = []
ADD_ASSISTS = []
ADD_GOALS = [("2000-11-12", "FC Aarau II", "28", 1, 0, 0), ("2000-11-12", "FC Aarau II", "43", 2, 0, 0)]   # RSSSF "28 43 Frei 65 73 N'Kufo"(사이 쉼표 빠짐)
DROP = {("2007-01-26", "assist", "59"),   # 상대가 걷어내려다 건드린 공
        ("2009-10-04", "assist", ""), ("2009-10-25", "assist", ""),   # 도움은 확실하나 어느 골인지 모름
        ("2011-09-21", "assist", "9"), ("2011-09-21", "assist", "52"), ("2011-10-29", "assist", "19")}   # 막힌 슛의 리바운드로 분류
NOT_PK = set()
SC_FIX = {}
MIN_FIX = {}
MIN_EST = set()   # all_games.csv 비고의 "90분 추정"은 build에서 더함
MINUTE_FIX = {}
FIN_FIX = {}
A_NO = {}
SCORER = {}
LAB_D = {"2000-11-12": "스위스 4부 2000-01 순위 없음 (2군, 소속 단계 확인 못 함; 리그 수준 추정)",
         "2003-02-15": "프랑스 4부 2002-03 1위/18팀 (CFA Groupe D, 리그 수준 추정)", "2004-01-25": "프랑스 4부 2003-04 3위/18팀 (CFA Groupe B, 리그 수준 추정)",
         "2006-09-09": "독일 5부 2006-07 2위/18팀 (Landesliga Bayern-Süd, 리그 수준 추정)", "2009-12-12": "스위스 2부 2009-10 7위/16팀 (Challenge League, 리그 수준 추정)",
         "2011-10-15": "스위스 3부 2011-12 9위/16팀 (1. Liga, 리그 수준 추정)", "2002-08-29": "아르메니아 1부 2002 4위/12팀 (Armenian Premier League)",
         "2012-09-15": "스위스 6부 2012-13 순위 없음 (2. Liga (regional); 리그 수준 추정)"}
# 세계 여러 리그의 90분 넘는 시각은 추가시간(연장은 아래 날짜만)
ET_D = {"2011-11-26", "2013-02-27"}
MAN_ELO = {}
ONE = set()
VARIANTS = {}

LEV = {"스위스 2부 1998-99": "Nationalliga B, 승강·강등 라운드 뒤 최종 순위, 리그 수준 추정", "스위스 2부 1999-00": "Nationalliga B, 리그 수준 추정"}
def relabel(l):
    import re
    b = re.match(r"(.+? \d+부 [\d-]+) ", l)
    if b and b.group(1) in LEV: return l.split(" (")[0] + f" ({LEV[b.group(1)]})"
    return l
