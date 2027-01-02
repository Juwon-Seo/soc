# 밀란 바로시 — 손으로 정한 값. build_baros.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def TAIL(ls):   # 라벨 꼬리(기존 선수 라벨과 같은 모양)
    return " (Czech First League)" if ls.startswith("체코 1부") else ""
# 컵·유럽 대회 단계(국내컵 dc 16강까지 · dk 8강 · dsf 준결승 · df 결승)
CUP = {"2002-12-18": "dk", "2003-03-02": "df", "2005-01-11": "dsf", "2005-01-25": "dsf", "2005-02-27": "df", "2008-03-08": "dk", "2008-04-05": "dsf", "2008-05-17": "df",
       "2007-03-31": "df", "2008-01-16": "dk", "2009-01-27": "dk", "2011-02-03": "dk", "2011-03-02": "dk", "2016-03-16": "dk", "2019-04-03": "dk",
       "2004-08-10": "clq", "2004-08-24": "clq", "2005-02-22": "cl16", "2005-03-09": "cl16", "2005-04-05": "clk", "2005-04-13": "clk", "2005-04-27": "clsf", "2005-05-03": "clsf", "2005-05-25": "clf", "2007-02-21": "cl16",
       "2008-09-18": "elq", "2008-10-02": "elq", "2008-10-23": "elg", "2008-11-06": "elg", "2008-11-27": "elg", "2008-12-03": "elg"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if c in ("TS1", "GB1", "FR1", "TR1", "TS1PO"): return "lg"
    if c in ("GBCS", "FRCH"): return "df"                        # 커뮤니티 실드·트로페 데 샹피옹
    if d in CUP: return CUP[d]
    return {"CL": "clg", "UEFA": "elk", "ELQ": "elq", "EL": "elg"}.get(c, "dc")
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE or g["date"] in ("2008-11-13", "2009-01-08", "2009-01-27") else 1   # 튀르키예컵 조별 단계
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2002-11-28": [1, 0, 0, 0, 1, 1], "2002-12-12": [2, 1, 1, 0, 1, 1], "2003-02-20": [1, 0, 0, 0, 1, 1], "2003-03-20": [2, 1, 1, 1, 1, 1], "2004-02-26": [1, 1, 0, 0, 1, 1], "2004-03-03": [2, 0, 2, 0, 1, 1],
       "2004-03-11": [1, 1, 0, 0, 1, 1], "2004-03-25": [2, 0, 1, 1, 1, 1], "2004-08-10": [1, 0, 0, 0, 1, 1], "2004-08-24": [2, 1, 2, 0, 1, 1], "2005-01-11": [1, 1, 0, 0, 1, 1], "2005-01-25": [2, 0, 1, 0, 1, 1],
       "2005-02-22": [1, 1, 0, 0, 1, 1], "2005-03-09": [2, 0, 3, 1, 1, 1], "2005-04-05": [1, 1, 0, 0, 1, 1], "2005-04-13": [2, 0, 2, 1, 1, 1], "2005-04-27": [1, 0, 0, 0, 1, 1], "2005-05-03": [2, 1, 0, 0, 1, 1],
       "2007-02-21": [1, 0, 0, 0, 1, 1], "2008-09-18": [1, 0, 0, 0, 1, 1], "2008-10-02": [2, 1, 4, 3, 1, 1], "2009-02-18": [1, 0, 0, 0, 1, 1], "2009-02-26": [2, 1, 0, 0, 1, 1], "2009-03-19": [2, 1, 1, 1, 1, 1],
       "2009-07-16": [1, 0, 0, 0, 1, 1], "2009-07-23": [2, 1, 1, 1, 1, 1], "2009-07-30": [1, 0, 0, 0, 1, 1], "2009-08-20": [1, 1, 0, 0, 1, 1], "2010-08-19": [1, 1, 0, 0, 1, 1], "2010-08-26": [2, 0, 2, 2, 1, 1],
       "2011-02-03": [1, 0, 0, 0, 1, 1], "2011-03-02": [2, 1, 2, 3, 1, 1], "2016-03-16": [1, 0, 0, 0, 1, 0], "2016-07-28": [1, 0, 0, 0, 1, 1], "2016-08-03": [2, 1, 2, 1, 1, 1], "2016-08-25": [2, 1, 1, 0, 1, 1]}
