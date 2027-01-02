# 마일 예디낙 — 손으로 정한 값. build_jedinak.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("NSL", "AL", "TR1", "GB1", "GB2", "GB2PO"): return "lg"   # 챔피언십 승격 플레이오프는 기존 선수와 같이 리그 비중
    if c == "ALF": return "mlpf" if g["date"] == "2008-02-24" else "mlp"   # 메이저 준결승 두 경기는 mlp
    if c == "TRC": return "dsf" if "준결승" in r else "dk" if "8강" in r else "dc"
    if c == "CGB": return "dsf" if "준결승" in r else "dc"
    if c == "FAC": return "df" if r == "Final" else "dsf" if "Semi" in r else "dk" if "Sixth" in r else "dc"
    raise KeyError((c, r))
COMP_D = {}
DROP = {"2003-08-28"}   # 바르테크스 UEFA컵 예선: 출전 근거를 확인하지 못함
OPP_NAME = {"Adelaide Force": "Adelaide City", "Newcastle United": "Newcastle United Jets", "South Melbourne": "South Melbourne FC", "Marconi-Fairfield": "Marconi Stallions",
            "Gençlerbirliği": "Genclerbirligi Ankara", "Diyarbakırspor": "Diyarbakirspor", "Eskişehirspor": "Eskisehirspor", "Kasımpaşa": "Kasimpasa",
            "Akçaabat Sebatspor": "Akcaabat Sebatspor", "Mersin İdmanyurdu": "Mersin Idmanyurdu", "Fenerbahçe": "Fenerbahce", "Beşiktaş": "Beşiktaş JK", "Istanbul Basaksehir FK (Istanbul BB)": "Büyüksehir Belediyespor"}
OPP_KEEP = {"Newcastle United"}   # 잉글랜드의 뉴캐슬 유나이티드(2011년 이후 경기)
EXACT = {"NSL", "AL", "ALF"}
SCORER = {"Tita(Melih Gökçek)": "Tita"}
MIN, MIN_OK = {}, {}
RANK_OK = set()
MINUTE_FIX = {}
A_NO = {("2012-10-27", 23): "골키퍼가 놓친 코너킥"}
KO1 = {"2009-10-28", "2010-10-26"}
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2011-03-02": [2, 0, 2, 0, 1, 1], "2012-01-10": [1, 1, 0, 0, 1, 1], "2018-05-12": [1, 0, 0, 0, 0, 1]}
FIN_X = {"2009-10-28": [1], "2012-01-10": [0, 0, 1, -1], "2018-05-12": [0, 0, 0, 0]}
LAB_NAME = {}
LAB_FMT = {"호주 A리그 2001": "National Soccer League", "호주 A리그 2002": "National Soccer League", "호주 A리그 200": "A-League, 정규 리그 최종 순위"}
LAB_D = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2002-04-07": (1177, "호주 A리그 2001-02 12위/13팀 (National Soccer League)"),   # Adelaide City
    "2003-01-31": (1186, "호주 A리그 2002-03 13위/13팀 (National Soccer League)"),   # Wollongong Wolves
    "2003-03-15": (1216, "호주 A리그 2002-03 10위/13팀 (National Soccer League)"),   # Brisbane Strikers
    "2007-12-22": (1344, "호주 A리그 2007-08 3위/8팀 (A-League, 정규 리그 최종 순위)"),   # Sydney FC
    "2007-12-31": (1311, "호주 A리그 2007-08 5위/8팀 (A-League, 정규 리그 최종 순위)"),   # Melbourne Victory
    "2008-08-31": (1381, "호주 A리그 2008-09 3위/8팀 (A-League, 정규 리그 최종 순위)"),   # Brisbane Roar
    "2008-09-26": (1267, "호주 A리그 2008-09 7위/8팀 (A-League, 정규 리그 최종 순위)"),   # Perth Glory
    "2008-10-03": (1393, "호주 A리그 2008-09 2위/8팀 (A-League, 정규 리그 최종 순위)"),   # Adelaide United
    "2008-11-29": (1267, "호주 A리그 2008-09 7위/8팀 (A-League, 정규 리그 최종 순위)"),   # Perth Glory
    "2008-12-13": (1311, "호주 A리그 2008-09 5위/8팀 (A-League, 정규 리그 최종 순위)"),   # Sydney FC
    "2009-09-26": (1723, "쉬페르리그 2009-10 2위/18팀"),   # Fenerbahce
    "2009-10-28": (1189, "튀르키예 2부 2009-10 13위/18팀"),   # Mersin Idmanyurdu
    "2010-10-26": (1068, "튀르키예 3부 2010-11 16위/18팀"),   # Akcaabat Sebatspor
}
