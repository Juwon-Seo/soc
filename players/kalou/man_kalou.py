# 살로몬 칼루 — 손으로 정한 값. build_kalou.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("NL1", "PONL", "GB1", "FR1", "L1", "BRA1"): return "lg"
    if c == "GBCS": return "df"
    if c == "UEFA": return "elq" if r.startswith("First Round") else "elg" if r.startswith("Group") else "elk"
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg"
    if c == "CAFCC": return "cfc"
    if c == "CL":
        if r.startswith(("조별", "Group")): return "clg"
        if r.startswith("16강"): return "cl16"
        if r.startswith("8강"): return "clk"
        if r.startswith("준결승"): return "clsf"
        if r == "결승": return "clf"
    if r.startswith(("8강", "Quarter")): return "dk"
    if r.startswith(("준결승", "Semi")): return "dsf"
    if r == "결승": return "df"
    if re.match(r"\d라운드|4라운드|16강|64강|First Round|Second Round|Round of 16", r): return "dc"
    raise KeyError((c, r))
OPP_NAME = {"Macclesfield Town (- 2020)": "Macclesfield Town", "Corinthians": "Sport Club Corinthians Paulista", "Grêmio": "Grêmio Foot-Ball Porto Alegrense", "Sport Recife": "Sport Club do Recife", "Bahia": "Esporte Clube Bahia",
            "Internacional": "Sport Club Internacional", "Palmeiras": "Sociedade Esportiva Palmeiras", "Fortaleza": "Fortaleza Esporte Clube", "Flamengo": "CR Flamengo",
            "Bayern Munich": "FC Bayern Munich", "PSV": "PSV Eindhoven", "1. Fußballclub Heidenheim 1846": "1.FC Heidenheim 1846", "Coritiba FC": "Coritiba Foot Ball Club", "Vasco da Gama": "Clube de Regatas Vasco da Gama",
            "Atlético Goianiense": "Atlético Clube Goianiense", "Atlético Mineiro": "Clube Atlético Mineiro", "Fluminense": "Fluminense Football Club", "São Paulo FC": "São Paulo Futebol Clube"}
OPP_D = {}
DATE_FIX = {"2005-03-02": "2005-03-03"}  # NAC 컵 8강: UEFA 기사(2005.3.3)와 카위트·송종국 파일이 3월 3일
COMP_FIX = {"2011-10-26": "dc"}          # 에버턴 리그컵은 4라운드(16강)
OTHER_GAME = {("2009-04-18", "OTA")}     # 같은 날짜 아르헨티나 아르세날 경기
X = "Excelsior Rotterdam"
# 엑셀시오르 임대(2004.1~6): 골을 넣은 리그 4경기와 승격 플레이오프 6경기. 출전 분은 모두 추정(90분, 교체로 들어간 페인담전만 30분)
ADD_GAMES = [("2004-03-12", "NL1", "", "H", X, "FC Eindhoven", 3, 3, "", 1), ("2004-03-26", "NL1", "", "A", X, "BV Veendam", 4, 1, "", 1),
             ("2004-04-23", "NL1", "", "H", X, "HFC Haarlem", 3, 0, "", 1), ("2004-05-14", "NL1", "", "A", X, "Helmond Sport", 1, 1, "", 1),
             ("2004-05-19", "PONL", "", "A", X, "De Graafschap Doetinchem", 0, 0, "", 0), ("2004-05-22", "PONL", "", "H", X, "Heracles Almelo", 0, 1, "", 0),
             ("2004-05-25", "PONL", "", "H", X, "FC Volendam", 2, 1, "", 0), ("2004-05-28", "PONL", "", "A", X, "FC Volendam", 2, 1, "", 0),
             ("2004-05-31", "PONL", "", "A", X, "Heracles Almelo", 2, 2, "", 0), ("2004-06-03", "PONL", "", "H", X, "De Graafschap Doetinchem", 2, 3, "", 0)]
