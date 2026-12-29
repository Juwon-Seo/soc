# 로베르토 아얄라 — 손으로 정한 값. build_ayala.py가 exec로 읽음. 근거는 judgments.md
START = "1995-08-01"   # 페로·리버 시절(1992~1995)은 경기별 근거가 거의 없어 뺌
# 페루자전(코파 이탈리아 2라운드): 이탈리아어 위키백과 대회 문서·todor66 9월 3일·24일 / 나폴리 시즌 문서 2일·23일
DATE_FIX = {"1997-09-02": "1997-09-03", "1997-09-23": "1997-09-24"}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("IT1", "ES1", "ES2", "AR1"): return "lg"
    if c == "SUC": return "df"
    if c == "CIT": return "df" if "결승" in r else "dk" if r.startswith("QF") else "dc"
    if c == "CDR": return "dk" if r == "QF" else "dc"
    if c == "UI": return "elq"            # 인터토토컵(비야·비센테·클라위버르트 등 같은 경기 선례)
    if c == "CL": return "clg" if "조별" in r else {"R16": "cl16", "QF": "clk", "SF": "clsf", "결승": "clf"}[r]
    if c == "UEFA": return {"R1": "elq", "SF": "elsf", "결승": "elf"}.get(r, "elk")
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2001-04-04": [1, 0, 0, 0, 1, 1], "2003-12-11": [2, 0, 0, 0, 1, 1]}
OPP_NAME = {
    "AFC Ajax": "Ajax Amsterdam", "AIK Solna": "AIK", "Albacete": "Albacete Balompié", "Alicante": "Alicante CF", "Argentinos Juniors": "AA Argentinos Juniors", "Aris": "Aris Thessaloniki",
    "Arsenal": "Arsenal de Sarandí", "Atalanta": "Atalanta BC", "Athletic de Bilbao": "Athletic Bilbao", "Atlético Tucumán": "Club Atlético Tucumán", "Banfield": "CA Banfield", "Bari": "SSC Bari",
    "Bayern Munich": "FC Bayern Munich", "Besiktas JK": "Beşiktaş JK", "Bologna": "Bologna FC 1909", "Brescia": "Brescia Calcio", "Cagliari": "Cagliari Calcio", "Castellón": "CD Castellón", "Celta": "Celta de Vigo",
    "Celtic Glasgow": "Celtic FC", "Chacarita Juniors": "CA Chacarita Juniors", "Chelsea": "Chelsea FC", "Chernomorets": "Chernomorets Novorossijsk", "Cremonese": "US Cremonese", "Córdoba": "Córdoba CF",
    "Deportivo Coruña": "Deportivo de La Coruña", "Eibar": "SD Eibar", "Empoli": "FC Empoli", "FC Basel": "FC Basel 1893", "Fiorentina": "ACF Fiorentina", "Gençlerbirligi SK": "Genclerbirligi Ankara",
    "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata", "Gimnàstic": "Gimnàstic de Tarragona", "Girona": "Girona FC", "Gramenet UEA": "UDA Gramenet", "Hamburgo SV": "Hamburger SV", "Huesca": "SD Huesca",
    "Huracán": "CA Huracán", "Hércules": "Hércules CF", "Independiente": "CA Independiente", "Inter": "Inter Milan", "Inter Milán": "Inter Milan", "Juventus": "Juventus FC", "Lanús": "CA Lanús", "Lazio": "SS Lazio",
    "Lecce": "US Lecce", "Legia Varsovia": "Legia Warszawa", "Levante": "Levante UD", "Milan": "AC Milan", "Murcia": "Real Murcia CF", "Real Murcia": "Real Murcia CF", "Málaga": "Málaga CF",
    "Newell's Old Boys": "CA Newell's Old Boys", "Olympiakos CFP": "Olympiacos Piraeus", "Olympique de Marsella": "Olympique Marseille", "Padova": "Calcio Padova", "Panathinaikos FC": "Panathinaikos",
    "Parma": "Parma Calcio 1913", "Perugia": "AC Perugia Calcio", "Piacenza": "Piacenza Calcio 1919", "Pontevedra": "Pontevedra CF", "RCD Espanyol": "RCD Espanyol Barcelona", "Racing Portuense": "Racing Club Portuense",
    "Racing de Santander": "Racing Santander", "Real Betis": "Real Betis Balompié", "Real Valladolid": "Real Valladolid CF", "Recreativo de Huelva": "Recreativo Huelva", "Reggiana": "AC Reggiana 1919",
    "Roda JC": "Roda JC Kerkrade", "Roma": "AS Roma", "Salamanca": "UD Salamanca", "Salernitana": "US Salernitana 1919", "Sampdoria": "UC Sampdoria", "San Lorenzo": "CA San Lorenzo de Almagro",
    "Spartak de Moscú": "Spartak Moscow", "Sturm Graz": "SK Sturm Graz", "Tenerife": "CD Tenerife", "Tigre": "Club Atlético Tigre", "Torino": "Torino FC", "Udinese": "Udinese Calcio", "Verona": "Hellas Verona",
    "Vicenza": "Vicenza Calcio", "Vélez Sarsfield": "CA Vélez Sarsfield", "Xerez": "Xerez CD",
}
# 원자료에 없던 경기(판정 단계에서 찾음): 코파 이탈리아 결승 두 경기(calcionapoli24 명단), 2009-03-14 알라베스전(miguelangelsanz.blogia.com 명단·교체)
ADD_GAMES = [("1997-05-08", "CIT", "결승 1차", "H", "SSC Napoli", "Vicenza", 1, 0, 90), ("1997-05-29", "CIT", "결승 2차", "A", "SSC Napoli", "Vicenza", 0, 3, 120),
             ("2009-03-14", "ES2", "28", "A", "Real Zaragoza", "Deportivo Alavés", 2, 2, 90)]
# 90분 추정: 코파 이탈리아 페루자전 2경기(시즌 합계로 출전만 확인)
MIN_EST = {"1997-09-03", "1997-09-24"}
MIN_FIX = {"1995-08-31": 90, "1999-10-20": 45, "2000-01-12": 45, "1996-03-10": 1, "2000-01-06": 1, "2010-11-14": 1}   # 하프타임 투입 45분, 추가시간 투입 1분, 레체전은 wlecce.it 명단·교체로 선발 90분
MINUTE_FIX = {}
A_NO = {("2007-09-01", 74): "아얄라의 헤더를 상대 가라이가 걷어낸 공을 올리베이라가 넣음"}
ADD_ASSISTS, ADD_GOALS = [], []
SCORER = {"Pulido": "Rubén Pulido"}
LAB_D = {"2003-12-11": "이스라엘 1부 2003-04 1위/12팀 (Ligat ha'Al)"}
MAN_ELO = {"2003-12-11": 1550, "2008-11-22": 1502, "2009-04-18": 1607}   # 순위 도구가 정한 값(league_points_add.json을 넣은 뒤)
FIN2 = {"2001-04-04": [0, 1, 0, 0]}   # 합산 1차전: 승부차기 없음, 2차전 우리·상대·승부차기
