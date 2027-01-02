# 마리우 자르데우 — 손으로 정한 값. build_jardel.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"1995-08-09": "1995-08-10"}   # 에멜레크 원정: 구단 자료 08-10이 다수
COMP_D = {}
for _c, _ds in {
 "lib": "1995-02-21 1995-03-14 1995-03-17 1995-03-22 1995-03-31",
 "libk": "1995-04-25 1995-05-03 1995-07-26 1995-08-02 1996-05-01 1996-05-08 1996-05-15 1996-05-24 2006-02-01", "libsf": "1995-08-10 1995-08-16 1996-06-04 1996-06-12", "libf": "1995-08-23 1995-08-30",
 "csa": "1995-09-20 1995-10-05", "csak": "1995-10-26 1995-11-02",
 "dk": "1995-05-05 1995-05-12 1996-05-03 1996-05-10 1998-02-04 2000-02-09 2001-01-31 2002-01-09 2003-03-09 2003-12-16",
 "dsf": "1994-07-24 1994-08-03 1995-05-23 1995-05-31 1996-05-29 1996-06-07 1997-04-30 2000-04-12 2001-02-07 2002-02-06",
 "df": "1995-06-14 1995-06-21 1998-05-24 2000-05-21 2000-05-25 2002-05-12",
 "clq": "2000-08-09 2000-08-22", "clk": "1997-03-05 1997-03-19 2000-04-04 2000-04-19 2001-04-03 2001-04-18",
 "elq": "2001-09-20 2001-09-27", "elg": "2001-10-18 2001-11-01", "elk": "2001-11-22 2001-12-06"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"PO1": "lg", "TR1": "lg", "GB1": "lg", "IT1": "lg", "BRA1": "lg", "BRA2": "lg", "ARG1": "lg", "AUS1": "lg", "ZYP1": "lg", "BU1": "lg",
            "CARI": "dc", "CAGA": "dc", "CAGO": "dc", "BRC": "dc", "POPO": "dc", "CGB": "dc", "FAC": "dc", "CL": "clg", "IHC": "cwc", "RECO": "df", "POSU": "df", "USC": "df"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "lib") or g["comp"] in ("CARI", "CAGA", "CAGO") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1995-02-14": [1, 0, 0, 0, 1, 0], "1995-05-12": [2, 1, 1, 1, 1, 0], "1995-05-23": [1, 0, 0, 0, 1, 0], "1995-05-31": [2, 1, 1, 2, 1, 0],
 "1996-05-29": [1, 0, 0, 0, 1, 0], "1996-06-07": [2, 1, 1, 3, 1, 0],
 "1995-04-25": [1, 0, 0, 0, 0, 0], "1995-05-03": [2, 1, 3, 0, 0, 0], "1995-07-26": [1, 1, 0, 0, 0, 0], "1995-08-02": [2, 0, 5, 0, 0, 0],
 "1995-08-16": [2, 1, 0, 0, 0, 0], "1995-08-23": [1, 1, 0, 0, 0, 0], "1995-09-20": [1, 1, 0, 0, 0, 0], "1995-10-05": [2, 0, 3, 1, 0, 0], "1995-10-26": [1, 1, 0, 0, 0, 0],
 "1996-05-01": [1, 0, 0, 0, 0, 0], "1996-05-15": [1, 0, 0, 0, 0, 0], "1996-06-12": [2, 0, 1, 0, 0, 0],
 "1999-08-15": [2, 1, 2, 1, 1, 1], "2000-04-04": [1, 1, 0, 0, 1, 1], "2000-04-19": [2, 0, 1, 1, 1, 1],
 "2000-08-09": [1, 0, 0, 0, 1, 1], "2000-08-22": [2, 1, 2, 1, 1, 1], "2001-04-03": [1, 1, 0, 0, 1, 1],
 "2001-09-20": [1, 0, 0, 0, 1, 1], "2001-09-27": [2, 1, 3, 0, 1, 1], "2001-10-18": [1, 0, 0, 0, 1, 1], "2001-11-01": [2, 1, 1, 0, 1, 1], "2001-12-06": [2, 1, 0, 2, 1, 1]}
