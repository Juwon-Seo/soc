# 브라이언 루이스 — 손으로 정한 값. build_bryanruiz.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"BE1", "NL1", "GB1", "GB2", "PO1", "BRA1"}
CUPS = {"BEP", "FAC", "CGB", "NLP", "POPK", "POCP"}
def comp_of(g):
    c, r = g["comp"], g["round"]; q = r.lower()
    if c == "CRC1": return "mlpsf" if "준결승" in r or "플레이오프 결승" in r else "mlpf" if "결승" in r or "파이널" in r else "lg"   # 코스타리카 1부 플레이오프는 멕시코 리기야와 같은 비중
    if c in LEAGUE: return "lg"
    if c in CUPS: return "dsf" if "준결승" in r or "semi" in q else "df" if "결승" in r or q == "final" else "dk" if "8강" in r else "dc"
    if c in ("NLSC", "POSU", "CRCSU"): return "df"
    if c in ("UIC", "ELQ"): return "elq"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg"
    if c == "EL": return "elg" if "group" in q else "elk"
    if c == "CCL": return "cccsf" if "준결승" in r else "cccf" if "결승" in r else "ccck" if "8강" in r else "ccc"
    if c in ("CNL", "UNCAF"): return "lcg" if "16강" in r or "1라운드" in r else "lck"   # CONCACAF 리그·UNCAF 클럽컵은 북중미 2부급 대회인 리그스컵과 같은 비중
    if c == "CLI": return "lib"
    raise KeyError((c, r))
COMP_D = {"2005-12-11": "mlpsf"}   # 아페르투라 2005 준결승 1차전(원자료에는 단계 표시가 없음)
_X = {"ha": "", "team": "LD Alajuelense", "min": "", "goals": "0", "assists": "0"}
# 원자료에 없던 경기 10개(nacion.com 경기 기사의 본문·명단·사진 설명, 스코어는 RSSSF와 대조. 근거는 judgments.md 1절)
EXTRA_GAMES = [dict(_X, date="2004-12-15", comp="CRC1", round="아페르투라 2004 준결승 1차전", opp="Deportivo Saprissa", score_real_club_opp="1-1"),
               dict(_X, date="2005-04-13", comp="CRC1", round="클라우수라 2005", opp="Santos de Guápiles", score_real_club_opp="3-3"),
               dict(_X, date="2005-11-23", comp="UNCAF", round="결승 1차전", opp="CD Olimpia", score_real_club_opp="1-0"),
               dict(_X, date="2004-03-06", comp="CRC1", round="클라우수라 2004", opp="Ramonense", score_real_club_opp="2-1", min="35"),
               dict(_X, date="2004-12-19", comp="CRC1", round="아페르투라 2004 준결승 2차전", opp="Deportivo Saprissa", score_real_club_opp="1-1"),
               dict(_X, date="2005-09-28", comp="UNCAF", round="8강 2차전", opp="CSD Municipal", score_real_club_opp="0-1"),
               dict(_X, date="2005-10-30", comp="CRC1", round="아페르투라 2005", opp="AD Brujas", score_real_club_opp="0-0"),
               dict(_X, date="2005-11-27", comp="CRC1", round="아페르투라 2005", opp="Puntarenas FC", score_real_club_opp="0-1"),
               dict(_X, date="2005-12-17", comp="CRC1", round="아페르투라 2005 준결승 2차전", opp="Pérez Zeledón", score_real_club_opp="1-0"),
               dict(_X, date="2006-04-17", comp="CRC1", round="클라우수라 2006 결승 1차전", opp="Deportivo Saprissa", score_real_club_opp="1-1")]
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Boca FC (벨리즈)": "Boca FC (Belize)", "Alianza FC (파나마)": "Alianza FC (Panamá)", "Excelsior Mouscron": "Excelsior Mouscron (-2009)", "RAEC Mons": "RAEC Mons (-2015)", "Beerschot VA": "Germinal Beerschot Antwerpen",
            "Футбольный клуб \"Локомотив\" Москва": "Lokomotiv Moscow", "PFK CSKA Moskva": "CSKA Moscow"}
