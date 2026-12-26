# 리산드로 마르티네스 — 손으로 정한 값. build_lisandromartinez.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("ARG1", "NL1", "GB1"): return "lg"
    if c in ("NLSC", "GBCS"): return "df"
    if c in ("ARGCUP", "ARGC"): return "dc"      # 코파 아르헨티나 64강, 코파 데 라 수페르리가 1라운드
    if c in ("NLP", "FAC", "CGB"):
        if r.startswith(("Semi-Finals", "준결승")): return "dsf"
        if r in ("Final", "결승"): return "df"
        if r in ("Quarter-Finals", "8강"): return "dk"
        if r in ("Second Round", "Third Round", "Fourth Round", "Fifth Round", "Round of 16", "3라운드", "4라운드(16강)"): return "dc"
    if c == "CSA": return "csak" if r.startswith("8강") else "csa"
    if c == "CLQ": return "clq"
    if c == "CL": return "cl16" if r.startswith("last 16") else "clg"
    if c == "EL": return "elg" if r.startswith("Group") else "elk"
    raise KeyError((c, r))
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {
 "América de Cali": "CD América de Cali", "Associazione Sportiva Roma": "AS Roma", "Aston Villa FC": "Aston Villa", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK",
 "Botafogo FR": "Botafogo de Futebol e Regatas", "CA Belgrano": "Club Atlético Belgrano", "CA San Martín": "CA San Martín (San Juan)", "CA San Martín de Tucumán": "Club Atlético San Martín (Tucumán)",
 "CA Tigre": "Club Atlético Tigre", "CA Tucumán": "Club Atlético Tucumán", "CA Unión": "CA Unión (Santa Fe)", "CDP Junior FC": "Junior FC", "Charlton Athletic FC": "Charlton Athletic",
 "Club Atlético de Madrid": "Atlético Madrid", "Club de Gimnasia y Esgrima": "Club de Gimnasia y Esgrima La Plata", "Gimnasia y Esgrima de La Plata": "Club de Gimnasia y Esgrima La Plata",
 "Estudiantes de La Plata": "Club Estudiantes de La Plata", "Fortuna Sittardia Combinatie": "Fortuna Sittard", "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "Ipswich Town FC": "Ipswich Town",
 "Leeds United FC": "Leeds United", "Leicester City FC": "Leicester City", "Manchester City FC": "Manchester City", "Newcastle United FC": "Newcastle United", "Nottingham Forest FC": "Nottingham Forest",
 "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki", "Tottenham Hotspur FC": "Tottenham Hotspur",
}
MIN_EST = set(); MIN = {}
MIN_TXT = {("2025-01-23", "92"): "90+2", ("2018-09-27", "94"): "90+4"}   # 추가시간 골 표시
# 뺀 도움: (날짜, 분) → 까닭
A_NO = {("2018-09-27", 94): "2014년 8월 이후인데 열어 볼 수 있는 출처가 한 곳뿐",
        ("2018-09-01", 58): "경기 기록 두 곳이 교체·경고·골 분까지 모두 같아 같은 원자료(한 곳으로 셈), 기사는 패스한 선수를 적지 않음"}
# 두 경기 합산(2차전, 홈 1/원정 0, 1차전 우리, 1차전 상대, 원정 다득점 있음, 연장 없음)
TIE = {"2018-09-27": [2, 0, 0, 0, 1, 0], "2018-11-01": [2, 1, 0, 2, 1, 0]}
TIE_L2 = {}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
 "2017-11-05": (1547, "아르헨티나 1부 2017-18 25위/28팀"),
 "2018-09-17": (1601, "아르헨티나 1부 2018-19 20위/26팀"),
 "2018-11-01": (1620, "콜롬비아 1부 2018 피날리사시온 6위/20팀 (리그 수준 추정)"),
 "2018-12-03": (1653, "아르헨티나 1부 2018-19 10위/26팀"),
}
