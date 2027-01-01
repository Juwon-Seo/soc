# 얀 콜레르 — 손으로 정한 값. build_koller.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"1999-11-04": "1999-11-02"}   # uefa.com 경기 페이지·위키백과 시즌 문서
GOAL_FIX = {"1998-05-03": -1}   # 73분 2-1 중단 뒤 0-5 몰수: 출전만 세고 골은 뺌(다른 선수의 중단·몰수 경기와 같게)
COMP_D = {"1998-02-03": "dk", "1999-02-20": "dk", "2001-01-24": "dk", "1999-04-11": "dsf", "1999-05-22": "dsf", "2000-08-05": "df", "2001-07-11": "dk", "2003-07-16": "dk", "2002-07-30": "dsf", "2003-07-21": "dsf", "2003-07-28": "df"}
def comp_of(g):
    d, c, r = g["date"], g["comp"], g["round"]
    if d in COMP_D: return COMP_D[d]
    if c == "챔피언스리그": return "clq" if r.startswith("예선") else "clg"
    if c == "UEFA컵": return "elf" if r == "Finale" else "elsf" if r == "Halbfinale" else "elq" if r.startswith(("예선", "1라운드", "1. Runde")) else "elk"
    if c == "인터토토컵": return "elq"
    return {"벨기에컵": "dc", "벨기에 리그컵": "dc", "DFB포칼": "dc", "쿠프 드 라 리그": "dc", "쿠프 드 프랑스": "dc", "러시아컵": "dc"}.get(c, "lg")
def ko_of(g, comp): return 0 if comp in ("lg", "clg") or g["date"] in TIE else 1
# 두 경기 합산: [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장] — raw/two_leg_ties.csv에서 만듦
TIE = {}
for _r in rd("two_leg_ties.csv"):
    _a, _b = [int(x) for x in _r["leg1"].split(" ")[0].split("-")]
    TIE[DATE_FIX.get(_r["leg1_date"], _r["leg1_date"])] = [1, int("(H)" in _r["leg1"]), 0, 0, 1, 1]
    TIE[DATE_FIX.get(_r["leg2_date"], _r["leg2_date"])] = [2, int("(H)" in _r["leg2"]), _a, _b, 1, 1]
OPP_NAME = {"FK SVARC Benesov": "FK Svarc Benesov", "SKP Union Cheb": "FC Union Cheb", "SK Slavia Praha": "SK Slavia Prague", "FK Jablonec": "FK Jablonec nad Nisou", "SK Sigma Olomouc MZ": "SK Sigma MZ Olomouc",
 "RSC Charleroi": "Royal Charleroi SC", "Sporting Charleroi": "Royal Charleroi SC", "Eendracht Aalst": "SC Eendracht Aalst", "Germinal Beerschot": "Germinal Beerschot Antwerpen", "KFC Verbroedering Geel": "AS Verbroedering Geel",
 "SCT Olimpija Ljubljana": "NK Olimpija Ljubljana", "1. FC Nürnberg": "1.FC Nuremberg", "Hansa Rostock": "FC Hansa Rostock", "Bayern München": "FC Bayern Munich", "Dynamo Kiew": "Dynamo Kyiv", "FC Liverpool": "Liverpool FC",
 "Boavista Porto": "Boavista FC", "Energie Cottbus": "FC Energie Cottbus", "TSV 1860 München": "TSV 1860 Munich", "FC Kopenhagen": "FC Copenhagen", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln",
 "Werder Bremen": "SV Werder Bremen", "Slovan Liberec": "FC Slovan Liberec", "AC Mailand": "AC Milan", "FC Arsenal": "Arsenal FC", "Lokomotive Moskau": "Lokomotiv Moskau", "EGC Wirges": "SpVgg EGC Wirges", "Austria Wien": "Austria Vienna",
 "FC Sochaux": "FC Sochaux-Montbéliard", "1. FSV Mainz 05": "1.FSV Mainz 05", "AS Nancy Lorraine": "AS Nancy-Lorraine", "AS Saint Etienne": "AS Saint-Étienne", "Stade Rennais FC 1901": "Stade Rennais FC", "CS Sedan Ardennes": "CS Sedan-Ardennes",
 "Paris Saint Germain FC": "Paris Saint-Germain", "Racing Club De Lens": "RC Lens", "Le Mans FC": "Le Mans Union Club 72", "FC Girondins De Bordeaux": "FC Girondins Bordeaux", "Toulouse FC": "FC Toulouse", "Stade De Reims": "Stade Reims",
 "Lille OSC": "LOSC Lille", "Olympique De Marseille": "Olympique Marseille", "FC Sochaux Montbeliard": "FC Sochaux-Montbéliard", "Olympique Lyonnais": "Olympique Lyon", "ES Troyes AC": "ESTAC Troyes", "Benfica Lissabon": "SL Benfica", "Lazio": "SS Lazio",
 "FK Shinnik Yaroslavl": "Shinnik Yaroslavl", "PFK Spartak Nalchik": "Spartak Nalchik", "FK Leon Saturn": "Saturn Ramenskoe", "PFK Cska Moskva": "CSKA Moscow", "FK Lokomotiv Moskva": "Lokomotiv Moscow", "FK Luch Vladivostok": "Luch Vladivostok",
 "FK Zenit": "Zenit St. Petersburg", "FK Tom Tomsk": "Tom Tomsk", "FK Khimki": "FC Khimki", "FK Amkar Perm": "Amkar Perm", "FK Dinamo Moskva": "Dynamo Moscow|Dinamo Moscow", "FK Spartak Moskva": "Spartak Moscow", "FK Moskva": "FC Moscow",
 "FK Rubin Kazan": "Rubin Kazan", "RFK Akhmat Groznyi": "Akhmat Grozny", "FK Rostov": "FC Rostov", "FK Kuban Krasnodar": "Kuban Krasnodar", "Aviron Bayonnais FC": "Aviron Bayonnais", "EFC Frejus Saint Raphael": "ÉFC Fréjus Saint-Raphaël",
 "Thonon Evian Grand Geneve FC": "FC Évian Thonon Gaillard", "Stade Plabennecois Football": "Stade Plabennecois", "Luzenac Ariege Pyrenees": "Luzenac Ariège Pyrénées", "Pacy Menilles Racing Club": "Pacy Vallée d'Eure Football", "Hyeres FC": "Hyères 83 FC",
 "US Creteil Lusitanos": "US Créteil-Lusitanos", "Rodez Aveyron Football": "Rodez AF", "RC Strasbourg Alsace": "RC Strasbourg Alsace", "En Avant Guingamp": "EA Guingamp", "SR Colmar": "Sports Réunis Colmar", "UJA Maccabi Paris Metropole": "UJA Maccabi Paris Métropole",
 "US Orleans Loiret": "US Orléans", "FC Rouen": "FC Rouen 1899"}
