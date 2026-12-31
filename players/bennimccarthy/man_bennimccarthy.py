# 베니 매카시 — 손으로 정한 값. build_bennimccarthy.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
COMP_D = {}
for _c, _ds in {"df": "1998-05-17 1999-05-13 2003-08-10 2003-08-29 2004-05-16 2004-08-20 2004-08-27 2006-05-14 2011-12-10", "dsf": "1999-04-14 2004-03-16 2006-03-22 2007-04-15 2010-01-14 2010-01-20 2011-01-26 2012-08-25",
 "dk": "1998-03-11 1999-03-24 2004-02-11 2006-03-15 2007-03-11 2007-12-18 2008-12-03 2009-12-02 2011-11-05",
 "elq": "1997-09-16 1997-09-30 1999-09-16 1999-09-30 2000-09-28 2001-09-27 2002-09-19 2002-10-03 2006-09-14 2006-09-28 2007-09-20 2007-10-04", "elg": "2006-10-19 2006-11-02 2006-11-23 2006-12-13",
 "cl16": "2004-02-25 2004-03-09 2005-02-23 2005-03-15", "clk": "2004-03-23 2004-04-07", "clsf": "2004-04-21 2004-05-04", "clf": "2004-05-26"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"에레디비시": "lg", "라리가": "lg", "프리메이라 리가": "lg", "프리미어리그": "lg", "남아공 1부": "lg", "UEFA컵": "elk", "인터토토컵": "elq", "챔스": "clg", "KNVB컵": "dc", "코파 델 레이": "dc", "포르투갈컵": "dc",
            "FA컵": "dc", "리그컵": "dc", "인터콘티넨털컵": "cwc", "텔콤 녹아웃": "dc"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1997-09-30": [2, 1, 1, 1, 1, 1], "1999-09-30": [2, 1, 2, 3, 1, 1], "1999-12-09": [2, 0, 7, 0, 1, 1], "1999-12-15": [1, 0, 0, 0, 1, 1], "2000-01-12": [2, 1, 3, 0, 1, 1], "2000-03-09": [2, 1, 0, 1, 1, 1],
       "2000-07-15": [1, 1, 0, 0, 1, 1], "2000-07-26": [1, 1, 0, 0, 1, 1], "2000-08-02": [2, 0, 1, 0, 1, 1], "2000-08-08": [1, 1, 0, 0, 1, 1], "2000-08-22": [2, 0, 2, 1, 1, 1], "2000-11-09": [2, 1, 0, 1, 1, 1],
       "2001-09-27": [2, 0, 4, 0, 1, 1], "2002-09-19": [1, 1, 0, 0, 1, 1], "2002-10-31": [1, 1, 0, 0, 1, 1], "2002-12-12": [2, 1, 0, 1, 1, 1], "2004-02-25": [1, 1, 0, 0, 1, 1], "2004-03-23": [1, 1, 0, 0, 1, 1],
       "2004-04-07": [2, 0, 2, 0, 1, 1], "2005-03-15": [2, 0, 1, 1, 1, 1], "2006-09-14": [1, 0, 0, 0, 1, 1], "2006-09-28": [2, 1, 2, 2, 1, 1], "2007-07-22": [1, 0, 0, 0, 1, 1], "2007-07-28": [2, 1, 2, 0, 1, 1]}
