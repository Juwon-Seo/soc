# 알바로 레코바 — 손으로 정한 값. build_recoba.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX, GOAL_FIX, SC_FIX, NAME_D, FIN_FIX = {}, {}, {}, {}, {}
DROP, DROP_GAMES, NOT_PK, A_NO = set(), set(), set(), {}
KO1 = {"2012-06-16", "2015-06-14"}   # 한 경기로 우승을 정한 우루과이 리그 결정전
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("URU", "LIG", "IT1", "GR1", "ITPO"): return "lg"
    if c == "SUC": return "csa"
    if c == "SCI": return "df"
    if c in ("CIT", "GRC"): return "dsf" if "준결승" in r else "df" if "결승" in r else "dk" if "8강" in r else "dc"
    if c == "UEFA": return "elq" if r.startswith("1라운드") else "elsf" if "준결승" in r else "elk"
    if c == "CLQ": return "clq"
    if c == "CL": return "clsf" if "준결승" in r else "clk" if "8강" in r else "cl16" if "16강" in r else "clg"
    if c == "CLI": return "lib"
    if c == "CSA": return "csa"
    raise KeyError(c)
def ko_of(g, comp):
    if g["date"] in KO1: return 1
    return 0 if comp in ("lg", "clg", "lib", "csa") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1997-05-07": [1,1,0,0,0,0], "1997-09-03": [1,0,0,0,1,1], "1997-09-23": [2,1,1,0,1,1], "1999-11-30": [1,1,0,0,1,1], "1999-12-15": [2,0,2,1,1,1], "2000-01-12": [1,0,0,0,1,1],
 "2000-09-14": [1,0,0,0,1,1], "2000-09-17": [1,1,0,0,1,1], "2000-09-24": [2,0,1,1,1,1], "2000-09-28": [2,1,3,0,1,1], "2000-11-29": [1,0,0,0,1,1], "2000-12-07": [2,1,0,0,1,1], "2001-02-15": [1,0,0,0,1,1],
 "2002-08-27": [2,1,0,0,1,1], "2002-12-19": [2,1,0,1,1,1], "2004-02-04": [1,0,0,0,1,1], "2004-02-26": [1,0,0,0,1,1], "2004-03-25": [2,1,0,0,1,1], "2004-08-24": [2,1,1,1,1,1], "2004-11-21": [1,1,0,0,1,1],
 "2005-02-16": [2,1,1,0,1,1], "2005-08-24": [2,1,2,0,1,1], "2007-12-19": [1,1,0,0,1,1], "2009-01-28": [2,1,0,0,1,1], "2012-08-14": [2,1,0,2,1,0]}
# 1차전 기록에 덧붙이는 2차전 결과 [우리, 상대, 승부차기]
LEG2 = {"1997-05-07": [2,1,0], "1997-09-03": [3,2,0], "1999-11-30": [3,1,0], "2000-01-12": [1,1,0], "2000-09-14": [4,1,0], "2000-09-17": [3,1,0], "2000-11-29": [0,0,0], "2001-02-15": [0,2,0], "2004-02-04": [2,2,-1],
 "2004-02-26": [0,0,0], "2004-11-21": [3,1,0], "2007-12-19": [0,4,0]}
OPP_NAME = {"Alianza Lima": "Club Alianza Lima", "Boca Juniors": "CA Boca Juniors", "CA Atenas": "CA Atenas de San Carlos", "CA Juventud de Las Piedras": "CA Juventud", "CS Miramar Misiones": "Miramar Misiones", "Catania": "Catania FC|Calcio Catania",
 "Central Español": "Central Español FC", "Centro Atlético Fénix": "CA Fénix", "Cerro Largo": "Cerro Largo FC", "Cruzeiro": "Cruzeiro Esporte Clube", "Gremio de Porto Alegre": "Grêmio Foot-Ball Porto Alegrense", "LDU Loja": "LDU de Loja", "Libertad": "Club Libertad Asunción",
 "Oriente Petrolero": "Club Deportivo Oriente Petrolero", "Palestino": "CD Palestino", "Skonto Riga (- 2016)": "Skonto Riga", "Salernitana": "US Salernitana 1919", "Thrasyvoulos": "Thrasyvoulos Fylis", "Toluca": "Deportivo Toluca", "Treviso": "Treviso FBC 1993",
 "Universidad de Chile": "Club Universidad de Chile", "Vasco da Gama": "Clube de Regatas Vasco da Gama", "Barcelona": "Barcelona SC Guayaquil", ("Asteras Tripolis", "GR1"): "Asteras Aktor|Asteras Tripolis", "FC Petrzalka": "FC Artmedia Bratislava"}
# 더한 경기: 다누비오 4(페냐롤 역사위원회 경기 기록의 명단·교체), 파니오니오스 그리스컵 8강 2(날짜·결과 RSSSF, 출전 Monobala)
ADD_GAMES = [("1994-09-03", "URU", "", "H", "Danubio FC", "CA Peñarol", 1, 6, 71), ("1995-05-10", "URU", "", "A", "Danubio FC", "CA Peñarol", 0, 4, 31), ("2010-10-24", "URU", "", "A", "Danubio FC", "CA Peñarol", 0, 1, 79), ("2011-04-09", "URU", "", "H", "Danubio FC", "CA Peñarol", 0, 1, 90),
 ("2009-02-18", "GRC", "8강 1차전", "H", "Panionios Athens", "Asteras Tripolis", 0, 1, ""), ("2009-03-04", "GRC", "8강 2차전", "A", "Panionios Athens", "Asteras Tripolis", 0, 1, "")]
