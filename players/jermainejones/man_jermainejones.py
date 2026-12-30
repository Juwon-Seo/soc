# 저메인 존스 — 손으로 정한 값. build_jermainejones.py가 exec로 읽음. 근거는 judgments.md
# ── 도움: 재조사 결과가 나오면 이 두 목록만 고치고 다시 빌드 ──
A_NO = {  # (날짜, 분): 까닭 — all_events.csv의 assist 가운데 넣지 않는 것
    ("2011-09-29", 82): "UEFA 경기 기록에 도움 항목이 없고, 샬케 팬 사이트 글은 후라도의 드리블 뒤 좁은 각도 슛으로 적음(존스 언급 없음)",
}
ADD_ASSISTS = []  # (날짜, 표시 분, 골 전 우리·상대 득점, 득점자)
SKIP_GAMES = set()
# ── 대회 ──
def comp_of(g):
    c, rn = g["comp"], g["round"]
    if c in ("L1", "L2", "GB1", "TR1", "MLS1"): return "lg"
    if c == "LPO": return "dsf" if rn == "Halbfinale" else "dk"
    if c == "DFB": return "dk" if rn == "Viertelfinale" else "dsf" if rn == "Halbfinale" else "dc"
    if c == "CLQ": return "clq"
    if c == "CL": return "cl16" if "16강" in rn or "last 16" in rn else "clk" if "8강" in rn else "clg"
    if c == "UEFA": return "elg"
    if c == "EL": return "elg" if "Gruppe" in rn else "elk"
    if c == "POUS": return "mlpf" if "MLS컵" in rn else "mlpsf" if " 결승" in rn else "mlp"
def ko_of(g, comp): return int(comp in ("dc", "dk", "dsf", "df", "mlpf") or "단판" in g["round"])
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2012-03-15": [2, 1, 0, 1, 1, 1], "2013-02-20": [1, 0, 0, 0, 1, 1], "2014-11-01": [1, 0, 0, 0, 1, 1], "2014-11-23": [1, 0, 0, 0, 1, 1], "2016-11-22": [1, 0, 0, 0, 1, 1]}
OPP_NAME = {"1. FC Dynamo Dresden": "SG Dynamo Dresden", "1. FC Köln": "1.FC Köln", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Nürnberg": "1.FC Nuremberg", "1. FC Saarbrücken": "1.FC Saarbrücken", "1. FSV Mainz 05": "1.FSV Mainz 05",
 "FSV Mainz 05": "1.FSV Mainz 05", "1. FSV Mainz 05 II": "1.FSV Mainz 05 II", "1899 Hoffenheim": "TSG 1899 Hoffenheim", "AEK Larnaka": "AEK Larnaca", "Atlético Madrid": "Atlético de Madrid", "Bayern München": "FC Bayern Munich", "Bayern Munich": "FC Bayern Munich",
 "FC Bayern München": "FC Bayern Munich", "Benfica Lissabon": "SL Benfica", "Chicago Fire FC": "Chicago Fire FC|Chicago Fire", "Colorado Rapids SC": "Colorado Rapids", "Columbus Crew": "Columbus Crew|Columbus Crew SC", "Dynamo Kiew": "Dynamo Kyiv|Dynamo Kiev",
 "Eintracht Trier": "SV Eintracht Trier 05", "Energie Cottbus": "FC Energie Cottbus", "Erzgebirge Aue": "FC Erzgebirge Aue", "FC Schweinfurt": "1.FC Schweinfurt 05", "FC Schweinfurt 05": "1.FC Schweinfurt 05", "FC St. Pauli Amateure": "FC St. Pauli II",
 "FC Viktoria Pilsen": "FC Viktoria Plzen", "FCSB": "FCSB|Steaua Bucharest", "Steaua Bukarest": "Steaua Bucharest", "Hansa Rostock": "FC Hansa Rostock|Hansa Rostock", "Hertha BSC Berlin": "Hertha BSC", "Houston Dynamo": "Houston Dynamo FC|Houston Dynamo",
 "Montreal Impact": "CF Montréal|Montreal Impact", "New York Red Bulls": "Red Bull New York|New York Red Bulls", "Real Salt Lake": "Real Salt Lake City", "SSV Reutlingen": "SSV Reutlingen 05", "TSV 1860 München": "TSV 1860 Munich", "Union Berlin": "1.FC Union Berlin",
 "Wacker Burghausen": "SV Wacker Burghausen", "Werder Bremen": "SV Werder Bremen", "Werder Bremen Amateure": "SV Werder Bremen II", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara"}
MINUTE_FIX = {("2009-05-23", "34"): "33",   # 파르판 자료와 맞춤(다른 기록 34분)
 ("2009-03-13", "91"): "90+1", ("2009-04-03", "93"): "90+3", ("2013-11-02", "94"): "90+4", ("2017-10-15", "93"): "90+3"}   # 추가시간
SCORER = {"Bindewald": "Uwe Bindewald", "Ciric": "Saša Ćirić", "Guié-Mien": "Rolf-Christel Guié-Mien", "Keller": "Jens Keller", "Kryszalowicz": "Paweł Kryszałowicz", "Köhler": "Benjamin Köhler", "Skela": "Ervin Skela", "Weissenberger": "Markus Weissenberger",
 "van Lent": "Arie van Lent", "Copado": "Francisco Copado", "Jacek Krzynówek": "Jacek Krzynówek", "Joel Matip": "Joël Matip"}
LAB_D = {"2001-11-28": "독일 3부 2001-02 10위/18팀 (Regionalliga Nord, 리그 수준 추정)", "2003-05-25": "2. 분데스리가 2002-03 13위/18팀 (감점 전 순위)", "2002-09-01": "독일 3부 2002-03 9위/19팀 (Regionalliga Süd, 리그 수준 추정)"}
NAME_D = {}
# 순위표 승점·득실 모형으로 계산한 값(league_points_add.json의 표·연결을 넣고 순위 도구로 계산)
MAN_ELO = {"2001-07-28": 1469, "2001-08-12": 1385, "2001-11-28": 1260, "2002-03-23": 1448, "2002-04-19": 1472, "2002-08-23": 1525, "2002-09-01": 1265, "2002-10-18": 1490, "2003-03-21": 1490, "2003-04-13": 1474, "2003-05-25": 1451}