OPP_NAME = {"Slezský FC Opava": "Slezsky FC Opava", "SFC Opava": "Slezsky FC Opava", "FK Viktoria Žižkov": "FK Viktoria Zizkov", "FC Viktoria Plzeň": "FC Viktoria Plzen", "FC Karviná": "MFK Karvina", "MFK Karviná": "MFK Karvina",
 "FK Chmel Blšany": "FK Chmel Blsany", "SK Slavia Praha": "SK Slavia Prague", "Slavia Prague": "SK Slavia Prague", "SK České Budějovice": "SK Ceske Budejovice", "FC Dukla Příbram": "FC Dukla Pribram", "FC Marila Příbram": "FK Marila Pribram",
 "SK Hradec Králové": "SK Hradec Kralove", "FC Hradec Králové": "FC Hradec Kralove", "Barcelona": "FC Barcelona", "Arsenal": "Arsenal FC", "Chelsea": "Chelsea FC", "WBA": "West Bromwich Albion", "West Brom": "West Bromwich Albion",
 "FC Basel": "FC Basel 1893", "Valencia": "Valencia CF", "Tottenham": "Tottenham Hotspur", "Southampton": "Southampton FC", "Middlesbrough": "Middlesbrough FC", "Fulham": "Fulham FC", "Sunderland": "Sunderland AFC", "Everton": "Everton FC",
 "Celtic": "Celtic FC", "Portsmouth": "Portsmouth FC", "Auxerre": "AJ Auxerre", "Marseille": "Olympique Marseille", "Wolves": "Wolverhampton Wanderers", "Olympiacos": "Olympiacos Piraeus", "Deportivo": "Deportivo de La Coruña",
 "Millwall": "Millwall FC", "Watford": "Watford FC", "Burnley": "Burnley FC", "Leverkusen": "Bayer 04 Leverkusen", "Juventus": "Juventus FC", "Blackburn": "Blackburn Rovers", "West Ham": "West Ham United", "Wycombe": "Wycombe Wanderers",
 "Liverpool": "Liverpool FC", "Charlton": "Charlton Athletic", "Doncaster": "Doncaster Rovers", "Newcastle": "Newcastle United", "Bolton": "Bolton Wanderers", "Man Utd": "Manchester United", "Man City": "Manchester City",
 "Birmingham": "Birmingham City", "Wigan": "Wigan Athletic", "Scunthorpe": "Scunthorpe United", "Leicester": "Leicester City", "Sheff Utd": "Sheffield United", "Girondins Bordeaux": "FC Girondins Bordeaux", "ES Troyes AC": "ESTAC Troyes",
 "Lille OSC": "LOSC Lille", "FC Sochaux": "FC Sochaux-Montbéliard", "AS Nancy": "AS Nancy-Lorraine", "Stade Rennais": "Stade Rennais FC", "Toulouse FC": "FC Toulouse", "Le Mans UC 72": "Le Mans Union Club 72", "RC Strasbourg": "RC Strasbourg Alsace",
 "US Créteil": "US Créteil-Lusitanos", "Preston": "Preston North End", "Cardiff": "Cardiff City", "Eskişehirspor": "Eskisehirspor", "Fenerbahçe": "Fenerbahce", "İstanbul Büyükşehir Belediyespor": "Büyüksehir Belediyespor", "Hacettepe": "Hacettepe Spor",
 "Ankaragücü": "MKE Ankaragücü", "Gençlerbirliği": "Genclerbirligi Ankara", "Gençlerbirliği SK": "Genclerbirligi Ankara", "Beşiktaş": "Beşiktaş JK", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Altay": "Altay SK", "FC Tobol": "Tobol Kostanay",
 "FC Levadia Tallinn": "Levadia Tallinn", "Kasımpaşa": "Kasimpasa", "Sturm Graz": "SK Sturm Graz", "Diyarbakırspor": "Diyarbakirspor", "Karabükspor": "Kardemir Karabükspor", "Kardemir Karabükspor": "Kardemir Karabükspor", "SK Dynamo České Budějovice": "SK Dynamo Ceske Budejovice",
 "FC Vysočina Jihlava": "FC Vysocina Jihlava", "1.FK Příbram": "FK Pribram", "1. FK Příbram": "FK Pribram", "FK Dukla Praha": "FK Dukla Prague", "1.FC Slovácko": "1.FC Slovacko", "1. FC Slovácko": "1.FC Slovacko", "FK Baumit Jablonec": "FK Jablonec",
 "Körfez FK": "Körfez FK", "Çaykur Rizespor": "Caykur Rizespor", "FK Mladá Boleslav": "FK Mlada Boleslav", "Bohemians Praha 1905": "Bohemians Prague 1905", "Bohemians 1905": "Bohemians Prague 1905", "FC Baník Ostrava": "FC Banik Ostrava",
 "FC Fastav Zlín": "FC Zlin", "Slovan Liberec": "FC Slovan Liberec", "Sparta Prague": "AC Sparta Praha", "PAOK": "PAOK Thessaloniki", "ATK/TJ Sokol Lanžhot": "TJ Sokol Lanzhot", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Port Vale": "Port Vale FC"}
# 2016-03-16 체코컵 8강 1차전(체코컵 공식 누리집 경기 글: 20분 페널티킥, 하프타임에 흐라모스타와 교체)
# 1999-08 체코컵 2라운드 흐라니체전: 골·상대·분은 체코컵 공식 누리집, 날짜는 추정(같은 라운드의 다른 경기가 8.3~8.4). 출전 분 추정
# 2015-09-29 클라토비전: 선발·교체 없음. 2017-09-27 발라슈스케 메지르지치전: 골만 확인, 출전 분 추정
ADD_GAMES = [("2016-03-16", "TSP", "8강 1차전", "A", "FK Mladá Boleslav", "FC Hradec Králové", 4, 1, 46),
             ("1999-08-04", "TSP", "2라운드", "A", "FC Baník Ostrava", "FC Dukla Hranice", 3, 3, 90),
             ("2015-09-29", "TSP", "3라운드", "A", "FK Mladá Boleslav", "SK Klatovy 1898", 5, 0, 90),
             ("2017-09-27", "TSP", "3라운드", "A", "FC Baník Ostrava", "TJ Valasske Mezirici", 6, 0, 90)]
ADD_GOALS = [("2016-03-16", "FC Hradec Králové", "20", 0, 0, "1"), ("1999-08-04", "FC Dukla Hranice", "37", 1, 3, "0"),
             ("2015-09-29", "SK Klatovy 1898", "14", 1, 0, "0"), ("2015-09-29", "SK Klatovy 1898", "74", 4, 0, "0"),
             ("2017-09-27", "TJ Valasske Mezirici", "85", 5, 0, "0")]
RANK_ADD = {"1999-08-04": {"rank": "14/15", "league_season": "체코 3부 1999-00"}, "2015-09-29": {"rank": "3/16", "league_season": "체코 4부 2015-16"}, "2017-09-27": {"rank": "14/16", "league_season": "체코 3부 2017-18"},
            "2016-03-16": {"rank": "2/15", "league_season": "체코 2부 2015-16"}}
# 갈라타사라이 동료 골 도움(구단 문자 중계·튀르키예축구협회·아나돌루 통신·파트론라르 뒤냐스 경기 글)
ADD_ASSISTS = [("2011-12-16", "Orduspor", "67", 1, 0, "Colin Kazım-Richards"), ("2012-01-03", "İstanbul Büyükşehir Belediyespor", "7", 0, 0, "Emre Çolak"),
               ("2012-01-14", "Karabükspor", "68", 3, 1, "Johan Elmander"), ("2012-01-14", "Karabükspor", "87", 4, 1, "Engin Baytar")]
MIN_EST, MIN_FIX = {"1999-08-04", "2008-01-06", "2017-09-27"}, {}
MINUTE_FIX = {("2009-03-15", "12"): "19", ("2003-05-03", "58"): "59", ("2009-03-19", "49"): "48", ("2007-01-27", "40"): "39"}
# 두 경기 합산 1차전은 2차전 스코어를 덧붙임
FIN_FIX = {"1999-08-04": [3, 3, 1], "2002-11-28": [1, 0, 0, 1, 0, 0], "2004-03-11": [1, 1, 0, 1, 2, 0], "2008-09-18": [4, 3, 0, 2, 1, 0], "2009-07-16": [1, 1, 0, 2, 0, 0], "2009-07-30": [4, 1, 0, 6, 0, 0],
           "2009-08-20": [5, 0, 0, 1, 1, 0], "2010-08-19": [2, 2, 0, 1, 1, 0], "2016-03-16": [4, 1, 0, 1, 1, 0]}
A_NO = {("2003-04-26", 15): "도움자를 머피로 적은 기사가 있고 구단 기록에는 도움자가 없음",
        ("2016-08-25", 41): "경기 기사는 부흐의 헤더 연결로 묘사",
        ("2017-04-01", 15): "길게 찬 공이 바로시 몸에 맞고 흐름"}
SCORER = {}
LAB_D = {"1999-08-04": "체코 3부 1999-00 14위/15팀 (MSFL, 리그 수준 추정)", "2015-09-29": "체코 4부 2015-16 3위/16팀 (Divize A, 리그 수준 추정)", "2017-09-27": "체코 3부 2017-18 14위/16팀 (MSFL, 리그 수준 추정)",
         "2013-10-30": "튀르키예 3부 2013-14 9위/18팀 (TFF Second League White Group, 리그 수준 추정)", "2019-08-28": "체코 4부 2019-20 3위/14팀 (Divize D, 리그 수준 추정)", "2016-03-16": "체코 2부 2015-16 2위/15팀 (FNL, 리그 수준 추정)"}
MAN_ELO = {"1999-08-04": 1136, "2015-09-29": 1103, "2017-09-27": 1111, "1999-05-16": 1440, "1999-08-01": 1496, "1999-09-18": 1485, "1999-10-17": 1483, "2000-03-25": 1485, "2000-08-05": 1544, "2000-08-12": 1484, "2000-11-10": 1570, "2000-11-19": 1567, "2001-04-08": 1432, "2001-05-13": 1527, "2001-07-28": 1642, "2001-08-04": 1497, "2001-08-12": 1554, "2001-08-18": 1583, "2001-09-14": 1545, "2001-09-30": 1534, "2001-10-14": 1504, "2001-11-18": 1523, "2001-11-23": 1541, "2006-01-28": 1367, "2009-10-01": 1544, "2010-03-14": 1490, "2011-12-16": 1535, "2012-01-03": 1508, "2012-01-07": 1404, "2012-01-14": 1490, "2013-03-09": 1414, "2013-05-04": 1440, "2013-10-30": 1097, "2015-03-14": 1469, "2015-08-02": 1496, "2015-11-07": 1428, "2016-03-16": 1348, "2016-08-07": 1409, "2016-08-25": 1535, "2017-03-05": 1384, "2017-05-01": 1415, "2017-05-27": 1504, "2017-07-28": 1388, "2017-08-12": 1422, "2017-10-01": 1421, "2017-10-13": 1453, "2017-10-29": 1514, "2018-03-17": 1413, "2018-03-30": 1411, "2018-04-28": 1514, "2018-08-04": 1407, "2018-09-21": 1438, "2019-02-16": 1448, "2019-02-24": 1519, "2019-03-01": 1438, "2019-04-03": 1448, "2019-08-28": 1084, "2019-09-01": 1462}   # 순위 도구가 정한 값
