# 오스카르 카르도소 — 손으로 정한 값. build_cardozo.py가 exec로 읽음. 근거는 judgments.md
LGS = {"PAR2", "PAR", "ARG1", "PO1", "TR1", "GR1"}
CUPS = {"POPO", "POCP", "TRC", "GRP"}
COMP_D = {"2005-12-22": "lg", "2019-11-05": "dsf", "2021-10-20": "dc", "2021-11-14": "dsf", "2023-11-09": "dsf", "2023-12-02": "df", "2024-12-06": "df"}
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    c, r = g["comp"], g["round"]
    if c in LGS: return "lg"
    if c in ("POSU", "PSC"): return "df"
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    final = bool(re.search(r"(?<!-)\bFinal\b", r)); semi = bool(re.search(r"\bMF\b|Semi|준결승", r)); qf = bool(re.search(r"\bQF\b|Quarter|8강", r)); r16 = bool(re.search(r"1/8F|last 16", r))
    if c in CUPS: return "df" if final else "dsf" if semi else "dk" if qf else "dc"
    if c in ("UEFA", "EL"): return "elf" if final else "elsf" if semi else "elk" if qf or r16 or re.search(r"1/16F|intermediate|Second Round", r) else "elg"
    if c == "CL": return "clk" if qf else "cl16" if r16 else "clg"
    if c == "LIB": return "libk" if qf else "lib"
    if c == "CS": return "csasf" if semi else "csak" if qf else "csa"
    raise KeyError(c)
def ko_of(g, comp):
    if g["date"] == "2005-12-22": return 1   # 단판 출전권 플레이오프
    if comp in ("lg", "clg", "elg", "lib", "csa", "csak", "csasf") or g["date"] in TIE: return 0
    return 0 if re.search(r"FG|Group|조$", g["round"]) else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2007-08-14": [1,1,0,0,1,1], "2008-02-21": [2,0,1,0,1,1], "2009-08-20": [1,1,0,0,1,1], "2010-02-23": [2,1,1,1,1,1], "2010-04-01": [1,1,0,0,1,1], "2010-04-08": [2,0,2,1,1,1],
 "2011-02-17": [1,1,0,0,1,1], "2011-02-24": [2,0,2,1,1,1], "2011-04-14": [2,0,4,1,1,1], "2011-04-20": [2,1,2,0,1,1], "2011-04-28": [1,1,0,0,1,1], "2011-08-16": [1,0,0,0,1,1], "2011-08-24": [2,1,2,2,1,1],
 "2012-02-15": [1,0,0,0,1,1], "2013-02-14": [1,0,0,0,1,1], "2013-03-14": [2,0,1,0,1,1], "2013-04-04": [1,1,0,0,1,1], "2013-04-15": [2,1,2,0,1,1], "2013-05-02": [2,1,0,1,1,1], "2014-08-21": [1,1,0,0,1,1],
 "2017-04-26": [2,0,1,2,1,1], "2017-07-11": [1,0,0,0,1,0], "2017-09-14": [2,0,1,0,1,0], "2017-10-24": [1,1,0,0,1,0], "2017-11-21": [1,1,0,0,1,0], "2018-08-30": [2,1,0,2,1,0], "2019-02-13": [2,1,1,1,1,0],
 "2019-02-21": [1,1,0,0,1,0], "2020-11-25": [1,1,0,0,1,0], "2020-12-02": [2,0,3,1,1,0], "2023-07-13": [1,1,0,0,0,0], "2024-07-17": [1,1,0,0,0,0], "2024-07-24": [2,0,2,0,0,0]}
