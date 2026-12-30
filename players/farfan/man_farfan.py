# 예페르손 파르판 — 손으로 정한 값. build_farfan.py가 exec로 읽음. 근거는 judgments.md
# ── 도움(재조사 결과가 나오면 이 두 목록만 고치고 다시 빌드) ──
A_NO = {  # (날짜, 분): 까닭 — all_events.csv의 assist 가운데 넣지 않는 것
    ("2017-10-23", 25): "파르판의 슛이 막힌 뒤 이어진 골(fclm.ru 구단 글, sports.ru 중계 글)",
    ("2010-04-24", 87): "파르판의 헤더를 골키퍼가 막아 나온 공(sportal.de 문자 중계, schalkefan.de)",
    ("2010-11-20", 56): "크로스가 상대 수비(메르테자커)에 맞고 나온 공(Trivela, sportal.de)",
    ("2010-12-18", 50): "크로스가 제로멜에게 맞고 굴절(sportal.de, schalkefan.de)",
    ("2012-05-05", 65): "훈텔라르가 자기 슛이 골대를 맞고 나온 공을 다시 넣음(sportal.de)",
    ("2012-10-20", 14): "벤더가 걷어낸 공이 득점자에게 감(sportal.de)",
}
ADD_ASSISTS = [  # (날짜, 표시 분, 골 전 우리·상대 득점, 득점자) — 새로 넣는 도움
    ("2012-03-18", "51", 2, 1, "Raúl"),   # Trivela(파르판이 도움)·Panamericana(파르판이 떨어뜨려 준 공) · sportal.de(드락슬러가 파르판에게, 파르판에게서 라울 앞으로 흐름) — 저장된 경기 기록은 드락슬러
    # 아래 4개는 sportal.de 문자 중계 한 곳(장면 글), 다른 사람을 도움자로 적은 기록 없음
    ("2008-12-06", "65", 0, 0, "Gerald Asamoah"),   # 크로스 → 헤더
    ("2009-02-28", "39", 0, 0, "Rafinha"),   # 패스 → 슛
    ("2011-11-06", "73", 1, 2, "Teemu Pukki"),   # 역습 돌파 뒤 패스
    ("2012-04-28", "84", 2, 0, "Raúl"),   # 코너킥 → 골
]
# ── 경기 ──
SKIP_GAMES = {"2007-09-26"}   # 용 헤렌벤전: 이긴 뒤 몰수패, 출전 명단을 찾지 못함
CUP = {"2004-01-31": "mlpf", "2021-11-21": "mlpf", "2021-11-28": "mlpf", "2002-10-01": "csak", "2002-10-22": "csak",
       "2010-03-24": "dsf", "2011-01-25": "dk", "2019-03-06": "dk", "2017-04-05": "dsf", "2017-05-02": "df"}
def comp_of(g):
    c, d, rn = g["comp"], g["date"], g["round"]
    if d in CUP: return CUP[d]
    if c in ("PER1", "PRESUD", "NL1", "L1", "UAE", "RU1"): return "lg"
    if c == "CL":
        if "4강" in rn or "Halbfinale" in rn: return "clsf"
        if "8강" in rn or "Viertelfinale" in rn: return "clk"
        if "16강" in rn or "Achtelfinale" in rn or "last 16" in rn: return "cl16"
        return "clg"
    if c == "UEFA": return "elq" if rn.startswith("1. Runde") else "elk" if "강" in rn else "elg"
    if c == "EL": return "elg" if "Gruppe" in rn or "Group" in rn or rn in ("4", "5") else "elk"
    if c in ("NLP", "DFB"):
        if "8강" in rn or "Viertelfinale" in rn: return "dk"
        if "4강" in rn or "Halbfinale" in rn: return "dsf"
        if "결승" in rn or "Finale" in rn: return "df"
        return "dc"
    return {"LIB": "lib", "SUD": "csa", "NLSC": "df", "DFL": "df", "CLQ": "clq", "ELQ": "elq", "UAELC": "dc", "UAESC": "df", "RUP": "dc", "RUSS": "df"}[c]
