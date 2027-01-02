# 가리 메델 — 손으로 정한 값. build_medel.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("ES1", "GB1", "IT1", "TR1", "BRA1", "ARG1"): return "lg"
    if c == "CHI1":
        if "플레이오프" in r or "8강" in r: return "mlp"
        return "mlpsf" if "4강" in r else "lg"
    if c == "LIB": return "lib"
    if c == "CSA": return "csa"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg" if r.lower().startswith("group") else "elk"
    if c == "CL": return "clg" if r.startswith("Group") else "cl16"
    if c == "TRC": return {"Gençlerbirliği SK": "dk", "Fenerbahçe SK": "dsf"}.get(g["opp"], "dc")
    if c in ("CHIC", "CHILC", "CARIO", "BRC", "FAC"): return "dc"
    if c == "CHISC": return {"준결승": "dsf", "결승": "df"}[r]
    if c == "CDR":
        if r.startswith("Quarter"): return "dk"
        return "dsf" if r.startswith("Semi") or r.startswith("4강") else "dc"
    if c == "CIT": return "dk" if r.startswith("Quarter") else "dsf" if r.startswith("Semi") else "dc"
    raise KeyError((c, r))
OPP_NAME = {
    "CF Universidad de Chile": "Club Universidad de Chile", "Everton de Viña del Mar": "CD Everton de Viña del Mar", "CD Concepción": "Deportes Concepción", "CD Antofagasta": "Deportes Antofagasta",
    "CD Huachipato": "Huachipato FC", "Audax CS Italiano": "Audax Italiano", "CD Universidad de Concepción": "Universidad de Concepción", "O'Higgins FC": "CD O'Higgins", "CD Melipilla": "Deportes Melipilla",
    "CD Coquimbo Unido": "Coquimbo Unido", "CD La Serena": "Deportes La Serena", "Lota Schwager": "CD Lota Schwager", "CD Universidad San Martín": "Universidad San Martín de Porres", "CSD Rangers": "Rangers de Talca",
    "CA River Plate (Montevideo)": "CA River Plate Montevideo", "SC Internacional": "Sport Club Internacional", "CD Santiago Morning": "Santiago Morning", "Municipal Iquique": "Club Deportes Iquique", "CD Iquique": "Club Deportes Iquique",
    "Argentinos Juniors": "AA Argentinos Juniors", "Estudiantes de La Plata": "Club Estudiantes de La Plata", "Arsenal de Sarandí": "Arsenal FC", "CA Tigre": "Club Atlético Tigre", "Real Racing Club": "Racing Santander",
    "Club Atlético de Madrid": "Atlético de Madrid", "Real Sporting de Gijón": "Sporting Gijón", "Real Madrid CF": "Real Madrid", "Real Sociedad de Fútbol": "Real Sociedad", "RCD Espanyol de Barcelona": "RCD Espanyol Barcelona",
    "Rayo Vallecano de Madrid": "Rayo Vallecano", "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Bologna Football Club 1909": "Bologna FC 1909", "Osmanlıspor FK": "Osmanlispor FK",
    "Gençlerbirliği SK": "Genclerbirligi Ankara", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Fenerbahçe SK": "Fenerbahce", "Sarpsborg 08 Fotballforening": "Sarpsborg 08 FF", "Malmö Fotbollförening": "Malmö FF",
    "CA Paranaense": "Club Athletico Paranaense", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "CA Mineiro": "Clube Atlético Mineiro",
    "SE Palmeiras": "Sociedade Esportiva Palmeiras", "EC Bahia": "Esporte Clube Bahia", "Cuiabá EC": "Cuiabá Esporte Clube (MT)", "Botafogo FR": "Botafogo de Futebol e Regatas", "Cruzeiro EC": "Cruzeiro Esporte Clube",
    "Bangu AC": "Bangu", "Fluminense FC": "Fluminense Football Club", "Volta Redonda FC": "Volta Redonda", "CN Marcílio Dias": "Clube Náutico Marcílio Dias (SC)", "EC Água Santa": "EC Água Santa (SP)", "Nova Iguaçu FC": "Nova Iguacu",
    "AA Portuguesa": "Portuguesa RJ", "Instituto AC Córdoba": "Instituto ACC", "Unión de Santa Fe": "CA Unión (Santa Fe)", "CD Unión La Calera": "Unión La Calera", "CD Limache": "Deportes Limache", "Barcelona SC": "Barcelona SC Guayaquil",
    "RB Bragantino": "Red Bull Bragantino"}