OPP_NAME = {"12 de Octubre": "Club 12 de Octubre de Itauguá", "Club 12 de Octubre": "Club 12 de Octubre de Itauguá", "2 de Mayo": "Club Sportivo 2 de Mayo", "CS 2 de Mayo": "Club Sportivo 2 de Mayo", "A.G.S Asteras Tripolis": "Asteras Tripolis|Asteras Aktor", "AEK FC": "AEK Athens",
 "AO Platanias": "Platanias Chania", "AO Xanthi": "Xanthi FC", "AOK Kerkyra": "AO Kerkyra|Kerkyraikos|AOK Kerkyra", "APO Levadiakos Football Club": "Levadiakos", "APS Atromitos Athinon": "Atromitos Athens", "Académica OAF": "Académica Coimbra", "Argentinos Juniors": "AA Argentinos Juniors",
 "Aris Thessalonikis": "Aris Thessaloniki", "Arsenal": "Arsenal FC", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens", "Athlitiki Enosi Larisas": "AE Larisa", "Banfield": "CA Banfield", "Belgrano (Cba)": "Club Atlético Belgrano", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Boca Juniors": "CA Boca Juniors",
 "CA Paranaense": "Club Athletico Paranaense", "CA Tembetary": "Atlético Tembetary", "CA Tigre": "Club Atlético Tigre", "CA Tucumán": "Club Atlético Tucumán", "CD Capiatá": "Deportivo Capiatá", "CD Recoleta": "Recoleta FC", "CD Universidad Católica (Chile)": "CD Universidad Católica",
 "CD Universidad Católica (Ecuador)": "CD Universidad Católica del Ecuador", "CDP Junior FC": "Junior FC|CD Popular Junior FC", 'CF "Os Belenenses"': "CF Os Belenenses", "CF Estrela da Amadora": "CF Estrela Amadora", "CS Ameliano": "Sportivo Ameliano", "CS Luqueño": "Sportivo Luqueño",
 "CS San Lorenzo": "Club Sportivo San Lorenzo", "CS Trinidense": "Club Sportivo Trinidense", "Cerro Corá": "Club Atlético Cerro Corá", "Cerro Porteño": "Club Cerro Porteño", "Cerro Porteño PF": "Club Cerro Porteño (PF)", "Club General Caballero JLM": "Club General Caballero (JLM)", "Club General Díaz": "Club General Díaz de Luque",
 "Club Nacional": "Club Nacional Asunción", "Club River Plate": "River Plate Asunción", "Colón SF": "CA Colón", "Estudiantes LP": "Club Estudiantes de La Plata", "FC Basel": "FC Basel 1893", "FC København": "FC Copenhagen", "FC Nürnberg": "1.FC Nuremberg", "FC Oţelul Galaţi": "Otelul Galati", "FC Twente": "FC Twente Enschede",
 "FK BATE Borisov": "BATE Borisov", "FK Metalist Kharkiv": "Metalist Kharkiv", "Metalist Kharkiv (- 2016)": "Metalist Kharkiv", "FK Rostov": "FC Rostov", "FK Shakhtar Donetsk": "Shakhtar Donetsk", "FK Spartak Moskva": "Spartak Moscow", "FK Vorskla Poltava": "Vorskla Poltava", "FK Zenit": "Zenit St. Petersburg",
 "Fernando de la Mora": "Club Fernando de la Mora", "Fortaleza EC": "Fortaleza Esporte Clube", "Galatasaray SK": "Galatasaray", "Gaziantepspor (- 2020)": "Gaziantepspor", "General Caballero ZC": "Club General Caballero (ZC)", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara",
 "Gimnasia y Esgrima (Jujuy)": "Club Atlético Gimnasia y Esgrima (Jujuy)", "Gimnasia y Esgrima LP": "Club de Gimnasia y Esgrima La Plata", "Godoy Cruz": "CD Godoy Cruz Antonio Tomba", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Guaraní": "Club Guaraní", "Hapoel Tel-Aviv FC": "Hapoel Tel Aviv", "Independiente": "CA Independiente",
 "KSC Lokeren (- 2020)": "KSC Lokeren (-2020)", "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)", "Keçiörengücü": "Ankara Keciörengücü", "Lanús": "CA Lanús", "Libertad": "Club Libertad Asunción", "Manchester United FC": "Manchester United", "Mersin Talimyurdu SK": "Mersin Idmanyurdu", "Naval": "Naval 1º de Maio",
 "Nueva Chicago": "CA Nueva Chicago", "Olimpia": "Club Olimpia", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Olympique de Marseille": "Olympique Marseille", "Panathinaikos Athlitikos Omilos": "Panathinaikos", "Panetolikos Agrinio": "Panetolikos GFS|Panetolikos", "Panionios Athens": "Panionios FC",
 "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki", "Paris SG": "Paris Saint-Germain", "Quilmes": "Quilmes AC", "R Central": "CA Rosario Central", "Resistencia SC": "Resistencia Sport Club", ("River Plate", "ARG1"): "CA River Plate", ("River Plate", "PAR"): "River Plate Asunción", ("San Lorenzo", "ARG1"): "CA San Lorenzo de Almagro",
 ("San Lorenzo", "PAR2"): "Club Sportivo San Lorenzo", ("San Lorenzo", "PAR"): "Club Sportivo San Lorenzo", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Sol de América": "Club Sol de América", "São Paulo FC": "São Paulo Futebol Clube", "Tacuary": "Tacuary Football Club", "Tacuary FBC": "Tacuary Football Club",
 "Veria NPS": "Veria FC", "Vitória FC": "Vitória Setúbal FC", "Vitória SC": "Vitória Guimarães SC", "Vélez Sarsfield": "CA Vélez Sarsfield", "Club Nacional de Football": "Club Nacional", "CA Atromitos": "Atromitos Athens"}