OPP_NAME = {"Olaria": "Olaria AC", "Itaperuna": "Itaperuna EC (RJ)", "Americano": "Americano FC (RJ)", "Flamengo": "CR Flamengo", "Fluminense": "Fluminense Football Club", "Grêmio": "Grêmio Foot-Ball Porto Alegrense",
 "Cruzeiro": "Cruzeiro Esporte Clube", "Remo": "Clube do Remo", "Paraná": "Paraná Clube", "Brasil de Farroupilha": "SE Brasil (Farroupilha)", "Palmeiras": "Sociedade Esportiva Palmeiras",
 "Brasil de Pelotas": "GE Brasil (Pelotas)", "Emelec": "CS Emelec", "El Nacional": "CD El Nacional", "Guarani de Venâncio Aires": "Guarani FC (Venâncio Aires)", "Olimpia": "Club Olimpia", "Santa Cruz": "FC Santa Cruz",
 "São Paulo": "São Paulo Futebol Clube", "Veranópolis": "Veranópolis EC", "Corinthians": "Sport Club Corinthians Paulista", "Caxias": "SER Caxias do Sul (RS)", "Internacional": "Sport Club Internacional",
 "Botafogo": "Botafogo de Futebol e Regatas", "Racing Club": "Racing Club", "Bragantino": "CA Bragantino|Red Bull Bragantino", "Bahia": "Esporte Clube Bahia", "River Plate": "CA River Plate", "Sport": "Sport Club do Recife",
 "Vasco da Gama": "Clube de Regatas Vasco da Gama", "Criciúma": "Criciúma EC", "Ajax": "Ajax Amsterdam", "Athletico Paranaense": "Club Athletico Paranaense", "Independiente": "CA Independiente", "Juventude": "Esporte Clube Juventude",
 "Santo Ângelo": "AER Santo Ângelo", "América de Cali": "CD América de Cali",
 "Vitória de Setúbal": "Vitória Setúbal FC", "União de Leiria": "UD Leiria", "Chaves": "GD Chaves", "Benfica": "SL Benfica", "Salgueiros": "SC Salgueiros", "Estrela da Amadora": "CF Estrela Amadora|Clube Futebol Estrela da Amadora",
 "Boavista": "Boavista FC", "Espinho": "SC Espinho", "Farense": "SC Farense", "Rio Ave": "Rio Ave FC", "Marítimo": "CS Marítimo", "Leça": "Leça FC", "Belenenses": "CF Os Belenenses", "Vitória de Guimarães": "Vitória Guimarães SC",
 "Braga": "SC Braga", "Gil Vicente": "Gil Vicente FC", "Varzim": "Varzim SC", "Campomaiorense": "SC Campomaiorense", "Académica": "Académica Coimbra", "Olympiacos": "Olympiacos Piraeus", "Juventude Évora": "Juventude Évora SC",
 "Beira-Mar": "SC Beira-Mar", "Alverca": "FC Alverca", "Croatia Zagreb": "GNK Dinamo Zagreb", "Sparta Prague": "AC Sparta Praha", "Santa Clara": "CD Santa Clara", "Fafe": "AD Fafe", "Bayern München": "FC Bayern Munich",
 "St. Gallen": "FC St. Gallen 1879", "Sturm Graz": "SK Sturm Graz", "Gençlerbirliği SK": "Genclerbirligi Ankara", "Gençlerbirliği": "Genclerbirligi Ankara", "İstanbulspor": "Istanbulspor", "Yimpaş Yozgatspor AŞ": "Yimpaş Yozgatspor",
 "Çaykur Rizespor": "Caykur Rizespor", "Fenerbahçe": "Fenerbahce", "Deportivo La Coruña": "Deportivo de La Coruña", "Paços de Ferreira": "FC Paços de Ferreira", "Vilanovense": "Vilanovense FC", "Leixões": "Leixões SC",
 "Porto": "FC Porto", "Moreirense": "Moreirense FC", "Wolverhampton Wanderers": "Wolverhampton Wanderers", "Portsmouth": "Portsmouth FC", "Walsall": "Walsall FC", "Gillingham": "Gillingham FC", "Southampton": "Southampton FC",
 "Liverpool": "Liverpool FC", "Fulham": "Fulham FC", "Tranmere Rovers": "Tranmere Rovers", "Desportivo das Aves": "Desportivo Aves|Desportivo Aves (- 2020)|CD Aves", "Naval 1º de Maio": "Naval 1º de Maio|Associação Naval 1893", "Nacional": "CD Nacional"}
