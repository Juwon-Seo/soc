# 차두리 — 손으로 정한 값. build_chaduri.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "L2", "SC1", "RSK1"): return "lg"
    if c == "DFB": return {"1. Runde": "dc", "2. Runde": "dc", "Achtelfinale": "dc", "Viertelfinale": "dk", "Halbfinale": "dsf"}[r]
    if c == "FAC": return {"16강": "dc", "8강": "dk", "4강": "dsf", "결승": "df"}[r]
    if c == "SLC": return {"8강": "dk", "준결승": "dsf"}[r]
    if c == "SFA": return "dc"
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg"
    if c == "ACL":
        if r == "조별리그" or r.startswith("16강"): return "acl"
        if r.startswith("8강"): return "aclk"
        if r.startswith("4강"): return "aclsf"
        if r.startswith("결승"): return "aclf"
    raise KeyError((c, r))
OPP_NAME = {
    "1. FC Saarbrücken II": "1.FC Saarbrücken II", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "TSV 1860 München": "TSV 1860 Munich", "Hansa Rostock": "FC Hansa Rostock",
    "FC Rot-Weiß Erfurt": "Rot-Weiß Erfurt", "1. FC Saarbrücken": "1.FC Saarbrücken", "Erzgebirge Aue": "FC Erzgebirge Aue", "Energie Cottbus": "FC Energie Cottbus",
    "1. FC Dynamo Dresden": "SG Dynamo Dresden", "Eintracht Trier": "SV Eintracht Trier 05", "1. FC Nürnberg": "1.FC Nuremberg", "1. FSV Mainz 05": "1.FSV Mainz 05", "1. FC Köln": "1.FC Köln",
    "Bayern München": "Bayern Munich", "Werder Bremen": "SV Werder Bremen", "Schalke 04": "FC Schalke 04",
    "1899 Hoffenheim": "TSG 1899 Hoffenheim", "FC Ingolstadt": "FC Ingolstadt 04", "Inverness CT": "Inverness Caledonian Thistle FC", "Utrecht": "FC Utrecht", "Motherwell": "Motherwell FC",
    "Hearts": "Heart of Midlothian FC", "Kilmarnock": "Kilmarnock FC", "Hamilton": "Hamilton Academical FC", "St Johnstone": "St. Johnstone FC", "Aberdeen": "Aberdeen FC", "St Mirren": "St. Mirren FC",
    "Dundee Utd": "Dundee United FC", "Dunfermline": "Dunfermline Athletic FC", "Peterhead": "Peterhead FC", "Falkirk": "Falkirk FC", "Hibernian": "Hibernian FC", "Rangers": "Rangers FC", "Braga": "SC Braga",
    "Rennes": "Stade Rennais FC", "Udinese": "Udinese Calcio",
    "Al-Ahli SC (Jeddah)": "Al-Ahli SFC", "Guangzhou Evergrande FC": "Guangzhou Evergrande", "Central Coast Mariners FC": "Central Coast Mariners", "Beijing Guoan FC": "Beijing Guoan",
    "Pohang Steelers FC": "Pohang Steelers", "Western Sydney Wanderers FC": "Western Sydney Wanderers", "CLB Hà Nội T&T": "Hanoi FC", "Gamba Ōsaka": "Gamba Osaka",
    "수원 삼성": "Suwon Samsung Bluewings", "성남FC": "Seongnam FC", "대구FC": "Daegu FC", "강원FC": "Gangwon FC", "전북 현대": "Jeonbuk Hyundai Motors", "대전 하나 시티즌": "Daejeon Citizen", "제주SK FC": "Jeju United",
    "전남 드래곤즈": "Jeonnam Dragons", "부산 아이파크": "Busan IPark", "울산 HD": "Ulsan Hyundai", "울산 현대": "Ulsan Hyundai", "포항 스틸러스": "Pohang Steelers", "인천 Utd": "Incheon United", "상주 상무": "Sangju Sangmu", "경남FC": "Gyeongnam FC", "광주FC": "Gwangju FC"}
OPP_D = {"2013-04-17": "Seongnam Ilhwa Chunma", "2013-07-07": "Seongnam Ilhwa Chunma"}   # 성남은 2014년부터 시민구단 성남 FC
# 원자료(all_games.csv)에 없지만 경기 단위 출전 근거가 있어 넣는 경기: 날짜, 대회, 라운드, 홈·원정, 상대, 우리, 상대 득점, 분
ADD_GAMES = [("2013-08-21", "ACL", "8강 1차전", "A", "Al-Ahli SC (Jeddah)", 1, 1, 90), ("2015-07-22", "FAC", "8강", "H", "포항 스틸러스", 2, 1, 90)]
# 출전은 확인됐지만 교체 여부를 못 찾아 풀타임으로 추정한 경기
MIN_EST = {"2013-08-21", "2014-07-16", "2014-08-13", "2015-07-22", "2015-10-14"}
MIN_OK = {"2013-09-18"}   # 원자료에 분이 비었지만 교체가 적힌 출전 명단으로 90분 확인
MINUTE_FIX = {("2009-04-19", "90"): "90+1"}
SCORER = {"바이얼레": "Markus Beierle", "치멘": "Daniyel Cimen", "몰리나": "Mauricio Molina", "하대성": "Dae-sung Ha", "데얀": "Dejan Damjanović", "박희성": "Hee-seong Park", "윤주태": "Ju-tae Yun", "고명진": "Myong-jin Ko", "에벨톤": "Everton Santos"}
A_NO = {("2008-11-28", 34): "직접 이은 장면을 적은 출처 없음"}
# 원자료에 골이 정해지지 않았던 도움: 날짜, 상대, 분, 골 전 스코어, 득점자
ADD_ASSISTS = [("2008-08-17", "Rot-Weiß Oberhausen", "82", 2, 0, "Njazi Kuqi")]
TIE = {"2010-08-19": [1, 1, 0, 0, 1, 1]}
TIE_L2 = {"2010-08-19": [0, 4, 0]}
FIN_FIX = {"2003-09-01": [1, 1, 1], "2015-05-16": [3, 0]}   # 승부차기 승 / K리그 데이터포털 스코어 칸은 상대 자책골이 빠진 2-0
_KS = " (K League Classic/K League 1, 스플릿 뒤 최종 순위)"
LAB_D = {"2013-04-20": "K리그1 2013 13위/14팀" + _KS, "2013-11-20": "K리그1 2013 3위/14팀" + _KS, "2003-09-01": "독일 3부 2003-04 13위/18팀 (Regionalliga Süd, 리그 수준 추정)",
         "2008-11-28": "2. 분데스리가 2008-09 11위/18팀 (감점 전 순위; 공식 10위, 코블렌츠 승점 3 감점을 되돌림)", "2008-08-17": "2. 분데스리가 2008-09 9위/18팀"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2003-09-01": 1243, "2004-10-26": 1428, "2004-11-05": 1473, "2005-04-03": 1428, "2005-04-17": 1473, "2005-04-29": 1387, "2006-02-25": 1862,
           "2008-11-28": 1487, "2009-04-19": 1558, "2013-04-20": 1401, "2013-11-20": 1519}