NAME_D = {}
_L = "Club Libertad"
# 원자료에 없던 코파 파라과이 경기(ABC Color·D10·라 나시온 기사로 출전 확인): 날짜, 대회, 라운드, 홈원정, 팀, 상대, 스코어, 분
ADD_GAMES = [("2019-11-05", "PARC", "준결승", "N", _L, "Club Sol de América", 4, 1, 90), ("2021-10-20", "PARC", "16강", "N", _L, "Guaraní (Trinidad)", 5, 0, 90), ("2021-11-14", "PARC", "준결승", "N", _L, "Club Olimpia", 1, 1, 24),
 ("2023-11-09", "PARC", "준결승", "N", _L, "Club Nacional", 3, 1, 14), ("2023-12-02", "PARC", "결승", "N", _L, "CS Trinidense", 1, 1, 50), ("2024-12-06", "PARC", "결승", "N", _L, "Club Nacional", 1, 0, 25)]
OPP_NAME["Guaraní (Trinidad)"] = "Club Guaraní (Trinidad)"
ADD_GOALS = [("2019-11-05", "Club Sol de América", "31", 0, 0, ""), ("2021-10-20", "Guaraní (Trinidad)", "85", 4, 0, ""), ("2023-11-09", "Club Nacional", "89", 2, 1, "1"), ("2025-03-22", "Club General Caballero JLM", "54", 3, 0, "1")]
ADD_ASSISTS = []
# 시각이 없는 골: 구간 가운데(두 골이면 고르게). 골 전 스코어를 모르는 세 골은 가능성이 큰 0-0
NOMIN = {"2004-05-02": ["46"], "2004-05-07": ["30", "60"], "2004-05-23": ["46"], "2004-07-09": ["46"], "2004-07-31": ["46"]}
# 뺀 도움 (날짜, 분) → 까닭
_one = "2014년 8월 이후 도움으로 적은 곳이 한 곳뿐"
A_NO = {("2008-02-21", 92): "마지막 패스가 레우라는 글", ("2012-11-20", 7): "상대가 먼저 건드린 공", ("2013-01-06", 37): "코너 뒤 두 번째 시도", ("2011-04-28", 50): "골대 맞고 나온 공", ("2012-01-28", 53): "상대 자책골", ("2012-02-15", 20): "리바운드", ("2013-04-04", 25): "리바운드", ("2015-10-28", 61): "직접 프리킥이 벽에 맞고 들어감"}
A_NO_D = {d: _one for d in "2019-04-07 2019-04-14 2019-05-05 2019-05-17 2019-07-29 2019-08-18 2019-09-14 2019-11-23 2020-01-19 2020-02-21 2020-09-05 2020-11-10 2021-05-09 2021-08-15 2022-04-20 2023-03-11 2024-01-24 2024-08-06".split()}
SC_FIX = {}
PK_FIX = {("2020-08-22", 85): 1, ("2020-11-10", 43): 1, ("2023-05-20", 19): 1, ("2025-09-13", 81): 0}
MIN_FIX = {"2009-10-26": 90, "2009-01-31": 90}
MIN_EST = {"2019-11-05", "2021-10-20", "2023-11-09", "2024-12-06"}   # 2006년 7월까지의 26경기는 분 자료가 없어 build가 90분 추정
MINUTE_FIX = {("2013-03-14", "90"): "90+2"}
FIN_FIX = {}
SCORER = {}
LAB_D = {"2023-11-09": "파라과이 1부 2023 클라우수라 3위/12팀 (APF División de Honor 클라우수라 2023, 경기 날짜에 진행 중이던 단계 순위)",
 "2025-03-22": "파라과이 1부 2025 아페르투라 9위/12팀 (Copa de Primera 아페르투라 2025, 경기 날짜에 진행 중이던 단계 순위)",
 "2019-02-13": "볼리비아 1부 2019 아페르투라 2위/14팀 (División Profesional Apertura 2019, 경기 날짜에 진행 중이던 단계 순위)",
 "2018-04-18": "우루과이 1부 2018 아페르투라 2위/16팀 (Uruguayan Primera División 아페르투라 2018, 경기 날짜에 진행 중이던 단계 순위)",
 "2024-07-17": "에콰도르 1부 2024 4위/16팀 (Ecuadorian Serie A, 연간 합산 순위)", "2024-07-24": "에콰도르 1부 2024 4위/16팀 (Ecuadorian Serie A, 연간 합산 순위)",
 "2019-11-05": "파라과이 1부 2019 클라우수라 5위/12팀 (APF División de Honor 클라우수라 2019, 경기 날짜에 진행 중이던 단계 순위)",
 "2021-10-20": "파라과이 2부 2021 순위 없음 (División Intermedia, 리그 수준 추정)"}