NAME_D = {}
DROP_GAMES = set(); ADD_GAMES = []; ADD_GOALS = []; ADD_ASSISTS = []
DROP = {("1998-05-03", "goal", "6")}
NOT_PK = set()
SC_FIX = {("1999-09-30", "64"): (2, 0), ("1999-10-03", "32"): (0, 1), ("1999-10-21", "17"): (0, 0), ("1999-10-21", "35"): (1, 0)}
# 체코 리그 교체 투입(시각 자료 없음): 투입 시각이 확인된 교체 출전의 평균으로 봄. 53분 도움·60분 경고가 있는 두 경기는 하프타임 투입(45분)
SUB_AVG = round(sum(_m) / len(_m)) if (_m := [int(g["min"]) for g in GAMES if g["lineup"] == "substitutes" and "추정" not in g["note"]]) else 25
MIN_FIX = {g["date"]: SUB_AVG for g in GAMES if g["lineup"] == "substitutes" and "추정" in g["note"]}
MIN_FIX.update({"1995-11-05": 45, "1995-11-26": 45})
FULL_CUP = {"2000-11-04", "2001-01-17", "2001-01-24"}   # 선수 기록표: 컵 3경기 선발 3·교체 아웃 0
def est_of(g): return g["date"] in MIN_FIX or "추정" in g["note"].replace("추정: 없음", "") and g["date"] not in FULL_CUP
MIN_EST = set()
MINUTE_FIX = {("2003-07-16", "30"): "31", ("2005-08-06", "82"): "81"}   # 로시츠키 자료와 같은 골이라 시각을 맞춤
FIN_FIX = {}
A_NO = {}
SCORER = {"Tomáš Rosický (Elfmeter)": "Tomáš Rosický"}
LAB_D = {}
TAG = {"체코 1부": "Czech First League", "벨기에 1부": "Belgian First Division", "벨기에 2부": "Tweede Klasse, 리그 수준 추정", "러시아 1부": "Russian Premier League", "프랑스 3부": "Championnat National, 리그 수준 추정",
       "슬로베니아 1부": "Slovenian PrvaLiga", "키프로스 1부": "Cypriot First Division", "2. 분데스리가": "2. Bundesliga"}
def relabel(l):
    k = next((k for k in TAG if l.startswith(k + " ")), None)
    return l.split(" (")[0] + f" ({TAG[k]})" if k else l