NAME_D = {"1995-08-23": "Atlético Nacional", "1995-08-30": "Atlético Nacional"}
SUB, OFF = 33, 73   # 시각을 모르는 교체 투입·선발 뒤 교체: 자르데우의 시각이 있는 교체 투입 34경기 평균 33분, 선발 뒤 교체 66경기 평균 73분
# (날짜, 대회, 라운드, 홈·원정, 팀, 상대, 득점, 실점, 분, 추정 여부)
ADD_GAMES = [
 ("1992-11-01", "CARI", "", "H", "Vasco da Gama", "Americano", 0, 0, SUB, 1),
 ("1996-12-08", "POPO", "", "A", "FC Porto", "Gil Vicente", 1, 0, 113, 0), ("1997-02-11", "POPO", "", "H", "FC Porto", "Varzim", 4, 0, 25, 0), ("1997-04-30", "POPO", "", "A", "FC Porto", "Benfica", 0, 2, 61, 0),
 ("1997-10-26", "POPO", "", "H", "FC Porto", "AD Valonguense", 8, 0, 54, 0), ("1998-02-04", "POPO", "", "A", "FC Porto", "SC Freamunde", 4, 0, 45, 0),
 ("2004-08-15", "ARG1", "", "H", "Newell's Old Boys", "CA Vélez Sarsfield", 0, 1, 81, 0), ("2004-08-25", "ARG1", "", "H", "Newell's Old Boys", "CA Huracán (Tres Arroyos)", 1, 0, 22, 0), ("2004-09-12", "ARG1", "", "H", "Newell's Old Boys", "CA Banfield", 1, 1, 26, 0),
 ("2005-10-16", "BRA1", "", "A", "Goiás", "Santos FC", 1, 1, SUB, 1), ("2005-10-29", "BRA1", "", "A", "Goiás", "Fortaleza Esporte Clube", 1, 1, SUB, 1), ("2005-11-02", "BRA1", "", "H", "Goiás", "Fluminense Football Club", 1, 2, SUB, 1), ("2005-11-16", "BRA1", "", "H", "Goiás", "São Paulo Futebol Clube", 3, 0, SUB, 1),
 ("2006-01-08", "CAGO", "", "A", "Goiás", "Vila Nova Futebol Clube (GO)", 0, 3, OFF, 1), ("2006-02-01", "CLI", "", "H", "Goiás", "Deportivo Cuenca", 3, 0, SUB, 1),
 ("2007-01-07", "POPO", "", "H", "SC Beira-Mar", "SC Santana", 6, 0, 90, 1),
 ("2007-03-17", "ZYP1", "", "H", "Anorthosis", "AEP Paphos", 4, 0, 90, 1),
] + [(d, "AUS1", "", ha, "Newcastle Jets", o, a, b, m, 0) for d, o, ha, a, b, m in [
 ("2007-09-15", "Adelaide United", "H", 1, 0, 20), ("2007-09-21", "Melbourne Victory", "H", 2, 2, 11), ("2007-09-29", "Sydney FC", "A", 0, 1, 90), ("2007-10-07", "Central Coast Mariners", "A", 1, 1, 19), ("2007-10-14", "Wellington Phoenix", "H", 2, 1, 6), ("2007-10-19", "Brisbane Roar", "H", 1, 1, 15),
 ("2007-11-03", "Sydney FC", "H", 0, 1, 18), ("2007-11-09", "Perth Glory", "H", 1, 4, 57), ("2007-11-25", "Central Coast Mariners", "H", 0, 0, 58), ("2007-11-30", "Brisbane Roar", "A", 1, 0, 45), ("2007-12-07", "Sydney FC", "A", 0, 1, 8)]
] + [(d, "BRA2", "", ha, "Criciúma", o, a, b, m, 0) for d, o, ha, a, b, m in [
 ("2008-08-05", "Marília AC (SP)", "H", 3, 2, 45), ("2008-08-08", "SE do Gama (DF)", "A", 0, 2, 45), ("2008-08-16", "Associação Atlética Ponte Preta", "H", 0, 3, 45), ("2008-08-23", "América FC (RN)", "A", 0, 1, 45), ("2008-08-26", "Esporte Clube Juventude", "H", 0, 1, 90), ("2008-08-29", "AD São Caetano (SP)", "A", 0, 0, 45),
 ("2008-09-05", "Clube de Regatas Brasil (AL)", "H", 3, 0, 90), ("2008-09-13", "Esporte Clube Bahia", "A", 0, 2, 69), ("2008-09-16", "ABC FC (RN)", "H", 2, 0, 85), ("2008-09-20", "Fortaleza Esporte Clube", "A", 1, 2, 70), ("2008-09-23", "Vila Nova Futebol Clube (GO)", "H", 1, 1, 84), ("2008-09-26", "Paraná Clube", "A", 1, 3, 75),
 ("2008-10-04", "Ceará Sporting Club", "H", 2, 0, 72), ("2008-10-10", "Avaí Futebol Clube", "A", 0, 3, 45), ("2008-10-17", "Red Bull Bragantino|CA Bragantino", "H", 1, 0, 85), ("2008-11-08", "Sport Club Corinthians Paulista", "H", 0, 2, 45)]
] + [(d, "BU1", "", ha, "Cherno More", o, a, b, m, 0) for d, o, ha, a, b, m in [
 ("2010-08-07", "Lokomotiv Plovdiv", "A", 0, 2, 8), ("2010-08-14", "Akademik Sofia", "H", 1, 0, 26), ("2010-09-20", "Levski Sofia", "H", 2, 3, 20), ("2010-10-31", "Lokomotiv Sofia", "H", 1, 0, 28), ("2010-11-07", "Kaliakra Kavarna", "A", 0, 4, 45), ("2010-11-14", "Minyor Pernik", "H", 3, 0, 16)]]
