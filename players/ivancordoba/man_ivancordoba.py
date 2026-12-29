# 이반 코르도바 — 손으로 정한 값. build_ivancordoba.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("IT1", "AR1", "ITPO"): return "lg"          # 2000-05-23 챔스 진출 플레이오프도 리그(기존 동료와 같게)
    if c == "SUC": return "df"
    if c == "KLUB": return "cwc"
    if c == "CMER": return "csak" if r.startswith("8강") else "csasf" if r.startswith("4강") else "csa"
    raise KeyError((c, r))                               # 나머지는 같은 경기 동료 자료의 대회 코드를 씀
# 인테르 경기 가운데 같은 날짜 동료 자료가 없는 경기의 대회 코드
COMP_D = {"2000-09-17": "dc", "2001-09-20": "elq", "2001-09-27": "elq"}
# 날짜: 원자료 -> 기존 동료 자료의 날짜(현지 날짜와 다른 것으로 보이는 것은 judgments.md에 보고)
DATE_FIX = {"2000-09-17": "2000-09-18", "2000-11-23": "2000-11-21", "2000-12-13": "2000-12-14"}
OPP_NAME = {"Argentinos Juniors": "AA Argentinos Juniors", "Belgrano": "Club Atlético Belgrano", "Boca Juniors": "CA Boca Juniors", "Chacarita Juniors": "CA Chacarita Juniors", "Colo-Colo": "CSD Colo-Colo", "Colón": "CA Colón", "Corinthians": "Sport Club Corinthians Paulista", "Cruzeiro": "Cruzeiro Esporte Clube",
 "Estudiantes": "Club Estudiantes de La Plata", "Ferro Carril Oeste": "Club Ferro Carril Oeste", "Gimnasia Jujuy": "Club Atlético Gimnasia y Esgrima (Jujuy)", "Gimnasia La Plata": "Club de Gimnasia y Esgrima La Plata", "Gimnasia y Tiro": "Club de Gimnasia y Tiro", "Huracán": "CA Huracán", "Independiente": "CA Independiente", "Instituto": "Instituto ACC",
 "Lanús": "CA Lanús", "Newell's Old Boys": "CA Newell's Old Boys", "Palmeiras": "Sociedade Esportiva Palmeiras", "Platense": "Club Atlético Platense", "Racing Club": "Racing Club", "River Plate": "CA River Plate", "Rosario Central": "CA Rosario Central", "São Paulo": "São Paulo Futebol Clube", "Talleres": "CA Talleres", "Unión": "CA Unión (Santa Fe)",
 "Universidad Católica": "CD Universidad Católica", "Vélez Sarsfield": "CA Vélez Sarsfield", "Brescia Calcio (- 2025)": "Brescia Calcio", "FC Brasov (- 2017)": "FC Brasov"}
# 두 경기 합산: [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1999-10-21": [1, 1, 0, 0, 0, 0], "1999-11-18": [1, 1, 0, 0, 0, 0], "2000-02-09": [1, 0, 0, 0, 1, 1], "2000-09-14": [1, 0, 0, 0, 1, 1], "2000-09-24": [2, 0, 1, 1, 1, 1], "2007-01-09": [1, 0, 0, 0, 1, 1]}
# 산로렌소 경기에서 확인한 출전 분(퇴장·교체). 나머지는 90분
MIN_FIX = {"1998-11-01": 34, "1998-11-05": 70, "1998-11-15": 86, "1999-10-15": 76}
# 경기별 기록 사이트에서 새로 찾은 골: (날짜, 분, 골 전 우리, 상대)
EV_ADD = [("1998-09-27", "83", 3, 1)]
SCORER = {"Sinisa Mihajlovic": "Siniša Mihajlović"}
LAB_D = {"1998-09-27": "아르헨티나 1부 아페르투라 1998 10위/20팀"}
MAN_ELO = {"CA Rosario Central|아르헨티나 1부 아페르투라 1998 10위/20팀": 1693, "CA Unión (Santa Fe)|아르헨티나 1부 아페르투라 1998 9위/20팀": 1693, "CA Independiente|아르헨티나 1부 클라우수라 1999 5위/20팀": 1724}   # 순위 도구가 정한 값
