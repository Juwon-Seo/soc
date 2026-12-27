# 세드리크 바캄부 — 손으로 정한 값. build_bakambu.py가 exec로 읽음. 근거는 judgments.md
QCOMP = {"TRP", "CDR", "CNFA", "FRC"}   # 하부 리그 상대가 섞인 컵: 이름이 정확히 같은 것만 라벨을 빌림
def GROUP(g):   # 컵 대회 가운데 조별 경기(무승부 1점)
    return g["comp"] == "TRP" and g["round"].startswith("조별")
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "TR1", "ES1", "GR1", "MLS"): return "lg"
    if c == "CSL": return "mlp" if r.startswith("챔피언십 단계") else "lg"   # 2020년 8강 뒤 두 경기 합산(기존 선수 자료와 같게)
    if c in ("CNSC", "TRSC"): return "df"
    if c == "ACL": return "acl"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg"
    if c in ("FRC", "FRL", "CDR", "GRP", "TRP", "CNFA"):
        if r.startswith(("8강전 전", "16강", "32강", "3라운드", "4라운드", "조별", "4th round", "intermediate", "last 16", "First", "Second", "Third", "Round of 16")): return "dc"
        if r.startswith(("결승", "Final")): return "df"
        if r.startswith(("준결승", "Semi")): return "dsf"
        if r.startswith(("8강", "Quarter")): return "dk"
    if c == "EL":
        if r.lower().startswith("group"): return "elg"
        return "elsf" if r.startswith("Semi") else "elk"
    if c == "ECL":
        if r.startswith("리그"): return "ecg"
        if r.startswith("결승"): return "ecf"
        if r.startswith("준결승"): return "ecsf"
        return "eck"   # 녹아웃 플레이오프·16강·8강
    raise KeyError((c, r))
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Jarville JF": "Jarville Jeunesse Foot", "Olympique de Marseille": "Olympique Marseille", "Toulouse FC": "FC Toulouse", "Dijon Football Côte d'Or": "Dijon FCO", "Paris Saint-Germain FC": "Paris Saint-Germain", "FC Girondins de Bordeaux": "FC Girondins Bordeaux",
 "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Gençlerbirliği": "Genclerbirligi Ankara", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Mersin İdmanyurdu": "Mersin Idmanyurdu", "İstanbul Başakşehir": "Basaksehir FK", "Fenerbahçe SK": "Fenerbahce", "Gaziantepspor (- 2020)": "Gaziantepspor", "Galatasaray SK": "Galatasaray",
 "AC Sparta Prague": "AC Sparta Praha", "Associazione Sportiva Roma": "AS Roma", "Ankaraspor": "Osmanlispor FK", "Shandong Luneng Taishan FC": "Shandong Luneng Taishan", "Jiangsu Suning FC": "Jiangsu Suning", "Chongqing Dangdai Lifan FC": "Chongqing Dangdai Lifan", "Guangzhou Evergrande Taobao FC": "Guangzhou Evergrande Taobao",
 "Guizhou Hengfeng FC": "Guizhou Hengfeng", "Shanghai SIPG FC": "Shanghai SIPG", "Guangzhou R&F FC": "Guangzhou R&F", "Changchun Yatai FC": "Changchun Yatai", "Henan Jianye FC": "Henan Jianye", "Tianjin Quanjian FC": "Tianjin Quanjian", "Shanghai Greenland Shenhua FC": "Shanghai Greenland Shenhua", "Dalian Yifang FC": "Dalian Yifang",
 "Beijing Renhe FC": "Beijing Renhe", "Tianjin Teda FC": "Tianjin Teda", "Hebei China Fortune FC": "Hebei China Fortune", "Jeonbuk Hyundai Motors FC": "Jeonbuk Hyundai Motors", "Buriram United FC": "Buriram United", "Chiang Rai United FC": "Singha Chiangrai United", "Wuhan Zall FC": "Wuhan Zall", "Qingdao Huanghai FC": "Qingdao Huanghai",
 "Shijiazhuang Ever Bright FC": "Cangzhou Mighty Lions", "Shanghai Shenhua FC": "Shanghai Shenhua", "Shanghai Port (Shanghai Haigang)": "Shanghai Port", "Dalian Pro (Dalian Ren)": "Dalian Professional", "Qarabağ Ağdam FK": "Qarabağ FK", "Aris Thessalonikis": "Aris Thessaloniki", "APS Atromitos Athinon": "Atromitos Athens",
 "Omilos Filathlon Irakliou FC": "OFI Crete", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki", "Panetolikos Agrinio": "Panetolikos", "Panathinaikos Athlitikos Omilos": "Panathinaikos", "APO Levadiakos Football Club": "Levadiakos", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens",
 "A.G.S Asteras Tripolis": "Asteras Tripolis", "Ionikos Nikeas": "Ionikos Nikea", "Volou Neos Podosferikos Syllogos": "Volos NFC", "Molde Fotballklubb": "Molde FK", "Bayern Munich": "FC Bayern Munich", "FC København": "FC Copenhagen", "Helsingin JK": "HJK Helsinki", "Vitória SC": "Vitória Guimarães SC", "Jagiellonia Białystok": "Jagiellonia Bialystok", "FK Mladá Boleslav": "FK Mlada Boleslav"}