ADD_GOALS = [("1997-10-26", "26", 1, 0, "PK"), ("1997-10-26", "35", 2, 0, ""), ("2005-11-16", "76", 2, 0, ""), ("2007-01-07", "84", 5, 0, ""), ("2007-03-17", "45", 1, 0, ""),
 ("2008-08-05", "68", 1, 2, ""), ("2008-09-05", "22", 0, 0, ""), ("2008-09-20", "50", 0, 2, ""), ("2008-10-17", "81", 0, 0, ""), ("2010-10-31", "66", 0, 0, "")]
ADD_ASSISTS = [("2001-10-01", "34", 0, 0, "João Pinto"), ("2001-10-18", "53", 0, 0, "Marius Niculae")]
PK_NO = {("2001-10-13", "54")}   # 원자료 표시는 PK지만 주앙 핀투 크로스를 머리로 넣은 골
# 시각이 없던 골: (분, 골 전 우리, 골 전 상대, 추정 여부)
GOAL_EST = {"1992-11-08": [("83", 0, 0, 0)], "1993-05-02": [("36", 1, 1, 1), ("54", 2, 1, 1), ("72", 3, 2, 1)], "1994-02-10": [("60", 1, 1, 1)], "1994-05-01": [("45", 0, 0, 1)],
 "1994-08-31": [("45", 0, 0, 1)], "1994-09-04": [("45", 0, 0, 1)], "1994-11-28": [("45", 0, 0, 1)], "1995-02-23": [("30", 0, 0, 1), ("60", 2, 1, 1)], "1995-04-12": [("30", 0, 0, 1), ("60", 2, 0, 1)],
 "1995-04-29": [("45", 1, 1, 1)], "1995-05-20": [("30", 0, 0, 1), ("60", 2, 0, 1)], "1995-06-08": [("45", 0, 0, 1)], "1995-06-24": [("30", 0, 0, 1), ("60", 2, 1, 1)], "1995-06-28": [("60", 1, 0, 1)], "1995-07-01": [("45", 2, 0, 1)],
 "1995-09-21": [("36", 0, 2, 0), ("86", 1, 2, 0)], "1995-09-28": [("32", 1, 0, 0)], "1995-11-05": [("85", 1, 0, 0)], "1995-11-11": [("72", 1, 1, 0)], "1996-06-07": [("61", 0, 1, 0)],
 "1996-06-23": [("58", 1, 0, 0), ("81", 2, 0, 0)], "1996-06-30": [("47", 1, 0, 0), ("52", 2, 0, 0), ("73", 3, 0, 0)]}