# 경기 단위 출전 근거를 직접 연 문서로 확인하지 못해 넣지 않는 경기(시즌 합계 역산이거나 검색 요약뿐)
NO_GAMES = {"2007-02-11", "2007-04-15", "2008-04-12", "2008-05-13"}
# 경기 기사·기록지로 확인한 출전 분(근거는 judgments.md 1절·2절)
MIN_FIX = {"2008-04-30": 90, "2009-09-16": 67, "2010-03-25": 80, "2011-08-18": 17, "2011-12-13": 62, "2011-12-20": 90}
# 날짜, 대회, 라운드, 홈·원정, 상대, 우리·상대 득점, 분 — 57분에 관중 소요로 중단된 준결승 2차전
ADD_GAMES = [("2018-04-19", "TRC", "준결승 2차전", "A", "Fenerbahçe SK", 0, 0, 57)]
DATE_FIX = {"2018-08-08": "2018-08-09"}   # LASK 1차전: 같은 경기의 다른 선수 자료와 같은 날짜
# 출전은 확인됐지만 선발·교체 시각을 다 확인하지 못한 경기(풀타임 또는 경기 끝까지로 추정)
MIN_EST = {"2006-08-27", "2007-05-27", "2007-11-25"}
# 2010-03-25 리버전: 신문의 13분·후반 3분은 9분 만에 중단된 경기를 이어 치른 날의 시계 → 9+13, 9+41+3
MINUTE_FIX = {("2013-02-15", "39"): "40", ("2022-09-04", "7"): "6", ("2010-03-25", "13"): "22", ("2010-03-25", "48"): "53"}
SCORER = {"Coke": "Coke", "Lorenzo De Silvestri": "Lorenzo De Silvestri"}
A_NO = {("2015-02-19", 45): "긴 공을 골키퍼가 놓쳐 나온 골", ("2015-04-04", 25): "두 번째 출처 없음, 상대 굴절 슛"}
TIE = {"2008-11-16": [1, 1, 0, 0, 1, 0], "2009-06-21": [2, 0, 4, 0, 1, 1], "2012-12-12": [1, 0, 0, 0, 1, 1], "2015-02-19": [1, 0, 0, 0, 1, 1], "2016-03-02": [2, 1, 0, 3, 1, 1]}
TIE_L2 = {"2008-11-16": [1, 1, 0], "2012-12-12": [1, 2, 0]}
FIN_FIX = {"2016-03-02": [3, 0, -1]}
_a = " (Primera División 아페르투라 2009 정규 단계, 경기 날짜에 진행 중이던 단계 순위)"
_c7 = " (Primera División 클라우수라 2007, 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)"
_c8 = " (Primera División 클라우수라 2008, 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)"
LAB_D = {"2007-07-28": "칠레 1부 2007 클라우수라 15위/21팀" + _c7, "2007-08-26": "칠레 1부 2007 클라우수라 2위/21팀" + _c7, "2007-11-25": "칠레 1부 2007 클라우수라 21위/21팀" + _c7,
         "2008-04-27": "칠레 1부 2008 7위/20팀 (Chilean Primera División (Apertura 2008), 경기 날짜에 진행 중이던 단계 순위)",
         "2008-07-13": "칠레 1부 2008 클라우수라 9위/19팀" + _c8, "2008-07-20": "칠레 1부 2008 클라우수라 19위/19팀" + _c8, "2008-09-21": "칠레 1부 2008 클라우수라 18위/19팀" + _c8,
         "2008-10-05": "칠레 1부 2008 클라우수라 15위/19팀" + _c8, "2008-11-16": "칠레 1부 2008 클라우수라 4위/19팀" + _c8, "2009-06-21": "칠레 1부 2009 4위/18팀" + _a}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2007-07-28": 1512, "2007-08-26": 1686, "2007-11-25": 1445, "2008-04-27": 1586, "2008-07-13": 1574, "2008-07-20": 1429, "2008-09-21": 1437, "2008-10-05": 1532, "2008-11-16": 1587, "2009-06-21": 1608, "2009-11-22": 1655}
