# 마우리시오 이슬라 — 손으로 정한 값. build_isla.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 국내컵·대륙 대회 단계(적지 않은 경기: 국내컵 16강까지·주 선수권·튀르키예컵·코파 칠레 조별 dc, 리베르타도레스 조별·16강 lib)
CUP = {"2008-01-23": "dk", "2010-02-04": "dsf", "2010-04-21": "dsf", "2010-01-27": "dk", "2013-01-09": "dk", "2013-01-22": "dsf", "2013-01-29": "dsf", "2014-01-21": "dk", "2013-03-06": "cl16", "2013-04-10": "clk",
       "2016-01-13": "dk", "2016-03-03": "dk", "2016-05-21": "df", "2018-01-31": "dk", "2018-02-07": "dk", "2020-02-05": "dk", "2020-03-03": "dsf",
       "2021-08-25": "dk", "2021-10-20": "dsf", "2021-10-27": "dsf", "2021-08-11": "libk", "2021-09-22": "libsf", "2021-09-29": "libsf", "2021-11-27": "libf",
       "2022-09-25": "dk", "2022-10-13": "dk", "2024-10-29": "dk", "2024-09-17": "libk", "2024-09-24": "libk"}
def comp_of(g):
    c, d, rn = g["comp"], g["date"], g["round"]
    if d in CUP: return CUP[d]
    if c in ("IT1", "GB1", "FR1", "TR1", "BRA1", "CLPD", "ARCL", "ARG1"): return "lg"
    if c == "UEFA" and rn.startswith("1라운드"): return "elq"   # 기존 선수(알렉시스·디 나탈레)와 같게
    if c in ("EL", "UEFA"): return "elg" if "조별" in rn or "Group" in rn else "elk"
    return {"CL": "clg", "CLQ": "clq", "ELQ": "elq", "CLI": "lib", "CS": "csa", "CHSC": "df", "BRSC": "df", "CIT": "dc", "FAC": "dc", "FRL": "dc", "FRC": "dc", "TRP": "dc", "BRC": "dc", "BRRJ": "dc",
            "CHLC": "dc", "ARCA": "dc"}[c]
