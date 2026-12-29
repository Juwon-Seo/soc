# 후안 — 손으로 정한 값. build_juan.py가 exec로 읽음. 근거는 judgments.md
# (대회, 원자료 날짜) → 바로잡은 날짜
DATE_FIX = {("CMER", "1999-10-20"): "1999-11-02", ("CMER", "1999-10-27"): "1999-11-05", ("CMER", "1999-11-18"): "1999-11-25", ("CMER", "1999-12-07"): "1999-12-09",
            ("CMER", "2000-11-01"): "2000-10-31", ("BRA1", "2000-09-01"): "2000-09-02", ("CMER", "2001-07-29"): "2001-07-28", ("CMER", "2001-11-21"): "2001-11-22", ("CMER", "2001-11-28"): "2001-11-29"}
COMP_D = {  # 단계가 있는 대회: 날짜 → 대회 코드
    "1997-04-25": "dk", "1997-05-06": "dsf", "2000-06-21": "dk", "2003-02-05": "dk", "2003-03-05": "dsf", "2002-07-24": "dk", "2002-07-29": "dsf",
    "2008-05-24": "df", "2009-01-21": "dk", "2010-02-04": "dsf", "2010-05-05": "df", "2011-04-19": "dsf", "2011-05-11": "dsf",
    "2013-09-26": "dk", "2017-06-28": "dk", "2017-08-16": "dsf", "2017-08-23": "dsf", "2017-09-07": "df", "2017-09-27": "df", "2001-07-08": "df", "2001-07-11": "df",
    "1999-11-02": "csak", "1999-11-05": "csak", "1999-11-25": "csasf", "1999-12-09": "csasf", "1999-12-16": "csaf", "1999-12-20": "csaf", "2000-10-31": "csak", "2000-11-08": "csak",
    "2001-10-24": "csak", "2001-10-31": "csak", "2001-11-22": "csasf", "2001-11-29": "csasf", "2001-12-12": "csaf", "2002-01-24": "csaf",
    "2015-05-20": "libk", "2015-05-27": "libk", "2015-07-22": "libsf",
    "2017-10-25": "csak", "2017-11-01": "csak", "2017-11-23": "csasf", "2017-11-30": "csasf", "2017-12-06": "csaf", "2017-12-13": "csaf",
    "2005-02-22": "cl16", "2008-02-19": "cl16", "2008-03-05": "cl16", "2008-04-09": "clk", "2009-03-11": "cl16", "2011-03-08": "cl16",
    "2005-09-15": "elq", "2006-09-14": "elq", "2006-09-28": "elq", "2007-02-22": "elk", "2007-03-08": "elk", "2007-03-14": "elk", "2007-04-05": "elk",
    "2009-08-27": "elq", "2010-02-18": "elk", "2010-02-25": "elk"}
_C = {"L1": "lg", "IT1": "lg", "BRA1": "lg", "RJ": "dc", "BRRS": "dc", "RSP": "dc", "PL": "dc", "BRC": "dc", "DFB": "dc", "CIT": "dc", "SCI": "df", "CL": "clg", "CLQ": "clq", "UEFA": "elg", "EL": "elg", "CLI": "lib", "CS": "csa", "CMER": "csa"}
def comp_of(g): return COMP_D.get(g["date"]) or _C[g["comp"]]
def ko_of(g, comp):   # 골·도움이 있는 경기 가운데 단판은 셋뿐
    return 1 if g["date"] in {"2006-09-09", "2013-04-03", "2013-04-21"} else 0
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1997-04-25": [2, 1, 1, 1, 1, 0], "1999-12-16": [1, 1, 0, 0, 0, 0], "2000-06-17": [2, 1, 3, 0, 0, 0], "2000-10-31": [1, 1, 0, 0, 1, 0], "2000-11-08": [2, 0, 1, 2, 1, 0],
       "2001-07-11": [2, 0, 5, 3, 0, 0], "2001-10-31": [2, 1, 0, 0, 0, 0], "2001-11-22": [1, 1, 0, 0, 0, 0], "2004-08-11": [1, 1, 0, 0, 1, 1], "2007-03-14": [2, 1, 1, 2, 1, 1],
       "2009-03-11": [2, 1, 0, 1, 1, 1], "2015-05-27": [2, 1, 0, 1, 1, 0], "2016-08-24": [1, 0, 0, 0, 1, 0], "2017-09-20": [2, 1, 0, 0, 1, 0], "2017-11-23": [1, 1, 0, 0, 1, 0]}
