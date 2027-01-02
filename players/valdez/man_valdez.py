# 넬손 발데스 — 손으로 정한 값. build_valdez.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX, GOAL_FIX, SC_FIX, MIN_FIX, NAME_D, SCORER, LAB_D, MAN_ELO = {}, {}, {}, {}, {}, {}, {}, {}
MIN_EST, DROP, DROP_GAMES, ET_D, NOT_PK = set(), set(), set(), set(), set()
ADD_GAMES, ADD_ASSISTS, ADD_GOALS = [], [], []
# 상대 Elo: 순위표 + 순위 도구로 구한 값
MAN_ELO = {"2008-08-09": 1203, "2014-03-30": 1316, "2017-02-05": 1478, "2017-03-02": 1394, "2017-05-11": 1394, "2018-07-24": 1147, "2019-03-13": 1455, "2019-04-25": 1455, "2019-09-22": 1445, "2019-11-24": 1649, "2020-01-18": 1489}
CUP = {"dk": "2004-02-03 2005-03-01 2006-01-25 2005-07-23 2013-01-15 2013-01-23", "dsf": "2004-03-16 2005-04-19 2004-07-29 2005-07-27 2012-04-11 2014-04-02 2014-04-16",
       "df": "2004-05-29 2004-08-02 2008-04-19 2012-05-09 2012-07-14", "cl16": "2005-02-23 2005-03-08 2006-02-22 2006-03-07 2013-02-12 2013-03-06 2014-02-25 2014-03-19",
       "elk": "2012-02-14 2012-02-23", "ccck": "2016-02-23 2016-03-02", "mlp": "2020-12-22", "mlpsf": "2016-11-22 2016-11-27", "mlpf": "2016-12-10", "libk": "2019-08-22 2019-08-29"}
CUPD = {d: k for k, v in CUP.items() for d in v.split()}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in CUPD: return CUPD[d]
    return {"L1": "lg", "ES1": "lg", "RU1": "lg", "UAE1": "lg", "GR1": "lg", "MLS1": "lg", "PR1": "lg", "CL": "clg", "EL": "elg", "UEFA": "elq", "POUS": "mlp", "CCL": "ccc", "CS": "csa", "CLI": "lib",
            "DFB": "dc", "CDR": "dc", "UAELC": "dc", "UAEPC": "dc", "USOC": "dc", "PRC": "dc"}[c]
# 단판 1, 리그식·두 경기 합산 0. UAE 리그컵은 조별리그
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg", "ccc", "lib", "csa") or g["comp"] == "UAELC" or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2008-10-02": [2, 0, 0, 2, 1, 1], "2012-10-30": [1, 0, 0, 0, 1, 1], "2012-11-28": [2, 1, 2, 0, 1, 1], "2016-10-30": [1, 1, 0, 0, 1, 1], "2016-11-27": [2, 0, 2, 1, 1, 1],
       "2017-03-02": [1, 1, 0, 0, 1, 0], "2017-05-11": [2, 0, 1, 1, 1, 0], "2019-08-29": [2, 1, 0, 2, 1, 0]}
