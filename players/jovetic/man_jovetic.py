# 스테반 요베티치 — 손으로 정한 값. build_jovetic.py가 exec로 읽음. 근거는 judgments.md
DROP_GAMES, DROP_EV = set(), set()
_R = {"dk": ["2007-03-14", "2013-01-16", "2016-01-19", "2018-01-09", "2026-02-04"],
      "dsf": ["2007-04-18", "2008-04-16", "2010-02-03", "2010-04-13", "2014-01-21", "2016-01-27", "2018-01-31", "2025-04-30", "2025-05-07"],
      "df": ["2008-05-07", "2014-08-10", "2018-03-31", "2018-08-04", "2021-05-19"],
      "cl16": ["2010-02-17", "2010-03-09", "2017-02-22", "2017-03-14"], "elk": ["2009-02-19", "2009-02-26"],
      "eck": ["2024-02-15", "2024-02-22", "2024-03-07", "2024-03-14", "2024-04-11", "2024-04-18", "2025-02-13", "2025-02-20"], "ecf": ["2024-05-29"],
      "ecg": ["2025-10-23", "2025-11-27", "2025-12-11"]}
CUP = {d: c for c, L in _R.items() for d in L}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in CUP: return CUP[d]
    return {"IT1": "lg", "GB1": "lg", "ES1": "lg", "FR1": "lg", "L1": "lg", "GR1": "lg", "ZYP1": "lg", "SRB1": "lg", "SCG1": "lg", "RELB": "lg", "SRBC": "dc", "CIT": "dc", "CGB": "dc", "FAC": "dc", "FRC": "dc",
            "FRL": "dc", "CDR": "dc", "GBCS": "df", "FRCH": "df", "DFB": "dc", "GRP": "dc", "ZYPC": "dc", "CL": "clg", "EL": "elg", "CLQ": "clq", "UEFAQ": "elq", "ECLQ": "ecq"}[c]
def ko_of(g, comp): return int(comp in ("dc", "dk", "dsf", "df", "ecf") and g["date"] not in TIE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2007-07-19": [1, 0, 0, 0, 1, 1], "2007-08-02": [2, 1, 6, 1, 1, 1], "2009-08-26": [2, 1, 2, 2, 1, 1], "2010-02-17": [1, 0, 0, 0, 1, 1], "2010-03-09": [2, 1, 1, 2, 1, 1],
       "2017-01-12": [2, 1, 0, 3, 1, 1], "2017-02-22": [1, 1, 0, 0, 1, 1], "2024-03-14": [2, 0, 1, 4, 0, 1], "2024-04-11": [1, 1, 0, 0, 0, 1], "2025-02-20": [2, 0, 1, 1, 0, 1],
       "2025-07-24": [1, 1, 0, 0, 0, 1], "2025-07-31": [2, 0, 1, 0, 0, 1], "2025-08-07": [1, 0, 0, 0, 0, 1], "2025-08-14": [2, 1, 4, 0, 0, 1]}
FIN_FIX = {"2007-07-19": [6, 1, 0, 5, 0, 0], "2010-02-17": [1, 2, 0, 3, 2, 0], "2017-02-22": [2, 1, 0, 0, 2, 0], "2024-04-11": [3, 2, 0, 0, 1, 1], "2025-07-24": [1, 0, 0, 4, 0, 0], "2025-08-07": [4, 0, 0, 5, 0, 0],
           "2022-07-31": [4, 4, -1]}