MIN_FIX = {"1992-11-08": SUB, "1994-08-03": OFF, "1995-03-28": OFF, "1995-03-31": OFF, "1995-04-18": 65, "1995-04-25": OFF, "1995-05-12": 84, "1995-05-31": 79, "1995-06-24": OFF, "1995-07-26": 86, "1995-08-02": OFF, "1995-08-30": 74,
 "1995-09-16": 28, "1995-11-28": 83, "1996-03-17": 22, "1996-04-07": OFF, "1996-05-08": 88, "1996-05-10": OFF, "1996-05-12": 45, "2004-01-13": OFF,
 "1997-03-09": 52, "1997-09-10": 90, "1997-12-17": 45, "2000-01-12": 90, "2000-02-09": 72, "2000-04-12": 90, "2000-08-25": 102}
MIN_EST = set("1992-11-08 1994-08-03 1995-03-28 1995-03-31 1995-04-18 1995-04-25 1995-05-12 1995-05-31 1995-06-24 1995-07-26 1995-08-02 1995-08-30 1995-11-28 1996-03-17 1996-04-07 1996-05-10 2004-01-13".split())
# (날짜, 원자료 분) → 쓸 분
MINUTE_FIX = {("1995-09-16", "90+?"): "90+2", ("1999-09-28", "24"): "23", ("2000-02-09", "78"): "70", ("2000-08-25", "103"): "102", ("2001-12-09", "19"): "20", ("2001-12-09", "28"): "29", ("2003-02-02", "33"): "34"}
GB_FIX = {("1996-05-01", "71"): (0, 1), ("2001-11-17", "45"): (0, 0), ("2001-11-17", "83"): (1, 1), ("2001-11-17", "89"): (2, 1)}
FIN_FIX = {"2001-02-07": [4, 4, -1]}
A_NO = {}
SCORER = {"Zlatko Zahovič": "Zlatko Zahovic", "Marius Niculae": "Marius Niculae"}
_G95 = "브라질 5부 1995 순위 없음 (Campeonato Gaúcho 1995 (state league); 리그 수준 추정)"
_CR = "브라질 5부 %s 순위 없음 (Campeonato Carioca %s (state league); 리그 수준 추정)"
LAB_D = {"1992-11-08": _CR % (1992, 1992), "1993-05-02": _CR % (1993, 1993), "1994-02-10": _CR % (1994, 1994),
 "1995-02-14": "브라질 세리에 B 1995 10위/24팀 (Campeonato Brasileiro Série B 1995, 단계 합산 최종 순위)", **{d: _G95 for d in "1995-02-17 1995-04-05 1995-04-12 1995-04-29 1995-05-20 1995-06-08 1995-07-01".split()},
 "1995-02-23": "브라질 3부 1995 12위/107팀 (Campeonato Brasileiro Série C 1995, 16강 탈락; 리그 수준 추정)", "1995-06-24": "브라질 3부 1995 11위/107팀 (Campeonato Brasileiro Série C 1995, 16강 탈락; 리그 수준 추정)",
 "1995-04-25": "파라과이 1부 1995 1위/13팀 (Paraguayan Primera División, 1·2단계 합산 순위)", "1995-05-03": "파라과이 1부 1995 1위/13팀 (Paraguayan Primera División, 1·2단계 합산 순위)",
 "1995-09-20": "아르헨티나 1부 아페르투라 1995 2위/20팀", "1995-10-05": "아르헨티나 1부 아페르투라 1995 2위/20팀", "1995-10-26": "아르헨티나 1부 아페르투라 1995 7위/20팀",
 "1996-05-12": "브라질 5부 1996 순위 없음 (Campeonato Gaúcho 1996 (state league); 리그 수준 추정)", "1996-05-15": "브라질 세리에 A 1996 12위/24팀",
 "1997-10-26": "포르투갈 4부 1997-98 순위 없음 (Terceira Divisão, 리그 수준 추정)", "1997-12-17": "포르투갈 3부 1997-98 순위 없음 (Segunda Divisão B Zona Sul, 리그 수준 추정)",
 "2001-11-17": "포르투갈 3부 2001-02 10위/20팀 (Segunda Divisão B Zona Norte, 리그 수준 추정)", "2002-05-12": "포르투갈 3부 2001-02 2위/20팀 (Segunda Divisão B Zona Norte, 리그 수준 추정)",
 "2005-11-16": "브라질 세리에 A 2005 11위/22팀", "2007-01-07": "포르투갈 4부 2006-07 순위 없음 (Terceira Divisão, 리그 수준 추정)", "2007-03-17": "키프로스 1부 2006-07 14위/14팀 (Cypriot First Division, 리그 수준 추정)",
 "2008-08-05": "브라질 세리에 B 2008 17위/20팀", "2008-09-05": "브라질 세리에 B 2008 20위/20팀", "2008-09-20": "브라질 세리에 B 2008 16위/20팀", "2008-10-17": "브라질 세리에 B 2008 7위/20팀", "2010-10-31": "불가리아 1부 2010-11 4위/16팀"}