def ko_of(g, comp): return int(comp in ("dc", "dk", "dsf", "df", "mlpf") and g["comp"] != "UAELC" and g["date"] not in TIE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2008-09-16": [1, 0, 0, 0, 1, 1], "2002-10-22": [2, 0, 1, 0, 0, 0], "2008-03-06": [1, 0, 0, 0, 1, 1], "2011-03-09": [2, 1, 1, 1, 1, 1], "2011-04-05": [1, 0, 0, 0, 1, 1],
       "2011-08-25": [2, 1, 0, 2, 1, 1], "2013-02-20": [1, 0, 0, 0, 1, 1], "2013-08-21": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Al-Shabab (UAE)": "Al-Shabab Al-Arabi Club", "Al-Wahda FC (UAE)": "Al-Wahda FC", "Al-Wasl FC": "Al-Wasl SC",
 "Alianza Atlético": "Alianza Atlético Sullana", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Baniyas SC": "FC Baniyas", "Cienciano": "Club Cienciano", "Cobreloa": "CD Cobreloa",
 "Crvena zvezda": "Red Star Belgrade", "Dibba Al-Fujairah": "Dibba SCC", "Dibba Al-Fujairah Club": "Dibba SCC", "FC Rubin Kazan": "Rubin Kazan", "FC Tosno (-2018)": "FC Tosno", "FCSB (Steaua București)": "FCSB|Steaua Bucharest|FC Steaua Bucharest|Steaua Bucuresti",
 "FK Dinamo Moskva": "Dinamo Moscow|Dynamo Moscow", "FK Krasnodar": "FC Krasnodar", "FK Rostov": "FC Rostov", "FK Spartak Moskva": "Spartak Moscow", "FK Ufa": "FC Ufa", "Gimnasia y Esgrima La Plata": "Club de Gimnasia y Esgrima La Plata",
 "Girondins Bordeaux": "FC Girondins Bordeaux|Girondins de Bordeaux", "Grau-Estudiantes": "Estudiantes de Medicina", "Juan Aurich": "Club Juan Aurich", "Nacional Montevideo": "Club Nacional", "Olimpia Asunción": "Club Olimpia",
 "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "PFK CSKA Moskva": "CSKA Moscow", "PFK Krylya Sovetov Samara": "Krylya Sovetov Samara", "Panathinaikos FC": "Panathinaikos|Panathinaikos Athens",
 "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki", "RFK Akhmat Grozny": "Akhmat Grozny", "Shabab Al-Ahli Dubai FC": "Al-Ahli Dubai Club", "Sport Boys": "Sport Boys Association",
 "Sport Coopsol Trujillo": "Sport Coopsol", "São Paulo FC": "São Paulo Futebol Clube", "Viktoria Plzeň": "FC Viktoria Plzen", "Fiorentina": "ACF Fiorentina", "Bayern Munich": "FC Bayern Munich"}
