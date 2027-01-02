# 리산드로 로페스 — 손으로 정한 값. build_lisandrolopez.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2004-03-07": "2004-03-06", "2004-04-18": "2004-04-17"}   # RSSSF 날짜 머리글·Página/12 다음 날 신문
COMP_D = {}
for _c, _ds in {
 "dc": "2006-01-11 2007-12-08 2008-11-09 2010-01-09 2010-01-13 2010-01-24 2010-10-27 2011-01-08 2011-01-22 2012-01-08 2012-01-22 2012-02-08 2012-10-31 2013-01-06 2016-05-25 2016-08-23 2016-10-19 2017-08-18 2017-09-01 2019-07-21 2021-09-22 2022-05-04 2023-03-08 2024-02-27",
 "dk": "2009-01-28 2010-01-27 2012-01-11 2012-03-21 2015-09-23 2015-09-30 2019-05-11 2019-05-14",
 "dsf": "2006-03-22 2009-03-22 2009-04-22 2012-01-31 2012-04-10 2014-05-10",
 "df": "2008-05-18 2009-05-31 2012-04-14 2012-04-28 2019-12-14",
 "cl16": "2007-02-21 2007-03-06 2008-02-19 2008-03-05 2009-02-24 2009-03-11 2010-02-16 2010-03-10 2011-03-16 2012-02-14 2012-03-07",
 "clk": "2009-04-07 2009-04-15 2010-03-30", "clsf": "2010-04-21 2010-04-27", "clq": "2009-08-19 2009-08-25 2011-08-16 2011-08-24",
 "elk": "2013-02-14 2013-02-21", "libk": "2015-05-20 2015-05-27 2020-12-16 2020-12-23", "libsf": "2015-07-15 2015-07-22", "csak": "2017-10-24 2017-11-01"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"ARG1": "lg", "PO1": "lg", "FR1": "lg", "QSL": "lg", "BRA1": "lg", "ARCL": "lg", "ARCM": "lg", "MLS1": "lg", "CL": "clg", "CLQ": "clq", "EL": "elg", "CLI": "lib", "CSA": "csa", "CCL": "ccc", "POSU": "df", "FRSC": "df", "GAU": "dc"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg", "lib", "csa") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2008-03-05": [2, 1, 0, 1, 1, 1], "2009-02-24": [1, 0, 0, 0, 1, 1], "2009-04-07": [1, 0, 0, 0, 1, 1], "2009-04-22": [2, 0, 2, 0, 1, 1], "2009-08-19": [1, 1, 0, 0, 1, 1], "2009-08-25": [2, 0, 5, 1, 1, 1],
       "2010-03-10": [2, 0, 1, 0, 1, 1], "2010-03-30": [1, 1, 0, 0, 1, 1], "2013-08-06": [2, 0, 1, 0, 1, 1], "2015-05-06": [1, 0, 0, 0, 1, 0], "2015-05-13": [2, 1, 2, 2, 1, 0], "2015-07-22": [2, 0, 2, 1, 1, 0],
       "2015-09-30": [2, 0, 1, 1, 1, 0], "2016-05-04": [2, 0, 0, 0, 1, 0], "2017-07-27": [2, 0, 3, 1, 1, 0], "2019-05-14": [2, 1, 0, 2, 0, 0]}