MAN_ELO = {'1992-11-08': 1157, '1993-05-02': 1160, '1994-02-10': 1161, '1994-05-01': 1671, '1994-08-31': 1617, '1994-09-04': 1618, '1994-11-28': 1651, '1995-02-14': 1376, '1995-02-17': 1171, '1995-02-23': 1330, '1995-04-05': 1171, '1995-04-12': 1171, '1995-04-25': 1714, '1995-04-29': 1171, '1995-05-03': 1714, '1995-05-20': 1171, '1995-05-23': 1657, '1995-05-31': 1657, '1995-06-08': 1171, '1995-06-24': 1334, '1995-06-28': 1747, '1995-07-01': 1171, '1995-08-23': 1756, '1995-09-16': 1814, '1995-09-20': 1782, '1995-09-21': 1657, '1995-09-28': 1773, '1995-10-05': 1782, '1995-10-26': 1731, '1995-10-31': 1747, '1996-05-12': 1167, '1996-05-15': 1697, '1996-10-27': 1433, '1996-11-03': 1527, '1996-11-16': 1479, '1997-02-15': 1539, '1997-04-06': 1433, '1997-04-20': 1479, '1997-09-13': 1552, '1997-09-22': 1450, '1997-09-27': 1489, '1997-10-06': 1473, '1997-10-26': 880, '1997-12-01': 1467, '1997-12-05': 1432, '1997-12-17': 1091, '1997-12-22': 1614, '1998-02-15': 1450, '1998-04-11': 1432, '1998-05-17': 1597, '1998-10-04': 1452, '1998-10-21': 1658, '1998-11-04': 1658, '1998-11-14': 1469, '1998-11-30': 1569, '1998-12-19': 1675, '1999-01-04': 1516, '1999-02-21': 1452, '1999-05-02': 1569, '1999-05-30': 1516, '1999-08-15': 1462, '1999-08-21': 1596, '1999-09-11': 1516, '1999-12-20': 1435, '2000-01-08': 1536, '2000-01-12': 1516, '2000-01-17': 1593, '2000-02-05': 1516, '2000-02-09': 1095, '2000-03-11': 1552, '2000-04-29': 1435, '2000-05-07': 1536, '2000-08-19': 1319, '2000-09-06': 1485, '2000-09-09': 1541, '2000-09-15': 1492, '2000-10-14': 1351, '2000-12-10': 1687, '2001-02-10': 1485, '2001-09-20': 1496, '2001-09-27': 1496, '2001-11-17': 1131, '2002-05-12': 1224, '2007-01-07': 910, '2007-03-17': 1326, '2008-08-05': 1302, '2008-09-05': 1212, '2008-09-20': 1315, '2008-10-17': 1359, '2010-10-31': 1416}
ONE = [("2001-10-01", "34"), ("2001-10-18", "53"), ("1996-05-26", "63"), ("1998-10-21", "75"), ("2000-01-12", "88"), ("2001-11-05", "76"), ("2002-01-09", "76"), ("2002-02-06", "65"), ("2003-02-24", "62")]
def _drop(f):
    GAMES[:] = [g for g in GAMES if not f(g)]; ds = {g["date"] for g in GAMES}; EVENTS[:] = [e for e in EVENTS if e["date"] in ds]
