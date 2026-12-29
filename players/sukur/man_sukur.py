# 하칸 쉬퀴르 — 손으로 정한 값. build_sukur.py가 exec로 읽음. 근거는 judgments.md
FROM = "1990-07-01"      # 사카리아스포르(1987~1990)는 경기별 기록 없음
UNCONF = set()
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("TR1", "IT1", "GB1"): return "lg"
    if c in ("TRSC", "TRPM", "ITSC"): return "df"      # 대통령컵은 오코차 자료와 같게, 총리컵도 같은 단판 우승컵으로
    if c in ("TRC", "CIT"):
        if "준결승" in r: return "dsf"
        if "결승" in r: return "df"
        return "dk" if "8강" in r and g["date"] != "2005-01-22" else "dc"      # 2005-01-22는 16강
    if c == "CLQ": return "clq"
    if c == "CL": return "clq" if r in ("1라운드", "2라운드") else "clg"
    if c == "UEFAQ": return "elq"
    if c == "UEFA":
        if r == "1라운드": return "elq"
        return "elg" if "조별" in r else "elsf" if r == "준결승" else "elf" if r == "결승" else "elk"
    if c == "EC2": return "elk"
    raise KeyError((c, r))
def ko_of(g, comp):
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE or "차전" in g["round"] or "조별" in g["round"] else 1
# 원자료 상대 이름 -> 기존 자료에 쓰인 이름
OPP_NAME = {"Ankaraspor": "Ankaraspor|Büyüksehir Belediyesi Ankaraspor", "Olympiacos": "Olympiacos Piraeus", "Austria Wien": "Austria Vienna", "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)|Kayseri Erciyesspor", "Fulham": "Fulham FC", "Charlton Athletic": "Charlton Athletic", "Akçaabat Sebatspor": "Akcaabat Sebatspor", "Alavés": "Deportivo Alavés", "Altay": "Altay SK", "Arsenal": "Arsenal FC", "Atalanta": "Atalanta BC", "Athletic Club": "Athletic Bilbao", "Avenir": "FC Avenir Beggen", "Aydınspor": "Aydinspor", "Bakırköyspor": "Bakirköyspor", "Bari": "SSC Bari|AS Bari", "Bartınspor": "Bartinspor", "Beşiktaş": "Beşiktaş JK", "Bologna": "Bologna FC 1909", "Brescia": "Brescia Calcio", "Chelsea": "Chelsea FC", "Chievo": "Chievo Verona", "Cork": "Cork City FC", "D.Ç. Karabükspor": "Kardemir Karabükspor", "Dardanelspor": "Canakkale Dardanel SK", "Diyarbakırspor": "Diyarbakirspor", "Erzurumspor": "Erzurumspor", "Eskişehirspor": "Eskisehirspor", "Fenerbahçe": "Fenerbahce", "Fiorentina": "AC Fiorentina|ACF Fiorentina", "Gençlerbirliği": "Genclerbirligi Ankara", "Gençlerbirliği Oftaşspor": "Genclerbirligi Oftasspor", "Girondins de Bordeaux": "FC Girondins Bordeaux", "Grasshoppers": "Grasshopper Club Zurich", "Gölcükspor": "Gölcükspor", "Helsingborg": "Helsingborgs IF", "Inter": "Inter Milan", "Juventus": "Juventus FC", "Kardemir D.Ç. Karabükspor": "Kardemir Karabükspor", "Karşıyaka": "Karsiyaka", "Kasımpaşa": "Kasimpasa", "Katowice": "GKS Katowice", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Mallorca": "RCD Mallorca", "Milan": "AC Milan", "Mladá Boleslav": "FK Mlada Boleslav", "Napoli": "SSC Napoli", "Padova": "Calcio Padova", "Panionios": "Panionios FC", "Parma": "AC Parma|Parma Calcio 1913", "Perugia": "AC Perugia|AC Perugia Calcio", "Piacenza": "Piacenza FC|Piacenza Calcio 1919", "Reggina": "Reggina Calcio|Reggina 1914", "Roma": "AS Roma", "Rosenborg": "Rosenborg BK", "Ruch": "Ruch Chorzow", "SK Rapid": "Rapid Vienna", "Sampdoria": "UC Sampdoria", "Sarıyer": "Sariyer", "Sion": "FC Sion", "Slaven": "Slaven Belupo Koprivnica", "Sparta Praha": "AC Sparta Praha", "Spartak Moskva": "Spartak Moscow", "Tiraspol": "Constructorul Chisinau", "Torino": "Torino Calcio", "Tromsø": "Tromsø IL", "Udinese": "Udinese Calcio", "Verona": "Hellas Verona", "Vestel Manisaspor": "Manisaspor", "Vicenza": "LR Vicenza|Vicenza Calcio", "Vitesse": "Vitesse Arnhem", "Çanakkale Dardanelspor": "Canakkale Dardanel SK", "Çaykur Rizespor": "Caykur Rizespor", "İstanbul Büyükşehir Bld.": "Büyüksehir Belediyespor", "İstanbulspor": "Istanbulspor", "Şekerspor": "Sekerspor"}
# 날짜, 팀, 상대, 대회, 라운드, 홈·원정, 스코어, 분
ADD_GAMES = [("1995-02-22", "Galatasaray", "Fenerbahçe", "TRC", "준결승 2차전", "H", 1, 1, 120),
             ("2000-09-08", "Inter", "Lazio", "ITSC", "단판", "A", 3, 4, 90)]
MIN_EST = {"1995-02-19", "1995-02-22"}
MIN_FIX = {"1995-02-19": 68, "1997-05-31": 120, "1998-05-15": 120}
MINUTE_FIX = {("1997-05-31", "117"): "116"}
SCORE_FIX = {}
GOAL_FIX = {"1992-02-24": ("18", 0, 0)}
A_YES = {("2007-09-16", 31)}
A_NO = {}
LAB_D = {"1990-12-05": "튀르키예 3부 1990-91 7위/18팀 (3.Lig 9조)", "1992-12-23": "튀르키예 3부 1992-93 9위/16팀 (3.Lig 6조)", "2005-01-22": "튀르키예 2부 2004-05 4위/18팀", "2006-02-02": "튀르키예 3부 2005-06 6위/10팀 (2.Lig B 4조)"}
MAN_ELO = {"1990-12-02": 1381, "1990-12-05": 1115, "1991-01-26": 1580, "1991-03-10": 1454, "1991-05-18": 1512, "1997-08-27": 1543, "1998-10-31": 1373, "1999-02-28": 1482, "1999-05-23": 1573, "1999-08-15": 1582, "1999-12-12": 1767, "1999-12-18": 1536, "2000-04-29": 1318, "1991-09-08": 1763, "1992-02-24": 1328, "1992-02-27": 1442, "1992-03-01": 1626, "1992-03-29": 1441, "1992-04-22": 1626, "1992-05-17": 1466, "1992-05-20": 1763, "1992-09-26": 1452, "1992-09-29": 1445, "1992-10-04": 1702, "1992-10-17": 1537, "1992-10-31": 1465, "1992-12-05": 1766, "1992-12-23": 1102, "1993-01-23": 1467, "1993-02-07": 1431, "1993-02-14": 1396, "1993-03-13": 1436, "1993-03-17": 1702, "1993-04-03": 1465, "1993-04-07": 1766, "1993-04-11": 1697, "1993-05-02": 1483, "1993-05-16": 1275, "1993-05-22": 1766, "1993-05-30": 1472, "1993-08-28": 1415, "1993-09-05": 1582, "1993-09-19": 1427, "1993-10-16": 1557, "1993-11-28": 1534, "1993-12-01": 1470, "1994-02-20": 1386, "1994-02-26": 1427, "1994-03-09": 1557, "1994-03-12": 1766, "1994-04-03": 1470, "1994-05-15": 1455, "1994-08-10": 1370, "1994-08-24": 1370, "1994-08-28": 1490, "1994-09-11": 1467, "1994-10-08": 1531, "1994-11-13": 1464, "1994-11-19": 1264, "1994-11-27": 1768, "1994-12-18": 1372, "1995-03-05": 1787, "1995-04-09": 1506, "1995-04-16": 1464, "1995-04-29": 1264, "1995-05-06": 1768, "1995-05-21": 1372, "1995-11-04": 1391, "1995-11-19": 1431, "1995-12-02": 1498, "1995-12-14": 1427, "1995-12-23": 1427, "1996-01-28": 1423, "1996-02-03": 1424, "1996-02-11": 1404, "1996-02-28": 1495, "1996-03-02": 1495, "1996-03-16": 1435, "1996-03-22": 1796, "1996-03-30": 1346, "1996-04-07": 1391, "1996-05-11": 1681, "1996-09-26": 1495, "1996-09-29": 1443, "1996-10-04": 1287, "1996-11-03": 1569, "1997-03-07": 1287, "1997-05-31": 1515, "1997-09-05": 1715, "1997-10-05": 1471, "1997-11-01": 1538, "1997-12-06": 1450, "1997-12-21": 1485, "1998-01-18": 1484, "1998-03-07": 1426, "1998-03-15": 1471, "1998-03-21": 1471, "1998-04-26": 1450, "1998-05-09": 1485, "1998-08-16": 1492, "1998-08-30": 1531, "1998-09-12": 1482, "1998-11-08": 1460, "1998-12-20": 1574, "1998-12-23": 1499, "1999-01-23": 1490, "1999-02-12": 1592, "1999-03-19": 1490, "1999-04-30": 1486, "1999-05-14": 1499, "1999-09-17": 1522, "1999-10-29": 1381, "1999-11-28": 1457, "1999-12-03": 1604, "2000-01-30": 1656, "2000-02-06": 1582, "2000-02-20": 1522, "2000-02-25": 1580, "2000-03-05": 1481, "2000-03-12": 1493, "2000-04-09": 1604, "2000-05-03": 1481, "2000-05-07": 1479, "2003-08-09": 1462, "2003-08-13": 1578, "2003-09-21": 1723, "2003-10-17": 1447, "2003-10-25": 1493, "2003-12-06": 1469, "2004-03-07": 1308, "2004-03-13": 1460, "2004-03-20": 1447, "2004-08-28": 1385, "2004-09-12": 1427, "2004-12-04": 1540, "2005-01-22": 1270, "2005-02-12": 1477, "2005-02-19": 1385, "2005-02-26": 1427, "2005-09-29": 1453, "2005-10-02": 1580, "2006-02-02": 1101, "2006-02-12": 1475, "2006-04-07": 1380, "2006-04-16": 1491, "2006-10-28": 1544, "2007-09-16": 1429}   # 순위 도구가 정한 값(league_points_add.json을 넣은 뒤)
PEN = {}
PK_NO, SCORER = set(), {}
