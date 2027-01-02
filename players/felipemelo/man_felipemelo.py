# 펠리피 멜루 — 손으로 정한 값. build_felipemelo.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 국내컵·대륙 대회 단계(적지 않은 경기: 국내컵 16강까지·주 선수권·튀르키예컵 조별 dc, 리베르타도레스 예선·조별·16강 lib)
CUP = {"2011-01-27": "dk", "2010-01-28": "dk", "2014-03-25": "dsf", "2014-04-16": "dsf", "2014-05-07": "df", "2015-04-30": "dsf", "2015-06-03": "df",
       "2016-01-19": "dk", "2016-01-27": "dsf", "2008-08-12": "clq", "2008-08-27": "clq", "2013-02-20": "cl16", "2013-03-12": "cl16", "2013-04-03": "clk", "2013-04-09": "clk",
       "2014-02-26": "cl16", "2014-03-18": "cl16",
       "2017-07-26": "dk", "2018-08-02": "dk", "2018-08-16": "dk", "2018-09-26": "dsf", "2019-07-10": "dk", "2019-07-17": "dk", "2021-02-28": "df", "2021-03-07": "df",
       "2022-07-28": "dk", "2022-08-17": "dk", "2022-09-15": "dsf",
       "2018-10-24": "libsf", "2018-10-31": "libsf", "2019-08-20": "libk", "2021-01-30": "libf", "2021-08-17": "libk", "2021-09-21": "libsf", "2021-09-28": "libsf", "2021-11-27": "libf",
       "2023-08-24": "libk", "2023-08-31": "libk", "2023-09-27": "libsf", "2023-10-04": "libsf", "2023-11-04": "libf"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in CUP: return CUP[d]
    if c in ("BRA1", "ES1", "IT1", "TR1"): return "lg"
    return {"CL": "clg", "UEFA": "elk", "EL": "elk" if "강" in g["round"] else "elg", "ELQ": "elq", "CLI": "lib", "CS": "csa", "RSUD": "df", "SCB": "df", "TRS": "df", "CWC": "cwc",
            "RJ": "dc", "RSP": "dc", "RSP2": "dc", "BRC": "dc", "CIT": "dc", "TRP": "dc"}[c]
SINGLE = {"2020-07-29", "2021-04-11"}   # 골·도움이 있는 단판 경기(파울리스타 8강, 수페르코파)
def ko_of(g, comp): return int(g["date"] in SINGLE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2014-04-16": [2, 0, 2, 2, 1, 1], "2015-04-30": [1, 1, 0, 0, 1, 1], "2017-04-22": [2, 1, 0, 3, 0, 0], "2018-09-26": [2, 0, 0, 1, 0, 0], "2018-10-31": [2, 1, 0, 2, 1, 0],
       "2019-03-26": [2, 1, 1, 1, 0, 0], "2019-07-23": [1, 0, 0, 0, 1, 0], "2020-10-29": [1, 0, 0, 0, 0, 0], "2023-04-12": [1, 1, 0, 0, 0, 0]}
OPP_NAME = {"AA Ponte Preta": "Associação Atlética Ponte Preta", "Ponte Preta": "Associação Atlética Ponte Preta", "AC ChievoVerona": "Chievo Verona", "AC Goianiense": "Atlético Clube Goianiense", 
 "AC Sparta Prague": "AC Sparta Praha", "AD São Caetano": "AD São Caetano (SP)", "São Caetano": "AD São Caetano (SP)", "ASD Reggina 1914": "Reggina Calcio", "Ajax": "Ajax Amsterdam", 
 "Americano": "Americano FC (RJ)", "América": "América Football Club (RJ)", "América FC": "América Futebol Clube (MG)", "Associazione Sportiva Roma": "AS Roma", 
 "Associação Ferroviária de Esportes": "Ferroviária", "Athletic Club": "Athletic Bilbao", "Atlético Mineiro": "Clube Atlético Mineiro", "CA Mineiro": "Clube Atlético Mineiro", 
 "Atlético Paranaense": "Atlético Paranaense|Club Athletico Paranaense", "CA Paranaense": "Atlético Paranaense|Club Athletico Paranaense", "Bahia": "Esporte Clube Bahia", 
 "EC Bahia": "Esporte Clube Bahia", "Bangu": "Bangu Atlético Clube (RJ)", "Bangu AC": "Bangu Atlético Clube (RJ)", "Bari": "SSC Bari|AS Bari", "Beşiktaş A.Ş.": "Beşiktaş JK", 
 "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Bologna": "Bologna FC 1909", "Bologna Football Club 1909": "Bologna FC 1909", "Botafogo": "Botafogo de Futebol e Regatas", 
 "Botafogo FR": "Botafogo de Futebol e Regatas", "Botafogo (PB)": "Botafogo FC (PB)", "Büyükşehir Bld.Spor": "Büyüksehir Belediyespor", "CA Linense": "Clube Atlético Linense (SP)", 
 "CA Tigre": "Club Atlético Tigre", "CA Tucumán": "Club Atlético Tucumán", "CDP Junior FC": "Junior FC", "CR Brasil": "Clube de Regatas Brasil (AL)", 
 "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "Vasco": "Clube de Regatas Vasco da Gama", "Vasco da Gama": "Clube de Regatas Vasco da Gama", 
 "CS Alagoano": "Centro Sportivo Alagoano (AL)", "CS Cristal": "Club Sporting Cristal", "CSyD Defensa y Justicia": "Defensa y Justicia", 
 "Cabofriense": "Associação Desportiva Cabofriense (RJ)", "Cagliari": "Cagliari Calcio", "Catania": "Calcio Catania", "Catania FC": "Calcio Catania", "Ceará": "Ceará Sporting Club", 
 "Ceará SC": "Ceará Sporting Club", "Cesena": "AC Cesena", "Club Atlético de Madrid": "Atlético de Madrid", "Club Bolívar": "Bolívar La Paz", 
 "Club Gimnàstic de Tarragona": "Gimnàstic de Tarragona", "Corinthians": "Sport Club Corinthians Paulista", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", 
 "Coritiba": "Coritiba Foot Ball Club", "Coritiba FBC": "Coritiba Foot Ball Club", "Criciúma": "Criciúma EC", "Cruzeiro": "Cruzeiro Esporte Clube", "Cruzeiro EC": "Cruzeiro Esporte Clube", 
 "Cuiabá EC": "Cuiabá Esporte Clube (MT)", "EC Juventude": "Esporte Clube Juventude", "Juventude": "Esporte Clube Juventude", "EC Vitória": "Esporte Clube Vitória", 
 "Vitória": "Esporte Clube Vitória", "EC Água Santa": "EC Água Santa (SP)", "El Ahly SC": "Al Ahly FC", "Entrerriense": "Entrerriense FC (RJ)", "Eskişehirspor": "Eskisehirspor", 
 "FC Bayern München": "FC Bayern Munich", "FC Girondins de Bordeaux": "FC Girondins Bordeaux", "FC Internazionale Milano": "Inter Milan", "Inter": "Inter Milan", 
 "Internazionale": "Inter Milan", "Fbm Makina Balçova Yaşam Spor": "Balcova Yasam Spor (1991-2022)", "Fenerbahçe A.Ş.": "Fenerbahce", "Figueirense": "Figueirense Futebol Clube", 
 "Fiorentina": "ACF Fiorentina", "Fluminense": "Fluminense Football Club", "Fluminense FC": "Fluminense Football Club", "Fortaleza EC": "Fortaleza Esporte Clube", 
 "Friburguense": "Friburguense AC", "Fulham": "Fulham FC", "Gama": "Sociedade Esportiva do Gama (DF)", "Gaziantepspor (- 2020)": "Gaziantepspor", "Genoa": "Genoa CFC", 
 "Gençlerbirliği": "Genclerbirligi Ankara", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Grêmio": "Grêmio Foot-Ball Porto Alegrense", 
 "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Guarani": "Guarani Futebol Clube (SP)", "Guarani FC": "Guarani Futebol Clube (SP)", "Internacional": "Sport Club Internacional", 
 "SC Internacional": "Sport Club Internacional", "Ituano FC": "Ituano Futebol Clube (SP)", "Kardemir D.Ç. Karabükspor": "Kardemir Karabükspor", 
 "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)", "LDU de Quito": "LDU Quito", "Lazio": "SS Lazio", "Lecce": "US Lecce", "MH Maccabi Haifa": "Maccabi Haifa", 
 "Madureira": "Madureira EC", "Manchester City FC": "Manchester City", "Medical Park Antalyaspor": "Antalyaspor", "Mersin Talimyurdu SK": "Mersin Idmanyurdu", 
 "Mersin İdman Yurdu": "Mersin Idmanyurdu", "Milan": "AC Milan", "Mirassol FC": "Mirassol Futebol Clube (SP)", "Mke Ankaragücü": "MKE Ankaragücü", "Nova Iguaçu FC": "Nova Iguaçu FC (RJ)", 
 "Olaria": "Olaria AC", "Olimpia": "Club Olimpia", "Olympique Lyonnais": "Olympique Lyon", "Palermo": "US Palermo|Palermo FC", "Palermo FC": "US Palermo|Palermo FC", 
 "Palmeiras": "Sociedade Esportiva Palmeiras", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Paraná": "Paraná Clube", "Parma": "Parma FC", "Parma Calcio 1913": "Parma FC", 
 "Paysandu": "Paysandu SC", "Portuguesa de Desportos": "Associação Portuguesa de Desportos|Portuguesa", "RC Celta de Vigo": "Celta de Vigo", 
 "RC Deportivo A Coruña": "Deportivo de La Coruña", "RC Recreativo de Huelva": "Recreativo Huelva", "RCD Espanyol de Barcelona": "RCD Espanyol Barcelona", "Real Madrid CF": "Real Madrid", 
 "Real Racing Club": "Racing Santander", "Real Sociedad de Fútbol": "Real Sociedad", "Red Bull Brasil": "Red Bull Brasil (SP)", "Roma": "AS Roma", "SC Recife": "Sport Club do Recife", 
 "SK Slavia Praha": "SK Slavia Prague", "Sampaio Corrêa FC": "Sampaio Corrêa FC (MA)", "Sampaio Corrêa FE": "Sampaio Corrêa Futebol e Esporte (RJ)", "Sampdoria": "UC Sampdoria", 
 "Sanica Boru Elaziğspor": "Elazigspor", "Santos": "Santos FC", "Siena FC": "AC Siena", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Sturm Graz": "SK Sturm Graz", 
 "São Paulo": "São Paulo Futebol Clube", "São Paulo FC": "São Paulo Futebol Clube", "Tigres de la UANL": "Tigres UANL", "Torino": "Torino FC", "Torku Konyaspor": "Konyaspor", 
 "Trabzonspor A.Ş.": "Trabzonspor", "US Livorno 1915": "AS Livorno", "Udinese": "Udinese Calcio", "Universidad Católica": "CD Universidad Católica", 
 "Volta Redonda": "Volta Redonda Futebol Clube (RJ)", "Volta Redonda FC": "Volta Redonda Futebol Clube (RJ)", "AA Portuguesa": "AA Portuguesa"}
NAME_D = {}
ADD_GAMES, ADD_GOALS = [], []
# 더할 도움: (날짜, 원자료 상대 이름, 시각, 우리·상대 골 전 득점, 득점자)
ADD_ASSISTS = [("2001-11-15", "São Paulo", "33", 0, 1, "Anderson Alves"), ("2005-10-30", "Valencia CF", "29", 0, 1, "David Aganzo"), ("2005-12-11", "Getafe CF", "19", 0, 0, "Antoñito"),
 ("2006-02-26", "Deportivo Alavés", "72", 1, 2, "Wilfried Dalmat"), ("2006-04-23", "Getafe CF", "38", 0, 1, "Antoñito"), ("2006-05-04", "Real Madrid CF", "75", 0, 3, "Sergio Matabuena"),
 ("2008-12-07", "Torino FC", "43", 1, 0, "Alberto Gilardino")]
# 시각을 모르는 골: 날짜 -> (추정 시각, 우리·상대 골 전 득점)
GOAL_EST = {"2002-04-28": ("45", 2, 1)}
MIN_FIX, MIN_EST = {"2004-10-16": 23, "2018-08-30": 3, "2001-11-15": 75}, {"2004-10-16"}
MINUTE_FIX = {}
# 최종 스코어(결승골·동점골 표시용): 단판 승부차기는 셋째 칸, 두 경기 합산 1차전은 [1차전, 승부차기, 2차전, 승부차기]
FIN_FIX = {"2015-04-30": [4, 1, 0, 1, 2, 0], "2019-07-23": [2, 2, 0, 4, 0, 0], "2020-10-29": [3, 1, 0, 1, 0, 0], "2023-04-12": [3, 0, 0, 3, 0, 0], "2021-04-11": [2, 2, -1]}
A_NO = {}
SCORER = {}
LAB_D = {"2002-02-14": "칠레 1부 2002 2위/16팀 (Chilean Primera División (Apertura 2002), 네 조 표를 합친 정규 단계 순위, 경기 이틀 뒤 시작한 단계)",
 "2002-03-13": "칠레 1부 2002 2위/16팀 (Chilean Primera División (Apertura 2002), 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)",
 "2002-04-28": "브라질 3부 2002 1위/4팀 (Campeonato Brasileiro Série C Group 12 (first stage), 리그 수준 추정)",
 "2004-02-04": "베네수엘라 1부 2003-04 1위/10팀 (Venezuelan Primera División, 클라우수라 2004 순위)",
 "2019-03-12": "페루 1부 2019 11위/18팀 (Liga 1 Torneo Apertura 2019, 경기 날짜에 진행 중이던 단계 순위)"}
MAN_ELO = {"2002-02-14": 1639, "2002-03-13": 1639, "2002-04-28": 1386, "2004-02-04": 1442, "2011-09-26": 1541, "2012-02-11": 1480, "2017-03-22": 1140, "2019-03-12": 1424, "2019-03-26": 1156, "2019-08-04": 1651, "2019-09-26": 1524, "2019-10-30": 1676, "2020-07-29": 1125, "2020-10-29": 1638, "2021-04-11": 1738, "2023-04-12": 1263}
