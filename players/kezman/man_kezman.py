# 마테야 케주만 — 손으로 정한 값. build_kezman.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
GOAL_FIX = {}
COMP_D = {"1998-10-10": "dk", "1999-06-23": "dsf", "1999-06-26": "df", "2008-09-24": "dc", "2008-11-12": "dc", "2009-01-14": "dk", "2009-02-04": "dsf", "2010-07-28": "df"}
CUPS = ("네덜란드컵", "잉글랜드 리그컵", "FA컵", "코파 델 레이", "튀르키예컵", "쿠프 드 프랑스", "유고슬라비아컵", "홍콩 리그컵", "홍콩 FA컵")
def comp_of(g):
    d, c, r = g["date"], g["comp"], g["round"]
    if d in COMP_D: return COMP_D[d]
    if c == "챔피언스리그 예선": return "clq"
    if c == "챔피언스리그": return "cl16" if "16" in r else "clk" if r.startswith("Quarter") else "clsf" if r.startswith("Semi") else "clg"
    if c == "컵위너스컵": return "elq" if r.startswith("1R") else "elk"
    if c == "UEFA컵": return "elq" if r.startswith(("1R", "1라운드", "First Round")) else "elg" if "Group" in r or "조별" in r else "elk"
    if c == "유로파리그": return "elg"
    if c == "AFC컵": return "ac2"
    if "슈퍼컵" in c: return "df"
    if c in CUPS:
        if r.startswith(("Semi", "준결승")): return "dsf"
        if r.startswith(("Quarter", "8강")): return "dk"
        return "df" if r in ("Final", "결승") else "dc"
    return "lg"
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg", "ac2") or "조별" in g["round"] or g["date"] in TIE else 1
# 두 경기 합산: [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장] — raw/two_leg_ties.csv에서 만듦
TIE = {}
for _r in rd("two_leg_ties.csv"):
    _a, _b = [int(x) for x in _r["leg1"].split(" ")[0].split("-")]
    TIE[_r["leg1_date"]] = [1, int("(H)" in _r["leg1"]), 0, 0, 1, 1]
    TIE[_r["leg2_date"]] = [2, int("(H)" in _r["leg2"]), _a, _b, 1, 1]
OPP_NAME = {"AS Monaco FC": "AS Monaco", "Athletic Club": "Athletic Bilbao", "Besiktas": "Beşiktaş JK", "Blackburn Rovers FC": "Blackburn Rovers", "Borac Čačak": "FK Borac 1926 Cacak", "Budućnost Podgorica": "Buducnost Podgorica", "Cadiz CF": "Cádiz CF",
 "Belshina Bobruisk": "Belshina Bobruisk", "FK Minsk": "FC Minsk", "Genclerbirligi OFTAS": "Genclerbirligi Oftasspor", "Milicionar": "FK Milicionar", "Železnik": "FK Zeleznik", "Priština": "FK Pristina", "Sutjeska": "FK Sutjeska Niksic", "Proleter Zrenjanin": "FK Proleter Zrenjanin",
 "Hajduk Beograd": "FK Hajduk Beograd", "Crvena zvezda": "Red Star Belgrade", "Deportivo Alaves": "Deportivo Alavés", "Deportivo A Coruña": "Deportivo A Coruña|Deportivo de La Coruña", "RC Deportivo La Coruna": "Deportivo A Coruña|Deportivo de La Coruña",
 "East Bengal": "East Bengal FC", "FC Girondins de Bordeaux": "FC Girondins Bordeaux", "FC Lorient Bretagne Sud": "FC Lorient", "FC Sochaux": "FC Sochaux-Montbéliard", "FC Sochaux-Montbeliard": "FC Sochaux-Montbéliard",
 "FK Dinamo Moskva": "Dynamo Moscow|Dinamo Moscow", "FK Kuban Krasnodar": "Kuban Krasnodar", "FK Moskva": "FC Moscow", "FK Rostov": "FC Rostov", "FK Rubin Kazan": "Rubin Kazan", "FK Spartak Moskva": "Spartak Moscow", "Flora Tallinn": "FC Flora Tallinn",
 "Gazelec Ajaccio": "Gazélec Football Club Olympique Ajaccio", "Gaziantepspor (1969-2020)": "Gaziantepspor", "Genclerbirligi": "Genclerbirligi Ankara", "Genclerbirligi SK": "Genclerbirligi Ankara", "Hajduk Kula": "FK Hajduk Kula",
 "Istanbul BBSK": "Istanbul Büyüksehir Belediyespor|Büyüksehir Belediyespor", "Kitchee SC": "Kitchee", "LOSC Lille Metropole": "LOSC Lille", "Lazio": "SS Lazio", "Le Mans UC 72": "Le Mans Union Club 72|Le Mans FC", "Le Mans FC": "Le Mans Union Club 72|Le Mans FC",
 "MKE Ankaragucu": "MKE Ankaragücü", "Malaga CF": "Málaga CF", "Mogren": "FK Mogren Budva", "NT Realty Wofoo Tai Po": "Tai Po", "TSW Pegasus": "Hong Kong Pegasus", "Obilić": "FK Obilic", "Olympique de Marseille": "Olympique Marseille",
 "PFK CSKA Moskva": "CSKA Moscow", "PFK Krylia Sovetov Samara": "Krylya Sovetov Samara", "PFK Spartak Nalchik": "Spartak Nalchik", "RFK Terek Groznyi": "Terek Grozny|Akhmat Grozny", "RC Celta de Vigo": "Celta de Vigo", "Racing Club de Lens": "RC Lens",
 "Rad": "FK Rad", "Radnički Kragujevac": "FK Radnicki 1923 Kragujevac", "Radnički Niš": "FK Radnicki Nis", "Real Betis Balompie": "Real Betis Balompié", "Real Racing Club": "Racing Santander", "Real Sociedad de Futbol": "Real Sociedad", "Rijeka": "HNK Rijeka",
 "Sartid Smederevo": "FK Sartid Smederevo", "Shakhtyor Soligorsk": "Shakhter Soligorsk", "Spartak Subotica": "FK Spartak Subotica", "Stade Rennais FC 1901": "Stade Rennais FC", "Toulouse FC": "FC Toulouse", "US Boulogne Cote d'Opale": "US Boulogne",
 "Vojvodina": "FK Vojvodina Novi Sad", "Zemun": "FK Zemun", "ČSK Čelarevo": "CSK Celarevo", "Čukarički": "FK Cukaricki"}
