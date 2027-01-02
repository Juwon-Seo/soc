# 막시 로드리게스 — 손으로 정한 값. build_maxirodriguez.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
COMP_D = {}
for _c, _ds in {"elq": "2007-10-04", "cl16": "2009-02-24 2009-03-11", "elk": "2011-02-17 2011-03-17 2008-02-14 2008-02-21", "dk": "2011-11-29 2012-03-18 2008-01-23 2008-01-30", "dsf": "2012-04-14",
 "libk": "2013-05-23 2013-05-29", "libsf": "2013-07-03 2013-07-10"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"ARG1": "lg", "ES1": "lg", "GB1": "lg", "URU1": "lg", "ARCM": "lg", "ARCL": "lg", "UEFA": "elg", "UEQ": "elq", "CDR": "dc", "CLQ": "clq", "CL": "clg", "EL": "elg", "ELQ": "elq", "FAC": "dc", "CGB": "dc",
            "LIB": "lib", "SUD": "csa", "ARGS": "df", "URSC": "df", "ARCU": "dc", "ARCS": "dc"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg", "lib", "csa") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]. 수페르리가컵 2019는 기존 선수 자료와 같게 원정 다득점·연장 없음
TIE = {"2007-08-16": [1, 1, 0, 0, 1, 1], "2007-10-04": [2, 0, 4, 0, 1, 1], "2008-08-27": [2, 1, 0, 1, 1, 1], "2009-02-24": [1, 1, 0, 0, 1, 1], "2009-08-19": [1, 0, 0, 0, 1, 1],
       "2009-10-27": [1, 0, 0, 0, 1, 1], "2009-11-10": [2, 1, 2, 0, 1, 1], "2013-07-03": [1, 1, 0, 0, 1, 0], "2019-04-12": [1, 0, 0, 0, 0, 0], "2019-04-21": [2, 1, 1, 0, 0, 0]}
OPP_NAME = {"Osasuna": "CA Osasuna", "AC Goianiense": "Atlético Clube Goianiense", "APÓEL": "APOEL Nicosia", "All Boys": "CA All Boys", "Almagro": "Club Almagro (Buenos Aires)", "Argentinos Juniors": "AA Argentinos Juniors",
 "Atlético Mineiro": "Clube Atlético Mineiro", "Atlético Tucumán": "Club Atlético Tucumán", "Atlético de Rafaela": "AMSD Atlético de Rafaela", "Banfield": "CA Banfield", "Belgrano": "Club Atlético Belgrano", "CA Belgrano": "Club Atlético Belgrano",
 "Blackpool": "Blackpool FC", "Boca Juniors": "CA Boca Juniors", "CA Atenas": "CA Atenas de San Carlos", "CA Central Córdoba": "CA Central Córdoba (SdE)", "CA Paranaense": "Club Athletico Paranaense", "CA Platense": "Club Atlético Platense",
 "CA Patronato": "CA Patronato", "CA San Martín": "CA San Martín (San Juan)", "CA Sarmiento": "CA Sarmiento (Junin)", "CA Tigre": "Club Atlético Tigre", "Tigre": "Club Atlético Tigre", "CA Torque": "Montevideo City Torque", "CA Unión": "CA Unión (Santa Fe)", "Unión de Santa Fe": "CA Unión (Santa Fe)",
 "CCyD El Tanque Sisley": "El Tanque Sisley", "CD Morón": "Club Deportivo Morón", "CS Peñarol": "CS Peñarol (San Juan)", "Chacarita Juniors": "CA Chacarita Juniors", "Club Libertad": "Club Libertad Asunción|Club Libertad", "Club Nacional de Football": "Club Nacional", "Nacional": "Club Nacional",
 "Colón": "CA Colón", "Crucero del Norte": "CM Crucero del Norte", "Defensor SC": "Defensor Sporting Club", "Deportivo La Coruña": "Deportivo de La Coruña", "Deportivo Lara": "Asociación Civil Deportivo Lara", "Estudiantes LP": "Club Estudiantes de La Plata", "Estudiantes de La Plata": "Club Estudiantes de La Plata",
 "FK Vojvodina": "FK Vojvodina Novi Sad", "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata", "Gimnasia y Esgrima de La Plata": "Club de Gimnasia y Esgrima La Plata", "Gimnàstic Tarragona": "Gimnàstic de Tarragona", "Godoy Cruz": "CD Godoy Cruz Antonio Tomba", "Grêmio": "Grêmio Foot-Ball Porto Alegrense",
 "Huracán": "CA Huracán", "Independiente": "CA Independiente", "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)", "Lanús": "CA Lanús", "Los Andes": "CA Los Andes", "Montevideo Wanderers FC": "Montevideo Wanderers", "Nueva Chicago": "CA Nueva Chicago", "Olimpia": "Club Olimpia", "Olimpo": "Club Olimpo",
 "Olympique de Marseille": "Olympique Marseille", "PSV": "PSV Eindhoven", "Portsmouth": "Portsmouth FC", "Quilmes": "Quilmes AC", "Rayo Vallecano de Madrid": "Rayo Vallecano", "Real Murcia": "Real Murcia CF", "River Plate": "CA River Plate", "Rosario Central": "CA Rosario Central", "San Lorenzo": "CA San Lorenzo de Almagro",
 "Talleres": "CA Talleres", "Universidad de Chile": "Club Universidad de Chile", "Vélez Sarsfield": "CA Vélez Sarsfield", "Lokomotiv Moscow": "Lokomotiv Moskau", "Chelsea": "Chelsea FC", "Liverpool": "Liverpool FC", "Everton": "Everton FC", "Arsenal de Sarandí": "Arsenal FC", "CA Sansinena": "CA Sansinena (General Cerri)"}
OPP_NAME.update({("Liverpool", "URU1"): "Liverpool FC Montevideo", ("CA River Plate", "URU1"): "CA River Plate Montevideo", ("Arsenal", "ARG1"): "Arsenal FC", "Real Betis": "Real Betis Balompié", "Fulham": "Fulham FC", "Sunderland": "Sunderland AFC",
 "Celta Vigo": "Celta de Vigo", "RCD Espanyol": "RCD Espanyol Barcelona", "Atlético Madrid": "Atlético de Madrid", "CF Gloria Bistrita": "CF Gloria Bistrita", "Arsenal": "Arsenal FC", "Oldham Athletic": "Oldham Athletic"})
NAME_D = {}
_A = "Atlético Madrid"; _N = "Newell's Old Boys"
# 원자료에 없던 경기: UEFA 경기 기록(명단·교체)과 리베르타드 디히탈 문자 중계로 출전·분 확인
ADD_GAMES = [("2007-07-21", "UEQ", "인터토토 3라운드 1차전", "A", _A, "CF Gloria Bistrita", 1, 2, 90), ("2007-07-28", "UEQ", "인터토토 3라운드 2차전", "H", _A, "CF Gloria Bistrita", 1, 0, 90),
 ("2007-11-29", "UEFA", "조별리그", "H", _A, "Aberdeen FC", 2, 0, 70), ("2007-12-05", "UEFA", "조별리그", "A", _A, "FC Copenhagen", 2, 0, 23),
 ("2008-02-14", "UEFA", "32강 1차전", "A", _A, "Bolton Wanderers", 0, 1, 90), ("2008-02-21", "UEFA", "32강 2차전", "H", _A, "Bolton Wanderers", 0, 0, 90),
 ("2008-01-23", "CDR", "8강 1차전", "A", _A, "Valencia CF", 0, 1, 90), ("2008-01-30", "CDR", "8강 2차전", "H", _A, "Valencia CF", 3, 2, 90),
 # 추가 조사: 아틀레티코 전 경기 기록 사이트 infoatleti(막시 전 경기표). 라스팔마스전 날짜는 토레스 자료(10-19)에 맞춤(infoatleti 10-20)
 ("2005-10-19", "CDR", "3라운드", "A", _A, "UD Las Palmas", 1, 0, 44), ("2005-11-30", "CDR", "4라운드", "A", _A, "CD Alcoyano", 1, 0, 30),
 ("2006-01-04", "CDR", "16강 1차전", "H", _A, "Real Zaragoza", 0, 1, 73), ("2006-01-11", "CDR", "16강 2차전", "A", _A, "Real Zaragoza", 2, 2, 12),
 ("2008-01-16", "CDR", "16강 2차전", "H", _A, "Real Valladolid CF", 1, 1, 26), ("2008-11-12", "CDR", "4라운드 2차전", "H", _A, "Orihuela CF", 0, 0, 19),
 # 추가 조사: 아르헨티나 기사 명단·교체(ascensodelinterior, La Nueva, Diario Hoy)
 ("2013-06-19", "ARCU", "코파 아르헨티나 16강", "N", _N, "CA Talleres", 0, 1, 90), ("2013-06-23", "ARG1", "피날 2013 19라운드", "H", _N, "Argentinos Juniors", 0, 1, 73),
 ("2014-07-25", "ARCU", "코파 아르헨티나 32강", "N", _N, "CA Talleres", 1, 3, 90)]
ADD_GOALS = [("2005-11-30", "CD Alcoyano", "63", 0, 0, "")]
ADD_ASSISTS = [("2008-05-03", "Recreativo Huelva", "55", 1, 0, "Sergio Agüero"), ("2008-10-01", "Olympique de Marseille", "4", 0, 0, "Sergio Agüero")]
# 독립 출처 두 곳이 없거나 리바운드인 2014년 8월 이후 도움
DROP = {("2016-09-11", "도움", "@"), ("2018-05-17", "도움", "@"), ("2021-02-27", "도움", "@"), ("2020-12-28", "도움", "@"),
        ("2006-02-05", "도움", "33"),
        ("2008-08-31", "도움", "38"),   # 포를란: infoatleti·리베르타드 디히탈 모두 아구에로 도움
        ("2007-10-31", "도움", "1"),    # 마니셰: 막시의 공을 수비가 빼앗고 포를란 슛을 골키퍼가 놓친 뒤의 골
        ("2013-06-10", "도움", "43")}   # 토레스 첫 골: 갈레티의 크로스를 수비가 놓침(리베르타드 디히탈·UEFA)
SC_FIX = {("2013-02-10", "76"): ("1", "1"), ("2013-08-31", "53"): ("0", "0")}
MIN_FIX = {"2007-10-25": 25}
MIN_EST = {"1999-11-28", "1999-12-05"}
MINUTE_FIX = {("2006-09-24", "87"): "89", ("2008-12-20", "7"): "6", ("2008-12-20", "88"): "90+1", ("2013-08-23", "90"): "90+1"}
FIN_FIX = {}
A_NO = {}
SCORER = {"Florin Raducanu": "Claudiu Răducanu"}
LAB_D = {"2005-11-30": "스페인 3부 2005-06 5위/20팀 (Segunda División B Grupo III, 리그 수준 추정)", "2016-05-12": "아르헨티나 4부 2016 1위/5팀 (Torneo Federal B 2016 1단계 2조 순위, 전체 최종 순위 16위, 리그 수준 추정)"}
# 기존 자료의 라벨 꼴에 맞춤
def relabel(l):
    m = re.match(r"아르헨티나 1부 피날 2013 (\d+위/20팀)$", l)
    if m: return f"아르헨티나 1부 2012-13 피날 {m[1]} (Torneo Final 2013 최종 순위)"
    if re.match(r"우루과이 1부 201[78](?: 연간)? \d+위/16팀$", l): return l + " (Uruguayan Primera División, 연간 합산 순위)"
    m = re.match(r"(아르헨티나 1부 2020-21 \d+위/\d팀) \(Copa Diego Maradona (.+)$", l)
    if m: return f"{m[1]} (Copa de la Liga Profesional 2020 (Copa Diego Maradona) {m[2].replace('조별', 'Fase de grupos')}"
    if re.match(r"아르헨티나 1부 2021 \d+위/13팀$", l): return l + " (Copa de la Liga Profesional Zone B, 경기 날짜에 진행 중이던 단계 순위)"
    if l.startswith("칠레 1부 2013 ") and "(" not in l: return l + " (Chilean Primera División (Torneo de Transición 2013))"
    if l.startswith("파라과이 1부 2021 ") and "(" not in l: return l + " (Paraguayan Primera División, 연간 합산 순위)"
    return l
# 순위표(league_points_add.json 포함)로 league_rank_apply가 계산한 값
MAN_ELO = {"2005-11-30": 1472, "2001-03-10": 1660, "2001-08-19": 1645, "2002-02-15": 1702, "2002-03-31": 1831, "2012-10-07": 1830, "2013-02-14": 1528, "2013-03-12": 1656, "2013-04-28": 1736, "2013-08-31": 1709, "2013-09-20": 1623, "2013-09-29": 1691, "2013-10-20": 1697, "2014-02-20": 1651, "2014-08-15": 1678, "2014-10-25": 1646, "2014-11-10": 1695, "2014-11-16": 1695, "2016-02-17": 1664, "2016-02-20": 1635, "2016-05-12": 1283, "2016-10-23": 1669, "2017-04-01": 1635, "2017-04-08": 1573, "2017-05-07": 1709, "2017-05-27": 1643, "2017-08-20": 1493, "2017-10-14": 1537, "2017-11-08": 1491, "2017-11-25": 1551, "2017-12-03": 1524, "2018-02-24": 1525, "2018-04-08": 1437, "2018-05-20": 1498, "2018-06-07": 1546, "2018-09-02": 1537, "2018-10-27": 1489, "2019-08-24": 1726, "2019-11-10": 1705, "2019-12-07": 1656, "2019-12-13": 1663, "2020-01-25": 1691, "2020-11-23": 1668, "2020-12-19": 1569, "2021-03-05": 1690, "2021-04-29": 1611, "2021-05-09": 1585}
# 도움을 적은 곳이 한 곳(또는 한 발행사)뿐인 것
ONE = {("2002-12-01", 9), ("2003-04-27", 47), ("2003-05-18", 16), ("2003-09-21", 34), ("2003-11-30", 15), ("2004-03-06", 87), ("2004-09-26", 51), ("2008-12-06", 6), ("2013-08-23", 90)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in _S)]"
def _add(d, o, m, a, b, s): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='assist', minute='{m}', minute_fixed='{m}', gf_before={a}, ga_before={b}, scorer='{s}'))"
VARIANTS = {"noone": "_S = ONE\n" + _rm, "maniche": _add("2007-10-31", "Sevilla FC", 1, 0, 0, "Maniche"), "malaga": _add("2008-08-31", "Málaga CF", 38, 1, 0, "Diego Forlán"), "union": _add("2013-06-10", "Unión de Santa Fe", 43, 1, 0, "Ignacio Scocco"), "novignal": "_S = {('2004-03-06', 87)}\n" + _rm,
 "torres": _add("2006-02-05", "FC Barcelona", 33, 0, 0, "Fernando Torres"), "sforza": _add("2020-12-28", "CA Central Córdoba", 90, 2, 1, "Juan Sforza"),
 "noadd": "EVENTS[:] = [e for e in EVENTS if e['date'] not in {x[0] for x in ADD_GOALS}]\nGAMES[:] = [g for g in GAMES if g['date'] not in {x[0] for x in ADD_GAMES}]"}
