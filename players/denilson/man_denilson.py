# 데닐손 — 손으로 정한 값. build_denilson.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
GOAL_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("BRA1", "ES1", "ES2", "FR1", "MLS", "VIE1"): return "lg"
    if c in ("PAU", "GOI", "RSP", "FRLC", "FRC"): return "dc"
    if c in ("BRC", "CDR"): return "dk" if "¼" in r else "dsf" if "준결승" in r else "dc"
    if c == "CONM": return "csaf" if "결승" in r else "csasf" if "½" in r else "csak" if "¼" in r else "csa"
    if c == "SCS": return "csasf" if "½" in r else "csak" if "8강" in r else "csa"
    return {"CMM": "csaf", "ORO": "csasf", "MERC": "csa", "SUDA": "csak" if r.startswith("3") else "csa", "UEFA": "elq" if r.startswith("64") else "elk", "USOC": "dsf", "MLSPO": "mlp"}[c]
def ko_of(g, comp): return 0 if comp == "lg" or g["date"] in TIE or g["comp"] in ("PAU", "GOI", "RSP", "MERC") or "Group" in g["round"] else 1
# 두 경기 합산: [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]. 골·도움이 있는 경기만
TIE = {"1994-11-16": [1, 1, 0, 0, 0, 0], "1994-12-02": [1, 0, 0, 0, 0, 0], "1994-12-09": [2, 1, 4, 3, 0, 0], "1997-03-11": [1, 0, 0, 0, 1, 0], "1997-04-03": [1, 0, 0, 0, 1, 0],
       "1998-04-19": [1, 1, 0, 0, 0, 0], "1998-05-10": [2, 1, 1, 2, 0, 0], "2002-10-29": [1, 0, 0, 0, 1, 1], "2008-09-17": [2, 1, 1, 3, 1, 0]}
