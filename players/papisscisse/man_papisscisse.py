# 파피스 시세 — 손으로 정한 값. build_papisscisse.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "FR2", "FR3", "L1", "GB1", "CSL", "TR1"): return "lg"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg" if "Group" in r else "elk"
    if g["date"] == "2021-02-09" or "8강" in r: return "dk"
    if "준결승" in r: return "dsf"
    return "df" if r == "결승" else "dc"
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    r = g["round"]
    return 0 if comp in ("lg", "elg") or g["date"] in TIE or "차전" in r or "leg" in r else 1
# 두 경기 합산(골·도움이 있는 경기): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2013-03-14": [2, 1, 0, 0, 1, 1], "2013-04-04": [1, 0, 0, 0, 1, 1], "2013-04-11": [2, 1, 1, 3, 1, 1],
       "2020-01-15": [1, 1, 0, 0, 1, 1], "2020-06-18": [2, 1, 1, 0, 1, 1]}
FIN_FIX = {"2013-04-04": [1, 3, 0, 1, 1, 0], "2020-01-15": [3, 1, 0, 2, 3, 0]}   # 1차전 + 2차전 결과
SKIP_GAMES = set()
OPP_NAME = {"1. FC Nürnberg": "1.FC Nuremberg", "APS Atromitos Athinon": "Atromitos Athens", "AS Moulins": "AS Moulins Football", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala",
            "Metalist Kharkiv (- 2016)": "Metalist Kharkiv", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Entente SSG": "Entente Sannois Saint-Gratien",
            "FC Libourne": "FC Libourne-Saint-Seurin", "US Quevilly-Rouen": "Quevilly Rouen Métropole", "Istres": "FC Istres Ouest Provence", "Croix-de-Savoie": "Olympique Croix de Savoie 74", "SC Toulon": "Sporting Club de Toulon"}
MIN_FIX = {"2021-02-09": 72}   # 72분 골의 헤더 도움(골 튀르키예 기사)이라 71분 교체를 72분으로
MIN_EST = {g["date"] for g in csv.DictReader(open(os.path.join(RAW, "all_games.csv"), encoding="utf-8")) if g["comp"] == "FR3"} | {"2018-05-02"}   # 출전만 확인, 분 근거 없음 → 90분 추정
MINUTE_FIX = {("2011-11-19", "95"): "90+5", ("2019-03-10", "45"): "45+2", ("2020-02-02", "45"): "45+1", ("2020-06-27", "45"): "45+3"}
YES = {("2008-11-11", "28"), ("2021-02-09", "72")}   # 후보 가운데 넣기로 한 도움
ADD_ASSISTS = []
A_NO = {("2022-09-17", 55): "2014년 8월 이후 한 곳뿐", ("2023-01-13", 92): "2014년 8월 이후 한 원자료뿐"}
SCORER = {}
LAB_D = {"2010-08-14": "독일 4부 2010-11 17위/18팀 (Regionalliga Nord, 리그 수준 추정)", "2013-09-25": "챔피언십 2013-14 15위/24팀", "2022-03-12": "쉬페르리그 2021-22 11위/20팀",
         "2022-11-19": "프랑스 6부 2022-23 순위 없음 (Régional 1 Martinique; 리그 수준 추정)"}
MAN_ELO = {"2023-01-13": 1469, "2005-10-01": 1254, "2005-10-07": 1197, "2005-10-11": 1236, "2005-12-17": 1208, "2006-01-21": 1310, "2006-04-21": 1260, "2006-05-06": 1228, "2006-05-13": 1278, "2006-10-13": 1336, "2006-10-20": 1373, "2006-10-27": 1281, "2006-11-03": 1396, "2006-11-19": 1370, "2007-02-19": 1477, "2007-04-20": 1461, "2008-01-18": 1294, "2008-02-08": 1343, "2008-02-22": 1349, "2009-03-06": 1385, "2009-05-15": 1334, "2009-11-06": 1380, "2009-11-26": 1402, "2010-08-14": 1149, "2013-09-25": 1483, "2016-10-16": 1352, "2019-03-10": 1403, "2022-03-12": 1522, "2022-09-17": 1287, "2022-11-19": 882, "2022-12-30": 1361, "2023-01-31": 1287, "2023-02-27": 1469, "2023-05-26": 1384, "2023-06-02": 1361}   # 순위 도구가 정한 값