OPP_NAME = {"Vitesse": "Vitesse Arnhem", "Willem II": "Willem II Tilburg", "NAC": "NAC Breda", "MVV": "MVV Maastricht", "De Graafschap": "De Graafschap Doetinchem", "Utrecht": "FC Utrecht", "PSV": "PSV Eindhoven", "Roda JC": "Roda JC Kerkrade", "AZ": "AZ Alkmaar",
 "Croatia Zagreb": "GNK Dinamo Zagreb", "Olympiakos Piraeus": "Olympiacos Piraeus", "UDI '19": "UDI '19", "NEC": "NEC Nijmegen", "FC Twente": "FC Twente Enschede", "Oviedo": "Real Oviedo", "Lausanne-Sport": "FC Lausanne-Sport", "Aris T.": "Aris Thessaloniki",
 "Alavés": "Deportivo Alavés", "Numancia": "CD Numancia", "Deportivo": "Deportivo de La Coruña", "Pelister": "FK Pelister Bitola", "Zenit": "Zenit St. Petersburg", "Rijeka": "HNK Rijeka", "Crvena Zvezda": "Red Star Belgrade", "Shakhtar": "Shakhtar Donetsk",
 "Sigma Olomouc": "SK Sigma Olomouc", "Liberec": "FC Slovan Liberec", "Sport Lisboa e Benfica": "SL Benfica", "FC de Alverca": "FC Alverca", "OB": "Odense Boldklub", "Recreativo": "Recreativo Huelva", "Viking": "Viking FK", "Partizan": "FK Partizan Belgrade",
 "Man Utd": "Manchester United", "CSKA Mosc.": "CSKA Moscow", "Estoril Praia": "GD Estoril Praia", "PSG": "Paris Saint-Germain", "AA Coimbra": "Académica Coimbra", "Artmedia": "FC Artmedia Bratislava", "Vitória FC": "Vitória Setúbal FC", "Vitória SC": "Vitória Guimarães SC",
 "Sheff Utd": "Sheffield United", "RB Salzburg": "Red Bull Salzburg", "Wisla Krakow": "Wisla Kraków", "Charlton": "Charlton Athletic", "Luton": "Luton Town", "B Leverkusen": "Bayer 04 Leverkusen", "Vetra": "FK Vetra Vilnius (–2010)", "Larissa": "AE Larisa", "Derby": "Derby County",
 "Coventry": "Coventry City", "Hull": "Hull City", "Stoke": "Stoke City", "Nottm Forest": "Nottingham Forest", "Peterborough": "Peterborough United", "Wolves": "Wolverhampton Wanderers", "Oxford": "Oxford United", "Blackpool": "Blackpool FC"}
OPP_NAME.update({"Athletic Club": "Athletic Bilbao", "Atlético Madrid": "Atlético de Madrid", "Arsenal": "Arsenal FC", "Barcelona": "FC Barcelona", "Basel": "FC Basel 1893", "Benfica": "SL Benfica", "Birmingham": "Birmingham City", "Bolton": "Bolton Wanderers", "Burnley": "Burnley FC", "Celtic": "Celtic FC", "Chelsea": "Chelsea FC", "Espanyol": "RCD Espanyol Barcelona", "Everton": "Everton FC", "Feyenoord": "Feyenoord Rotterdam", "Fulham": "Fulham FC", "Inter": "Inter Milan", "Juventus": "Juventus FC", "Las Palmas": "UD Las Palmas", "Lens": "RC Lens", "Liverpool": "Liverpool FC", "Lyon": "Olympique Lyon", "Mallorca": "RCD Mallorca", "Marseille": "Olympique Marseille", "Middlesbrough": "Middlesbrough FC", "Monaco": "AS Monaco", "Málaga": "Málaga CF", "Nancy": "AS Nancy-Lorraine", "Newcastle": "Newcastle United", "Osasuna": "CA Osasuna", "Portsmouth": "Portsmouth FC", "Reading": "Reading FC", "Real Valladolid": "Real Valladolid CF", "Sevilla": "Sevilla FC", "Sunderland": "Sunderland AFC", "Tottenham": "Tottenham Hotspur", "Udinese": "Udinese Calcio", "Valencia": "Valencia CF", "Villarreal": "Villarreal CF", "Watford": "Watford FC", "West Brom": "West Bromwich Albion", "West Ham": "West Ham United", "Wigan": "Wigan Athletic", "Blackburn": "Blackburn Rovers", "Racing Santander": "Racing Santander", "Man City": "Manchester City"})
NAME_D = {"2003-08-24": "Clube Futebol Estrela da Amadora", "2004-01-24": "Clube Futebol Estrela da Amadora"}
# 직접 연 글로 출전을 확인하지 못한 파이리츠 두 경기는 뺌
DROP_GAMES = {"2011-10-22", "2012-02-26"}
ADD_GAMES = []
ADD_GOALS = [("2011-08-12", "Black Leopards", "70", 1, 0, 0)]
ADD_ASSISTS = [("2007-01-27", "Luton", "10", 0, 0, "Matt Derbyshire")]
DROP = {("2011-10-22", "goal", "5"),
        ("2005-03-15", "assist", "69")}   # 조르즈 코스타: 콰레스마 코너를 톨도가 흘린 공(Record·UEFA)
