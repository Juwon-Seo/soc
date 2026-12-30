# 크리스티안 벤테케 — 손으로 정한 값. build_benteke.py가 exec로 읽음. 근거는 judgments.md
_C = {"BE1": "lg", "GB1": "lg", "MLS1": "lg", "UAE1": "lg", "BESC": "df", "QUCS": "df", "QUCC": "df", "CLQ": "clq", "ELQ": "elq", "ACLE": "acl", "ACL2": "ac2", "UPC": "dc", "USOC": "dk"}
def comp_of(g):
    c, r, d = g["comp"], g["round"].lower(), g["date"]
    if c in _C: return _C[c]
    if c == "BEC": return "dk" if r.startswith(("1/4", "kf")) else "dc"
    if c == "ULC": return "df" if d == "2026-05-01" else "dc"
    if c == "LGC": return "lcg" if d in LGC_GROUP else "lck"
    if c in ("FAC", "CGB"):
        if r == "final": return "df"
        if "semi" in r: return "dsf"
        return "dk" if "quarter" in r or r.startswith("sixth") else "dc"
    if c == "EL":
        if "group" in r: return "elg"
        return "elsf" if "semi" in r else "elf" if r == "final" else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    if comp in ("lg", "elg", "ac2", "acl", "lcg") or g["date"] in TIE: return 0
    return 1
LGC_GROUP = {"2023-07-26", "2023-07-29", "2024-07-26", "2024-07-31"}
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2010-01-20": [1, 1, 0, 0, 1, 1], "2012-08-09": [2, 0, 2, 1, 1, 1], "2013-01-08": [1, 0, 0, 0, 1, 1], "2013-01-22": [2, 1, 1, 3, 1, 1]}
FIN_FIX = {"2010-01-20": [3, 2, 0, 0, 1, 0], "2013-01-08": [1, 3, 0, 2, 1, 0], "2024-07-26": [3, 3, 1]}   # 1차전 + 2차전 결과
SKIP_GAMES = {"2009-10-28"}   # 비르통전: 출전을 직접 적은 자료가 없음(합계에서 거꾸로 셈)
OPP_NAME = {"Anderlecht": "RSC Anderlecht", "STVV": "Sint-Truidense VV", "FC Molenbeek Brussels": "FC Molenbeek Brüssel", "Roeselare": "KSV Roeselare (-2020)",
    "Tubize-Braine": "AFC Tubize", "Braga": "SC Braga", "Charleroi": "Royal Charleroi SC", "Sporting Lokeren": "KSC Lokeren (-2020)", "KSC Lokeren (- 2020)": "KSC Lokeren (-2020)",
    "Moeskroen": "Excelsior Mouscron (-2009)", "Germinal Beerschot": "Germinal Beerschot Antwerpen", "Beerschot AC": "Beerschot AC (-2013)", "Westerlo": "KVC Westerlo",
    "Club Brugge": "Club Brugge KV", "Standard": "Standard Liège", "Eupen": "KAS Eupen", "Lierse SK": "Lierse SK (-2018)", "Lierse SK (- 2018)": "Lierse SK (-2018)",
    "OH Leuven": "Oud-Heverlee Leuven", "Bergen": "RAEC Mons (-2015)", "SK Deinze": "KMSK Deinze", "FC Rubin Kazan": "Rubin Kazan", "Real Salt Lake": "Real Salt Lake City",
    "Pumas de la UNAM": "UNAM Pumas", "Club Santos Laguna": "Santos Laguna", "Colorado Rapids SC": "Colorado Rapids", "St. Louis City SC": "St. Louis CITY SC",
    "Houston Dynamo": "Houston Dynamo FC", "Al Rayyan SC": "Al-Rayyan SC", "Al Ain FC": "Al-Ain FC", "Al Duhail SC": "Al-Duhail SC", "Shabab Al Ahli Dubai FC": "Shabab Al-Ahli Club", "Baniyas SCC": "FC Baniyas", "Al Nasr CSC": "Al-Nasr SC (UAE)",
    "Kalba SCC": "Kalba FC", "Al Ittihad Saudi Club": "Al-Ittihad Club", "Al Wasl SC": "Al-Wasl SC", "KhorFakkan S&CC": "Khor Fakkan SSC", "Al Dhafra SCC": "Al-Dhafra FC",
    "Al Jazira SCC": "Al-Jazira Club", "Fujairah FC": "Al-Fujairah SC", "PFK Nasaf": "Nasaf Qarshi", "Al Khaldiya SC": "Al-Khaldiya FC"}