NAME_D = {"2007-10-02": "CSKA Moscow", "2007-12-12": "CSKA Moscow"}
DROP_GAMES = set(); ADD_GAMES = []; ADD_GOALS = []; ADD_ASSISTS = []; DROP = set(); NOT_PK = set(); SC_FIX = {}; MIN_FIX = {}
def est_of(g): return "90분 추정" in g["note"] or "120분 추정" in g["note"]
MINUTE_FIX = {("2001-11-28", "65"): "70", ("2006-11-23", "19"): "18"}   # 70분: 좁힌 구간 60~80분의 가운데. 18분: 이미 수록된 상대 선수 자료와 같은 골
FIN_FIX = {}; A_NO = {}
SCORER = {}
LAB_D = {"2009-01-25": "프랑스 4부 2008-09 9위/18팀 (CFA Groupe B, 리그 수준 추정)"}
TAG = {"세르비아 1부": "First League of FR Yugoslavia", "에스토니아 1부": "Meistriliiga", "크로아티아 1부": "Prva HNL", "덴마크 1부": "Danish Superliga", "벨라루스 1부": "Belarusian Premier League", "홍콩 1부": "Hong Kong First Division",
       "인도 1부": "I-League", "에이르스터 디비시(네덜란드 2부)": "Eerste Divisie", "잉글랜드 4부": "Football League Two, 리그 수준 추정", "튀르키예 3부": "TFF Second League, 리그 수준 추정", "스페인 3부": "Segunda División B Grupo I, 리그 수준 추정", "러시아 1부": "Russian Premier League"}
def relabel(l):
    k = next((k for k in TAG if l.startswith(k + " ")), None)
    return l.split(" (")[0] + f" ({TAG[k]})" if k else l
MAN_ELO = {"1998-09-12": 1413, "1999-03-03": 1395, "1999-03-06": 1356, "1999-07-14": 1347, "1999-07-21": 1347, "1999-08-04": 1519, "1999-10-16": 1425, "1999-10-30": 1579, "1999-11-05": 1425, "1999-11-20": 1428, "1999-11-24": 1349, "1999-12-01": 1431, "1999-12-11": 1349, "1999-12-18": 1444, "2000-03-01": 1432, "2000-03-04": 1423, "2000-03-18": 1420, "2000-03-25": 1325, "2000-04-02": 1579, "2000-04-15": 1425, "2000-04-29": 1450, "2000-05-06": 1424, "2000-05-13": 1349, "2000-05-20": 1444, "2001-01-24": 1358, "2003-02-05": 1380, "2005-01-08": 1301, "2005-10-20": 1488, "2006-09-14": 1441, "2006-09-28": 1441, "2007-03-17": 1516, "2008-01-16": 1113, "2008-01-23": 1148, "2008-03-21": 1387, "2009-01-25": 1076, "2011-02-13": 1105, "2011-03-31": 935, "2011-04-13": 1228, "2011-04-22": 991, "2011-05-21": 890, "2011-05-29": 950, "2011-09-23": 1439, "2011-10-14": 1393}
# 도움을 적은 곳이 한 곳뿐인 것
ONE = {("2000-11-08", 45), ("2000-12-17", 22), ("2002-10-26", 36), ("2002-10-26", 68), ("2003-05-10", 47), ("2003-05-10", 85), ("2004-05-02", 58), ("2006-10-15", 20)}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in {set(k)!r})]"
def _add(d, o, m, gf, ga, sc): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='assist', minute='{m}', gf_before={gf}, ga_before={ga}, scorer='{sc}', pk_word='0'))"
VARIANTS = {"noone": _rm(*ONE), "noaz": _rm(("2000-12-17", 22)), "nogro": _rm(("2001-01-31", 41)), "noexc": _rm(("2003-05-10", 47), ("2003-05-10", 85)), "noexc32": _rm(("2003-05-10", 32)), "nofan": _rm(("2002-10-26", 36), ("2002-10-26", 68), ("2004-05-02", 58)),
            "noaux": _rm(("2002-10-30", 64)), "maxi": _add("2006-01-21", "Real Zaragoza", 27, 0, 0, "Maxi Rodriguez"), "nec89": _add("2004-04-17", "NEC Nijmegen", 89, 2, 0, "Mark van Bommel"), "aux34": _add("2002-10-30", "AJ Auxerre", 34, 0, 0, "Arnold Bruggink"),
            "utr65": "MINUTE_FIX.pop(('2001-11-28', '65'))"}
