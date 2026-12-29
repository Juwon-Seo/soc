# 모하메드 시소코 — 손으로 정한 값. build_sissoko.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, d, r = g["comp"], g["date"], g["round"]
    if c in ("ES1", "GB1", "IT1", "IT2", "FR1", "FR2", "CSL", "IND1", "IDN1", "MEX2", "HKG1"): return "lg"
    if c in ("USC", "GBCS", "HKCC"): return "df"      # UEFA 슈퍼컵·커뮤니티 실드·홍콩 커뮤니티컵
    if c == "KLUB": return "cwc"
    if c == "CLQ": return "clq"
    if c == "ELQ" or c == "UEFA" and r.startswith("1라운드"): return "elq"
    if c == "CL": return "clk" if r.startswith("Quarter") else "cl16" if ("knockout" in r or "16강" in r) else "clg"
    if c == "UEFA": return "elsf" if r.startswith("4강") else "elf" if r == "결승" else "elk"
    if c == "EL": return "elg" if r.startswith("조별") else "elk"
    if r.startswith(("6th", "5th round")) and (c == "FAC" and r.startswith("6th") or c == "CGB") or r.startswith("8강"): return "dk"
    if r.startswith(("Semi", "준결승")): return "dsf"
    if r.startswith(("Final", "결승")): return "df"
    return "dc"
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(도움·골이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2004-02-26": [1, 1, 0, 0, 1, 1], "2004-04-08": [1, 0, 0, 0, 1, 1]}
FIN_FIX = {"2004-02-26": [3, 2, 0, 0, 2, 0], "2004-04-08": [2, 1, 0, 0, 2, 1]}   # 1차전 + 2차전 결과
OPP_NAME = {"AS Nancy": "AS Nancy-Lorraine", "Ajax": "Ajax Amsterdam", "Anderlecht": "RSC Anderlecht", "Arsenal": "Arsenal FC", "Atalanta": "Atalanta BC", "Atlante FC": "CF Atlante", "Bari": "AS Bari", "Besiktas JK": "Beşiktaş JK",
 "Bologna": "Bologna FC 1909", "Bologna Football Club 1909": "Bologna FC 1909", "Brescia": "Brescia Calcio", "Cafetaleros de Tapachula": "Cafetaleros de Chiapas", "Cagliari": "Cagliari Calcio", "Catania": "Calcio Catania", "Catania Calcio": "Calcio Catania",
 "Cesena": "AC Cesena", "Chamois Niort": "Chamois Niortais FC", "Chievo": "Chievo Verona", "Correcaminos UAT": "Correcaminos de la UAT", "Everton": "Everton FC", "FC Sochaux": "FC Sochaux-Montbéliard", "Fiorentina": "ACF Fiorentina", "Fulham": "Fulham FC",
 "Genoa": "Genoa CFC", "Gençlerbirliği": "Genclerbirligi Ankara", "Girondins Bordeaux": "FC Girondins Bordeaux", "Inter": "Inter Milan", "Jiangsu Guoxin-Sainty": "Jiangsu Guoxin Sainty", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Leones Negros UdeG": "CD Leones Negros de la UdeG",
 "Liaoning Whowin": "Liaoning FC", "Locminé": "Saint-Colomban Locminé", "Middlesbrough": "Middlesbrough FC", "Milan": "AC Milan", "Napoli": "SSC Napoli", "Palermo": "US Palermo", "Parma": "Parma FC", "Persegres Gresik United": "Gresik United FC", "Petržalka": "FC Artmedia Petrzalka",
 "Portsmouth": "Portsmouth FC", "Pusamania Borneo FC": "Borneo FC Samarinda", "RCD Espanyol": "RCD Espanyol Barcelona", "Reading": "Reading FC", "Real Betis": "Real Betis Balompié", "Real Murcia": "Real Murcia CF", "Real Valladolid": "Real Valladolid CF", "Reggina": "Reggina Calcio", "Roma": "AS Roma",
 "Sablé FC": "Sablé-sur-Sarthe FC", "Sampdoria": "UC Sampdoria", "Siena": "AC Siena", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Stade Brest": "Stade Brestois 29", "Stade Rennais": "Stade Rennais FC", "Steaua București": "Steaua Bucharest", "Sturm Graz": "SK Sturm Graz", "Sunderland": "Sunderland AFC",
 "São Paulo FC": "São Paulo Futebol Clube", "Torino": "Torino FC", "Toulouse FC": "FC Toulouse", "Udinese": "Udinese Calcio", "Werder Bremen": "SV Werder Bremen", "Zenit": "Zenit St. Petersburg", "Évian TG": "FC Évian Thonon Gaillard"}
NAME_D = {}
NEW_NAME = {"Potros UAEM", "Venados FC", "Murciélagos FC", "Tai Po", "Perseru Serui"}   # 처음 나오는 상대
NO_GAME = {"2015-07-08"}                          # 출전 근거가 시즌 합계 역산뿐
MIN_FIX = {"2009-01-14": 75}
MIN_EST = {"2012-01-20", "2015-08-19", "2018-09-29"}
MINUTE_FIX = {("2004-03-14", "92"): "90+2", ("2010-12-12", "93"): "90+3", ("2017-06-02", "47"): "45+2"}
A_NO = {("2008-09-14", 67): "수비에 막혀 흘러나온 공(문자 중계)", ("2017-10-07", 51): "출처 한 곳(2014년 8월 이후 두 곳 필요)"}
SCORER = {}
LAB_D = {"2010-10-30": "세리에A 2010-11 1위", "2016-11-18": "인도 슈퍼리그 2016 3위/8팀 (Indian Super League, 정규 리그 최종 순위)"}
MAN_ELO = {"2016-11-18": 1169, "2017-05-14": 1212, "2017-06-15": 1085, "2017-07-28": 1097, "2017-10-07": 1085, "2018-01-26": 1296}   # 순위 도구가 정한 값