EXACT = {"CRC1", "UNCAF", "CNL", "CCL", "CRCSU"}   # 같은 날짜의 다른 팀과 이름이 비슷해도 묶지 않는 대회
SCORER = {}
# 원자료에 분이 없는 경기는 90분으로 두고, 교체 단서가 있는 경기만 아래 값(모두 추정)
MIN = {"2004-04-21": 55, "2004-05-02": 45, "2005-02-19": 30, "2004-12-19": 120, "2005-02-26": 22, "2005-07-28": 5, "2005-07-31": 24, "2005-08-07": 30, "2005-09-28": 30, "2005-10-16": 68, "2006-03-26": 68}
# 시각을 모르는 골: 날짜 → [(분, 골 전 우리, 골 전 상대), …]
MIN_GOAL = {"2003-12-23": [(30, 0, 0), (60, 2, 0)], "2003-12-28": [(45, 2, 1)], "2004-04-04": [(85, 6, 2)], "2004-09-12": [(31, 1, 0)]}
RANK_OK = set()
MINUTE_FIX = {}
# 원자료에 없던 도움(근거는 judgments.md 3절)
EXTRA_EVENTS = [{"date": "2021-04-24", "d": "2021-04-24", "type": "assist", "minute": "74", "minute_fixed": "", "gf_before": "3", "ga_before": "0", "opp": "CS Cartaginés", "scorer": "Johan Venegas", "pk_word": "0"},
                {"date": "2008-04-15", "d": "2008-04-15", "type": "assist", "minute": "70", "minute_fixed": "", "gf_before": "2", "ga_before": "0", "opp": "Standard Liège", "scorer": "Massimo Moia", "pk_word": "0"},
                {"date": "2008-04-15", "d": "2008-04-15", "type": "assist", "minute": "82", "minute_fixed": "", "gf_before": "3", "ga_before": "0", "opp": "Standard Liège", "scorer": "Gil Vermouth", "pk_word": "0"}]
A_NO = {("2012-11-10", 67): "PK 유도", ("2014-03-29", 36): "PK 유도", ("2016-04-04", 32): "PK 유도", ("2017-02-25", 86): "PK 유도", ("2013-04-13", 66): "자책골 유도",
        ("2009-02-07", 89): "골대 맞고 나온 프리킥", ("2005-10-25", 9): "골키퍼가 놓친 크로스", ("2017-05-07", 52): "골대 맞고 나온 크로스",
        ("2020-11-07", 68): "출처 한 곳", ("2021-09-25", 49): "출처 한 곳", ("2012-01-07", 87): "사모라의 크로스가 굴절된 뒤 골"}
KO1 = {"2020-11-24", "2020-12-02"}   # CONCACAF 리그 2020은 단판
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2003-10-22": [2, 1, 5, 0, 0, 1], "2004-04-14": [1, 1, 0, 0, 0, 1], "2005-05-16": [2, 0, 1, 0, 0, 1], "2005-07-28": [1, 0, 0, 0, 0, 1], "2005-10-25": [2, 1, 0, 1, 0, 1],
       "2008-01-30": [1, 0, 0, 0, 1, 1], "2008-02-27": [2, 1, 1, 5, 1, 1], "2008-03-18": [1, 0, 0, 0, 1, 1], "2008-04-15": [2, 1, 2, 2, 1, 1], "2009-01-28": [1, 1, 0, 0, 1, 1],
       "2008-08-14": [1, 1, 0, 0, 1, 1], "2009-08-20": [1, 1, 0, 0, 1, 1], "2010-02-25": [2, 0, 1, 0, 1, 1], "2011-04-14": [2, 1, 1, 5, 1, 1], "2011-08-16": [1, 1, 0, 0, 1, 1], "2011-08-24": [2, 0, 2, 2, 1, 1],
       "2015-08-18": [1, 1, 0, 0, 1, 1], "2018-02-22": [2, 1, 3, 1, 1, 1], "2020-12-10": [1, 0, 0, 0, 1, 1], "2021-05-16": [1, 0, 0, 0, 1, 1], "2022-08-18": [1, 1, 0, 0, 1, 0]}