OPP_NAME = {"AA Coimbra": "Académica Coimbra", "AA Ponte Preta": "Associação Atlética Ponte Preta", "AC Sparta Prague": "AC Sparta Praha", "AD Cali": "Deportivo Cali", "AFC Ajax": "Ajax Amsterdam", "AMSyD Atlético de Rafaela": "AMSD Atlético de Rafaela",
 "Atlético de Rafaela": "AMSD Atlético de Rafaela", "APÓEL": "APOEL Nicosia", "AS Monaco FC": "AS Monaco", "Aimoré": "CE Aimoré", "Al Ahli SC": "Al-Ahli SC", "Al Arabi SC": "Al-Arabi SC", "Al Duhail SC": "Lekhwiya SC", "Al Kharaitiyat SC": "Al-Kharaitiyat SC", "Al Khor SC": "Al-Khor SC",
 "Al Rayyan SC": "Al-Rayyan SC", "Al Sadd SC": "Al-Sadd SC", "Al Sailiya SC": "Al-Sailiya SC", "Al Shahaniya SC": "Al-Shahania SC", "Al Shamal SC": "Al-Shamal SC", "Al Wakrah SC": "Al-Wakrah SC", "El Jaish SC": "El-Jaish SC", "Almagro": "Club Almagro",
 "Argentinos Juniors": "AA Argentinos Juniors", "Artmedia Bratislava": "FC Artmedia Bratislava", "Associação Naval 1º de Maio": "Associação Naval 1893", "Banfield": "CA Banfield", "Beşiktaş": "Beşiktaş JK", "Boca Juniors": "CA Boca Juniors", "Brasil de Pelotas": "GE Brasil (Pelotas)",
 "CA Belgrano": "Club Atlético Belgrano", "CA Central Córdoba": "CA Central Córdoba (SdE)", "CA Mineiro": "Clube Atlético Mineiro", "CA Mitre": "CA Mitre (Santiago del Estero)", "CA Platense": "Club Atlético Platense", "CA San Martín de San Juan": "CA San Martín (San Juan)",
 "CA San Martín de Tucumán": "Club Atlético San Martín (Tucumán)", "CA Tigre": "Club Atlético Tigre", "CA Tucumán": "Club Atlético Tucumán", "CA Unión": "CA Unión (Santa Fe)", "CD Riestra": "Club Deportivo Riestra", "CF Estrela da Amadora": "Clube Futebol Estrela da Amadora|CF Estrela Amadora", "Estrela da Amadora": "Clube Futebol Estrela da Amadora|CF Estrela Amadora",
 "CF Universidad de Chile": "Club Universidad de Chile", "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "CSyD Defensa y Justicia": "Defensa y Justicia", "CSyD Flandria": "CSD Flandria", "Chacarita Juniors": "CA Chacarita Juniors", "Club Atlético de Madrid": "Atlético de Madrid", "Club Bolívar": "Bolívar La Paz",
 "Club Gimnasia y Tiro": "Club de Gimnasia y Tiro", "Club Libertad": "Club Libertad Asunción", "Club Nacional de Football": "Club Nacional", "Club Puebla": "Puebla FC", "Colón": "CA Colón", "Coritiba FBC": "Coritiba Foot Ball Club", "Cruzeiro EC": "Cruzeiro Esporte Clube", "Cruzeiro-RS": "EC Cruzeiro",
 "Dijon Football Côte d'Or": "Dijon FCO", "Estudiantes": "Club Estudiantes de La Plata", "Estudiantes LP": "Club Estudiantes de La Plata", "Estudiantes de La Plata": "Club Estudiantes de La Plata", "Estudiantes de Mérida FC": "Estudiantes de Mérida", "FC Bayern München": "FC Bayern Munich", "FC Girondins de Bordeaux": "FC Girondins Bordeaux",
 "FK Dynamo Kyiv": "Dynamo Kyiv", "FK Rubin Kazan": "Rubin Kazan", "Fenerbahçe SK": "Fenerbahce", "Figueirense FC": "Figueirense Futebol Clube", "Fluminense FC": "Fluminense Football Club", "Gazélec Ajaccio": "Gazélec Ajaccio|Gazélec Football Club Olympique Ajaccio", "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata", "Gimnasia y Esgrima (LP)": "Club de Gimnasia y Esgrima La Plata",
 "Gimnasia y Esgrima de La Plata": "Club de Gimnasia y Esgrima La Plata", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Huracán (TA)": "CA Huracán (Tres Arroyos)", "Independiente": "CA Independiente", "Instituto": "Instituto ACC", "Instituto AC Córdoba": "Instituto ACC", "Juventude": "Esporte Clube Juventude", "Lanús": "CA Lanús", "Lille OSC": "LOSC Lille",
 "Luçon VF": "Vendée Luçon Football", "Lyon-La Duchère": "AS Lyon-Duchère", "MH Hapoel Tel Aviv": "Hapoel Tel Aviv", "Manchester United FC": "Manchester United", "Newell's Old Boys": "CA Newell's Old Boys", "Nueva Chicago": "CA Nueva Chicago", "Olimpo": "Club Olimpo", "Olympique de Marseille": "Olympique Marseille", "Paris Saint-Germain FC": "Paris Saint-Germain", "Quilmes": "Quilmes AC",
 "RC Strasbourg": "RC Strasbourg Alsace", "Racing Club de Lens": "RC Lens", "Real Madrid CF": "Real Madrid", "River Plate": "CA River Plate", "Rosario Central": "CA Rosario Central", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "SC Recife": "Sport Club do Recife", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "San Lorenzo": "CA San Lorenzo de Almagro",
 "Sport Lisboa e Benfica": "SL Benfica", "Stade Rennais FC 1901": "Stade Rennais FC", "São Paulo FC": "São Paulo Futebol Clube", "Talleres": "CA Talleres", "Tigres de la UANL": "Tigres UANL", "Toulouse FC": "FC Toulouse", "US Boulogne Côte d'Opale": "US Boulogne", "Vitória FC": "Vitória Setúbal FC", "Vitória de Setúbal": "Vitória Setúbal FC", "Vitória SC": "Vitória Guimarães SC",
 "Vélez Sarsfield": "CA Vélez Sarsfield", "Águilas Doradas Rionegro": "Rionegro Águilas", ("Arsenal", "ARG1"): "Arsenal de Sarandí", ("Arsenal FC", "ARG1"): "Arsenal de Sarandí", ("Arsenal FC", "ARCM"): "Arsenal de Sarandí", "Boca Unidos": "CA Boca Unidos", "Unión": "CA Unión (Santa Fe)"}