# 저장본의 '프리킥에서 이어진 패스' 표기가 PK로 잘못 읽힌 두 골
NOT_PK = {("2003-08-17", "23"), ("2004-03-13", "72")}
SC_FIX = {("2012-05-19", "61"): ("2", "2")}
MIN_FIX = {"2009-12-02": 120, "2011-01-26": 14, "2011-08-12": 28, "2011-11-05": 85, "2012-08-25": 45, "2012-02-15": 90, "2012-03-17": 90, "2012-05-19": 90}
MIN_EST = {"2011-08-12"}
# 스왈로스전 두 골: 직접 읽은 글로는 85분 안, 0-1 뒤라는 것만 알 수 있어 1~85분을 셋으로 나눈 자리(추정)
MINUTE_FIX = {("2011-11-05", "73"): "28", ("2011-11-05", "79"): "57", ("2012-05-19", "90+2"): "90+4", ("2003-11-26", "49"): "50", ("2004-12-07", "85"): "86"}
FIN_FIX = {"2000-11-09": [5, 3]}   # 경기장 스코어. 공식 처리는 3-0
A_NO = {}
SCORER = {}
LAB_D = {}
def relabel(l): return re.sub(r"^남아공 1부", "남아프리카공화국 1부", l)
MAN_ELO = {"1997-09-30": 1562, "1998-10-29": 930, "1999-09-30": 1599, "1999-12-15": 1627, "2000-01-12": 1627, "2000-07-15": 1322, "2000-08-08": 1530, "2000-08-22": 1530, "2000-11-09": 1609, "2002-09-19": 1465, "2003-08-24": 1395, "2003-12-17": 1459, "2004-01-24": 1395, "2004-10-24": 1581, "2005-03-05": 1581, "2007-07-22": 1359, "2007-07-28": 1359, "2009-09-22": 1619, "2011-08-12": 1269, "2011-11-05": 1400, "2012-03-17": 1377, "2012-05-19": 1293}
# 도움을 적은 곳이 한 곳(또는 한 계열)뿐인 것
ONE = {("1998-08-28", 83), ("1998-09-13", 6), ("2000-08-08", 22), ("2002-05-05", 38), ("2004-01-17", 21), ("2005-12-17", 40), ("2006-04-14", 43), ("2007-01-27", 10)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in _S)]"
def _add(d, o, m, a, b, s): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='assist', minute='{m}', minute_fixed='{m}', gf_before={a}, ga_before={b}, scorer='{s}', pk_word=0))"
VARIANTS = {"noone": "_S = ONE\n" + _rm, "nolyon": "_S = {('2004-03-23', 44)}\n" + _rm, "costa": _add("2005-03-15", "Inter", 69, 0, 2, "Jorge Costa"), "noluton": "_S = {('2007-01-27', 10)}\n" + _rm, "mokoena": _add("2007-03-11", "Man City", 28, 0, 0, "Aaron Mokoena"),
 "nocapucho": "_S = {('2002-02-10', 53)}\n" + _rm, "nopirates": "GAMES[:] = [g for g in GAMES if g['date'] < '2011-07-01']\nEVENTS[:] = [e for e in EVENTS if e['date'] < '2011-07-01']"}
