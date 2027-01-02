# 디에고 시메오네 — 손으로 정한 값. build_simeone.py가 exec로 읽음. 근거는 judgments.md
UNCONF = set()     # 라싱 2005-03-19·04-16·11-15는 파히나12 명단·교체표로 선발 90분 확인
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("IT1", "IT2", "ES1", "AR1"): return "lg"
    if c in ("SUC", "USC"): return "df"
    if c == "ITPO": return "lg"
    if c in ("CDR", "CIT"):
        r = (r.split() or [""])[0]
        return {"F": "df", "SF": "dsf", "QF": "dk"}.get(r, "dc")
    if c == "UI": return "elq"
    if c == "CL": return "clq" if "예선" in r else "clk" if r.startswith("QF") else "clg"
    if c == "UEFA": return "elf" if r == "F" else "elsf" if r.startswith("SF") else "elk" if r.startswith(("R16", "R32", "QF")) else "elq"
    raise KeyError((c, r))
def ko_of(g, comp):
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1995-02-01": [2, 1, 0, 0, 1, 1], "1995-02-07": [1, 0, 0, 0, 1, 1], "1995-11-28": [1, 1, 0, 0, 1, 1], "1997-12-09": [2, 1, 0, 2, 1, 1], "1998-08-12": [1, 1, 0, 0, 1, 1],
       "1998-10-28": [1, 1, 0, 0, 1, 1], "1999-01-27": [2, 1, 1, 2, 1, 1], "2000-01-13": [1, 0, 0, 0, 1, 1], "2000-01-26": [2, 1, 2, 3, 1, 1], "2000-04-12": [1, 1, 0, 0, 1, 1], "2004-07-28": [1, 0, 0, 0, 1, 1]}
# 원자료 상대 이름 -> 기존 자료에 쓰인 이름(같은 날짜·같은 시즌에 많이 쓰인 것을 고름)
OPP_NAME = {"AFC Ajax": "Ajax Amsterdam", "Albacete": "Albacete Balompié", "Almagro": "Club Almagro", "Ancona": "Ancona Calcio", "Anderlecht": "RSC Anderlecht", "Argentinos Juniors": "AA Argentinos Juniors", "Arsenal": "Arsenal FC", "Atalanta": "Atalanta BC", "Athletic Club": "Athletic Bilbao",
 "Atlético Madrid": "Atlético de Madrid", "Avellino": "US Avellino 1912", "BV Borussia Dortmund": "Borussia Dortmund", "Banfield": "CA Banfield", "Barcelona": "FC Barcelona", "Bari": "SSC Bari|AS Bari", "Bayer Leverkusen": "Bayer 04 Leverkusen", "Beşiktaş": "Beşiktaş JK", "Boca Juniors": "CA Boca Juniors",
 "Bologna": "Bologna FC 1909", "Brescia": "Brescia Calcio", "Cagliari": "Cagliari Calcio", "Casertana": "Casertana FC", "Castel di Sangro": "Castel Di Sangro CEP 1953", "Celta": "Celta de Vigo", "Celta Vigo": "Celta de Vigo", "RC Celta de Vigo": "Celta de Vigo", "Cesena": "AC Cesena|Cesena FC", "Chelsea": "Chelsea FC", "Chievo": "Chievo Verona",
 "Osasuna": "CA Osasuna", "Club Atlético Osasuna": "CA Osasuna", "Colón": "CA Colón", "Como": "Como Calcio", "Cádiz": "Cádiz CF", "Deportivo": "Deportivo de La Coruña|Deportivo A Coruña", "Deportivo La Coruña": "Deportivo de La Coruña|Deportivo A Coruña", "RC Deportivo La Coruña": "Deportivo de La Coruña|Deportivo A Coruña", "Empoli": "FC Empoli", "Espanyol": "RCD Espanyol Barcelona", "RCD Espanyol": "RCD Espanyol Barcelona",
 "Estudiantes LP": "Club Estudiantes de La Plata", "FC Steaua Bucareşti": "Steaua Bucharest", "FC Tescoma Zlín": "FC Tescoma Zlin", "Feyenoord": "Feyenoord Rotterdam", "Fiorentina": "AC Fiorentina|ACF Fiorentina", "Foggia": "Calcio Foggia 1920", "Genoa": "Genoa CFC", "Gimnasia Jujuy": "Club Atlético Gimnasia y Esgrima (Jujuy)", "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata",
 "Huracán TA": "CA Huracán (Tres Arroyos)", "Huracán de Tres Arroyos": "CA Huracán (Tres Arroyos)", "Independiente": "CA Independiente", "Instituto": "Instituto ACC", "Inter": "Inter Milan", "Juventus": "Juventus FC", "KS Widzew Łódź": "Widzew Lodz", "Lanús": "CA Lanús", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Lleida": "UE Lleida", "Logroñés": "CD Logroñés", "Lucchese": "AS Lucchese Libertas|Lucchese Calcio",
 "Lyon": "Olympique Lyon", "Maribor": "NK Maribor", "Marseille": "Olympique Marseille", "Messina": "ACR Messina", "Milan": "AC Milan", "Modena": "Modena FC", "Nantes": "FC Nantes", "Napoli": "SSC Napoli", "Neuchâtel Xamax": "Neuchâtel Xamax FCS", "Newell's Old Boys": "CA Newell's Old Boys", "OFK Belgrado": "OFK Beograd", "Olimpo": "Club Olimpo", "Padova": "Calcio Padova", "Palermo": "US Palermo",
 "Parma": "AC Parma|Parma Calcio 1913", "Perugia": "AC Perugia|AC Perugia Calcio", "Pescara": "Pescara Calcio", "Piacenza": "Piacenza FC|Piacenza Calcio 1919", "Porto": "FC Porto", "Quilmes": "Quilmes AC", "Ravenna": "US Ravenna", "Real Burgos": "Real Burgos CF", "Real Madrid CF": "Real Madrid", "Real Racing Club": "Racing Santander", "Real Valladolid": "Real Valladolid CF", "Reggiana": "AC Reggiana",
 "Reggina": "Reggina Calcio|Reggina 1914", "River Plate": "CA River Plate", "Roma": "AS Roma", "Rosario Central": "CA Rosario Central", "Salernitana": "US Salernitana 1919|US Salernitana", "Sampdoria": "UC Sampdoria", "San Lorenzo": "CA San Lorenzo de Almagro", "Schalke 04": "FC Schalke 04", "Sevilla": "Sevilla FC", "Sevilla CF": "Sevilla FC", "Skonto": "Skonto Riga", "Sparta Prague": "AC Sparta Praha",
 "Sporting Gijón": "Sporting Gijón", "Sporting de Gijón": "Sporting Gijón", "Real Sporting de Gijón": "Sporting Gijón", "Strasbourg": "RC Strasbourg Alsace", "Sturm Graz": "SK Sturm Graz", "Taranto": "Taranto SS", "Tenerife": "CD Tenerife", "Tiro Federal": "CA Tiro Federal Argentino (Rosario)|CA Tiro Federal Argentino", "Torino": "Torino Calcio", "Udinese": "Udinese Calcio", "Valencia": "Valencia CF", "Venezia": "AC Venezia 1907",
 "Verona": "Hellas Verona", "Vicenza": "LR Vicenza|Vicenza Calcio", "Vélez Sarsfield": "CA Vélez Sarsfield", "Wisła Kraków": "Wisla Kraków", "Real Oviedo CF": "Real Oviedo", "Real Betis": "Real Betis Balompié", "Cremonese": "US Cremonese", "Cosenza": "Cosenza Calcio|AS Cosenza Calcio", "Mallorca": "RCD Mallorca", "Zaragoza": "Real Zaragoza"}