OPP_NAME = {"Borac Čačak": "FK Borac 1926 Cacak", "ČSK Čelarevo": "CSK Celarevo", "FK Smederevo": "FK Smederevo 1924", "Hajduk Kula": "FK Hajduk 1912", "Srem Sremska Mitrovica": "FK Srem Sremska Mitrovica",
            "FK Bežanija": "FK Bezanija", "FK Vojvodina": "FK Vojvodina Novi Sad", "Mladost Apatin": "FK Mladost Apatin", "Zrinjski Mostar": "HSK Zrinjski Mostar", "Čukarički": "FK Cukaricki", "Banat Zrenjanin": "FK Banat Zrenjanin",
            "Napredak Kruševac": "FK Napredak Krusevac", "Mladost Lučani": "FK Mladost Lucani", "SK Slavia Praha": "SK Slavia Prague", "Juventus": "Juventus FC", "Bologna": "Bologna FC 1909", "Chievo": "Chievo Verona", "Reggina": "Reggina Calcio",
            "Bayern Munich": "FC Bayern Munich", "Inter": "Inter Milan", "Siena": "AC Siena", "Atalanta": "Atalanta BC", "Cagliari": "Cagliari Calcio", "Roma": "AS Roma", "Torino": "Torino FC", "Catania": "Calcio Catania", "Catania FC": "Calcio Catania",
            "Sampdoria": "UC Sampdoria", "Lecce": "US Lecce", "Milan": "AC Milan", "Napoli": "SSC Napoli", "Genoa": "Genoa CFC", "Udinese": "Udinese Calcio", "Palermo": "US Palermo", "Palermo FC": "US Palermo", "Livorno": "AS Livorno", "Lazio": "SS Lazio", "Parma": "Parma FC",
            "Bari": "AS Bari|SSC Bari", "Cesena": "AC Cesena|Cesena FC", "Novara": "Novara Calcio 1908|Novara FC", "Novara Calcio 1908": "Novara Calcio 1908|Novara FC", "Bologna Football Club 1909": "Bologna FC 1909", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Associazione Sportiva Roma": "AS Roma",
            "Parma Calcio 1913": "Parma FC|Parma Calcio 1913", "PFK CSKA Moskva": "CSKA Moscow", "Beşiktaş Jimnastik Kulübü": "Besiktas JK|Beşiktaş JK", "Yzeure": "Moulins-Yzeure Foot 03", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens", "Athlitiki Enosi Kifisias": "Kifisia FC",
            "Aris Thessalonikis": "Aris Thessaloniki", "Omilos Filathlon Irakliou FC": "OFI Crete", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki", "A.G.S Asteras Tripolis": "Asteras Tripolis", "Panetolikos Agrinio": "Panetolikos",
            "APS Atromitos Athinon": "Atromitos Athens", "Panathinaikos Athlitikos Omilos": "Panathinaikos", "Volou Neos Podosferikos Syllogos": "Volos NFC", "PAS Lamia": "PAS Lamia 1964", "Fenerbahçe": "Fenerbahce", "Nea Salamis Famagusta": "Nea Salamina Famagusta",
            "SK Rapid Wien": "Rapid Vienna", "FK Zemun": "FK Zemun", "Delfino Pescara 1936": "Delfino Pescara 1936", "Olympique Lyon": "Olympique Lyon"}
DATE_FIX = {"2007-09-27": "2007-09-22"}
NAME_D = {"2006-04-08": "FK Vozdovac"}
ADD_GAMES, ADD_GOALS, ADD_ASSISTS = [], [], []
MIN_FIX, MIN_EST = {}, {"2007-03-14"}
MINUTE_FIX = {("2007-08-11", "28"): "27"}
SCORER = {}
LAB_D = {"2021-10-26": "독일 4부 2021-22 2위/20팀 (Regionalliga West, 리그 수준 추정)", "2025-07-24": "조지아 1부 2025 3위/10팀 (Erovnuli Liga)", "2025-07-31": "조지아 1부 2025 3위/10팀 (Erovnuli Liga)",
         "2026-10-25": "키프로스 1부 2026-27 3위/14팀 (Cypriot First Division, 2026년 12월 15일 현재 순위)", "2026-12-20": "키프로스 1부 2026-27 1위/14팀 (Cypriot First Division, 2026년 12월 15일 현재 순위)",
         "2026-09-18": "키프로스 1부 2026-27 6위/14팀 (Cypriot First Division, 2026년 12월 15일 현재 순위)"}