# 앞 세 값은 기본 빌드에 없는 골·도움(반대값 계산용)
MAN_ELO = {"1998-05-03": 1300, "2003-08-31": 978, "2008-11-03": 1525, "1995-05-24": 1450, "1995-07-29": 1497, "1996-09-15": 1337, "1996-09-21": 1686, "1996-10-19": 1435, "1996-10-27": 1481, "1996-11-02": 1362, "1996-11-16": 1393, "1997-02-15": 1337, "1997-04-12": 1362, "1997-11-22": 1443, "1998-01-31": 1466, "1998-02-03": 1443, "1998-02-08": 1439, "1998-02-28": 1568, "1998-03-15": 1395, "1998-03-22": 1443, "1998-08-17": 1401, "1998-08-30": 1330, "1998-09-02": 1401, "1998-09-05": 1367, "1998-09-18": 1697, "1998-09-26": 1527, "1998-10-23": 1708, "1998-10-31": 1474, "1998-11-08": 1412, "1998-11-14": 1595, "1998-11-27": 1566, "1998-12-05": 1534, "1999-01-09": 1285, "1999-01-23": 1367, "1999-01-30": 1671, "1999-02-20": 1461, "1999-03-06": 1527, "1999-03-10": 1461, "1999-04-02": 1708, "1999-04-24": 1412, "1999-05-01": 1595, "1999-05-05": 1278, "1999-05-16": 1534, "1999-08-15": 1407, "1999-09-30": 1407, "1999-10-03": 1542, "1999-10-13": 1449, "1999-10-24": 1376, "1999-11-07": 1467, "1999-11-19": 1638, "1999-11-28": 1517, "1999-12-11": 1387, "2000-01-23": 1495, "2000-01-29": 1351, "2000-02-12": 1431, "2000-03-05": 1542, "2000-03-11": 1449, "2000-03-26": 1454, "2000-04-22": 1517, "2000-07-26": 1417, "2000-08-19": 1576, "2000-08-26": 1400, "2000-09-05": 1504, "2000-09-16": 1344, "2000-11-25": 1584, "2000-12-16": 1369, "2001-02-02": 1504, "2001-02-18": 1344, "2001-02-24": 1576, "2001-05-20": 1369, "2002-08-31": 935, "2005-08-22": 1448, "2008-08-31": 1541, "2008-09-27": 1653, "2009-04-10": 1454, "2009-04-25": 1599, "2009-05-30": 1636, "2009-08-16": 1454, "2009-08-22": 1560, "2009-10-18": 1636, "2010-01-16": 1237, "2010-05-21": 1223, "2010-08-14": 1346, "2010-09-03": 1241, "2010-09-15": 1215, "2010-09-24": 1208, "2010-09-28": 1095, "2010-11-26": 1255, "2010-12-17": 1196, "2011-02-04": 1241, "2011-02-18": 1215, "2011-03-12": 1095, "2011-03-19": 1196, "2011-04-01": 1305}
# 도움을 적은 곳이 한 곳(또는 한 계열)뿐인 것
ONE = {(e["date"], int(e["minute"])) for e in EVENTS if e["type"] == "assist" and "한 계열뿐" in e["flags"] and e["date"] not in ("2008-08-31", "2008-07-30")}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in {set(k)!r})]"
def _add(d, m): return f"EVENTS.append(dict(next(e for e in rd('all_events.csv') if e['date'] == '{d}' and e['minute'] == '{m}'), type='assist', pk_word='0'))"
VARIANTS = {"noone": _rm(*ONE), "antwerp": "EVENTS.append(next(e for e in rd('all_events.csv') if e['date'] == '1998-05-03' and e['type'] == 'goal'))\nfor g in GAMES: g['goals'] += g['date'] == '1998-05-03'",
            "nobelcup": f"GAMES[:] = [g for g in GAMES if g['date'] not in {FULL_CUP!r}]", "wirges": _add("2003-08-31", "13"), "gambino": _add("2003-11-22", "32"), "bober": _add("2008-11-03", "57"),
            "norosicky": _rm(("2003-07-16", 30)), "nomisimovic": _rm(("2008-03-16", 12)), "nokringe55": _rm(("2005-08-06", 55)), "notikh": _rm(("2008-08-31", 68)), "nosavin": _rm(("2008-07-30", 41)), "nopiq": _rm(("2007-10-31", 67)),
            "noewerthon": _rm(("2004-05-08", 80)), "nolok": _rm(*[k for k in ONE if "1996-08" < k[0] < "1999-06"]), "olim10": "SC_FIX[('1999-09-30', '64')] = (1, 0)", "ger00": "for e in EVENTS:\n    if e['date'] == '1999-10-03': e['ga_before'] = 0",
            "lommeldc": "COMP_D['1998-02-03'] = 'dc'"}