OPP_NAME = {"Grêmio": "Grêmio Foot-Ball Porto Alegrense", "Sporting Cristal": "Club Sporting Cristal", "Corinthians": "Sport Club Corinthians Paulista", "Peñarol": "CA Peñarol", "Santos": "Santos FC", "Olimpia": "Club Olimpia", "Palmeiras": "Sociedade Esportiva Palmeiras",
 "Flamengo": "CR Flamengo", "Fluminense": "Fluminense Football Club", "Vasco da Gama": "Clube de Regatas Vasco da Gama", "Botafogo": "Botafogo de Futebol e Regatas", "Botafogo-SP": "Botafogo FC (SP)", "Cruzeiro": "Cruzeiro Esporte Clube", "Atlético Mineiro": "Clube Atlético Mineiro",
 "Atlético Paranaense": "Atlético Paranaense|Club Athletico Paranaense", "Criciúma": "Criciúma EC", "Juventude": "Esporte Clube Juventude", "Vitória": "Esporte Clube Vitória", "Vila Nova": "Vila Nova Futebol Clube (GO)", "Internacional": "Sport Club Internacional", "Goiás": "Goiás EC",
 "Bahia": "Esporte Clube Bahia", "Sport Recife": "Sport Club do Recife", "Náutico": "Clube Náutico Capibaribe", "Guarani": "Guarani Futebol Clube (SP)", "Bragantino": "CA Bragantino", "Portuguesa Santista": "AA Portuguesa (SP)", "América-SP": "América Futebol Clube (SP)",
 "Coritiba": "Coritiba Foot Ball Club", "Paraná": "Paraná Clube", "Paysandu": "Paysandu SC", "Figueirense": "Figueirense Futebol Clube", "Ipatinga": "Ipatinga FC", "Ponte Preta": "Associação Atlética Ponte Preta", "Grêmio Barueri": "Grêmio Barueri Futebol Ltda.", "São Caetano": "AD São Caetano (SP)",
 "Paulista FC": "Paulista FC (SP)", "Rio Claro": "Rio Claro Futebol Clube (SP)", "Rio Preto": "Rio Preto EC (SP)", "Atlético Goianiense": "Atlético Clube Goianiense", "Ferroviária": "AFE Ferroviária|Ferroviária", "Mogi Mirim": "Mogi Mirim EC", "Novorizontino": "Grêmio Novorizontino",
 "Juventus-SP": "CA Juventus (SP)|CA Juventus", "Rio Branco-SP": "Rio Branco EC (SP)", "São José-SP": "São José EC", "União São João": "União São João EC (SP)", "Inter de Limeira": "AA Internacional de Limeira|AA Internacional (Limeira)", "Sergipe": "CS Sergipe", "Sampaio Corrêa": "Sampaio Corrêa FC (MA)",
 "São Paulo": "São Paulo Futebol Clube", "Boca Juniors": "CA Boca Juniors", "Vélez Sarsfield": "CA Vélez Sarsfield", "Argentinos Juniors": "AA Argentinos Juniors", "Colo-Colo": "CSD Colo-Colo", "Universidad de Chile": "Club Universidad de Chile", "Matonense": "SE Matonense",
 "Celta Vigo": "Celta de Vigo", "Real Valladolid": "Real Valladolid CF", "Valladolid": "Real Valladolid CF", "Mallorca": "RCD Mallorca", "Barcelona": "FC Barcelona", "Espanyol": "RCD Espanyol Barcelona", "Deportivo La Coruña": "Deportivo de La Coruña|Deportivo A Coruña", "Sevilla": "Sevilla FC",
 "Villarreal": "Villarreal CF", "Tenerife": "CD Tenerife", "Atlético Madrid": "Atlético de Madrid", "Extremadura": "CF Extremadura", "Las Palmas": "UD Las Palmas", "Universidad Las Palmas": "Universidad de Las Palmas", "Alavés": "Deportivo Alavés", "Albacete": "Albacete Balompié", "Badajoz": "CD Badajoz (- 2012)|CD Badajoz",
 "Lleida": "UE Lleida", "Jaén": "Real Jaén CF", "Murcia": "Real Murcia CF", "Compostela": "SD Compostela", "Levante": "Levante UD", "Elche": "Elche CF", "Eibar": "SD Eibar", "Getafe": "Getafe CF", "Leganés": "CD Leganés", "Córdoba": "Córdoba CF", "Salamanca": "UD Salamanca",
 "Numancia": "CD Numancia", "Osasuna": "CA Osasuna", "Málaga": "Málaga CF", "Valencia": "Valencia CF", "Ceuta": "AD Ceuta", "Gama": "Sociedade Esportiva do Gama (DF)", "América-MG": "América Futebol Clube (MG)",
 "Vejle": "Vejle Boldklub", "Willem II": "Willem II Tilburg", "Bologna": "Bologna FC 1909", "Zimbru Chișinău": "FC Zimbru Chisinau", "Viktoria Žižkov": "FK Viktoria Zizkov", "Auxerre": "AJ Auxerre",
 "Monaco": "AS Monaco", "Metz": "FC Metz", "Nice": "OGC Nice", "Lille": "LOSC Lille", "Lens": "RC Lens", "Lyon": "Olympique Lyon", "Rennes": "Stade Rennais FC", "Sochaux": "FC Sochaux-Montbéliard", "Troyes": "ESTAC Troyes", "PSG": "Paris Saint-Germain", "Saint-Étienne": "AS Saint-Étienne",
 "Toulouse": "FC Toulouse", "Strasbourg": "RC Strasbourg Alsace", "Nancy": "AS Nancy-Lorraine", "Nantes": "FC Nantes", "Le Mans": "Le Mans Union Club 72", "Wasquehal": "Wasquehal Football", "Marseille": "Olympique Marseille",
 "DC United": "D.C. United", "Chicago Fire": "Chicago Fire FC|Chicago Fire", "Chivas USA": "CD Chivas USA", "Houston Dynamo": "Houston Dynamo FC|Houston Dynamo", "LA Galaxy": "Los Angeles Galaxy", "Kansas City Wizards": "Sporting Kansas City|Kansas City Wizards"}
NAME_D = {}
# 코파 마요르카 두 경기(1999-01-20·02-03)는 둘 중 하나만 뛴 것으로 계산되는데 어느 쪽인지 정해지지 않아 뺌. 볼로냐 2차전은 유럽 통산 9경기 역산으로 넣음
DROP_GAMES = {"1999-01-20", "1999-02-03"}
ADD_GAMES = [("1998-12-08", "UEFA", "16강 2차전", "H", "Real Betis", "Bologna", 1, 0, 90)]
ADD_GOALS = []; ADD_ASSISTS = []; NOT_PK = set(); MIN_FIX = {"1998-11-24": 90}
DROP = {("2006-04-15", "assist", "62")}   # 릴전: 그 기록이 골 넣은 선수를 잘못 적어(실제 포베르) 도움 기록도 믿을 수 없음
SC_FIX = {("2001-05-13", "71"): ("0", "1")}
def est_of(g): return "추정" in g.get("note", "")
MINUTE_FIX = {("1997-03-19", "06"): "6", ("2008-03-09", "90"): "90+1"}
FIN_FIX = {}; A_NO = {}
SCORER = {"Juninho Paulista": "Juninho", "Kleber": "Kléber"}
LAB_D = {}
TAG = {"페루 1부 1994": "Torneo Descentralizado", "브라질 세리에 B 1995": "Campeonato Brasileiro Série B 1995, 조별 탈락 팀은 승점순 추정", "브라질 세리에 B 1996": "Campeonato Brasileiro Série B 1996, 8강 탈락 팀은 승점순 추정",
       "브라질 세리에 B 1997": "Campeonato Brasileiro Série B 1997, 최종 단계 4위", "브라질 세리에 B 1998": "Campeonato Brasileiro Série B 1998, 조별 탈락 팀은 승점순 추정",
       "브라질 3부 1996": "Campeonato Brasileiro Série C 1996, 조별 탈락 팀은 승점순 추정; 리그 수준 추정", "브라질 3부 1997 2위": "Campeonato Brasileiro Série C 1997 준우승; 리그 수준 추정", "브라질 3부 1997": "Campeonato Brasileiro Série C 1997, 조별 탈락 팀은 승점순 추정; 리그 수준 추정",
       "브라질 3부 1998": "Campeonato Brasileiro Série C 1998, 탈락 단계 안에서 승점순 추정; 리그 수준 추정", "스페인 3부 2003-04": "Segunda División B Grupo IV, 리그 수준 추정", "베트남 1부 2009": "V.League 1, 리그 수준 추정"}
