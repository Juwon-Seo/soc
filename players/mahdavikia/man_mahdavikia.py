# 메흐디 마흐다비키아 — 손으로 정한 값. build_mahdavikia.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"1999-07-17": "1999-07-18"}   # 바젤 1차전(뤼베크): 바젤 1999-2000 시즌 문서 7월 18일 18시, RSSSF는 7월 17~18일
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c == "L1": return "lg"
    if c == "DFB": return "dc"            # 1라운드~16강까지만 출전
    if c == "LPO": return {"Vorrunde": "dk", "Halbfinale": "dsf", "Finale": "df"}[r]
    if c == "CLQ": return "clq"
    if c == "CL": return "clg"
    if c == "UI": return "elq"            # 인터토토컵(판데르파르트·얀커 등 선례)
    if c == "EL": return "elq" if r.startswith("1. Runde") else "elg" if r.startswith("Gruppe") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1999-08-04": [2, 1, 2, 2, 1, 1], "2000-08-08": [1, 0, 0, 0, 1, 1]}
OPP_NAME = {
    "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln", "1. FC Nürnberg": "1.FC Nuremberg", "1. FC Union Berlin": "1.FC Union Berlin", "1. FSV Mainz 05": "1.FSV Mainz 05",
    "1899 Hoffenheim": "TSG 1899 Hoffenheim", "AS Rom": "AS Roma", "Bayern München": "FC Bayern Munich", "Brøndby IF": "Bröndby IF", "Deportivo La Coruña": "Deportivo de La Coruña",
    "Dnipro Dnipropetrowsk": "Dnipro Dnipropetrovsk", "Energie Cottbus": "FC Energie Cottbus", "Erzgebirge Aue": "FC Erzgebirge Aue", "FC Arsenal": "Arsenal FC", "FC Basel": "FC Basel 1893",
    "FC Kopenhagen": "FC Copenhagen", "Hansa Rostock": "FC Hansa Rostock", "Juventus Turin": "Juventus FC", "Panathinaikos Athen": "Panathinaikos", "Rapid Bukarest": "Rapid Bucharest",
    "Slavia Prag": "SK Slavia Prague", "TSV 1860 München": "TSV 1860 Munich", "Werder Bremen": "SV Werder Bremen", "ZSKA Moskau": "CSKA Moscow", "ZSKA Sofia": "CSKA Sofia",
}
ADD_GAMES = []
MIN_EST, MIN_FIX = set(), {}
MINUTE_FIX = {}
A_NO = {("2000-02-13", 61): "통신 기사와 경기 글은 프레거의 크로스를 상대 수비가 이어 준 골(집계 한 곳만 마흐다비키아)", ("2000-09-13", 72): "PK 유도", ("2000-09-23", 82): "경기 보고들이 푸칼의 크로스로 적음",
        ("2002-11-16", 26): "마흐다비키아의 슛이 막힌 뒤 리바운드", ("2007-02-10", 11): "PK 유도", ("2007-12-08", 82): "띄운 패스가 상대 수비 발끝에 닿아 굴절"}
# 원자료에 없던 도움(날짜, 상대, 분, 골 전 우리·상대, 득점자)
ADD_ASSISTS = [("1999-11-21", "Arminia Bielefeld", "74", 3, 0, "Tony Yeboah"), ("2003-12-16", "Eintracht Frankfurt", "52", 1, 0, "Naohiro Takahara"), ("2005-10-23", "Borussia Dortmund", "74", 0, 1, "Piotr Trochowski"),
               ("2006-05-02", "1. FC Köln", "3", 0, 0, "Sergej Barbarez"), ("2006-12-16", "Alemannia Aachen", "67", 1, 1, "Collin Benjamin")]
ADD_GOALS = []
SCORER = {}
LAB_D = {"1999-08-04": "쉬페르리그 1998-99 4위/18팀 (Süper Lig, 1999-00 개막 전 경기라 직전 시즌 순위)", "2000-08-27": "독일 3부 2000-01 7위/19팀 (Regionalliga Nord, 리그 수준 추정)",
         "2005-08-20": "독일 3부 2005-06 8위/18팀 (Regionalliga Süd, 리그 수준 추정)", "2007-08-05": "독일 3부 2007-08 4위/19팀 (Regionalliga Nord, 리그 수준 추정)", "2000-08-08": "덴마크 1부 2000-01 2위/12팀 (Danish Superliga)"}
MAN_ELO = {"2000-08-08": 1515, "2000-08-27": 1291, "2003-10-29": 1461, "2007-08-05": 1331}   # 순위 도구가 정한 값
