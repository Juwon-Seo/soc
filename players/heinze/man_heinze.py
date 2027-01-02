# 가브리엘 하인체 — 손으로 정한 값. build_heinze.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("ARG1", "PO1", "ES1", "FR1", "GB1", "IT1"): return "lg"
    if c in ("ARGS", "SUC"): return "df"                 # 시즌 결승(수페르피날)·수페르코파 = 국내컵 결승
    if c == "UI": return "elq"                           # 인터토토컵(오코차·아넬카 선례)
    if c == "UEFA": return "elq" if r.startswith("1라운드") else "elk"
    if c == "EL": return "elk"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg" if r == "조별리그" else "cl16" if r.startswith("16강") else "clk" if r.startswith("8강") else "clsf"
    if c == "LIB": return "libk" if r.startswith("8강") else "libsf" if r.startswith("준결승") else "lib"
    if "8강" in r: return "dk"
    return "dsf" if r.startswith("준결승") else "df" if r == "결승" else "dc"
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 1 if comp in ("dc", "dk", "dsf", "df") else 0
OPP_NAME = {"Evian Thonon Gaillard": "FC Évian Thonon Gaillard", "Bayonne": "Aviron Bayonnais FC", "FC Național București": "FC National Bucuresti", "Deportivo Lara": "Asociación Civil Deportivo Lara", "Ajaccio": "AC Ajaccio", "Alavés": "Deportivo Alavés", "Alicante": "Alicante CF", "All Boys": "CA All Boys", "Almería": "UD Almería", "Alverca": "FC Alverca", "Argentinos Juniors": "AA Argentinos Juniors", "Arles-Avignon": "AC Arles-Avignon", "Atalanta": "Atalanta BC", "Atlético Madrid": "Atlético de Madrid", "Atlético Mineiro": "Clube Atlético Mineiro", "Atlético de Rafaela": "AMSD Atlético de Rafaela", "Auxerre": "AJ Auxerre", "Barcelona": "FC Barcelona", "Bastia": "SC Bastia", "Belgrano": "Club Atlético Belgrano", "Benfica": "SL Benfica", "Besançon": "Besançon Racing Club", "Boavista": "Boavista FC", "Boca Juniors": "CA Boca Juniors", "Bologna": "Bologna FC 1909", "Bordeaux": "FC Girondins Bordeaux", "Boulogne": "US Boulogne", "Brescia": "Brescia Calcio", "Brest": "Stade Brestois 29", "Brive": "ESA Brive", "Caen": "SM Caen", "Cagliari": "Cagliari Calcio", "Catania": "Calcio Catania", "Celta Vigo": "Celta de Vigo", "Celtic": "Celtic FC", "Cesena": "AC Cesena", "Chaves": "GD Chaves", "Chievo": "Chievo Verona", "Colón": "CA Colón", "Copenhagen": "FC Copenhagen", "Deportivo La Coruña": "Deportivo de La Coruña", "Espanyol": "RCD Espanyol Barcelona", "Estudiantes LP": "Club Estudiantes de La Plata", "Everton": "Everton FC", "Fenerbahçe": "Fenerbahce", "Fiorentina": "ACF Fiorentina", "Fulham": "Fulham FC", "Genoa": "Genoa CFC", "Getafe": "Getafe CF", "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata", "Godoy Cruz": "CD Godoy Cruz Antonio Tomba", "Grenoble": "Grenoble Foot 38", "Grêmio": "Grêmio Foot-Ball Porto Alegrense", "Guingamp": "EA Guingamp", "Independiente": "CA Independiente", "Internazionale": "Inter Milan", "Juventus": "Juventus FC", "Lanús": "CA Lanús", "Las Palmas": "UD Las Palmas", "Laval": "Stade Lavallois", "Lazio": "SS Lazio", "Le Havre": "Le Havre AC", "Le Mans": "Le Mans Union Club 72", "Lecce": "US Lecce", "Lens": "RC Lens", "Lille": "LOSC Lille", "Liverpool": "Liverpool FC", "Lorient": "FC Lorient", "Luçon": "Vendée Luçon Football", "Lyon": "Olympique Lyon", "Mallorca": "RCD Mallorca", "Marseille": "Olympique Marseille", "Martigues": "FC Martigues", "Metz": "FC Metz", "Middlesbrough": "Middlesbrough FC", "Milan": "AC Milan", "Monaco": "AS Monaco", "Montpellier": "Montpellier HSC", "Murcia": "Real Murcia CF", "Málaga": "Málaga CF", "Nacional": "Club Nacional", "Nancy": "AS Nancy-Lorraine", "Nantes": "FC Nantes", "Napoli": "SSC Napoli", "Nice": "OGC Nice", "Numancia": "CD Numancia", "Olimpia": "Club Olimpia", "Olimpo": "Club Olimpo", "Olympiacos": "Olympiacos Piraeus", "Osasuna": "CA Osasuna", "Oviedo": "Real Oviedo", "Palermo": "US Palermo", "Parma": "Parma FC", "Porto": "FC Porto", "Portsmouth": "Portsmouth FC", "Quilmes": "Quilmes AC", "Rangers": "Rangers FC", "Reading": "Reading FC", "Real Betis": "Real Betis Balompié", "Real Unión": "Real Unión Club", "Rennes": "Stade Rennais FC", "River Plate": "CA River Plate", "Roma": "AS Roma", "Rosario Central": "CA Rosario Central", "Saint-Étienne": "AS Saint-Étienne", "Salgueiros": "SC Salgueiros", "San Lorenzo": "CA San Lorenzo de Almagro", "San Martín de San Juan": "CA San Martín (San Juan)", "Sedan": "CS Sedan-Ardennes", "Sevilla": "Sevilla FC", "Siena": "AC Siena", "Sochaux": "FC Sochaux-Montbéliard", "Southampton": "Southampton FC", "Sparta Prague": "AC Sparta Praha", "Strasbourg": "RC Strasbourg Alsace", "Tavriya Simferopol": "SC Tavriya Simferopol", "Tigre": "Club Atlético Tigre", "Toulouse": "FC Toulouse", "Troyes": "ESTAC Troyes", "Universidad de Chile": "Club Universidad de Chile", "Unión de Santa Fe": "CA Unión (Santa Fe)", "Valencia": "Valencia CF", "Valenciennes": "Valenciennes FC", "Valladolid": "Real Valladolid CF", "Villarreal": "Villarreal CF", "Vélez Sarsfield": "CA Vélez Sarsfield", "Watford": "Watford FC", "Yzeure": "AS Yzeure", "Zaragoza": "Real Zaragoza", "Zenit St Petersburg": "Zenit St. Petersburg", "Zürich": "FC Zürich", "Újpest": "Újpest FC", "Žilina": "MSK Zilina"}
# 원자료(all_games.csv)에 없지만 출전 근거가 있어 넣는 경기: 시즌 합계의 쿠프 드 프랑스 1경기 = 그 시즌 마르세유의 유일한 이 대회 경기
ADD_GAMES = [("2011-01-09", "FRC", "64강", "A", "Marseille", "Evian Thonon Gaillard", 1, 3, "")]
MIN_EST = {"2011-01-09"}
MIN_FIX = {}
# 수록된 동료(긱스·판데르파르트·스네이더르) 자료와 같은 값 / 2014-03-05는 cooperativa.cl이 45+1'로 적음
MINUTE_FIX = {("2005-08-24", "61"): "60", ("2008-09-27", "19"): "18", ("2009-03-14", "33"): "34", ("2014-03-05", "45"): "45+1"}
A_NO = {("2009-11-08", 44): "셰루가 30m 앞에서 공을 빼앗아 바로 찬 슛"}
# 날짜, 상대, 분, 골 전 스코어, 득점자
ADD_ASSISTS = [("2001-11-25", "Nantes", "57", 0, 1, "Bartholomew Ogbeche"), ("2001-11-25", "Nantes", "62", 1, 1, "Ronaldinho"),
               ("2002-10-26", "Marseille", "81", 2, 0, "Martín Cardetti"), ("2003-03-22", "Sedan", "69", 0, 0, "Mauricio Pochettino")]
ADD_GOALS = []
SCORER = {"Ruud van Nistelrooij": "Ruud van Nistelrooy"}
TIE = {"2001-07-15": [1, 0, 0, 0, 1, 1], "2005-08-24": [2, 0, 3, 0, 1, 1], "2007-04-10": [2, 1, 1, 2, 1, 1]}
TIE_L2 = {"2001-07-15": [4, 0, 0]}
FIN_PEN = {"2002-02-10": 1}   # 1-1 뒤 승부차기 7-6 승
LAB_D = {"2002-01-19": "프랑스 5부 2001-02 15위/16팀 (CFA 2 Groupe D, 리그 수준 추정)", "2001-11-25": "리그1 2001-02 10위", "2002-10-26": "리그1 2002-03 3위", "2003-03-22": "리그1 2002-03 19위"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1998-12-19": 1804, "2002-01-19": 913, "2013-06-10": 1627}
