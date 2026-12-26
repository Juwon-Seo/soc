# 조반니 디로렌초 — 손으로 정한 값. build_dilorenzo.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"IT1", "IT2", "IT3", "IT3P"}
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("CIT", "Quarter-Finals"): "dk", ("CIT", "Semi-Finals 1st Leg"): "dsf", ("CIT", "Semi-Finals 2nd Leg"): "dsf", ("CIT", "Final"): "df", ("CIT", "*"): "dc",
        ("CLP", "Semifinale - Andata"): "dsf", ("CLP", "Semifinale - Ritorno"): "dsf", ("CLP", "Finale - Andata"): "df", ("CLP", "Finale - Ritorno"): "df", ("CLP", "*"): "dc",
        ("SCI", "Semi-Finals"): "dsf", ("SCI", "Final"): "df",
        ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "*"): "elg",
        ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "Last 16 2nd Leg"): "cl16",
        ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "*"): "clg"}
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Lecce": "US Lecce", "Crotone": "FC Crotone", "Benevento": "Benevento Calcio", "Venezia": "Venezia FC", "Spezia": "Spezia Calcio", "Ascoli": "Ascoli Calcio", "Modena": "Modena FC",
            "Parma": "Parma Calcio 1913", "Bologna": "Bologna FC 1909", "Fiorentina": "ACF Fiorentina", "Genoa": "Genoa CFC", "Club Brugge": "Club Brugge KV", "AC Reggiana": "AC Reggiana 1919",
            "ACD Virtus Entella": "Virtus Entella", "AlbinoLeffe": "UC AlbinoLeffe", "Ancona": "US Ancona", "Avellino": "US Avellino 1912", "US Avellino": "US Avellino 1912",
            "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Bologna Football Club 1909": "Bologna FC 1909", "Bodø Glimt": "FK Bodø/Glimt",
            "Akragas": "Akragas Calcio", "Barletta": "SS Barletta Calcio", "Brescia": "Brescia Calcio", "Casertana": "Casertana FC", "Catania": "Calcio Catania", "Catanzaro": "US Catanzaro",
            "Cesena": "AC Cesena", "Cittadella": "AS Cittadella", "Como": "Como 1907", "Cosenza": "Cosenza Calcio", "Cremonese": "US Cremonese", "FK Spartak Moskva": "Spartak Moscow",
            "Fidelis Andria": "AS Fidelis Andria", "Foggia": "Foggia Calcio", "Fondi": "Unicusano Fondi", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Inter Milaan": "Inter Milan",
            "Ischia Isolaverde": "SSD Ischia Isolaverde", "Ischia": "SSD Ischia Isolaverde", "Juve Stabia": "SS Juve Stabia", "Latina": "US Latina Calcio", "Monza": "AC Monza", "Novara": "Novara Calcio 1908",
            "Padova": "Calcio Padova", "Paganese": "Paganese Calcio 1926", "Palermo": "US Palermo", "Perugia": "AC Perugia Calcio", "Pescara": "Delfino Pescara 1936", "Pro Vercelli": "FC Pro Vercelli 1892",
            "Frosinone": "Frosinone Calcio", "Atalanta": "Atalanta BC", "Reggina": "Reggina 1914", "Salernitana": "US Salernitana 1919", "Savoia": "US Savoia 1908", "Siena": "AC Siena", "Siracusa": "Unione Sportiva Siracusa", "Taranto": "Taranto FC 1927",
            "Ternana": "Ternana Calcio", "Carpi": "Carpi FC 1909", "Messina": "ACR Messina", "Melfi": "AS Melfi", "Monopoli": "SS Monopoli 1966", "Matera": "Matera Calcio", "Martina Franca": "AS Martina Franca 1947",
            "Lupa Castelli Romani": "Lupa Castelli Romani", "Bari": "FC Bari 1908"}
OPP_Y = {("Bari", True): "AS Bari", ("Foggia", True): "Foggia Calcio"}   # (이름, 2015년 7월 전)
OPP_D = {}
# 저장소에 없던 상대(대부분 이탈리아 3부)
KEEP = {"US Ancona", "Akragas Calcio", "Aversa Normanna", "Caronnese", "Unicusano Fondi", "SSD Ischia Isolaverde", "Lupa Castelli Romani", "Lupa Roma", "AS Martina Franca 1947", "Matera Calcio", "Vibonese",
        "Vigor Lamezia", "Virtus Francavilla", "ACR Messina", "US Savoia 1908", "Taranto FC 1927", "SS Monopoli 1966", "Casertana FC", "AS Fidelis Andria", "Cosenza Calcio"}