NAME_D = {}
ADD_GAMES = [   # 날짜, 대회, 라운드, 홈/원정, 팀, 상대, 득점, 실점, 분
 ("2003-11-07", "ARG1", "아페르투라 14", "A", "Racing Club", "Newell's Old Boys", 0, 0, 75),   # Página/12: 선발, 에스테베스로 교체(시각 없음)
 ("2003-11-22", "ARG1", "아페르투라 16", "H", "Racing Club", "Independiente", 1, 1, 90),   # La Nueva 명단·교체
 ("2003-11-29", "ARG1", "아페르투라 17", "H", "Racing Club", "Quilmes", 1, 1, 90),   # La Nueva 명단·교체
 ("2003-12-06", "ARG1", "아페르투라 18", "A", "Racing Club", "Arsenal", 0, 0, 34),   # La Nueva: 56분 투입
 ("2003-12-12", "ARG1", "아페르투라 19", "H", "Racing Club", "Olimpo", 1, 2, 90),   # La Nueva: 선수별 평에 여러 번 등장, 교체 시각 없음
 ("2004-02-13", "ARG1", "클라우수라 1", "H", "Racing Club", "Colón", 1, 1, 90),   # La Nueva 명단·교체
 ("2004-03-21", "ARG1", "클라우수라 6", "A", "Racing Club", "Boca Juniors", 1, 4, 90),   # Página/12: 전반 헤더 골대
 ("2004-04-30", "ARG1", "클라우수라 12", "H", "Racing Club", "Nueva Chicago", 1, 1, 90),   # La Nueva 명단·교체
 ("2004-05-29", "ARG1", "클라우수라 16", "H", "Racing Club", "River Plate", 1, 2, 90),   # La Nueva 명단·교체
 ("2004-06-27", "ARG1", "클라우수라 19", "A", "Racing Club", "Olimpo", 1, 1, 90),   # La Nueva: 전반·후반 장면에 등장, 교체 시각 없음
 ("2004-04-09", "ARG1", "클라우수라 9", "A", "Racing Club", "Lanús", 2, 1, 90),   # Página/12 명단·교체
 ("2004-05-08", "ARG1", "클라우수라 13", "A", "Racing Club", "Estudiantes LP", 0, 1, 90),   # Página/12 명단·교체
 ("2019-07-21", "ARCA", "32강 전 라운드", "H", "Racing Club", "Boca Unidos", 0, 0, 90),   # Infobae 선발, 승부차기 성공
 ("2019-12-14", "ARCT", "결승", "H", "Racing Club", "CA Tigre", 2, 0, 6),   # La Capital(마르델플라타): 후반 39분 투입
]
ADD_GOALS = []
ADD_ASSISTS = [("2012-02-08", "FC Girondins de Bordeaux", "118", 2, 1, "Jimmy Briand"),   # Lyon Mag
 ("2004-03-14", "CA Vélez Sarsfield", "68", 1, 1, "M. González"),   # La Nueva: 로페스와 벽 패스 뒤 득점(시각 추정)
 ("2004-04-30", "Nueva Chicago", "11", 0, 0, "Andrés Orozco")]   # La Nueva: 로페스 코너킥, 오로스코 헤더
