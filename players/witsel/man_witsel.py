# 악셀 비첼 — 손으로 정한 값. build_witsel.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"BE1", "BET", "BEPO1", "BEPO2", "PO1", "RU1", "CSL", "L1", "ES1", "FR1"}   # 벨기에 우승 결정전·플레이오프도 리그(루카쿠 자료와 같게)
# 대회·단계 → 대회 코드(같은 경기 다른 선수 자료가 있으면 그 코드와 대조)
COMP = {("BEC", "1/8"): "dc", ("BEC", "R6"): "dc", ("BEC", "KF H"): "dk", ("BEC", "KF T"): "dk", ("BEC", "HF H"): "dsf", ("BEC", "HF T"): "dsf", ("BEC", "준결승 2차전"): "dsf", ("BEC", "F"): "df",
        ("BESC", "*"): "df", ("RUSS", "*"): "df", ("DFL", "*"): "df", ("SUC", "Semi-Finals"): "dsf",
        ("UEFAQ", "*"): "elq", ("UEFA", "1라운드 1차전"): "elq", ("UEFA", "1라운드 2차전"): "elq", ("UEFA", "조별 리그"): "elg", ("UEFA", "*"): "elk",
        ("CLQ", "*"): "clq", ("CL", "last 16 1st leg"): "cl16", ("CL", "last 16 2nd leg"): "cl16", ("CL", "16강 1차전"): "cl16", ("CL", "16강 2차전"): "cl16",
        ("CL", "8강 1차전"): "clk", ("CL", "8강 2차전"): "clk", ("CL", "Quarter-Finals 1st leg"): "clk", ("CL", "Quarter-Finals 2nd leg"): "clk", ("CL", "*"): "clg",
        ("EL", "Group D"): "elg", ("EL", "*"): "elk",
        ("POP", "*"): "dc", ("POCP", "조별 리그"): "dc", ("POCP", "준결승"): "dsf", ("POCP", "결승"): "df",
        ("RUP", "Quarter-Finals"): "dk", ("RUP", "Semi-Finals"): "dsf", ("RUP", "Final"): "df", ("RUP", "*"): "dc",
        ("CNFA", "8강 1차전"): "dk", ("CNFA", "8강 2차전"): "dk", ("CNFA", "*"): "dc", ("ACL", "*"): "acl", ("DFB", "*"): "dc",
        ("CDR", "Quarter-Finals"): "dk", ("CDR", "Semi-Finals 1st Leg"): "dsf", ("CDR", "Semi-Finals 2nd Leg"): "dsf", ("CDR", "*"): "dc", ("KLUB", "*"): "cwc", ("FRC", "*"): "dc"}
COMP_D = {}
# 원자료 상대 이름 → 저장소 표기(같은 경기 다른 선수 자료가 없을 때만 필요한 것)
OPP_NAME = {"Spartak Vladikavkaz (-2020)": "Spartak Vladikavkaz", "Volga Nizhniy Novgorod (- 2016)": "Volga Nizhniy Novgorod", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Kuban Krasnodar (-2018)": "Kuban Krasnodar",
            "Mordovia Saransk (-2020)": "Mordovia Saransk", "FK Krasnodar": "FC Krasnodar", "FK Dinamo Moskva": "Dynamo Moscow", 'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "FK Ufa": "FC Ufa", "FK Rostov": "FC Rostov",
            "PFK CSKA Moskva": "CSKA Moscow", "FC Rubin Kazan": "Rubin Kazan", "FK Spartak Moskva": "Spartak Moscow", "RFK Akhmat Grozny": "Akhmat Grozny", "FC Tosno (-2018)": "FC Tosno"}
MIN = {}
MIN_EST = {"2008-05-10"}   # 경고 두 장 퇴장, 86분은 기사(85분 골 1분 뒤)로 추정
MINUTE_FIX = {("2017-05-13", "80"): "81"}   # 기존 파투 자료와 같게
GOALS_FIX = {"2019-02-05": 0}   # 데이터셋의 1골은 승부차기
RANK_OK = {"2011-07-27"}   # 트라브존스포르: 같은 경기 기존 선수(아이마르) 라벨과 같게(2010-11 순위)
# 수집표에 후보로만 있던 도움(판정에서 넣음)
EXTRA_EVENTS = [{"date": "2010-12-03", "comp": "BE1", "opp": "KSC Lokeren (-2020)", "type": "assist", "minute": "90+4", "minute_fixed": "90+4", "gf_before": "0", "ga_before": "2", "scorer": "Mehdi Carcela"}]
EXTRA_RANKS = {("2010-12-03", "KSC Lokeren (-2020)"): ("벨기에 1부 2010-11", "6/16")}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2014-03-29", 49): "비첼 슛의 리바운드", ("2016-04-16", 88): "비첼 슛의 리바운드", ("2016-11-06", 10): "비첼 슛의 리바운드",
        ("2010-04-11", 87): "도움 표시가 한 곳뿐이고 문자 중계는 니케즈의 슛과 데 카마르호의 재슛이 막힌 뒤 데 카마르호가 넣은 골로 적음",
        ("2010-09-22", 45): "도움 표시가 한 곳뿐이고 기사는 골키퍼가 쳐낸 코너킥이 시망에게 갔다고 적음",
        ("2014-11-01", 7): "비첼의 헤더가 골대를 맞고 나온 공을 하비 가르시아가 넣음",
        ("2009-02-26", 80): "유럽축구연맹 사건표에만 있고, 같은 연맹의 경기 기사는 달마의 크로스를 음보카니가 넣었다고 적음",
        ("2015-10-20", 56): "헐크가 중앙선에서 고날롱의 공을 빼앗아 혼자 몰고 가 넣은 골(유럽축구연맹 기사·막시풋)"}