OPP_NAME = {
    "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln", "1. FC Nürnberg": "1.FC Nuremberg", "1. FC Union Berlin": "1.FC Union Berlin", "1. FSV Mainz 05": "1.FSV Mainz 05", "1. FSV Mainz 05 II": "1.FSV Mainz 05 II",
    "AC Goianiense": "Atlético Clube Goianiense", "AD Cabofriense": "Associação Desportiva Cabofriense (RJ)", "AS Rom": "AS Roma", "Aimoré": "CE Aimoré", "América": "América Football Club (RJ)", "América FC": "América Futebol Clube (MG)",
    "América Mineiro": "América Futebol Clube (MG)", "América-MG": "América Futebol Clube (MG)", "Americano": "Americano FC (RJ)", "Arsenal": "Arsenal FC", "Atalanta": "Atalanta BC", "Atlético Mineiro": "Clube Atlético Mineiro",
    "AA Ponte Preta": "Associação Atlética Ponte Preta", "Avenida": "EC Avenida", "Bahia": "Esporte Clube Bahia", "Bangu": "Bangu Atlético Clube (RJ)", "Bangu AC": "Bangu Atlético Clube (RJ)", "Baník Ostrava": "FC Banik Ostrava", "Bari": "AS Bari",
    "Barreira": "Barreira EC (RJ)", "Basilea": "FC Basel 1893", "Bayern München": "FC Bayern Munich", "BayernMonaco": "FC Bayern Munich", "Beşiktaş Istanbul": "Beşiktaş JK", "Boca Juniors": "CA Boca Juniors", "Bologna": "Bologna FC 1909", "Bordeaux": "FC Girondins Bordeaux",
    "Botafogo": "Botafogo de Futebol e Regatas", "Botafogo FR": "Botafogo de Futebol e Regatas", "Botafogo de Ribeirão Preto": "Botafogo FC (SP)", "Brescia": "Brescia Calcio", "CA Mineiro": "Clube Atlético Mineiro",
    "CA Paranaense": "Atlético Paranaense", "CDP Junior FC": "Junior FC", "CF Universidad de Chile": "Club Universidad de Chile", "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "CSKASofia": "CSKA Sofia", "Cabofriense": "Associação Desportiva Cabofriense (RJ)",
    "Cagliari": "Cagliari Calcio", "Catania": "Calcio Catania", "Caxias": "SER Caxias do Sul (RS)", "Ceará": "Ceará Sporting Club", "Ceará SC": "Ceará Sporting Club", "Cesena": "AC Cesena", "Chelsea": "Chelsea FC", "Chievo": "Chievo Verona", "Cluj": "CFR Cluj",
    "Corinthians": "Sport Club Corinthians Paulista", "Coritiba": "Coritiba Foot Ball Club", "Coritiba FBC": "Coritiba Foot Ball Club", "Criciúma": "Criciúma EC", "Cruzeiro": "Cruzeiro Esporte Clube", "Cruzeiro EC": "Cruzeiro Esporte Clube", "Cruzeiro-RS": "EC Cruzeiro",
    "Cuiabá": "Cuiabá Esporte Clube (MT)", "Dinamo Bukarest": "FC Dinamo 1948", "Dynamo Kiew": "Dynamo Kyiv", "EC Bahia": "Esporte Clube Bahia", "EC Vitória": "Esporte Clube Vitória", "Empoli": "FC Empoli", "Energie Cottbus": "FC Energie Cottbus",
    "Entrerriense": "Entrerriense FC (RJ)", "FC Brügge": "Club Brugge KV", "FC Liverpool": "Liverpool FC", "Figueirense FC": "Figueirense Futebol Clube", "Fiorentina": "ACF Fiorentina", "Flamengo": "CR Flamengo", "Fluminense": "Fluminense Football Club", "Fluminense FC": "Fluminense Football Club",
    "Fortaleza EC": "Fortaleza Esporte Clube", "Friburguense": "Friburguense AC", "Genoa": "Genoa CFC", "Goiás": "Goiás EC", "Grêmio": "Grêmio Foot-Ball Porto Alegrense", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Guarani": "Guarani Futebol Clube (SP)",
    "Hansa Rostock": "FC Hansa Rostock", "Independiente": "CA Independiente", "Inter": "Inter Milan", "Inter Mailand": "Inter Milan", "Internacional": "Sport Club Internacional", "Itaperuna": "Itaperuna EC (RJ)", "Joinville EC": "Joinville Esporte Clube (SC)",
    "Juventude": "Esporte Clube Juventude", "Juventude (RS)": "Esporte Clube Juventude", "Juventus": "Juventus FC", "Kieler SV Holstein": "Holstein Kiel", "Kosice": "MFK Kosice", "Lajeadense": "CE Lajeadense", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Livorno": "AS Livorno",
    "Macaé Esporte FC": "Macaé Esporte Futebol Clube (RJ)", "Madureira": "Madureira EC", "Milan": "AC Milan", "Nacional": "Club Nacional", "Nacional (AM)": "Nacional FC (AM)", "Napoli": "SSC Napoli", "Nova Iguaçu FC": "Nova Iguaçu FC (RJ)", "Náutico": "Clube Náutico Capibaribe",
    "Olaria": "Olaria AC", "Olympiakos Piräus": "Olympiacos Piraeus", "Palermo": "US Palermo", "Palmeiras": "Sociedade Esportiva Palmeiras", "Parma": "Parma Calcio 1913", "Peñarol": "CA Peñarol", "Ponte Preta": "Associação Atlética Ponte Preta", "Portuguesa de Desportos": "Portuguesa",
    "Reggina": "Reggina Calcio", "Rio Branco (AC)": "Rio Branco Football Club (AC)", "Rio Branco-AC": "Rio Branco Football Club (AC)", "River Plate": "CA River Plate", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "SC Recife": "Sport Club do Recife", "SE Palmeiras": "Sociedade Esportiva Palmeiras",
    "Salgueiro": "Salgueiro AC", "Sampdoria": "UC Sampdoria", "San Lorenzo": "CA San Lorenzo de Almagro", "Santa Cruz": "Santa Cruz FC (PE)", "Santos": "Santos FC", "Shakthar": "Shakhtar Donetsk", "Siena": "AC Siena", "Sport Recife": "Sport Club do Recife", "São Caetano (SP)": "AD São Caetano (SP)",
    "São Luiz": "EC São Luiz", "São Paulo": "São Paulo Futebol Clube", "São Paulo FC": "São Paulo Futebol Clube", "São Paulo-RS": "SC São Paulo (Rio Grande)", "TSV 1860 München": "TSV 1860 Munich", "Tigres de la UANL": "Tigres UANL", "Torino": "Torino FC", "Udinese": "Udinese Calcio",
    "União São João (SP)": "União São João EC (SP)", "Universidad Católica": "CD Universidad Católica", "Universidad de Chile": "Club Universidad de Chile", "Vasco": "Clube de Regatas Vasco da Gama", "Vasco da Gama": "Clube de Regatas Vasco da Gama", "Veranópolis": "Veranópolis EC",
    "Vitória": "Esporte Clube Vitória", "Volta Redonda": "Volta Redonda Futebol Clube (RJ)", "Werder Bremen": "SV Werder Bremen", "Ypiranga": "Ypiranga FC", "ZSKA Sofia": "CSKA Sofia",
}
# 날짜, 대회, 라운드, 홈/원정, 팀, 상대, 득점, 실점, 분
ADD_GAMES = [("2001-07-11", "CDC", "결승 2차전", "N", "Flamengo", "São Paulo", 2, 3, 90), ("2012-08-19", "BRA1", "", "A", "Internacional", "Portuguesa", 1, 1, 45)]
# 분 추정: 교체 투입(시각 모름) 18분 = 분을 아는 교체 투입 20경기 평균 17.8분, 선발 뒤 교체 아웃(시각 모름) 61분 = 분을 아는 51경기 평균 60.9분, 명단이 없거나 리가포칼은 90분
MIN_SUB, MIN_OUT = 18, 61
MIN_FIX = {"1997-04-25": 70, "2002-02-09": 90, "2002-03-03": 90, "2002-03-17": 90, "2002-07-24": 90, "2002-07-29": 90, "2013-04-03": 90}   # 04-25: 40분에 골 → 0~40분의 가운데 20분 투입
MIN_EST_ADD = {"2001-07-11", "2012-08-19"}
MIN_SURE = {"2013-04-03"}   # 아크리 축구협회 잡지 명단: 선발, 교체 없음
MINUTE_FIX = {}
A_NO = {("2004-08-15", 87): "후안의 슛이 막힌 뒤 보로닌이 넣은 골(저장된 경기 기록의 분류가 '골문으로 간 슛')", ("2011-02-06", 81): "후안의 헤더가 골대에 맞고 나온 공을 로리아가 넣음(인테르 구단 경기 기록)",
        ("2012-03-04", 16): "후안이 크로스바를 맞힌 공을 보리니가 넣음", ("2011-05-01", 57): "페널티킥을 얻어 냄",
        ("2013-04-03", 63): "포를란의 프리킥을 파브리시우가 머리로 돌려 놓고 카이우가 넣음(아크리 축구협회 잡지 경기 기사)"}