def relabel(l):
    if l.startswith("브라질 5부"): return l.replace("Campeonato Paulista ", "Campeonato Paulista Série A1 ")
    k = next((k for k in TAG if l.startswith((k + " ", k + "/"))), None)
    return l.split(" (")[0] + f" ({TAG[k]})" if k else l
MAN_ELO = {"1994-11-16": 1647, "1995-03-25": 1339, "1996-03-21": 1236, "1996-05-21": 1167, "1996-06-01": 1401, "1996-10-09": 1732, "1997-02-19": 1198, "1997-03-11": 1417, "1997-03-19": 1380, "1998-01-28": 1333, "1998-03-10": 1336, "1998-03-21": 1172, "1998-04-05": 1244, "1998-04-19": 1802, "1998-05-10": 1814, "2001-05-19": 1653, "2001-06-10": 1668, "2003-10-08": 1468, "2008-03-16": 1759, "2008-06-29": 1609, "2008-10-04": 1622, "2008-10-19": 1759, "2009-06-21": 1122}
# 도움을 적은 곳이 한 곳뿐인 것(릴전은 이미 뺌)
ONE = {("1994-12-09", 15), ("1999-01-03", 74), ("1999-04-18", 2), ("1999-04-18", 71), ("1999-06-13", 81), ("2000-09-23", 56), ("2000-09-23", 83), ("2001-05-19", 8), ("2001-06-10", 79), ("2002-09-01", 17),
       ("2003-02-08", 37), ("2003-03-09", 21), ("2003-10-26", 42), ("2004-05-23", 87), ("2006-02-25", 19), ("2008-07-16", 34)}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in {set(k)!r})]"
def _dg(*k): return f"GAMES[:] = [g for g in GAMES if g['date'] not in {set(k)!r}]"
_INF = ("2001-02-11", "2001-03-11", "2001-03-25", "2001-04-01", "2001-04-15", "2001-06-02")
VARIANTS = {"noone": _rm(*ONE), "lil": "EVENTS.append(dict(date='2006-04-15', opp='Lille', type='assist', minute='62', gf_before=1, ga_before=3, scorer='Julien Faubert', pk_word='0'))",
            "novil": _rm(("1999-01-03", 74)), "nomet": _rm(("2006-02-25", 19)), "norma": _rm(("2003-02-08", 37)), "nomal": _rm(("2003-03-09", 21)), "nosan": _rm(("2000-09-23", 56), ("2000-09-23", 83)), "nohue": _rm(("2001-06-10", 79)),
            "nocel": _rm(("2002-11-17", 88)), "ten51": "MINUTE_FIX[('2001-12-02', '56')] = '51'", "ten86": "MINUTE_FIX[('2001-12-02', '56')] = '86'", "cri38": "MINUTE_FIX[('1996-11-03', '58')] = '38'",
            "alb00": "[e.update(ga_before=0) for e in EVENTS if e['date'] == '2001-05-13']", "alb02": "[e.update(ga_before=2) for e in EVENTS if e['date'] == '2001-05-13']", "noinf": _dg(*_INF, "1998-11-24", "1998-12-08"),
            "nobol2": _dg("1998-12-08"), "mal": "".join(f"GAMES.append(dict(date='{d}', comp='CDR', round='16강', ha='H', team='Real Betis', opp='Mallorca', score_real_club_opp='0-1', gf=0, ga=1, min=90, goals=0, note='추정'));" for d in ("1999-01-20", "1999-02-03")) + _dg("1998-12-08")}