NAME_D = {}
# 분을 모르는 경기: 교체 출전 32분, 선발로 나와 교체된 경기 75분으로 추정. 아래는 따로 정한 것
MIN_FIX, MIN_EST = {"2004-03-17": 45}, {"2004-03-17"}   # 교체 투입 뒤 49분에 골
MINUTE_FIX = {("2003-10-26", "71"): "66", ("2004-06-13", "80"): "75", ("2005-04-23", "84"): "87"}   # 교체 시각까지 적은 경기 글을 따름(다른 기록 71분·80분). 2005-04-23은 PSV 글 두 곳이 87분(다른 기록 84분)
FIN_FIX = {}
SCORER = {"Joel Matip": "Joël Matip"}
PA, PC = "(Torneo Apertura, 경기 날짜에 진행 중이던 단계 순위)", "(Torneo Clausura, 경기 날짜에 진행 중이던 단계 순위)"
LAB_D = {"2002-10-22": "우루과이 1부 2002 클라우수라 5위/10팀 (Uruguayan Primera División 클라우수라 2002, 경기 날짜에 진행 중이던 단계 순위)",
 "2004-01-31": "페루 1부 2003 종합 2위/12팀 (Torneo Descentralizado 2003, 연간 합산 순위)",
 "2007-01-25": "에이르스터 디비시(네덜란드 2부) 2006-07 7위/20팀 (Eerste Divisie)", "2008-08-09": "독일 5부 2008-09 2위/18팀 (Oberliga Südwest, 리그 수준 추정)",
 "2010-08-16": "독일 3부 2010-11 17위/20팀 (감점 전 순위; 3. Liga, 리그 수준 추정)", "2013-09-25": "독일 3부 2013-14 3위/20팀 (3. Liga, 리그 수준 추정)",
 "2015-09-13": "UAE 프로리그 2015-16 11위/14팀 (UAE Pro League)", "2015-09-26": "UAE 프로리그 2015-16 10위/14팀 (UAE Pro League)",
 "2016-09-17": "UAE 프로리그 2016-17 2위/14팀 (UAE Pro League)", "2016-10-10": "UAE 프로리그 2016-17 11위/14팀 (UAE Pro League)", "2016-10-15": "UAE 프로리그 2016-17 9위/14팀 (UAE Pro League)",
 "2017-08-26": "러시아 1부 2017-18 12위/16팀 (Russian Premier League)", "2017-10-19": "몰도바 1부 2017 1위/10팀 (Moldovan National Division)", "2017-11-02": "몰도바 1부 2017 1위/10팀 (Moldovan National Division)",
 "2017-12-02": "러시아 1부 2017-18 10위/16팀 (Russian Premier League)", "2018-04-08": "러시아 1부 2017-18 11위/16팀 (Russian Premier League)", "2019-04-24": "러시아 1부 2018-19 9위/16팀 (Russian Premier League)",
 "2020-07-12": "러시아 1부 2019-20 9위/16팀 (Russian Premier League)",
 "2021-04-06": "페루 1부 2021 첫 단계 조 8위/9팀 (Liga 1 Fase 1 2021 B조, 경기 날짜에 진행 중이던 단계 순위)", "2021-08-29": "페루 1부 2021 둘째 단계 8위/18팀 (Liga 1 Fase 2 2021, 경기 날짜에 진행 중이던 단계 순위)",
 "2021-09-12": "페루 1부 2021 둘째 단계 12위/18팀 (Liga 1 Fase 2 2021, 경기 날짜에 진행 중이던 단계 순위)", "2021-09-25": "페루 1부 2021 둘째 단계 16위/18팀 (Liga 1 Fase 2 2021, 경기 날짜에 진행 중이던 단계 순위)"}
MAN_ELO = {"2002-10-13": 1422, "2002-10-22": 1542, "2002-12-08": 1513, "2003-03-09": 1467, "2003-03-15": 1458, "2003-03-23": 1494, "2003-06-15": 1617, "2003-10-01": 1524, "2003-10-05": 1549, "2003-10-08": 1565, "2003-10-19": 1499, "2003-10-22": 1398, "2003-10-26": 1407, "2003-11-02": 1472, "2004-01-31": 1589, "2004-02-29": 1413, "2004-03-17": 1464, "2004-04-03": 1442, "2004-04-10": 1428, "2004-04-18": 1337, "2004-05-02": 1507, "2004-05-13": 1464, "2004-05-16": 1450, "2004-05-19": 1557, "2004-06-13": 1487, "2007-01-25": 1243, "2008-08-09": 1162, "2010-08-16": 1335, "2013-09-25": 1442, "2015-09-13": 1365, "2015-09-26": 1362, "2016-09-17": 1467, "2016-10-10": 1314, "2016-10-15": 1333, "2017-08-26": 1552, "2017-10-19": 1453, "2017-11-02": 1453, "2017-12-02": 1564, "2018-04-08": 1552, "2019-04-24": 1524, "2020-07-12": 1482, "2021-04-06": 1395, "2021-08-29": 1467, "2021-09-12": 1435, "2021-09-25": 1377}