# 1차전: [우리, 상대, 0, 2차전 우리, 2차전 상대, 0]. 승부차기: [우리, 상대, 이기면 1·지면 -1]
FIN_FIX = {"2008-10-02": [2, 0, -1], "2012-10-30": [2, 0, 0, 3, 1, 0], "2016-10-30": [3, 0, 0, 1, 2, 0], "2017-03-02": [1, 1, 0, 2, 1, 0], "2016-06-28": [1, 1, 1]}
# 골 시각: 발렌시아 경기 기록 누리집의 시간표·글("minuto 93")
MINUTE_FIX = {("2012-12-21", "89"): "90+4", ("2013-02-09", "89"): "90+3", ("2010-12-12", "67"): "66"}
OPP_NAME = {"1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln", "1. FC Nürnberg": "1.FC Nuremberg", "1. FSV Mainz 05": "1.FSV Mainz 05", "1899 Hoffenheim": "TSG 1899 Hoffenheim",
 "Bayern Munich": "FC Bayern Munich", "Bayern München II": "FC Bayern Munich II", "Eintracht Trier": "SV Eintracht Trier 05", "Energie Cottbus": "FC Energie Cottbus", "Hansa Rostock": "FC Hansa Rostock", "SpVgg Weiden": "SpVgg SV Weiden",
 "BFC Viktoria 1889": "BFC Viktoria 89", "Atlético Madrid": "Atlético de Madrid", "Real Racing Club": "Racing Santander", "Real Sporting de Gijón": "Sporting Gijón",
 "Dynamo Moscow": "Dynamo Moscow|Dinamo Moscow", "Lokomotiv Moscow": "Lokomotiv Moscow|Lokomotiv Moskau", "Alania Vladikavkaz": "Alania Vladikavkaz|Spartak Vladikavkaz",
 "Panathinaikos FC": "Panathinaikos", "A.G.S Asteras Tripolis": "Asteras Tripolis", "AO Platanias": "Platanias Chania", "Apollon Smyrnis": "Apollon Smyrni", "Aris Thessalonikis": "Aris Thessaloniki", "GS Ergotelis": "Ergotelis FC",
 "Panetolikos Agrinio": "Panetolikos", "Panthrakikos Komotini": "Panthrakikos",
 "Al Ahli FC": "Al-Ahli Dubai Club", "Al Ain FC": "Al-Ain FC", "Al Dhafra SCC": "Al-Dhafra FC", "Al Nasr CSC": "Al-Nasr SC (UAE)", "Al Shaab CSC": "Al-Shaab CSC", "Al Wahda FC": "Al-Wahda FC", "Al Wasl SC": "Al-Wasl SC",
 "Emirates CSC": "Emirates Club", "Sharjah SCC": "Sharjah FC", "Chicago Fire SC": "Chicago Fire|Chicago Fire FC", "Colorado Rapids SC": "Colorado Rapids", "Columbus Crew SC": "Columbus Crew SC|Columbus Crew",
 "Houston Dynamo": "Houston Dynamo|Houston Dynamo FC", "Montreal Impact FC": "CF Montréal|Montreal Impact",
 "CD Capiatá": "Deportivo Capiatá", "CS Luqueño": "Sportivo Luqueño", "CS San Lorenzo": "Club Sportivo San Lorenzo", "CS Trinidense": "Club Sportivo Trinidense", "Club 12 de Octubre": "Club 12 de Octubre de Itauguá",
 "Club General Díaz": "Club General Díaz de Luque", "Club Libertad": "Club Libertad Asunción", "Club River Plate": "River Plate Asunción", "Club Nacional": "Club Nacional Asunción", "Cristóbal Colón (JAS)": "Club Cristóbal Colón (JAS)",
 "CA Mineiro": "Clube Atlético Mineiro", "CDP Junior FC": "Junior FC", "Barcelona SC": "Barcelona SC Guayaquil", "Club Universitario de Deportes": "Universitario de Deportes", "Club Nacional de Football": "Club Nacional",
 "Defensor SC": "Defensor Sporting Club", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "SE Palmeiras": "Sociedade Esportiva Palmeiras"}
def relabel(l): return l
# 뺀 도움 (날짜, 분) → 까닭
PK_EARN = "본인이 얻은 PK를 동료가 넣은 골"; OPPT = "상대가 쳐내거나 걷어내려다 굴절된 공"
A_NO = {("2004-09-18", 20): PK_EARN, ("2006-11-10", 85): PK_EARN, ("2008-09-24", 7): PK_EARN, ("2009-03-21", 64): PK_EARN, ("2010-02-26", 47): PK_EARN,
        ("2009-11-08", 54): "골키퍼가 놓친 자기 슛의 리바운드", ("2010-12-12", 71): OPPT, ("2006-11-10", 7): OPPT, ("2019-10-05", 5): OPPT,
        ("2005-11-02", 24): "굴절된 크로스(누구에게 맞았는지 모름)", ("2018-09-23", 85): "2014년 8월 이후, 적은 곳이 한 곳뿐"}
# 2014년 8월 전, 도움을 적은 곳이 한 계열뿐(넣음)
ONE = [("2003-11-08", 79), ("2004-11-02", 90), ("2005-03-01", 9), ("2005-05-14", 92), ("2005-10-15", 79), ("2005-11-19", 43), ("2009-03-14", 27), ("2009-03-14", 65)]
# 반대로 했을 때의 값을 재는 용도(환경 변수 VARIANT)
def _keep(*k): return f"for _k in {list(k)!r}: A_NO.pop(tuple(_k))"
def _drop(*k): return f"_S = {set(k)!r}\nEVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], mins(e['minute'])[0]) in _S)]"
VARIANTS = {"noone": _drop(*ONE), "udi24": _keep(("2005-11-02", 24)), "nohajnal": _drop(("2008-10-02", 92)), "noolimpia": _drop(("2019-11-24", 52)), "churin": _keep(("2018-09-23", 85)),
 "noand": _drop(("2004-11-02", 90)), "nobayern": _drop(("2008-08-23", 8)), "getafe89": "MINUTE_FIX.pop(('2012-12-21', '89'))", "celta89": "MINUTE_FIX.pop(('2013-02-09', '89'))", "bilbao92": "MINUTE_FIX[('2012-10-20', '88')] = '90+2'",
 "paok": "EVENTS.append({'date': '2011-09-29', 'opp': 'PAOK Thessaloniki', 'type': 'goal', 'minute': '52', 'minute_fixed': '52', 'gf_before': 0, 'ga_before': 1, 'scorer': 'Nelson Valdez', 'pk_word': 0}); next(g for g in GAMES if g['date'] == '2011-09-29')['goals'] = 1",
 "luque5": _keep(("2019-10-05", 5)), "malaga71": _keep(("2010-12-12", 71), ("2010-12-12", 70)),
 "novanc": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2015-09-23']; next(g for g in GAMES if g['date'] == '2015-09-23')['goals'] = 0",
 "noprc": "GAMES[:] = [g for g in GAMES if g['comp'] != 'PRC']; EVENTS[:] = [e for e in EVENTS if e['date'] != '2018-07-24']"}
