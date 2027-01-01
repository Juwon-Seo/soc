# 파울로 완초페 — 손으로 정한 값. build_wanchope.py가 exec로 읽음. 근거는 judgments.md
# 시카고: 수집본 날짜가 세계시 기준이라 현지 날짜로 고침(RSSSF usa07)
DATE_FIX = {"2007-08-05": "2007-08-04", "2007-08-19": "2007-08-18", "2007-08-23": "2007-08-22", "2007-08-26": "2007-08-25", "2007-09-02": "2007-09-01", "2007-09-09": "2007-09-08",
            "2007-09-16": "2007-09-15", "2007-09-21": "2007-09-20", "2007-09-30": "2007-09-29", "2007-10-07": "2007-10-06", "2007-10-14": "2007-10-13"}
GOAL_FIX = {"2005-01-15": -1}
COMP_D = {"1999-03-06": "dk", "1999-12-15": "dk", "2000-12-19": "dk"}   # FA컵·리그컵 8강
for _d in "2003-08-14 2003-10-15 1999-09-16 1999-09-30".split(): COMP_D[_d] = "elq"   # UEFA컵 예선·1라운드
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"프리미어리그": "lg", "챔피언십": "lg", "라리가": "lg", "카타르 1부": "lg", "코스타리카 1부": "lg", "아르헨티나 1부": "lg", "J1리그": "lg", "MLS": "lg", "MLS 플레이오프": "mlpsf",
            "UEFA컵": "elk", "인터토토컵": "elq", "FA컵": "dc", "리그컵": "dc", "J리그컵": "dc"}[g["comp"]]
def ko_of(g, comp): return 0 if comp == "lg" or g["date"] in TIE or g["comp"] == "J리그컵" else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1997-09-16": [1, 0, 0, 0, 1, 1], "1997-10-01": [2, 1, 1, 0, 1, 1], "1998-09-23": [2, 0, 1, 1, 1, 1], "1999-08-04": [2, 0, 1, 0, 1, 1], "1999-08-24": [2, 0, 0, 1, 1, 1], "1999-09-16": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"Arsenal": "Arsenal FC", "Chelsea": "Chelsea FC", "Everton": "Everton FC", "Liverpool": "Liverpool FC", "Southampton": "Southampton FC", "Sunderland": "Sunderland AFC", "Middlesbrough": "Middlesbrough FC", "Fulham": "Fulham FC",
 "Watford": "Watford FC", "Portsmouth": "Portsmouth FC", "Blackburn": "Blackburn Rovers", "Bolton": "Bolton Wanderers", "Leicester": "Leicester City", "Coventry": "Coventry City", "Charlton": "Charlton Athletic", "Bradford": "Bradford City",
 "Barnsley": "Barnsley FC", "Ipswich": "Ipswich Town", "Walsall": "Walsall FC", "Burnley": "Burnley FC", "Gillingham": "Gillingham FC", "Bournemouth": "AFC Bournemouth", "Steaua București": "Steaua Bucharest", "Wimbledon FC": "Wimbledon FC|Wimbledon FC (- 2004)",
 "KSC Lokeren": "KSC Lokeren (-2020)", "Dyskobolia Grodzisk": "Dyskobolia Grodzisk Wielkopolski", "Espanyol": "RCD Espanyol Barcelona", "Atlético Madrid": "Atlético de Madrid", "Real Betis": "Real Betis Balompié", "Albacete": "Albacete Balompié",
 "Al-Khor": "Al-Khor SC", "Al-Shamal": "Al-Shamal SC", "Al-Arabi": "Al-Arabi SC", "AD Municipal Liberia": "Liberia Mía", "Municipal Puntarenas": "Puntarenas FC", "AD Ramonense": "Ramonense",
 "Boca Juniors": "CA Boca Juniors", "Banfield": "CA Banfield", "Lanús": "CA Lanús", "Independiente": "CA Independiente", "San Lorenzo": "CA San Lorenzo de Almagro", "Estudiantes de La Plata": "Club Estudiantes de La Plata",
 "Gimnasia La Plata": "Club de Gimnasia y Esgrima La Plata", "Godoy Cruz": "CD Godoy Cruz Antonio Tomba", "Newell's Old Boys": "CA Newell's Old Boys", "Argentinos Juniors": "AA Argentinos Juniors", "Quilmes": "Quilmes AC", "Colón": "CA Colón",
 "Omiya Ardija": "RB Omiya Ardija", "Real Salt Lake": "Real Salt Lake City", "Kansas City Wizards": "Sporting Kansas City", "Chivas USA": "CD Chivas USA", "LA Galaxy": "Los Angeles Galaxy"}