ADD_GOALS = []
ADD_ASSISTS = [("2011-10-01", "CS Cerrito", "66", 1, 0, "Tabaré Viudez"), ("2011-10-14", "El Tanque Sisley", "83", 2, 0, "Tabaré Viudez"), ("2011-11-26", "Montevideo Wanderers", "68", 1, 1, "Alexander Medina"), ("2012-02-19", "CA River Plate Montevideo", "33", 1, 0, "Tabaré Viudez"),
 ("2012-02-26", "Defensor Sporting Club", "90+2", 1, 2, "Alexis Rolín"), ("2012-04-21", "CA Rentistas", "11", 0, 0, "Richard Porta"), ("2012-11-18", "CA Juventud de Las Piedras", "32", 0, 1, "Gonzalo Bueno"), ("2013-08-24", "CA Rentistas", "90+5", 0, 0, "Juan Manuel Díaz"), ("2013-11-24", "CA Peñarol", "84", 1, 3, "Diego Arismendi")]
MIN_FIX = {"1995-08-19": 88, "2010-04-25": 90, "1998-01-08": 34, "1997-09-23": 70, "1998-01-21": 30, "1998-08-26": 20}
MIN_EST = {"2009-01-28", "1997-09-23", "1998-01-21", "1998-08-26"}
MINUTE_FIX = {("2010-04-25", "48"): "47"}
SCORER = {}
_S = "경기 날짜에 진행 중이던 단계 순위"
LAB_D = {"2009-04-12": "그리스 1부 2008-09 16위/16팀 (Super League Greece)", "2009-01-28": "그리스 2부 2008-09 11위/18팀 (감점 전 순위; 베타 에트니키, 리그 수준 추정)"}
for _d, _x in {'2011-10-14': '2011-12 아페르투라 9', '2011-11-26': '2011-12 아페르투라 10', '2012-02-19': '2011-12 클라우수라 7', '2012-02-26': '2011-12 클라우수라 1', '2012-04-21': '2011-12 클라우수라 16', '2012-09-14': '2012-13 아페르투라 11', '2012-11-18': '2012-13 아페르투라 9', '2013-08-24': '2013-14 아페르투라 5', '2013-11-24': '2013-14 아페르투라 8'}.items(): LAB_D[_d] = f"우루과이 1부 {_x}위/16팀 (Uruguayan Primera División, {_S})"
def relabel(l):
    l = l.split(" (")[0] if l.startswith(("우루과이", "그리스 1부", "칠레", "콜롬비아")) else l
    if l.startswith("우루과이"): return l + (f" (Uruguayan Primera División, {_S})" if re.search("아페르투라|클라우수라", l) else " (Uruguayan Primera División, 연간 합산 순위)")
    if l.startswith("그리스 1부"): return l + " (Super League Greece)"
    if l.startswith("칠레 1부 2012"): return l + " (Chilean Primera División, 연간 합산 순위)"
    if l.startswith("칠레"): return l + " (Chilean Primera División, 단계 순위)"
    if l.startswith("콜롬비아"): return l + " (연간 합산 순위)"
    return l
MAN_ELO = {}
# 도움을 적은 곳이 한 곳(또는 한 계열)뿐인 것
ONE = {("1999-01-31", 45), ("1999-01-31", 52), ("1999-05-16", 1), ("1999-12-15", 41), ("2000-01-12", 29), ("2001-02-25", 18), ("2002-04-21", 60), ("2002-05-05", 24), ("2002-08-27", 31), ("2008-03-30", 4), ("2008-10-18", 64), ("2008-10-18", 77), ("2009-02-21", 92),
 ("2011-10-01", 66), ("2011-10-14", 83), ("2011-11-26", 68), ("2012-02-26", 92), ("2012-04-15", 36), ("2012-04-21", 11), ("2012-11-18", 32), ("2013-03-10", 44), ("2013-11-24", 84)}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], mins(e['minute'])[0]) in {set(k)!r})]"
def _add(t, d, o, m, a, b, s): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='{t}', minute='{m}', minute_fixed='{m}', gf_before={a}, ga_before={b}, scorer='{s}', pk_word=0))"
_g = "; next(g for g in GAMES if g['date'] == '1999-05-16')['goals'] = 1"
VARIANTS = {"noone": _rm(*ONE), "panno": _rm(("2008-10-18", 64), ("2008-10-18", 77), ("2009-02-21", 92)), "blanc": _rm(("2000-12-03", 13)), "chievo": _rm(("2002-04-21", 60)), "corners": _rm(("2001-02-25", 18), ("2002-05-05", 24), ("2002-08-27", 31)),
 "frey": _add("goal", "1999-05-16", "Inter Milan", "4", 1, 0, "") + _g, "bueno12": _add("assist", "2012-09-14", "Central Español", "51", 1, 0, "Gonzalo Bueno"), "nac9": _rm(*[(a[0], sum(map(int, a[2].split("+")))) for a in ADD_ASSISTS]),
 "pan3": ";".join([_add("assist", "2009-04-12", "Thrasyvoulos", "35", 1, 0, "Anderson Gonzaga"), _add("assist", "2009-04-12", "Thrasyvoulos", "61", 2, 0, "Fabián Estoyanoff"), _add("assist", "2009-04-26", "Asteras Tripolis", "62", 2, 3, "Georgios Tzavellas")]),
 "veria": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2009-01-28']; next(g for g in GAMES if g['date'] == '2009-01-28')['goals'] = 0", "milan29": _rm(("2000-01-12", 29)),
 "brocchi": _add("goal", "2001-04-08", "Vicenza Calcio", "90+4", 0, 1, "") + "; next(g for g in GAMES if g['date'] == '2001-04-08')['goals'] += 1",
 "danno": "GAMES[:] = [g for g in GAMES if 'Danubio' not in g['team']]; EVENTS[:] = [e for e in EVENTS if e.get('team') != 'Danubio FC']"}