MIN_FIX = {"2008-11-23": 1, "2008-02-22": 20, "2008-04-19": 20}   # 90분 교체 투입 0분 → 1분, 교체 투입 시각을 모르는 두 경기는 20분 추정
MIN_EST = {"2008-02-22", "2008-04-19", "2008-04-26", "2010-01-20", "2010-11-10"}   # 출전 분 자료 없음
MINUTE_FIX = {("2012-03-21", "60"): "61", ("2012-03-21", "67"): "68", ("2012-10-30", "90"): "90+2"}
SCORE_FIX = {}
A_YES = {("2015-11-21", 81), ("2013-01-22", 89)}
A_NO = {
    ("2010-01-23", 40): "경기 글은 이부가 데뵐러에게 내줬다고 적음",
    ("2010-03-14", 29): "골키퍼 코파의 잘못 찬 킥이 이부에게 간 골",
    ("2016-01-08", 12): "상대 수비가 걷어내려던 공을 싱클레어가 받음(스포츠몰), 도움으로 적은 곳은 데이터셋 한 곳",
}
SCORER = {}
LAB_D = {
    "2010-10-27": "벨기에 3부 2010-11 13위/18팀 (Derde klasse A, 리그 수준 추정)", "2011-09-21": "벨기에 3부 2011-12 6위/18팀 (Derde klasse A, 리그 수준 추정)",
    "2010-02-20": "벨기에 1부 2009-10 9위/16팀", "2012-08-09": "카자흐스탄 1부 2012 3위/14팀 (Kazakhstan Premier League)",
    "2012-10-30": "잉글랜드 3부 2012-13 6위/24팀 (Football League One, 리그 수준 추정)", "2013-08-28": "잉글랜드 3부 2013-14 4위/24팀 (Football League One, 리그 수준 추정)",
    "2026-09-16": "쿠웨이트 1부 2026-27 1위/12팀 (Kuwaiti Premier League, 2026년 12월 18일 현재 순위, 리그 수준 추정)",
    "2026-10-09": "UAE 프로리그 2026-27 10위/14팀 (2026년 12월 15일 현재 순위)", "2026-10-18": "UAE 프로리그 2026-27 11위/14팀 (UAE Pro League, 2026년 12월 15일 현재 순위)",
    "2026-10-28": "바레인 1부 2026-27 1위/12팀 (Bahraini Premier League, 2026년 12월 25일 현재 순위, 리그 수준 추정)",
    "2026-11-04": "바레인 1부 2026-27 1위/12팀 (Bahraini Premier League, 2026년 12월 25일 현재 순위, 리그 수준 추정)",
    "2026-12-09": "우즈베키스탄 1부 2026 4위/16팀 (Uzbekistan Super League, 최종 순위)"}
MAN_ELO = {('Cercle Brugge', '2009-10'): 1511, ('KRC Waregem', '2010-11'): 1156, ('KMSK Deinze', '2011-12'): 1208, ('Cercle Brugge', '2011-12'): 1574, ('Zulte Waregem', '2011-12'): 1451,
    ('Sint-Truidense VV', '2011-12'): 1322, ('Standard Liège', '2011-12'): 1554, ('FC Aktobe', '2012-13'): 1407, ('Swindon Town', '2012-13'): 1370, ('Rotherham United', '2013-14'): 1374,
    ('Toronto FC', '2023'): 1433, ('New York City FC', '2023'): 1532, ('Seattle Sounders FC', '2024'): 1608, ('Kuwait SC', '2026-27'): 1305, ('Al-Khaldiya FC', '2026-27'): 1342,
    ('Nasaf Qarshi', '2026-27'): 1281, ('FCV Dender EH', '2007-08'): 1366}   # 순위 도구가 정한 값(덴더는 넣지 않은 골이라 쓰이지 않음)