def relabel(l):
    l = re.sub(r"^(파라과이 1부 202[45] .*?\()APF División de Honor", r"\1Copa de Primera", l)
    m = re.match(r"(파라과이 1부 200[456] (아페르투라|클라우수라) \d+위/\d+팀) \(", l)
    if m: l = f"{m[1]} (Torneo {'Apertura' if m[2] == '아페르투라' else 'Clausura'} {l[8:12]}, 경기 날짜에 진행 중이던 단계 순위)"
    l = re.sub(r" \(Intermedia\)$", " (División Intermedia, 리그 수준 추정)", l)
    return l
MAN_ELO = {"2004-05-02": 1161, "2004-05-07": 1177, "2004-05-23": 1263, "2004-07-09": 1161, "2004-07-31": 1263, "2004-08-22": 1476, "2004-08-28": 1502, "2005-06-25": 1499, "2005-09-14": 1454, "2005-09-24": 1475, "2005-10-31": 1436, "2005-11-20": 1454, "2005-12-03": 1475, "2005-12-10": 1499, "2005-12-22": 1586, "2006-01-27": 1588, "2006-02-11": 1557, "2006-02-17": 1543, "2006-03-08": 1522, "2006-03-11": 1492, "2006-03-17": 1468, "2006-03-25": 1434, "2006-04-09": 1588, "2006-04-29": 1543, "2006-06-02": 1503, "2006-07-21": 1451, "2006-08-13": 1771, "2006-09-10": 1716, "2006-10-15": 1819, "2006-11-18": 1817, "2006-12-09": 1632, "2007-04-15": 1614, "2007-05-06": 1649, "2008-01-19": 1358, "2012-10-18": 1371, "2013-11-01": 1576, "2014-12-25": 1168, "2015-03-22": 1472, "2016-12-18": 1391, "2017-04-09": 1345, "2017-04-26": 1583, "2017-09-14": 1694, "2017-09-23": 1620, "2017-09-27": 1463, "2017-10-24": 1681, "2017-11-09": 1492, "2017-11-21": 1680, "2018-04-18": 1597, "2018-05-03": 1442, "2018-05-14": 1499, "2018-06-09": 1487, "2018-10-22": 1423, "2018-11-17": 1477, "2018-12-06": 1518, "2019-02-09": 1395, "2019-02-13": 1506, "2019-02-21": 1632, "2019-04-10": 1691, "2020-02-28": 1511, "2020-03-03": 1564, "2020-08-22": 1530, "2020-09-05": 1511, "2020-10-17": 1489, "2020-10-22": 1564, "2020-11-10": 1435, "2020-11-25": 1446, "2020-12-02": 1446, "2020-12-19": 1511, "2020-12-23": 1530, "2021-02-07": 1595, "2021-02-21": 1565, "2021-03-01": 1445, "2021-04-18": 1547, "2021-04-25": 1565, "2021-05-03": 1445, "2021-07-31": 1565, "2021-08-15": 1523, "2021-10-20": 1242, "2021-12-03": 1445, "2022-02-27": 1464, "2022-04-13": 1368, "2022-07-02": 1530, "2022-08-21": 1561, "2022-08-27": 1481, "2022-09-14": 1530, "2022-09-18": 1510, "2022-11-06": 1488, "2023-03-05": 1562, "2023-04-02": 1595, "2023-04-10": 1499, "2023-04-17": 1451, "2023-05-20": 1512, "2023-07-07": 1562, "2023-07-13": 1608, "2023-07-16": 1548, "2023-09-02": 1465, "2023-09-16": 1512, "2023-09-23": 1562, "2023-10-20": 1490, "2023-11-09": 1562, "2024-01-24": 1547, "2024-02-04": 1511, "2024-04-06": 1530, "2024-05-30": 1617, "2024-06-05": 1561, "2024-07-17": 1611, "2024-07-24": 1611, "2024-07-28": 1547, "2024-09-11": 1451, "2024-11-28": 1511, "2025-01-29": 1496, "2025-03-22": 1489, "2025-03-28": 1458, "2025-05-27": 1567, "2025-09-13": 1489, "2025-10-18": 1458, "2019-04-14": 1395}