KO1 = set()
KO0 = {"2025-06-19", "2012-01-03", "2012-01-18"}   # 조별 리그식(클럽 월드컵, 타사 다 리가)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2007-05-09": [2, 1, 1, 0, 1, 1], "2007-08-16": [1, 0, 0, 0, 1, 1], "2008-01-30": [1, 0, 0, 0, 1, 1], "2008-10-02": [2, 1, 2, 2, 1, 1],
       "2010-02-18": [1, 1, 0, 0, 1, 1], "2010-03-11": [1, 0, 0, 0, 1, 1], "2011-07-27": [1, 1, 0, 0, 1, 1], "2011-08-16": [1, 0, 0, 0, 1, 1], "2011-08-24": [2, 1, 2, 2, 1, 1],
       "2012-03-06": [2, 1, 2, 3, 1, 1], "2013-03-14": [2, 1, 0, 2, 1, 1], "2013-08-07": [2, 1, 1, 0, 1, 1], "2015-03-12": [1, 1, 0, 0, 1, 1], "2018-05-15": [2, 0, 0, 0, 1, 1]}
# 최종 스코어 덧붙임: 승부차기(1 이김·-1 짐), 1차전은 0과 2차전 결과
FIN_X = {"2015-07-12": [1], "2018-05-01": [-1], "2007-08-16": [0, 1, 0, 0], "2008-01-30": [0, 4, 0, 0], "2010-02-18": [0, 0, 0, 0], "2010-03-11": [0, 1, 0, 0],
         "2011-07-27": [0, 1, 1, 0], "2011-08-16": [0, 3, 1, 0], "2015-03-12": [0, 0, 1, 0]}
LAB_NAME = {}
LAB_FMT = {"러시아 1부": "Russian Premier League", "러시아 2부": "Russian Football National League", "룩셈부르크 1부": "Luxembourg National Division", "아일랜드 1부": "League of Ireland Premier Division"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2007-04-21": (1394, "벨기에 1부 2006-07 15위/18팀"),   # Sint-Truidense VV
    "2007-08-05": (1480, "벨기에 1부 2007-08 7위/18팀"),   # Zulte Waregem
    "2007-08-16": (1278, "룩셈부르크 1부 2007-08 10위/14팀 (Luxembourg National Division)"),   # UN Käerjeng 97
    "2007-08-19": (1617, "벨기에 1부 2007-08 4위/18팀"),   # Cercle Brugge
    "2007-08-25": (1407, "벨기에 1부 2007-08 14위/18팀"),   # KSV Roeselare (-2020)
    "2007-09-16": (1539, "벨기에 1부 2007-08 6위/18팀"),   # KAA Gent
    "2007-10-07": (1558, "벨기에 1부 2007-08 5위/18팀"),   # Germinal Beerschot Antwerpen
    "2007-10-21": (1397, "벨기에 1부 2007-08 16위/18팀"),   # RAEC Mons (-2015)
    "2007-12-07": (1479, "벨기에 1부 2007-08 8위/18팀"),   # Royal Charleroi SC
    "2007-12-23": (1478, "벨기에 1부 2007-08 10위/18팀"),   # KRC Genk
    "2008-01-19": (1480, "벨기에 1부 2007-08 7위/18팀"),   # Zulte Waregem
    "2008-01-30": (1617, "벨기에 1부 2007-08 4위/18팀"),   # Cercle Brugge
    "2008-03-01": (1490, "벨기에 1부 2007-08 9위/18팀"),   # KVC Westerlo
    "2008-03-14": (1558, "벨기에 1부 2007-08 5위/18팀"),   # Germinal Beerschot Antwerpen
    "2008-09-26": (1728, "벨기에 1부 2008-09 2위/18팀"),   # RSC Anderlecht
    "2008-11-09": (1452, "벨기에 1부 2008-09 13위/18팀"),   # Germinal Beerschot Antwerpen
    "2009-01-31": (1335, "벨기에 1부 2008-09 16위/18팀"),   # KSV Roeselare (-2020)
    "2009-03-15": (1489, "벨기에 1부 2008-09 8위/18팀"),   # KRC Genk
    "2009-04-05": (1452, "벨기에 1부 2008-09 13위/18팀"),   # Germinal Beerschot Antwerpen
    "2009-04-25": (1461, "벨기에 1부 2008-09 10위/18팀"),   # KV Mechelen
    "2009-05-16": (1590, "벨기에 1부 2008-09 4위/18팀"),   # KAA Gent
    "2009-05-24": (1728, "벨기에 1부 2008-09 2위/18팀"),   # RSC Anderlecht
    "2010-09-11": (1513, "벨기에 1부 2010-11 9위/16팀"),   # Cercle Brugge
    "2012-01-18": (1410, "포르투갈 2부 2011-12 12위/16팀"),   # CD Santa Clara
    "2015-10-28": (1260, "러시아 2부 2015-16 7위/20팀 (Russian Football National League)"),   # FC Tosno
    "2016-10-02": (1710, "러시아 1부 2016-17 1위/16팀 (Russian Premier League)"),   # Spartak Moscow
    "2016-10-20": (1467, "아일랜드 1부 2016 1위/12팀 (League of Ireland Premier Division)"),   # Dundalk FC
    "2016-11-30": (1601, "러시아 1부 2016-17 7위/16팀 (Russian Premier League)"),   # FC Ufa
}