MAN_ELO = {"2006-09-20": 1314, "2006-10-25": 1281, "2006-10-28": 1391, "2007-03-14": 1396, "2007-07-19": 1400, "2007-08-02": 1400, "2007-09-02": 1364, "2007-09-26": 1330, "2007-10-24": 1293, "2007-12-08": 1364, "2007-12-12": 1381, "2021-02-10": 1437, "2021-10-26": 1260, "2022-07-31": 1459, "2023-09-24": 1401, "2023-09-27": 1570, "2023-10-30": 1461, "2023-11-12": 1474, "2024-01-28": 1377, "2024-03-03": 1439, "2024-03-14": 1578, "2024-04-03": 1570, "2024-04-07": 1417, "2024-11-23": 1475, "2024-12-02": 1584, "2024-12-22": 1416, "2025-02-07": 1380, "2025-02-20": 1584, "2025-05-12": 1562, "2025-07-24": 1375, "2025-07-31": 1375, "2025-11-01": 1353, "2026-01-09": 1491, "2026-10-25": 1587, "2026-12-20": 1688}
A_NO = {("2008-04-12", 49): "PK 유도", ("2010-03-20", 73): "PK 유도", ("2021-04-03", 50): "PK 유도", ("2025-10-27", 94): "PK 유도",
        ("2014-03-22", 88): "골키퍼가 막은 슛의 리바운드", ("2016-05-07", 40): "막힌 슛 뒤의 골", ("2018-02-24", 47): "골대를 맞고 나온 공", ("2018-08-11", 69): "상대에 굴절된 크로스", ("2020-01-20", 11): "골키퍼가 막은 헤더의 리바운드", ("2025-08-14", 9): "막힌 슛의 리바운드",
        ("2024-05-19", 73): "두 번째 출처 없음", ("2025-08-14", 49): "두 번째 출처 없음", ("2026-09-18", 46): "두 번째 출처 없음"}
CLUB8 = [("2024-11-23", "Apollon Limassol", "90+7", 2, 1, "Andronikos Kakoulli"), ("2024-12-22", "Nea Salamis Famagusta", "49", 1, 0, "Veljko Simić"), ("2025-01-03", "AEK Larnaca", "31", 0, 0, "Andronikos Kakoulli"),
         ("2025-04-06", "Aris Limassol", "46", 1, 1, "Loizos Loizou"), ("2025-04-26", "Pafos FC", "48", 2, 0, "Willy Semedo"), ("2025-05-07", "AEK Larnaca", "32", 0, 1, "Loizos Loizou"),
         ("2025-05-18", "APOEL Nicosia", "89", 1, 1, "Mariusz Stępiński"), ("2025-11-09", "APOEL Nicosia", "5", 0, 0, "Nikolas Panayiotou")]
ONE = [("2008-11-09", "23"), ("2009-04-11", "53"), ("2009-12-06", "26"), ("2010-01-31", "7"), ("2010-02-24", "14"), ("2010-05-09", "15")]
def _noass(L): EVENTS[:] = [e for e in EVENTS if not (e["type"] != "goal" and (e["date"], e["minute"]) in L)]
VARIANTS = {"club8": "ADD_ASSISTS[:] = CLUB8; TIE.update({'2025-05-07': [2, 0, 0, 0, 0, 1]})", "mil": "_noass([('2010-02-24', '14')])", "araz": "A_NO.pop(('2025-08-14', 49))", "ast": "_noass([('2023-11-12', '90+6')])", "pan": "[A_NO.pop(k) for k in list(A_NO) if '두 번째' in A_NO[k]]", "all8": "ADD_ASSISTS[:] = CLUB8; TIE.update({'2025-05-07': [2, 0, 0, 0, 0, 1]}); [A_NO.pop(k) for k in list(A_NO) if '두 번째' in A_NO[k]]",
            "noone": "_noass(ONE)", "nozr": "EVENTS[:] = [e for e in EVENTS if e['date'] not in ('2007-07-19', '2007-08-02')]; [g.update(goals=0) for g in GAMES if g['date'] in ('2007-07-19', '2007-08-02')]",
            "nozrg": "EVENTS[:] = [e for e in EVENTS if e['date'] not in ('2007-07-19', '2007-08-02')]; GAMES[:] = [g for g in GAMES if g['date'] not in ('2007-07-19', '2007-08-02')]"}
