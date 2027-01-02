# 오디온 이갈로 — 손으로 정한 값. build_ighalo.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2011-12-07": "2011-11-20"}
DROP_GAMES = {"2022-09-09"}
DROP_EV = {("2015-12-26", "56", "goal")}
DROP_GOALS = [("2015-12-26", 0)]
PK_ADD = {("2017-04-15", "39")}
CUP = {"2016-03-13": "dk", "2016-04-24": "dsf", "2020-06-27": "dk", "2020-07-19": "dsf", "2020-08-16": "elsf",
       "2022-02-21": "dk", "2022-04-03": "dsf", "2022-05-19": "df", "2023-03-14": "dk", "2023-04-23": "dsf", "2023-05-12": "df",
       "2023-02-26": "aclsf", "2023-04-29": "aclf", "2023-05-06": "aclf"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in CUP: return CUP[d]
    return {"SA1": "lg", "ES1": "lg", "CSL": "lg", "GB1": "lg", "GB2": "lg", "E3G4": "lg", "ES2": "lg", "NO1": "lg", "IT1": "lg", "ES2PO": "lg", "E3G4PO": "lg", "SACUP": "dc", "FAC": "dc", "CDR": "dc", "EFLC": "dc",
            "NOC": "dc", "CIT": "dc", "CHFA": "df", "EL": "elk", "CL": "clg", "ACL": "acl", "KLUB": "cwc", "SASC": "dsf"}[c]
def ko_of(g, comp): return int(comp in ("dk", "dsf", "df", "aclsf", "cwc") or comp == "dc" and g["comp"] != "CDR" or g["date"] == "2023-02-20")
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2010-05-16": [1, 1, 0, 0, 1, 1], "2011-06-18": [2, 0, 0, 0, 1, 1], "2012-11-29": [2, 1, 0, 1, 1, 1], "2013-12-08": [1, 0, 0, 0, 1, 1], "2020-02-27": [2, 1, 1, 1, 1, 1], "2020-03-12": [1, 0, 0, 0, 1, 1]}
OPP_NAME = {"Beijing Renhe FC": "Beijing Renhe", "Beijing Sinobo Guoan FC": "Beijing Guoan", "Chongqing Dangdai Lifan FC": "Chongqing Dangdai Lifan", "Dalian Yifang FC": "Dalian Yifang", "Guangzhou Evergrande Taobao FC": "Guangzhou Evergrande Taobao", "Guangzhou R&F FC": "Guangzhou R&F", "Guizhou Hengfeng FC": "Guizhou Hengfeng", "Hebei China Fortune FC": "Hebei China Fortune", "Henan Jianye FC": "Henan Jianye", "Jiangsu Suning FC": "Jiangsu Suning", "Liaoning Hongyun FC": "Liaoning FC", "Shandong Luneng Taishan FC": "Shandong Luneng Taishan", "Shanghai SIPG FC": "Shanghai SIPG", "Tianjin Quanjian FC": "Tianjin Quanjian", "Tianjin Teda FC": "Tianjin Teda", "Tianjin Jinmen Tiger": "Tianjin Teda", "Tianjin Tianhai FC": "Tianjin Tianhai", "Yanbian Funde FC": "Yanbian Funde", "Vålerenga Fotball": "Vålerenga Fotball Elite", "AC ChievoVerona": "Chievo Verona", "US Città di Palermo": "US Palermo|Palermo FC", "FC Internazionale Milano": "Inter Milan", "Poli Ejido": "Polideportivo Ejido", "Real Jaén": "Real Jaén CF", "CD San Roque": "CD San Roque de Lepe", "Atlético Ciudad": "Atlético Ciudad (- 2010)", "Novara Calcio": "Novara Calcio 1908|Novara FC", "Villarreal B": "Villarreal CF B", "Recreativo de Huelva": "Recreativo Huelva", "Real Sociedad de Fútbol": "Real Sociedad", "Real Racing Club": "Racing Santander", "Real Madrid CF": "Real Madrid", "Rayo Vallecano de Madrid": "Rayo Vallecano", "RCD Espanyol de Barcelona": "RCD Espanyol Barcelona", "Club Atlético de Madrid": "Atlético de Madrid", "Real Sporting de Gijón": "Sporting Gijón", "Real Valladolid": "Real Valladolid CF", "Rotherham United FC": "Rotherham United", "Leeds United FC": "Leeds United", "Charlton Athletic FC": "Charlton Athletic", "Blackburn Rovers FC": "Blackburn Rovers", "Sheffield Wednesday FC": "Sheffield Wednesday", "Nottingham Forest FC": "Nottingham Forest", "Birmingham City FC": "Birmingham City", "Ipswich Town FC": "Ipswich Town", "Derby County FC": "Derby County", "Wigan Athletic FC": "Wigan Athletic", "Wolverhampton Wanderers FC": "Wolverhampton Wanderers", "Cardiff City FC": "Cardiff City", "Huddersfield Town AFC": "Huddersfield Town", "Bolton Wanderers FC": "Bolton Wanderers", "Norwich City FC": "Norwich City", "Brighton & Hove Albion FC": "Brighton & Hove Albion", "Guizhou Hengfeng Zhicheng FC": "Guizhou Hengfeng Zhicheng", "Shanghai Greenland Shenhua FC": "Shanghai Greenland Shenhua", "Wuhan Zall FC": "Wuhan Zall", "Jiangsu FC (1994 - 2021)": "Jiangsu Suning", "Shanghai Port": "Shanghai SIPG", "Al Ra'ed Saudi Club": "Al-Raed SFC", "Al Nassr Saudi Club": "Al-Nassr FC", "Al Fateh Saudi Club": "Al-Fateh SC", "Al Ahli Saudi Club": "Al-Ahli SFC", "Damac Saudi Club": "Damac FC", "Al Qadisiyah Saudi Club": "Al-Qadsiah FC", "Al Ittihad Saudi Club": "Al-Ittihad Club", "Al Batin Saudi Club": "Al-Batin FC", "Al Hilal Saudi Club": "Al-Hilal SFC", "Al Ettifaq Saudi Club": "Al-Ettifaq FC", "Al Ain Saudi Club": "Al-Ain SFC (KSA)", "Al Faisaly Saudi Club": "Al-Faisaly FC", "Al Wehda Saudi Club": "Al-Wehda FC", "Abha Saudi Club": "Abha Club", "Al Hazem SC": "Al-Hazem SC", "Al Fayha Saudi Club": "Al-Fayha FC", "Al Ta'ee Saudi Club": "Al-Tai FC", "Al Taawoun Saudi Club": "Al-Taawoun FC", "Al Jazira SCC": "Al-Jazira Club", "Al Shabab Saudi Club": "Al-Shabab FC", "KF Istiķlol": "FC Istiklol", "Al Rayyan SC": "Al-Rayyan SC", "Al Khaleej Saudi Club": "Al-Khaleej FC", "Wydad Athletic Club": "Wydad Casablanca", "Shabab Al Ahli Dubai FC": "Shabab Al-Ahli Club", "Al Duhail SC": "Al-Duhail SC", "Al Adalah Saudi Club": "Al-Adalah FC", "Al Orobah Saudi Club": "Al-Orobah FC", "Al Okhdood SC": "Al-Okhdood Club", "Al Riyadh Saudi Club": "Al-Riyadh SC", "Al Kholood Saudi Club": "Al-Kholood Club"}
NAME_D = {}
ADD_GAMES, ADD_GOALS, ADD_ASSISTS, GOAL_EST = [], [], [], {}
MIN_FIX, MIN_EST = {"2010-10-27": 90, "2019-12-06": 24}, {"2010-10-27"}
MINUTE_FIX = {("2011-10-31", "87"): "89", ("2013-10-31", "90"): "90+1"}
FIN_FIX = {"2010-05-16": [2, 0, 0, 0, 1, 0], "2013-12-08": [2, 0, 0, 0, 2, 1], "2020-03-12": [5, 0, 0, 2, 1, 0]}
A_NO = {("2008-07-02", 43): "상대 자책골", ("2010-04-11", 51): "수비가 걷어 낸 공", ("2010-04-18", 70): "막힌 슛 뒤", ("2011-10-31", 78): "골대·골키퍼를 맞고 나온 공", ("2011-12-18", 44): "골대를 맞고 나온 공",
        ("2013-02-09", 95): "PK 유도", ("2017-07-09", 22): "PK 유도", ("2017-09-15", 48): "골키퍼가 막은 슛의 리바운드", ("2019-09-21", 7): "상대 자책골",
        ("2015-01-17", 15): "두 번째 출처 없음(Sky·Sports Mole은 라윤의 크로스)", ("2015-04-03", 23): "상대 수비(크리스티)에게 맞고 나온 공", ("2017-10-22", 82): "두 번째 출처 없음", ("2025-03-14", 2): "경기별 두 번째 출처 없음(언론의 시즌 합계뿐)"}
SCORER = {}
LAB_D = {}
MAN_ELO = {"2007-09-16": 1480, "2007-10-21": 1426, "2007-11-03": 1376, "2008-04-06": 1431, "2008-04-13": 1318, "2008-06-01": 1378, "2008-06-04": 1037, "2008-07-02": 1067, "2008-07-20": 1369, "2008-07-27": 1431, "2009-10-24": 1334, "2009-12-06": 1415, "2010-01-10": 1416, "2010-03-07": 1411, "2010-03-14": 1334, "2010-04-04": 1502, "2010-04-14": 1410, "2010-05-01": 1420, "2011-02-05": 1638, "2011-05-01": 1518, "2011-05-12": 1586, "2011-06-18": 1646, "2014-09-30": 1563, "2015-01-10": 1466, "2015-01-17": 1490, "2015-02-10": 1563, "2016-01-30": 1490, "2021-10-22": 1558, "2022-02-06": 1428, "2022-03-08": 1558, "2022-05-23": 1558, "2022-08-31": 1355, "2022-10-15": 1367, "2022-12-21": 1382, "2022-12-26": 1616, "2023-01-05": 1645, "2023-02-20": 1545, "2023-03-10": 1504, "2023-03-18": 1382, "2023-04-04": 1355, "2023-04-18": 1616, "2023-09-27": 1164, "2024-09-22": 1067}
ONE = [("2008-06-04", "86"), ("2013-05-18", "90+3")]
WEAK = [("2021-05-19", "72"), ("2023-03-18", "33")]
TOT = []
def _noass(L): EVENTS[:] = [e for e in EVENTS if not (e["type"] != "goal" and (e["date"], e["minute"]) in L)]
def _nogoal(d, m):
    EVENTS[:] = [e for e in EVENTS if not (e["date"] == d and e["minute"] == m and e["type"] == "goal")]; g = next(g for g in GAMES if g["date"] == d); g["goals"] = int(g["goals"]) - 1
VARIANTS = {
 "chelsea": "ADD_GOALS.append(('2015-12-26', 'Chelsea FC', '56', 1, 1, '0'))",
 "norayo": "_nogoal('2013-01-19', '24')",
 "damac": "ADD_GOALS.append(('2021-12-19', 'Damac Saudi Club', '71', 3, 0, '0'))",
 "noone": "_noass(ONE)", "noweak": "_noass(WEAK)", "nobacuna": "_noass(TOT)", "min87": "MINUTE_FIX.pop(('2011-10-31', '87'))",
 "addx": "[A_NO.pop(k) for k in [('2015-01-17', 15), ('2017-10-22', 82)]]",
 "nopk": "next(e for e in EVENTS if e['date'] == '2017-04-15' and e['minute'] == '39')['pk_word'] = '0'",
}
