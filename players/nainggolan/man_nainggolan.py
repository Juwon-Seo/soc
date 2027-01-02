# 라자 나잉골란 — 손으로 정한 값. build_nainggolan.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"IT1", "IT2", "BE1", "BE2", "IDN1"}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in LEAGUE: return "lg"   # 벨기에 1부 챔피언 플레이오프(4팀 리그)와 벨기에 2부 승격 플레이오프도 리그 비중
    if c in ("CIT", "BEP"): return "dsf" if "Semi" in r else "dk" if "Quarter" in r else "dc"
    if c == "ELQ": return "elq"
    if c == "ECLQ": return "ecq"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg" if "Group" in r else "cl16" if "16" in r else "clk" if "Quarter" in r else "clsf"
    if c == "EL": return "elg" if "Group" in r else "elk"
    raise KeyError((c, r))
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Treviso FBC": "Treviso FBC 1993", "Lillestrøm Sportsklubb": "Lillestrøm SK", "RWD Molenbeek": "RWDM Brussels", "K. Lierse SK": "K Lierse SK", "FC Seraing": "RFC Seraing",
            "KV RS Waasland-SK Beveren": "SK Beveren", "K. Patro Eisden Maasmechelen": "Patro Eisden Maasmechelen", "SV Zulte-Waregem": "Zulte Waregem",
            "KSC Lokeren": "KSC Lokeren-Temse", "US Arezzo": "AC Arezzo", "PFK CSKA Moskva": "CSKA Moscow",
            "Bologna Football Club 1909": "Bologna FC 1909", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Associazione Sportiva Roma": "AS Roma", "Bayern Munich": "FC Bayern Munich",
            "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "RU Saint-Gilloise": "Union Saint-Gilloise",
            "Royal Charleroi Sporting Club": "Royal Charleroi SC", "FC Messina": "FC Messina Peloro", "Modena FC 2018": "Modena FC", "Novara Calcio": "Novara Calcio 1908", "Rimini Calcio": "Rimini FC"}
SCORER = {}
# 출전만 확인된 경기의 추정 분
MIN = {"2006-05-28": 32, "2008-04-05": 32, "2008-04-26": 90}
MINUTE_FIX = {}
EXTRA_GAMES, EXTRA_EVENTS = [], []
# 원자료의 도움 후보 가운데 넣는 것(날짜, 분) / 넣지 않는 도움과 까닭
A_CAND_OK = {("2016-02-21", 62), ("2017-02-19", 10), ("2017-05-14", 56), ("2019-10-30", 72)}
A_NO = {("2014-09-13", 46): "상대 골키퍼 자책골", ("2014-09-27", 75): "기사 세 곳이 흘러나온 공을 찬 골로 적고 나잉골란을 언급하지 않음", ("2017-04-04", 90): "골키퍼가 막아 낸 나잉골란의 슛을 살라가 다시 넣음"}
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2014-02-05": [1, 1, 0, 0, 1, 1], "2017-02-16": [1, 0, 0, 0, 1, 1], "2017-04-04": [2, 1, 0, 2, 1, 1], "2018-04-24": [1, 0, 0, 0, 1, 1], "2018-05-02": [2, 1, 2, 5, 1, 1],
       "2022-08-04": [1, 0, 0, 0, 0, 1], "2022-08-11": [2, 1, 3, 1, 0, 1], "2025-04-27": [2, 0, 2, 0, 0, 1], "2025-05-11": [2, 0, 1, 2, 0, 1], "2026-04-27": [2, 0, 1, 1, 0, 1]}
# 1차전 뒤에 붙이는 값: [1차전 승부차기, 2차전 우리, 2차전 상대, 2차전 승부차기]
FIN_X = {"2014-02-05": [0, 0, 3, 0], "2017-02-16": [0, 0, 1, 0], "2018-04-24": [0, 4, 2, 0], "2022-08-04": [0, 2, 0, 0]}
LAB_FMT = {"벨기에 1부 2021-22": "Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위", "노르웨이 1부": "Eliteserien", "벨기에 2부 2026-27": "Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정", "벨기에 2부": "Challenger Pro League, 리그 수준 추정", "인도네시아 1부": "Liga 1, 정규 단계 순위, 리그 수준 추정"}
RANK_FIX = {("세리에B 2009-10", "AC Ancona"): 13, ("세리에A 2010-11", "Bologna Football Club 1909"): 15, ("벨기에 2부 2025-26", "RWDM Brussels"): 11, ("벨기에 2부 2025-26", "Jong Genk"): 15,
            ("벨기에 2부 2025-26", "ROC Charleroi"): 17}   # (리그 시즌, 상대) → 감점 전 순위