# 도움을 적은 곳이 한 곳뿐인 것(2014년 8월 전, 반대되는 기록이 없어 넣음)
ONE = {("2008-12-01", 59), ("2010-12-07", 87), ("2013-01-06", 65)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], mins(e['minute'])[0]) in _S)]"
def _keep(*k): return f"for _k in {list(k)!r}: A_KEEP.add(tuple(_k))"
_early = "GAMES[:] = [g for g in GAMES if not (g['date'] >= _a and g['date'] < _b)]; EVENTS[:] = [e for e in EVENTS if not (e['date'] >= _a and e['date'] < _b)]"
_cp = "GAMES[:] = [g for g in GAMES if g['comp'] != 'PARC']; EVENTS[:] = [e for e in EVENTS if any(g['date'] == e['date'] for g in GAMES)]"
def _ng(d, m=None): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'goal' and e['date'] == '{d}'" + (f" and e['minute'] == '{m}'" if m else "") + ")]"
VARIANTS = {"noone": "_S = ONE\n" + _rm, "noearly": "_a, _b = '2000', '2006-08-01'\n" + _early, "nofeb": "_a, _b = '2000', '2004-08-15'\n" + _early, "nonac": "_a, _b = '2004-08-15', '2006-08-01'\n" + _early,
 "nocp": _cp, "olajohn": _keep(("2012-11-20", 7)), "gaitan": _keep(("2013-01-06", 37)), "dimaria": _keep(("2008-02-21", 92)), "cerro19": _keep(("2019-09-14", 27)), "diaz20": _keep(("2020-11-10", 34)),
 "allone": "A_NO_D.clear()", "type3": "_S = {('2009-10-26', 63), ('2011-01-16', 18), ('2011-03-02', 92)}\n" + _rm, "nopk25": _ng("2025-03-22", "54"), "luqpk": "PK_FIX[('2025-09-13', 81)] = 1",
 "noplay05": "_a, _b = '2005-12-22', '2005-12-23'\n" + _early, "play05k": "COMP_D['2005-12-22'] = 'dc'", "nocpgol": "EVENTS[:] = [e for e in EVENTS if e['date'] not in ('2019-11-05', '2021-10-20', '2023-11-09')]", "nowo": _ng("2019-05-05")}
OPP_NAME.update({"Ankaraspor": "Osmanlispor FK", "Akhisarspor": "Akhisar Belediyespor", "CD Aves": "Desportivo Aves|CD Aves"})