SINGLE = {"2011-01-19", "2016-05-21", "2016-08-15"}   # 골·도움이 있는 단판 경기(코파 이탈리아 16강·3라운드, 쿠프 드 프랑스 결승)
def ko_of(g, comp): return int(g["date"] in SINGLE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2008-01-16": [2, 0, 0, 0, 1, 1], "2022-06-25": [2, 1, 3, 1, 0, 0]}
OPP_NAME = {"ABC FC": "ABC FC (RN)", "Audax CS Italiano": "Audax Italiano", "Barcelona SC": "Barcelona SC Guayaquil", "CD Coquimbo Unido": "Coquimbo Unido", "CD Huachipato": "Huachipato FC", "CD Iquique": "Club Deportes Iquique", "CD La Serena": "Deportes La Serena", "CD Limache": "Deportes Limache", "CD Unión La Calera": "Unión La Calera", "CF Universidad de Chile": "Club Universidad de Chile", "Estudiantes de La Plata": "Club Estudiantes de La Plata", "Everton de Viña del Mar": "CD Everton de Viña del Mar", "Instituto AC Córdoba": "Instituto ACC", "O'Higgins FC": "CD O'Higgins",
 "AC Goianiense": "Atlético Clube Goianiense", "Associazione Sportiva Roma": "AS Roma", "CA Mineiro": "Clube Atlético Mineiro", "CA Paranaense": "Atlético Paranaense|Club Athletico Paranaense", "EC Bahia": "Esporte Clube Bahia", "Bangu AC": "Bangu Atlético Clube (RJ)", "Bari": "SSC Bari|AS Bari", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Bologna": "Bologna FC 1909", "Bologna Football Club 1909": "Bologna FC 1909", "Botafogo FR": "Botafogo de Futebol e Regatas", "CA Tucumán": "Club Atlético Tucumán", "CDP Junior FC": "Junior FC", "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "CS Cristal": "Club Sporting Cristal", "CSyD Defensa y Justicia": "Defensa y Justicia", "Cagliari": "Cagliari Calcio", "Catania": "Calcio Catania", "Catania FC": "Calcio Catania", "Ceará SC": "Ceará Sporting Club", "Cesena": "AC Cesena", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "Coritiba FBC": "Coritiba Foot Ball Club", "Inter": "Inter Milan", "Fiorentina": "ACF Fiorentina", "Fluminense FC": "Fluminense Football Club", "Fortaleza EC": "Fortaleza Esporte Clube", "Genoa": "Genoa CFC", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "SC Internacional": "Sport Club Internacional", "LDU de Quito": "LDU Quito", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Milan": "AC Milan", "Palermo": "US Palermo|Palermo FC", "Palermo FC": "US Palermo|Palermo FC", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Parma": "Parma FC", "Parma Calcio 1913": "Parma FC", "Roma": "AS Roma", "SC Recife": "Sport Club do Recife", "Sampdoria": "UC Sampdoria", "Società Sportiva Lazio S.p.A.": "SS Lazio", "São Paulo FC": "São Paulo Futebol Clube", "Torino": "Torino FC", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Bayern Munich": "FC Bayern Munich", "Atalanta": "Atalanta BC", "Napoli": "SSC Napoli", "Juventus": "Juventus FC", "Brescia": "Brescia Calcio", "CA Bucaramanga": "Atlético Bucaramanga", "CA Central Córdoba": "CA Central Córdoba (SdE)", "CA Juventud Unida Universitario": "Juventud Unida Universitario", "CA Platense": "Club Atlético Platense", "CD Copiapó": "Deportes Copiapó", "CD Magallanes": "Magallanes", "CD Riestra": "Club Deportivo Riestra", "CD Santiago Wanderers": "Santiago Wanderers", "CD Unión San Felipe": "Unión San Felipe", "CDP Curicó Unido": "Curicó Unido", "Chievo": "Chievo Verona", "Empoli": "FC Empoli", "FC Nordsjaelland": "FC Nordsjælland", "Football Bourg BP 01": "Football Bourg-en-Bresse Péronnas 01", "Gimnasia y Esgrima de La Plata": "Club de Gimnasia y Esgrima La Plata", "Lech Poznan": "Lech Poznań", "Livorno": "AS Livorno", "Novara": "Novara Calcio 1908|Novara FC", "Paris Saint-Germain FC": "Paris Saint-Germain", "Reggina": "Reggina Calcio", "Siena": "AC Siena", "Sportklub Puntigamer Sturm Graz": "SK Sturm Graz", "Tarsus İdman Yurdu SK": "Tarsus Idman Yurdu", "Toulouse FC": "FC Toulouse", "İstanbulspor": "Istanbulspor", "Erzurumspor FK": "Büyüksehir Belediye Erzurumspor"}
NAME_D = {}
# (날짜, 대회, 라운드, 홈·원정, 팀, 상대, 득점, 실점, 분): 코파 이탈리아 3경기(명단·교체를 경기 기록 사이트에서 읽음)
ADD_GAMES = [("2008-01-23", "CIT", "8강 1차전", "H", "Udinese Calcio", "Catania", 3, 2, 90),
             ("2010-02-04", "CIT", "준결승 1차전", "A", "Udinese Calcio", "Roma", 0, 2, 90),
             ("2010-04-21", "CIT", "준결승 2차전", "H", "Udinese Calcio", "Roma", 1, 0, 90)]
ADD_GOALS = []
ADD_ASSISTS = [("2011-01-09", "Milan", "53", 1, 1, "Alexis Sánchez"), ("2016-08-15", "SPAL", "44", 2, 0, "Marco Borriello")]
GOAL_EST = {}
MIN_FIX, MIN_EST = {"2011-01-19": 43}, set()   # 77분 교체 투입, 연장까지
MINUTE_FIX = {("2021-04-05", "45+2"): "44"}
FIN_FIX = { "2011-01-19": [2, 2, -1]}
A_NO = {("2017-02-26", 69): "두 번째 출처의 본문을 읽지 못함(검색 요약만)"}
SCORER = {}
LAB_D = {"2021-01-28": "브라질 세리에 A 2020 6위/20팀", "2022-04-17": "브라질 세리에 A 2022 9위/20팀", "2022-05-04": "아르헨티나 1부 2022 13위/28팀",
 "2022-05-24": "페루 1부 2022 3위/19팀 (Liga 1 Torneo Apertura 2022, 경기 날짜에 진행 중이던 단계 순위)",
 "2022-06-25": "칠레 2부 2022 4위/17팀 (Primera B de Chile, 리그 수준 추정)",
 "2022-07-17": "칠레 1부 2022 3위/16팀", "2022-08-11": "칠레 1부 2022 8위/16팀", "2022-08-27": "칠레 1부 2022 13위/16팀",
 "2024-02-18": "아르헨티나 리가 컵 2024 조 7위/14팀 (Copa de la Liga Profesional 2024 A조, 경기 날짜에 진행 중이던 단계 순위)",
 "2024-03-31": "아르헨티나 리가 컵 2024 조 13위/14팀 (Copa de la Liga Profesional 2024 A조, 경기 날짜에 진행 중이던 단계 순위)",
 "2025-04-01": "콜롬비아 1부 2025 아페르투라 9위/20팀 (Torneo Apertura 2025 1단계, 경기 날짜에 진행 중이던 단계 순위)",
 "2022-03-12": "브라질 5부 2022 순위 없음 (Campeonato Carioca 2022 (state league); 리그 수준 추정)"}
MAN_ELO = {"2021-01-28": 1662, "2022-03-12": 1134, "2022-04-17": 1661, "2022-05-04": 1626, "2022-05-24": 1561, "2022-06-25": 1283, "2022-07-17": 1581, "2022-08-11": 1543, "2022-08-27": 1475, "2023-01-28": 1431, "2023-02-03": 1551, "2023-02-25": 1564, "2024-02-18": 1642, "2024-03-31": 1550, "2024-10-06": 1527, "2025-04-01": 1608}