# 유형상 도움이 아닌 것: PK 유도, 막힌 슛 리바운드, 상대 자책골
DROP = {("2007-10-24", "도움", "@"), ("2009-02-08", "도움", "@"), ("2008-08-24", "도움", "@"), ("2009-01-04", "도움", "51"), ("2010-05-08", "도움", "@"), ("2013-03-03", "도움", "@"),
        ("2011-03-19", "도움", "@"), ("2013-02-24", "도움", "@"),   # 슛이 고미스 맞고 굴절 / 헤더 막힌 리바운드
        ("2015-12-06", "도움", "@"), ("2017-07-27", "도움", "@"), ("2018-04-19", "도움", "33"), ("2022-04-02", "도움", "@")}   # 2014년 8월 이후 한 곳뿐·충돌
DROP.add(("2012-10-04", "도움", "@"))   # 크로스를 상대 수비수가 잘못 잡은 공
SC_FIX = {("2004-03-06", ""): (0, 0), ("2004-03-14", ""): (0, 0), ("2004-04-17", ""): (1, 0)}
MIN_FIX = {"2017-07-27": 21, "2004-03-26": 44, "2004-04-17": 84, "2004-05-23": 86}   # 투입·퇴장·교체 시각(La Nación, La Nueva)
MIN_EST = {"2003-11-07", "2004-03-21", "2003-12-12", "2004-06-27"}   # build가 minutes_check.csv의 '추정'을 더함
MIN_SURE = {"2004-04-24", "2017-07-27", "2004-03-26", "2004-04-17", "2004-05-23", "2004-08-21", "2004-08-25", "2004-09-12", "2004-09-19", "2005-02-26", "2005-06-19"}   # 명단·교체 확인
MINUTE_FIX = {("2004-03-06", ""): "5", ("2004-03-14", ""): "35", ("2004-04-17", ""): "47", ("2004-05-23", ""): "45", ("2005-03-06", "28"): "29", ("2005-05-29", "26"): "24", ("2014-05-10", ""): "45",
        ("2008-04-05", "86"): "87", ("2008-04-12", "26"): "25", ("2009-01-04", "90+3"): "90+2"}   # 기사로 좁힌 구간의 가운데
FIN_FIX = {"2008-03-05": [1, 0, -1], "2009-02-24": [2, 2, 0, 0, 0, 0], "2009-04-07": [2, 2, 0, 0, 1, 0], "2009-08-19": [5, 1, 0, 3, 1, 0], "2010-03-30": [3, 1, 0, 0, 1, 0], "2013-01-06": [3, 3, -1],
 "2015-04-08": [2, 2, 1], "2015-05-06": [2, 2, 0, 3, 1, 0], "2021-09-22": [3, 3, -1]}   # [우리, 상대, 승부차기, 2차전 우리, 2차전 상대, 2차전 승부차기]