NAME_D = {}
DROP_GAMES = {"2006-03-11", "2006-03-25"}   # 출전 근거 없음(시즌 합계에 맞춘 추정뿐)
ADD_GAMES = [("1997-01-05", "코스타리카 1부", "", "A", "Herediano", "AD Carmelita", 2, 0, 90)]   # La Nación 1997-01-06
ADD_GOALS = [("1997-01-05", "AD Carmelita", "63", 0, 0, 1)]
ADD_ASSISTS = [("1997-10-06", "Leicester", "62", 1, 0, "Francesco Baiano")]
DROP = {("2005-01-15", "goal", "66"),   # 상대 아이토르 오시오의 자책골
        ("2000-03-04", "assist_candidate", "3"),   # 램퍼드의 패스
        ("2002-01-01", "assist", "91")}   # 허커비와 주고받은 뒤 득점
NOT_PK = set()
SC_FIX = {}
MIN_FIX = {}
MIN_EST = {"1997-01-05", "2005-09-23", "2006-02-07", "2006-02-15", "2006-02-18", "2006-02-25", "2006-03-05", "2006-03-15", "2006-03-19", "2006-03-30"}
MINUTE_FIX = {("2000-04-01", "11"): "10", ("2003-09-20", "90"): "90+3", ("2006-11-24", "90"): "90+1"}
FIN_FIX = {}
A_NO = {}
SCORER = {}
LAB_D = {"1997-01-05": "코스타리카 1부 1996-97 6위/12팀 (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"}
def relabel(l):
    if l.startswith("코스타리카"): return l.split(" (")[0] + " (Primera División de Costa Rica, 연간 합산 순위, 리그 수준 추정)"
    if l.startswith("잉글랜드 3부"): return l[:-1] + ", 리그 수준 추정)"
    return l
MAN_ELO = {"1997-01-05": 1352, "1997-09-16": 1224, "1997-10-01": 1224, "1998-09-23": 1388, "2002-01-05": 1320, "2006-03-19": 1462, "2006-09-02": 1725, "2006-10-29": 1606, "2007-09-08": 1497}
# 도움을 적은 곳이 한 곳(또는 한 계열)뿐인 것
ONE = {("1997-09-24", 75), ("1997-09-27", 83), ("1997-10-06", 62), ("1998-01-11", 15), ("1998-10-17", 73), ("1998-12-28", 29), ("1999-05-05", 17), ("1999-08-21", 53), ("1999-08-28", 34),
       ("2000-01-22", 60), ("2000-11-29", 81), ("2002-02-10", 56), ("2003-11-01", 4)}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in {set(k)!r})]"
def _add(d, o, m, a, b, s): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='assist', minute='{m}', minute_fixed='{m}', gf_before={a}, ga_before={b}, scorer='{s}', pk_word=0))"
VARIANTS = {"noone": _rm(*ONE), "bradford": _rm(("1999-08-28", 34)), "haaland1": _rm(("2000-08-23", 23)), "howey": _rm(("2002-02-10", 56)), "haaland2": _rm(("2000-12-16", 65)), "fowler": _rm(("2003-11-01", 4)), "anelka": _rm(("2004-05-15", 41)),
            "arsenal": _rm(("1999-10-03", 29)), "leicester": _rm(("1997-10-06", 62)), "lomas": _add("2000-03-04", "Watford", "3", 0, 0, "Steve Lomas"), "swp": _add("2002-01-01", "Sheffield United", "90+1", 2, 1, "Shaun Wright-Phillips"),
            "oviedo": _add("1997-01-05", "AD Carmelita", "80", 1, 0, "Allan Oviedo"), "norwich": _add("2002-01-13", "Norwich City", "43", 0, 0, "Eyal Berkovic"),
            "sevilla": "EVENTS.append(dict(next(e for e in rd('all_events.csv') if e['date'] == '2005-01-15' and e['type'] == 'goal' and e['minute'] == '66')))\nfor g in GAMES: g['goals'] = int(g['goals']) + (g['date'] == '2005-01-15')",
            "burnley": _add("2001-12-29", "Burnley", "38", 2, 0, "Eyal Berkovic"),
            "no1997": "GAMES[:] = [g for g in GAMES if g['date'] != '1997-01-05']\nEVENTS[:] = [e for e in EVENTS if e['date'] != '1997-01-05']",
            "shamal": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2005-09-23']", "santos": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2006-02-25']"}