ADD_GOALS = [("2001-07-11", "São Paulo", "47", 0, 1), ("2012-08-19", "Portuguesa", "75", 0, 0), ("2002-04-17", "Madureira", "30", 0, 1), ("2002-04-17", "Madureira", "60", 1, 2), ("2002-04-21", "América", "45", 0, 0)]
SCORER = {"Tuta": "Tuta", "Caio Canedo": "Caio"}
_R = " (Campeonato Carioca 2002 (state league); 리그 수준 추정)"
LAB_D = {
    "2017-11-23": "콜롬비아 1부 2017 1위/20팀 (Torneo Finalización 2017 1단계, 경기 날짜 직전에 끝난 단계 순위)",
    "2001-07-11": "브라질 세리에 A 2001 7위/28팀",
    "2000-10-31": "아르헨티나 1부 1999-00 1위/20팀 (추정, 가까운 반시즌 순위표)", "2000-11-08": "아르헨티나 1부 1999-00 1위/20팀 (추정, 가까운 반시즌 순위표)",
    "2001-07-28": "아르헨티나 1부 클라우수라 2001 1위/20팀", "2001-09-27": "아르헨티나 1부 아페르투라 2001 5위/20팀", "2001-10-31": "아르헨티나 1부 아페르투라 2001 10위/20팀",
    "1997-04-25": "브라질 세리에 A 1997 3위/26팀", "1997-10-07": "브라질 세리에 A 1997 14위/26팀", "2000-07-30": "브라질 세리에 A 2000 21위/25팀",
    "2002-02-09": "브라질 세리에 B 2002 21위/26팀 (1단계 표, 강등)", "2002-04-17": "브라질 5부 2002 순위 없음" + _R,
    "2002-03-17": "브라질 3부 2002 4위/4팀 (Campeonato Brasileiro Série C Group 12 (first stage), 리그 수준 추정)", "2002-04-21": "브라질 3부 2002 4위/4팀 (Campeonato Brasileiro Série C Group 12 (first stage), 리그 수준 추정)",
    "2015-03-25": "브라질 5부 2015 순위 없음 (Campeonato Gaúcho 2015 (state league); 리그 수준 추정)", "2015-05-27": "콜롬비아 1부 2015 9위/20팀 (Torneo Apertura 2015 1단계, 경기 날짜 직전에 끝난 단계 순위)",
    "2017-03-11": "브라질 4부 2017 17위/68팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)",
}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1997-04-25": 1809, "1997-10-07": 1672, "2000-07-30": 1655, "2001-07-11": 1766, "2002-02-09": 1316, "2002-03-17": 1187, "2002-04-17": 1158, "2002-04-21": 1187, "2015-03-25": 1143, "2015-05-27": 1628, "2017-03-11": 1169, "2017-11-23": 1746}