# 1차전 뒤에 붙이는 값: [1차전 승부차기, 2차전 우리, 2차전 상대, 2차전 승부차기]
FIN_X = {"2004-04-14": [0, 1, 1, 0], "2005-07-28": [0, 6, 0, 0], "2008-01-30": [0, 4, 0, 0], "2008-03-18": [0, 4, 0, 0], "2008-08-14": [0, 0, 4, 0], "2009-01-28": [0, 0, 2, 0], "2009-08-20": [0, 0, 0, 0],
         "2011-08-16": [0, 1, 3, 0], "2015-08-18": [0, 1, 3, 0], "2020-12-10": [0, 1, 1, 0], "2021-05-16": [0, 2, 2, 0], "2022-08-18": [0, 1, 1, 0]}
LAB_NAME = {}
_A = "Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정"
def _crc(d):   # 2020년 이후 코스타리카 1부는 경기 날짜에 진행 중이던 단계의 순위
    y, st = int(d[:4]), "아페르투라" if d[5:] >= "07-10" else "클라우수라"
    return f"Liga FPD {st} {y}, 경기 날짜에 진행 중이던 단계의 " + ("두 조 통합 순위" if (st, y) in (("아페르투라", 2020), ("아페르투라", 2022)) else "정규리그 순위")
LAB_FMT = {"벨기에 2부": "Tweede Klasse, 리그 수준 추정", "아제르바이잔 1부": "Azerbaijan Premier League", "잉글랜드 4부": "Football League Two, 리그 수준 추정", "잉글랜드 3부": "Football League One, 리그 수준 추정"}
LAB_D = {"2003-10-22": "벨리즈 1부 2003-04 순위 없음 (Boca FC, 축구협회 'A' 토너먼트 참가 팀이라 리그 순위표에 없음, 리그 수준 추정)",
         "2004-04-14": "리가MX 2003-04 17위/20팀 (Liga MX 클라우수라 2004, 경기 날짜에 진행 중이던 단계의 전체 순위)",
         "2005-07-28": "벨리즈 1부 2005 순위 없음 (Placencia Pirates, 순위표를 찾지 못함, 리그 수준 추정)",
         "2020-11-24": "파나마 1부 2020 4위/10팀 (Liga Panameña de Fútbol, 경기 날짜에 진행 중이던 클라우수라 2020 정규 단계 순위)",
         "2020-12-02": "니카라과 1부 2020-21 1위/10팀 (Liga Primera de Nicaragua 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 정규리그 순위, 리그 수준 추정)",
         "2022-08-18": "파나마 1부 2022 6위/12팀 (Liga Panameña de Fútbol, 경기 날짜에 진행 중이던 클라우수라 2022 두 조 통합 순위)"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2003-10-22": (772, "벨리즈 1부 2003-04 순위 없음 (Boca FC, 축구협회 'A' 토너먼트 참가 팀이라 리그 순위표에 없음, 리그 수준 추정)"),   # Boca FC (Belize)
    "2003-12-23": (1378, "코스타리카 1부 2003-04 8위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Ramonense
    "2003-12-28": (1371, "코스타리카 1부 2003-04 9위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # CS Cartaginés
    "2004-01-02": (1324, "코스타리카 1부 2003-04 12위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD San Carlos
    "2004-04-04": (1437, "코스타리카 1부 2003-04 4위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Guanacasteca
    "2004-04-14": (1394, "리가MX 2003-04 17위/20팀 (Liga MX 클라우수라 2004, 경기 날짜에 진행 중이던 단계의 전체 순위)"),   # CF Monterrey
    "2004-08-22": (1369, "코스타리카 1부 2004-05 8위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Santos de Guápiles
    "2004-08-29": (1315, "코스타리카 1부 2004-05 12위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Belén
    "2004-09-12": (1362, "코스타리카 1부 2004-05 9위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Puntarenas FC
    "2004-09-26": (1442, "코스타리카 1부 2004-05 3위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Deportivo Saprissa
    "2004-10-03": (1411, "코스타리카 1부 2004-05 5위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Pérez Zeledón
    "2004-11-03": (1345, "코스타리카 1부 2004-05 10위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Ramonense
    "2004-11-21": (1549, "코스타리카 1부 2004-05 1위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # CS Herediano
    "2004-11-24": (1345, "코스타리카 1부 2004-05 10위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Ramonense
    "2004-11-28": (1331, "코스타리카 1부 2004-05 11위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Liberia Mía
    "2004-12-01": (1392, "코스타리카 1부 2004-05 6위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Carmelita
    "2004-12-05": (1392, "코스타리카 1부 2004-05 6위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Carmelita
    "2004-12-12": (1362, "코스타리카 1부 2004-05 9위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Puntarenas FC
    "2005-02-19": (1411, "코스타리카 1부 2004-05 5위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Pérez Zeledón
    "2005-05-16": (1442, "코스타리카 1부 2004-05 3위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Deportivo Saprissa
    "2005-07-28": (772, "벨리즈 1부 2005 순위 없음 (Placencia Pirates, 순위표를 찾지 못함, 리그 수준 추정)"),   # Placencia Pirates
    "2005-09-11": (1357, "코스타리카 1부 2005-06 8위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Liberia Mía
    "2005-09-25": (1303, "코스타리카 1부 2005-06 12위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Ramonense
    "2005-11-06": (1398, "코스타리카 1부 2005-06 5위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # CS Herediano
    "2006-02-18": (1398, "코스타리카 1부 2005-06 5위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # CS Herediano
    "2006-03-04": (1379, "코스타리카 1부 2005-06 6위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Brujas
    "2006-03-19": (1349, "코스타리카 1부 2005-06 9위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Santos de Guápiles
    "2006-03-26": (1379, "코스타리카 1부 2005-06 6위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # AD Brujas
    "2006-12-16": (1475, "벨기에 1부 2006-07 8위/18팀"),   # KVC Westerlo
    "2007-04-28": (1469, "벨기에 1부 2006-07 9위/18팀"),   # RAEC Mons (-2015)
    "2007-05-05": (1394, "벨기에 1부 2006-07 15위/18팀"),   # Sint-Truidense VV
    "2007-08-05": (1454, "벨기에 1부 2007-08 11위/18팀"),   # Excelsior Mouscron (-2009)
    "2007-09-30": (1558, "벨기에 1부 2007-08 5위/18팀"),   # Germinal Beerschot Antwerpen
    "2007-11-11": (1439, "벨기에 1부 2007-08 13위/18팀"),   # KV Mechelen
    "2007-12-08": (1461, "벨기에 1부 2007-08 12위/18팀"),   # KSC Lokeren (-2020)
    "2008-01-20": (1454, "벨기에 1부 2007-08 11위/18팀"),   # Excelsior Mouscron (-2009)
    "2008-01-26": (1478, "벨기에 1부 2007-08 10위/18팀"),   # KRC Genk
    "2008-01-30": (1400, "벨기에 2부 2007-08 1위/19팀 (Tweede Klasse, 리그 수준 추정)"),   # KV Kortrijk
    "2008-02-02": (1263, "벨기에 1부 2007-08 18위/18팀"),   # RWDM Brussels
    "2008-02-15": (1617, "벨기에 1부 2007-08 4위/18팀"),   # Cercle Brugge
    "2008-02-27": (1400, "벨기에 2부 2007-08 1위/19팀 (Tweede Klasse, 리그 수준 추정)"),   # KV Kortrijk
    "2008-03-01": (1407, "벨기에 1부 2007-08 14위/18팀"),   # KSV Roeselare (-2020)
    "2008-03-09": (1558, "벨기에 1부 2007-08 5위/18팀"),   # Germinal Beerschot Antwerpen
    "2008-09-20": (1461, "벨기에 1부 2008-09 10위/18팀"),   # KV Mechelen
    "2008-09-28": (1452, "벨기에 1부 2008-09 13위/18팀"),   # Germinal Beerschot Antwerpen
    "2008-10-04": (1514, "벨기에 1부 2008-09 7위/18팀"),   # KSC Lokeren (-2020)
    "2008-10-18": (1290, "벨기에 1부 2008-09 17위/18팀"),   # AFC Tubize
    "2008-11-14": (1513, "벨기에 1부 2008-09 6위/18팀"),   # KVC Westerlo
    "2008-11-29": (1335, "벨기에 1부 2008-09 16위/18팀"),   # KSV Roeselare (-2020)
    "2009-01-28": (1489, "벨기에 1부 2008-09 8위/18팀"),   # KRC Genk
    "2009-03-01": (1514, "벨기에 1부 2008-09 7위/18팀"),   # KSC Lokeren (-2020)
    "2009-03-07": (1290, "벨기에 1부 2008-09 17위/18팀"),   # AFC Tubize
    "2009-03-22": (1556, "벨기에 1부 2008-09 5위/18팀"),   # Zulte Waregem
    "2009-04-04": (1384, "벨기에 1부 2008-09 15위/18팀"),   # FCV Dender EH
    "2009-04-12": (1513, "벨기에 1부 2008-09 6위/18팀"),   # KVC Westerlo
    "2009-04-17": (1489, "벨기에 1부 2008-09 8위/18팀"),   # KRC Genk
    "2009-04-26": (1335, "벨기에 1부 2008-09 16위/18팀"),   # KSV Roeselare (-2020)
    "2009-08-20": (1375, "아제르바이잔 1부 2009-10 3위/12팀 (Azerbaijan Premier League)"),   # Qarabağ FK
    "2013-08-27": (1213, "잉글랜드 4부 2013-14 6위/24팀 (Football League Two, 리그 수준 추정)"),   # Burton Albion
    "2014-09-23": (1313, "잉글랜드 3부 2014-15 13위/24팀 (Football League One, 리그 수준 추정)"),   # Doncaster Rovers
    "2020-08-29": (1408, "코스타리카 1부 2020-21 4위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # CS Herediano
    "2020-09-18": (1295, "코스타리카 1부 2020-21 12위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # Municipal Grecia
    "2020-09-26": (1408, "코스타리카 1부 2020-21 4위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # CS Herediano
    "2020-10-03": (1359, "코스타리카 1부 2020-21 7위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # Guadalupe FC
    "2020-11-24": (1258, "파나마 1부 2020 4위/10팀 (Liga Panameña de Fútbol, 경기 날짜에 진행 중이던 클라우수라 2020 정규 단계 순위)"),   # San Francisco FC
    "2020-12-02": (1340, "니카라과 1부 2020-21 1위/10팀 (Liga Primera de Nicaragua 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 정규리그 순위, 리그 수준 추정)"),   # Real Estelí FC
    "2020-12-10": (1422, "코스타리카 1부 2020-21 3위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # CS Cartaginés
    "2021-01-23": (1391, "코스타리카 1부 2020-21 5위/12팀 (Liga FPD 클라우수라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # AD San Carlos
    "2021-04-09": (1342, "코스타리카 1부 2020-21 9위/12팀 (Liga FPD 클라우수라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Municipal Grecia
    "2021-05-16": (1408, "코스타리카 1부 2020-21 4위/12팀 (Liga FPD 클라우수라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Deportivo Saprissa
    "2021-10-27": (1372, "코스타리카 1부 2021-22 6위/12팀 (Liga FPD 아페르투라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Municipal Grecia
    "2022-02-17": (1372, "코스타리카 1부 2021-22 6위/12팀 (Liga FPD 클라우수라 2022, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Sporting FC San José
    "2022-04-19": (1311, "코스타리카 1부 2021-22 11위/12팀 (Liga FPD 클라우수라 2022, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Pérez Zeledón
    "2022-07-23": (1295, "코스타리카 1부 2022-23 12위/12팀 (Liga FPD 아페르투라 2022, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # AD Guanacasteca
    "2022-08-06": (1325, "코스타리카 1부 2022-23 10위/12팀 (Liga FPD 아페르투라 2022, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # Guadalupe FC
    "2022-08-18": (1233, "파나마 1부 2022 6위/12팀 (Liga Panameña de Fútbol, 경기 날짜에 진행 중이던 클라우수라 2022 두 조 통합 순위)"),   # Alianza FC (Panamá)
    "2005-10-25": (1413, "코스타리카 1부 2005-06 4위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"),   # Pérez Zeledón(뺀 도움 계산용)
    "2020-11-07": (1422, "코스타리카 1부 2020-21 3위/12팀 (Liga FPD 아페르투라 2020, 경기 날짜에 진행 중이던 단계의 두 조 통합 순위)"),   # CS Cartaginés(뺀 도움 계산용)
    "2021-04-24": (1349, "코스타리카 1부 2020-21 8위/12팀 (Liga FPD 클라우수라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # CS Cartaginés
    "2021-09-25": (1359, "코스타리카 1부 2021-22 7위/12팀 (Liga FPD 아페르투라 2021, 경기 날짜에 진행 중이던 단계의 정규리그 순위)"),   # Sporting FC San José(뺀 도움 계산용)
}