MIN_EST = {"2005-02-11", "2005-12-04"}
MIN_FIX = {"1997-09-03": 90, "1998-01-08": 90, "1998-09-09": 90, "1998-10-28": 90, "1998-11-11": 79, "1999-02-17": 90, "1999-03-09": 90, "2005-02-11": 90, "2005-03-19": 90, "2005-04-16": 90, "2005-09-06": 59, "2005-11-15": 90}
# 골 시각: 카세르타나 45분(추정), 팔레르모 29분(57분 교체, 0~57분의 가운데, 추정)
MINUTE_FIX = {("1998-09-30", "90"): "90+4", ("1998-11-29", "90"): "90+5"}
SCORE_FIX = {}
GOAL_FIX = {"1991-09-01": ("45", 0, 1), "1991-10-13": ("29", 0, 0)}
A_YES = {("1995-10-05", 5), ("1995-11-28", 75), ("1996-01-24", 89), ("1996-03-27", 20), ("1996-09-11", 33), ("1997-04-13", 14), ("2005-10-15", 5)}
A_NO = {
 ("1998-09-30", 94): "저장된 경기 기록 한 곳만 시메오네. inter.it 문자 중계는 피를로가 베르고미에게 열어 준 공이 문전으로 올라와 혼전, 사모라노의 첫 슛이 빗나간 뒤 조르카에프가 넣은 것으로 적음",
 ("1998-10-28", 26): "저장된 경기 기록 한 곳만 시메오네. inter.it 문자 중계는 프리킥을 피를로가 건드려 주고 벤톨라가 슛한 것으로 적음",
 ("1999-01-27", 84): "저장된 경기 기록 한 곳만 시메오네. inter.it 문자 중계는 조르카에프의 슛이 막혀 뒤로 흐른 공을 제 엘리아스가 찬 것으로 적음",
 ("2000-01-13", 81): "신문 제목 하나와 저장된 기록은 시메오네, 다른 신문 글과 에릭손 감독의 말은 스탄코비치의 긴 패스",
 ("2002-12-15", 35): "저장된 경기 기록 한 곳만 시메오네. 경기 글은 코라디가 긴 크로스를 머리로 떨군 공",
}
LAB_D = {"1998-10-28": "이탈리아 3부 1998-99 10위/18팀 (뺀 도움의 시험용)", "1995-02-01": "스페인 3부 1994-95 3위/20팀 (Segunda División B Grupo I, 리그 수준 추정)"}
MAN_ELO = {"1991-10-13": 1563, "1993-10-06": 1740, "1994-01-09": 1715, "1994-05-08": 1715, "1994-11-05": 1954, "1995-02-01": 1481, "1995-09-10": 1710, "1995-10-08": 1754, "1996-01-24": 1710, "1996-02-25": 1754,
    "1996-09-11": 1584, "1996-09-25": 1656, "1998-10-28": 1187, "2004-07-28": 1478, "2005-05-08": 1725, "2005-06-12": 1671, "2005-08-20": 1666}   # 순위 도구가 정한 값
N_TEAMS = {"세리에B": 20, "루마니아": 18, "엑스트라클라사": 18, "라트비아": 8, "오스트리아": 10, "러시아": 16, "체코": 16, "세르비아": 16, "아르헨티나": 20}
PK_NO, SCORER, DATE_FIX = set(), {}, {}