SCORER = {"Jonatan Viera": "Jonathan Viera", "Volkan Sen": "Volkan Şen"}
OPP_D = {}   # 2020년 이름
for _d in ("2020-10-17", "2020-10-22"): OPP_D[_d] = "Shandong Taishan"
for _d in ("2020-08-22", "2020-09-25", "2020-11-07"): OPP_D[_d] = "Shanghai Port"
# 골 시각(표시): 2014-12-17은 튀르키예 축구협회 80분, 2015-02-05 세 번째 골은 경기 기사 90+2분
MIN_TXT = {("2023-12-08", "90"): "90+5", ("2014-12-17", "79"): "80", ("2015-02-05", "90"): "90+2"}
MIN_EST = {"2018-06-09"}
# 후보 가운데 골로 올린 것
GOAL_OK = {("2017-03-04", "80")}
# 뺀 도움: (날짜, 분) → 까닭
A_NO = {("2013-08-16", 4): "PK 유도", ("2015-05-25", 60): "PK 유도", ("2023-12-08", 95): "PK 유도", ("2018-11-07", 18): "골키퍼가 쳐낸 공이 몸에 맞고 방향이 바뀜", ("2020-09-22", 47): "비에라의 슈팅이 몸에 맞고 흐른 공",
        ("2017-03-04", 80): "본인 골로 셈", ("2022-10-22", 50): "2014년 8월 이후인데 한 계열 기록뿐이고 다른 기록과 엇갈림"}
# 두 경기 합산: [차전, 홈 1/원정 0, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2015-04-14": [2, 0, 1, 1, 1, 1], "2015-12-03": [1, 0, 0, 0, 1, 1], "2016-03-10": [1, 1, 0, 0, 1, 1], "2016-04-07": [1, 1, 0, 0, 1, 1], "2016-04-14": [2, 0, 2, 1, 1, 1], "2016-11-30": [1, 0, 0, 0, 1, 1], "2017-11-30": [2, 1, 0, 1, 1, 1],
 "2018-08-22": [1, 1, 0, 0, 1, 1], "2018-09-26": [2, 0, 5, 1, 1, 1], "2018-11-25": [1, 1, 0, 0, 1, 1], "2018-11-30": [2, 0, 1, 1, 1, 1], "2020-10-17": [1, 0, 0, 0, 0, 1], "2020-10-22": [2, 1, 2, 2, 0, 1], "2020-11-07": [1, 0, 0, 0, 0, 1],
 "2022-04-28": [1, 0, 0, 0, 0, 1], "2023-04-12": [2, 1, 0, 3, 1, 1], "2024-02-22": [2, 0, 0, 1, 0, 1], "2025-02-13": [1, 0, 0, 0, 0, 1], "2025-03-06": [1, 1, 0, 0, 0, 1], "2025-03-13": [2, 0, 2, 2, 0, 1], "2025-04-10": [1, 1, 0, 0, 0, 1], "2025-04-17": [2, 0, 2, 0, 0, 1], "2025-05-01": [1, 1, 0, 0, 0, 1]}
# 1차전 골의 최종 스코어에 붙이는 2차전 결과 [우리, 상대, 승부차기]
TIE_L2 = {"2015-12-03": [2, 0, 0], "2016-03-10": [0, 0, 0], "2016-04-07": [4, 2, 0], "2016-11-30": [1, 1, 0], "2018-08-22": [3, 0, 0], "2018-11-25": [2, 2, 0], "2020-10-17": [2, 1, 0], "2020-11-07": [1, 1, 0], "2022-04-28": [0, 0, 0],
 "2025-02-13": [0, 1, 0], "2025-03-06": [4, 0, 0], "2025-04-10": [1, 1, 0], "2025-05-01": [2, 2, 0]}
PENS = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
 "2014-01-04": (859, "프랑스 6부 2013-14 순위 없음 (Division d'Honneur (Centre-Ouest); 리그 수준 추정)"),
 "2014-10-29": (1094, "튀르키예 3부 2014-15 15위/18팀 (TFF Second League Red Group, 리그 수준 추정)"),
 "2014-12-17": (1139, "튀르키예 3부 2014-15 7위/19팀 (감점 전 순위; TFF Second League White Group, 리그 수준 추정)"),
 "2015-02-05": (1139, "튀르키예 3부 2014-15 7위/19팀 (감점 전 순위; TFF Second League White Group, 리그 수준 추정)"),
 "2014-12-31": (1262, "튀르키예 2부 2014-15 6위/18팀 (TFF 1. Lig)"),
 "2019-05-01": (1221, "중국 2부 2019 4위/16팀 (China League One, 리그 수준 추정)"),
 "2019-05-29": (1216, "중국 2부 2019 5위/16팀 (China League One, 리그 수준 추정)"),
 "2021-04-28": (1394, "중국 슈퍼리그 2021 2위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)"),
 "2023-03-05": (1373, "그리스 1부 2022-23 14위/14팀 (리그 수준 추정)"),
 "2024-02-22": (1624, "크로아티아 1부 2023-24 1위/10팀 (Croatian Football League (HNL))"),
 "2024-10-31": (1212, "스페인 6부 2024-25 1위/11팀 (Primera División Extremeña 2조, 리그 수준 추정)"),
 "2024-12-12": (1391, "몰도바 1부 2024-25 4위/8팀 (Moldovan Super Liga, 플레이오프·스플릿 뒤 최종 순위)"),
}