MIN_EST = {g[0] for g in ADD_GAMES} | {"2021-01-06"}
MIN_OK = set(); MIN_FIX = {"2004-03-26": 30}  # VI: 교체로 들어가 82분 골, 투입 시각은 모름
MINUTE_FIX = {("2004-11-04", "62"): "63", ("2004-12-01", "33"): "32"}  # 카위트 파일과 같은 값
SCORER = {"Dirk Kuijt": "Dirk Kuyt"}
A_NO = {
    ("2006-11-08", 84): "자기 슛이 막혀 흐른 공(기록 유형 Shot on goal, 드로그바 설명과 같음)",
    ("2007-04-15", 109): "자기 슛이 막혀 흐른 공(기록 유형 Shot on goal)",
    ("2007-04-18", 31): "Sky 기사는 라이트필립스가 램파드와 패스를 주고받은 뒤 혼자 돌파해 넣었다고 적음",
    ("2007-12-29", 29): "라이트필립스의 슛이 칼루의 몸에 맞고 에시앙에게 흐름",
    ("2008-02-16", 60): "램파드가 자기 첫 슛이 막힌 뒤 다시 넣음",
    ("2008-09-24", 49): "골키퍼 제임스가 크로스를 놓친 공",
    ("2009-10-28", 26): "칼루의 헤더가 수비에 맞고 되돌아온 공",
    ("2012-03-06", 54): "하미레스 크로스를 칼루가 찼으나 수비에 맞고 흐른 공을 마타가 넣음",
    ("2012-10-27", 2): "상대(봉) 자책골 유도",
    ("2013-04-07", 53): "칼루의 발리슛이 골대에 맞은 뒤 로들랭이 머리로 넣음",
    ("2015-04-05", 68): "슛이 골키퍼·골대에 맞은 공",
    ("2015-05-03", 13): "슛이 골대에 맞은 공",
    ("2017-02-25", 52): "칼루가 태클에 넘어지며 공이 이비셰비치에게 굴러감",
    ("2017-11-18", 71): "두 번째 출처 없음(2014년 8월 이후 단일 출처)",
    ("2018-09-28", 23): "페널티킥 유도",
}
ADD_EVENTS = [("goal", "2004-03-12", "FC Eindhoven", "81", 2, 2, "Salomon Kalou"), ("goal", "2004-03-26", "BV Veendam", "82", 3, 1, "Salomon Kalou"),
              ("goal", "2004-04-23", "HFC Haarlem", "22", 0, 0, "Salomon Kalou"), ("goal", "2004-05-14", "Helmond Sport", "90", 0, 1, "Salomon Kalou"),
              ("assist", "2004-05-31", "Heracles Almelo", "68", 0, 0, "René van Dieren"), ("assist", "2004-05-31", "Heracles Almelo", "75", 1, 0, "Mounir El Hamdaoui")]
TIE = {"2004-09-30": [2, 1, 1, 0, 1, 1], "2007-01-10": [1, 0, 0, 0, 1, 1], "2008-03-05": [2, 1, 0, 0, 1, 1], "2009-02-25": [1, 1, 0, 0, 1, 1],
       "2010-02-24": [1, 0, 0, 0, 1, 1], "2012-03-27": [1, 0, 0, 0, 1, 1], "2012-08-29": [2, 1, 0, 1, 1, 1]}
TIE_L2 = {"2007-01-10": [4, 0, 0], "2009-02-25": [2, 2, 0], "2010-02-24": [0, 1, 0], "2012-03-27": [2, 1, 0]}
FIN_FIX = {"2005-04-20": [1, 1, -1], "2009-12-02": [3, 3, -1], "2017-02-08": [1, 1, -1]}
ED = "에이르스터 디비시(네덜란드 2부) 2003-04 "
LAB_D = {"2019-08-11": "독일 4부 2019-20 6위/18팀 (Regionalliga Bayern 2019~2021 최종, 리그 수준 추정)",
         "2004-03-12": ED + "16위/19팀", "2004-03-26": ED + "14위/19팀", "2004-04-23": ED + "13위/19팀", "2004-05-14": ED + "5위/19팀", "2004-05-31": ED + "4위/19팀"}
# 순위 도구 값(league_points_add.json의 승점 표 연결 뒤)
MAN_ELO = {"2012-08-29": 1516, "2014-01-05": 1252, "2015-08-10": 1488, "2015-10-27": 1440, "2019-08-11": 1162}