RANK_OK = set()
# 순위 도구(승점 표 보완 뒤)로 계산한 값
MAN_ELO = {
    ("Treviso FBC 1993", "세리에B 2008-09 22위/22팀"): 1371,
    ("UC AlbinoLeffe", "세리에B 2008-09 9위/22팀"): 1456,
    ("Frosinone Calcio", "세리에B 2008-09 11위/22팀"): 1437,
    ("US Avellino", "세리에B 2008-09 21위/22팀"): 1393,
    ("US Sassuolo", "세리에B 2008-09 7위/22팀"): 1468,
    ("AC Ancona", "세리에B 2009-10 13위/22팀 (감점 전 순위)"): 1437,
    ("Chievo Verona", "세리에B 2019-20 6위/20팀"): 1489,
    ("Beerschot VA", "벨기에 1부 2021-22 18위/18팀 (Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위)"): 1313,
    ("KAS Eupen", "벨기에 1부 2021-22 15위/18팀 (Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위)"): 1438,
    ("KV Oostende", "벨기에 1부 2021-22 12위/18팀 (Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위)"): 1462,
    ("KAA Gent", "벨기에 1부 2021-22 5위/18팀 (Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위)"): 1702,
    ("KV Kortrijk", "벨기에 1부 2021-22 13위/18팀 (Belgian First Division A, 플레이오프·스플릿 뒤 최종 순위)"): 1500,
    ("Lillestrøm SK", "노르웨이 1부 2022 4위/16팀 (Eliteserien)"): 1537,
    ("SSC Bari", "세리에B 2022-23 3위/20팀"): 1558,
    ("Benevento Calcio", "세리에B 2022-23 20위/20팀"): 1427,
    ("Dewa United FC", "인도네시아 1부 2023-24 5위/18팀 (Liga 1, 정규 단계 순위, 리그 수준 추정)"): 1203,
    ("Persik Kediri", "인도네시아 1부 2023-24 9위/18팀 (Liga 1, 정규 단계 순위, 리그 수준 추정)"): 1158,
    ("K Lierse SK", "벨기에 2부 2024-25 8위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1346,
    ("RFC Liège", "벨기에 2부 2024-25 9위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1318,
    ("Lommel SK", "벨기에 2부 2024-25 11위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1296,
    ("Zulte Waregem", "벨기에 2부 2024-25 1위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1420,
    ("RFC Seraing", "벨기에 2부 2024-25 14위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1255,
    ("RWDM Brussels", "벨기에 2부 2024-25 3위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1410,
    ("Patro Eisden Maasmechelen", "벨기에 2부 2024-25 5위/15팀 (Challenger Pro League, 리그 수준 추정)"): 1388,
    ("RWDM Brussels", "벨기에 2부 2025-26 11위/17팀 (감점 전 순위, Challenger Pro League, 리그 수준 추정)"): 1307,
    ("Lommel SK", "벨기에 2부 2025-26 5위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1365,
    ("K Lierse SK", "벨기에 2부 2025-26 10위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1310,
    ("Jong KAA Gent", "벨기에 2부 2025-26 9위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1316,
    ("Jong Genk", "벨기에 2부 2025-26 15위/17팀 (감점 전 순위, Challenger Pro League, 리그 수준 추정)"): 1284,
    ("RFC Liège", "벨기에 2부 2025-26 4위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1358,
    ("ROC Charleroi", "벨기에 2부 2025-26 17위/17팀 (감점 전 순위, Challenger Pro League, 리그 수준 추정)"): 1226,
    ("SK Beveren", "벨기에 2부 2025-26 1위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1485,
    ("Francs Borains", "벨기에 2부 2025-26 12위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1297,
    ("Beerschot VA", "벨기에 2부 2025-26 3위/17팀 (Challenger Pro League, 리그 수준 추정)"): 1399,
    ("K Lierse SK", "벨기에 2부 2026-27 10위/15팀 (Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정)"): 1293,
    ("Club NXT", "벨기에 2부 2026-27 14위/15팀 (Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정)"): 1260,
    ("RFC Liège", "벨기에 2부 2026-27 11위/15팀 (Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정)"): 1289,
    ("KSC Lokeren-Temse", "벨기에 2부 2026-27 9위/15팀 (Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정)"): 1300,
    ("Jong KAA Gent", "벨기에 2부 2026-27 8위/15팀 (Challenger Pro League, 진행 중 시즌 현재 순위, 리그 수준 추정)"): 1306,
}