_noest = lambda e: (e["date"], str(e["minute"])) not in {(d, v[0]) for d, L in GOAL_EST.items() for v in L if v[3]} and (e["date"], e["minute"]) != ("2007-03-17", "45")
_ST = lambda g: g["comp"] in ("CARI", "CAGA", "CAGO")
VARIANTS = {
 "noest": "EVENTS[:] = [e for e in EVENTS if _noest(e)]",
 **{f"one{i}": f"EVENTS[:] = [e for e in EVENTS if e['type'] == 'goal' or (e['date'], e['minute']) != {x!r}]" for i, x in enumerate(ONE)},
 "psu3": "g = next(g for g in GAMES if g['date'] == '1999-08-15'); g['goals'] = 3; EVENTS[:] = [e for e in EVENTS if e['date'] != '1999-08-15'] + [dict(date='1999-08-15', type='goal', minute=m, minute_fixed=m, gf_before=a, ga_before=b, scorer='Jardel', pk_word='') for m, a, b in (('5', 0, 0), ('83', 1, 1), ('86', 2, 1))]",
 "xiano": "_drop(lambda g: g['date'] == '2007-03-17')", "xvas83": "_drop(lambda g: g['date'] == '1992-11-08')",
 "noone": "EVENTS[:] = [e for e in EVENTS if e['type'] == 'goal' or (e['date'], e['minute']) not in ONE]",
 "old": "EVENTS[:] = [e for e in EVENTS if e['type'] == 'goal' or (e['date'], e['minute']) not in ONE[:2]]",
 "cru": "EVENTS.append(dict(date='1995-09-28', type='assist', minute='20', minute_fixed='20', gf_before=0, ga_before=0, scorer='Paulo Nunes'))",
 "nostate": "_drop(_ST)", "nobr": "_drop(lambda g: g['date'] < '1996-07-20')", "nobrstate": "_drop(lambda g: g['date'] < '1995-01-15')",
 "nac": "GAMES.append(dict(date='1995-04-07', comp='CLI', round='', ha='H', team='Grêmio', opp='El Nacional', score_real_club_opp='2-0', gf=2, ga=0, min=90, goals=1, est=1)); COMP_D['1995-04-07'] = 'lib'; MAN_ELO['1995-04-07'] = 1583; RANKS['1995-04-07'] = '에콰도르 1부 1995 6위/12팀 (Ecuadorian Serie A, 연간 합산 순위)'; EVENTS.append(dict(date='1995-04-07', type='goal', minute='71', minute_fixed='71', gf_before=0, ga_before=0, scorer='Jardel', pk_word=''))",
 "br55": "EVENTS.append(dict(date='2000-02-05', type='goal', minute='55', minute_fixed='55', gf_before=1, ga_before=0, scorer='Jardel', pk_word='')); next(g for g in GAMES if g['date'] == '2000-02-05')['goals'] = 2",
 "cdb94": "GAMES.extend([dict(date='1994-05-27', comp='BRC', round='', ha='H', team='Vasco da Gama', opp='Santa Cruz FC (PE)', score_real_club_opp='3-1', gf=3, ga=1, min=90, goals=2), dict(date='1994-06-19', comp='BRC', round='', ha='A', team='Vasco da Gama', opp='Clube Atlético Mineiro', score_real_club_opp='4-3', gf=4, ga=3, min=90, goals=1)]); COMP_D['1994-06-19'] = 'dk'; MAN_ELO['1994-05-27'] = 1380; MAN_ELO['1994-06-19'] = 1800; TIE['1994-05-27'] = [2, 1, 0, 1, 1, 0]; TIE['1994-06-19'] = [2, 0, 3, 1, 1, 0]; RANKS['1994-05-27'] = '브라질 세리에 B 1994 12위/24팀 (추정)'; RANKS['1994-06-19'] = '브라질 세리에 A 1994 4위/24팀'; EVENTS.extend([dict(date=d, type='goal', minute=m, minute_fixed=m, gf_before=a, ga_before=b, scorer='Jardel', pk_word='') for d, m, a, b in [('1994-05-27', '26', 0, 0), ('1994-05-27', '55', 2, 1), ('1994-06-19', '45', 1, 2)]])",
}