# 쿠네오 임대(2012-13): 경기 단위 명단을 새로 확인한 경기 (날짜, 상대, 쿠네오-상대 스코어, 분, 근거)
CUNEO = [('2012-09-23', 'UC AlbinoLeffe', '0-0', 35, 'targatocn 경기 기록표(벤치, 후반 10분 아르카리 대신 투입)'),
         ('2012-09-30', 'Trapani Calcio', '0-3', 90, 'livesicilia.it 경기 기록표'),
         ('2012-10-07', 'US Cremonese', '1-1', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2012-10-14', 'FC Südtirol', '1-2', 90, 'targatocn 경기 기록표'),
         ('2012-10-21', 'Portogruaro Calcio', '0-1', 90, 'targatocn 경기 기록표'),
         ('2012-10-28', 'Tritium Calcio 1908', '0-0', 90, 'targatocn 경기 기록표'),
         ('2012-11-04', 'Pavia Calcio 1911', '2-0', 90, 'targatocn 경기 기록표'),
         ('2012-11-11', 'FC Lumezzane', '2-1', 90, 'targatocn 경기 기록표'),
         ('2012-11-18', 'San Marino', '0-1', 90, 'targatocn 경기 기록표'),
         ('2012-11-23', 'Como 1907', '4-1', 90, 'targatocn 경기 기록표'),
         ('2012-12-02', 'Carpi FC 1909', '0-0', 90, 'targatocn 경기 기록표'),
         ('2012-12-16', 'Virtus Entella', '1-0', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2013-01-06', 'Treviso FBC 1993', '0-0', 78, 'targatocn 경기 기록표(후반 33분 세리노와 교체)'),
         ('2013-01-13', 'US Lecce', '0-2', 90, 'uslecce.it 경기 보고, targatocn 경기 기록표'),
         ('2013-01-26', 'AC Reggiana 1919', '0-0', 90, 'targatocn 경기 기록표'),
         ('2013-02-10', 'Trapani Calcio', '0-1', 65, 'livesicilia.it 경기 기록표(후반 20분 파세로와 교체)'),
         ('2013-02-17', 'US Cremonese', '0-2', 72, 'targatocn 경기 기록표(72분 세리노와 교체)'),
         ('2013-03-03', 'Portogruaro Calcio', '0-1', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2013-03-10', 'Tritium Calcio 1908', '1-2', 90, 'targatocn 경기 기록표'),
         ('2013-03-17', 'Pavia Calcio 1911', '2-0', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2013-03-24', 'FC Lumezzane', '1-1', 90, 'targatocn 경기 기록표'),
         ('2013-04-07', 'San Marino', '0-0', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2013-04-14', 'Como 1907', '1-1', 90, 'targatocn 경기 기록표'),
         ('2013-04-21', 'Carpi FC 1909', '3-1', 90, 'sports.ru 경기 기록(선발, 교체 없음)'),
         ('2013-05-05', 'Virtus Entella', '1-1', 90, 'targatocn 경기 기록표'),
         ('2013-05-12', 'Feralpisalò', '1-3', 70, 'sports.ru 경기 기록: 70분 두 번째 경고 퇴장(targatocn 기사도 후반 퇴장)')]
MIN = {}
MIN_EST = {"2015-03-15"}   # 선발만 확인되고 교체 목록이 없는 경기
KO0 = set()
A_NO = {("2016-03-19", 13): "출처 한 곳(마테라 구단 기록 사이트)뿐", ("2016-09-11", 29): "출처 한 곳뿐", ("2017-03-01", 75): "수비수가 걷어낸 공을 다시 찬 골이라는 기사가 있고 도움 출처는 한 곳",
        ("2018-02-10", 66): "독립 출처 한 곳뿐(voetbalkrant와 sports.ru는 같은 데이터일 가능성, 경기 기사에는 도움 선수 없음)",
        ("2019-12-22", 94): "상대 자책골 유도(오비앙)", ("2025-01-12", 5): "상대 자책골 유도(몬티포)",
        ("2021-03-03", 90): "페널티킥 유도", ("2025-09-28", 60): "페널티킥 유도", ("2025-10-25", 33): "페널티킥 유도"}
TIE = {"2017-05-24": [2, 1, 1, 2, 0, 0], "2020-02-12": [1, 0, 0, 0, 1, 1], "2023-02-21": [1, 0, 0, 0, 0, 1], "2023-03-15": [2, 1, 2, 0, 0, 1]}
FIN_X = {"2020-02-12": [0, 1, 1, 0], "2023-02-21": [0, 3, 0, 0]}
# 순위 도구로 계산한 값. 감점 시즌은 감점 전 순위
_C = "Lega Pro Girone C, 리그 수준 추정"
MAN_ELO = {"2016-01-16": (1131, f"이탈리아 3부 2015-16 10위/18팀 (감점 전 순위; {_C})"),
           "2016-03-13": (1117, f"이탈리아 3부 2015-16 13위/18팀 (감점 전 순위; {_C})"),
           "2016-04-24": (1044, f"이탈리아 3부 2015-16 16위/18팀 (감점 전 순위; {_C})"),
           "2016-10-16": (1087, f"이탈리아 3부 2016-17 18위/20팀 ({_C})"),
           "2017-03-12": (1110, f"이탈리아 3부 2016-17 14위/20팀 (감점 전 순위; {_C})"),
           "2017-05-24": (1157, f"이탈리아 3부 2016-17 7위/20팀 ({_C})"),
           "2018-02-27": (1426, "세리에B 2017-18 15위/22팀 (감점 전 순위)"),
           "2018-04-14": (1392, "세리에B 2017-18 21위/22팀 (감점 전 순위)"),
           "2018-04-17": (1436, "세리에B 2017-18 13위/22팀 (감점 전 순위)"),
           "2018-04-28": (1415, "세리에B 2017-18 20위/22팀 (감점 전 순위)"),
           "2018-05-12": (1426, "세리에B 2017-18 16위/22팀 (감점 전 순위)"),
           "2023-05-21": (1893, "세리에A 2022-23 4위 (감점 전 순위)")}   # 다른 선수 자료의 같은 팀·시즌 라벨
CUN_KO = {"US Lecce": "레체전", "UC AlbinoLeffe": "알비놀레페전", "Trapani Calcio": "트라파니전", "Tritium Calcio 1908": "트리티움전", "FC Lumezzane": "루메차네전", "Virtus Entella": "비르투스 엔텔라전", "AC Reggiana 1919": "레지아나전",
          "Treviso FBC 1993": "트레비소전", "US Cremonese": "크레모네세전", "FC Südtirol": "쥐트티롤전", "Portogruaro Calcio": "포르토그루아로전", "Pavia Calcio 1911": "파비아전", "San Marino": "산마리노전",
          "Como 1907": "코모전", "Carpi FC 1909": "카르피전", "Feralpisalò": "페랄피살로전"}