A_NO = {}
SCORER = {"M. González": "Mariano González", "G. Fernández": "Gastón Fernández", "Bastos": "Michel Bastos", "Gourcuff": "Yoann Gourcuff"}
LAB_D = {"2024-03-02": "아르헨티나 리가 컵 2024 Zona B 조 8위/14팀 (Copa de la Liga Profesional 2024 B조)", "2024-03-09": "아르헨티나 리가 컵 2024 Zona B 조 2위/14팀 (Copa de la Liga Profesional 2024 B조)",
 "2004-04-30": "아르헨티나 1부 클라우수라 2004 18위/20팀",
 "2012-01-08": "프랑스 4부 2011-12 3위/17팀 (CFA Groupe B, 리그 수준 추정)",
 "2015-04-08": "브라질 5부 2015 순위 없음 (Campeonato Gaúcho 2015 (state league); 리그 수준 추정)",
 "2016-03-18": "콜롬비아 1부 2016 아페르투라·피날리사시온 합산 5위/20팀 (리그 수준 추정)",
 "2017-08-18": "아르헨티나 2부 2017-18 14위/25팀 (감점 전 순위; Primera B Nacional, 개막 전 경기)",   # 공식 13위, 리에스트라 승점 10 감점을 되돌리면 14위
 "2020-10-21": "베네수엘라 1부 2020 10위/17팀 (Liga FUTVE, 연간 합산 순위)"}
def relabel(l): return l
MAN_ELO = {"2003-11-01": 1674, "2004-03-14": 1734, "2004-04-24": 1691, "2004-04-30": 1622, "2004-08-21": 1623, "2004-08-29": 1699, "2004-11-20": 1697, "2004-11-27": 1687, "2005-02-26": 1687, "2005-03-06": 1651, "2005-04-10": 1665, "2005-04-16": 1718, "2005-05-29": 1619, "2011-12-17": 1628, "2012-01-08": 1148, "2013-10-19": 1265, "2013-11-23": 1280, "2013-12-06": 1267, "2013-12-15": 1272, "2015-04-08": 1143, "2016-02-21": 1705, "2016-03-18": 1651, "2016-04-02": 1639, "2016-10-01": 1612, "2016-12-04": 1768, "2017-08-18": 1461, "2018-08-13": 1693, "2018-08-19": 1687, "2018-09-29": 1580, "2018-12-03": 1646, "2019-02-18": 1631, "2019-03-16": 1597, "2019-09-22": 1691, "2019-09-29": 1696, "2020-10-21": 1385, "2021-01-09": 1688, "2021-11-29": 1664, "2022-07-23": 1585, "2022-09-03": 1509, "2022-09-24": 1602, "2023-03-03": 1670, "2023-04-22": 1645, "2024-03-02": 1663, "2024-03-09": 1736, "2024-09-23": 1623}   # 순위 도구 결과
ONE = {("2003-10-25", 20), ("2003-10-25", 52), ("2003-10-28", 78), ("2003-11-01", 89), ("2004-03-14", 68), ("2004-04-30", 11), ("2005-03-06", 28), ("2005-12-22", 59), ("2007-02-25", 70), ("2008-12-17", 63), ("2009-02-15", 90), ("2012-02-08", 118)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int((e['minute'] or '0').split('+')[0])) in _S)]"
VARIANTS = {"noone": "_S = ONE\n" + _rm,
 "add4": "EVENTS += [dict(e, type='assist') for e in rd('all_events.csv') if e['type'] == '도움' and (e['date'], int((e['minute'] or '0').split('+')[0])) in {('2015-12-06', 62), ('2017-07-27', 90), ('2018-04-19', 33), ('2022-04-02', 32)}]",
 "hap": "EVENTS += [dict(e, type='assist') for e in rd('all_events.csv') if e['type'] == '도움' and e['date'] == '2012-10-04']",
 "vel": "_S = {('2004-03-14', 68)}\n" + _rm,
 "bor": "_S = {('2012-02-08', 118)}\n" + _rm,
 "tol": "_S = {('2011-12-07', int((e['minute'] or '0').split('+')[0])) for e in EVENTS if e['date'] == '2011-12-07' and e['type'] == 'assist'}\n" + _rm,
 "lan": "ADD_ASSISTS = [('2005-06-19', 'Lanús', '47', 0, 0, 'Marcelo Guerrero')]\nEVENTS += [dict(EVENTS[0], date='2005-06-19', opp='Lanús', type='assist', minute='47', gf_before='0', ga_before='0', scorer='Marcelo Guerrero', pk='', assister='Lisandro López')]",
 "gau": "COMP_D.update({'2015-04-11': 'dsf', '2015-04-19': 'dsf', '2015-05-03': 'df'})"}
