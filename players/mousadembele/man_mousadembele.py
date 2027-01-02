# 무사 뎀벨레 — 손으로 정한 값. build_mousadembele.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("BE1", "NL1", "NLPO", "GB1", "CSL"): return "lg"
    if c == "NLSC": return "df"
    if c == "UEFA": return "elq" if r in ("R1", "R1R", "1라운드 1차전", "1라운드 2차전") else "elg" if r in ("1", "2", "4", "5", "조별리그") else "elk"
    if c == "CL": return "cl16" if r.startswith("last 16") else "clg"
    if c == "ELQ": return "elq"
    if c == "EL": return "elk" if re.match(r"intermediate|last 16|Quarter|Second Round", r) else "elg"
    if c == "BEC": return {"1/16": "dc", "1/8": "dc", "KF H": "dk"}[r]
    if c == "NLP": return {"8강": "dk", "4강": "dsf", "결승": "df"}.get(r, "dc")
    if c == "FAC": return "dsf" if r.startswith("Semi") else "dc"
    if c == "CGB": return "dk" if r == "8강" else "dsf" if r.startswith("4강") else "df" if r == "결승" else "dc"
    raise KeyError((c, r))
OPP_NAME = {
    "Charleroi": "Royal Charleroi SC", "Oostende": "KV Oostende", "Anderlecht": "RSC Anderlecht", "Beveren": "KSK Beveren", "Club Brugge": "Club Brugge KV", "FC Molenbeek Brussels": "FC Molenbeek Brüssel",
    "Genk": "KRC Genk", "Gent": "KAA Gent", "La Louvière": "RAA La Louvière", "Lierse": "Lierse SK", "Mons": "RAEC Mons", "Mouscron": "Excelsior Mouscron (-2009)", "Sint-Truiden": "Sint-Truidense VV", "Westerlo": "KVC Westerlo", "Tongeren": "KSK Tongeren",
    "AZ": "AZ Alkmaar", "Ajax": "Ajax Amsterdam", "Cambuur": "Cambuur-Leeuwarden bvo", "De Graafschap": "De Graafschap Doetinchem", "Excelsior": "Excelsior Rotterdam", "FC Twente": "FC Twente Enschede", "Twente": "FC Twente Enschede",
    "Feyenoord": "Feyenoord Rotterdam", "Groningen": "FC Groningen", "Heerenveen": "SC Heerenveen", "Heracles": "Heracles Almelo", "Jong Ajax": "Ajax Amsterdam U21", "MVV": "MVV Maastricht", "NAC": "NAC Breda", "NEC": "NEC Nijmegen",
    "PSV": "PSV Eindhoven", "RBC": "RBC Roosendaal", "RKC": "RKC Waalwijk", "Roda JC": "Roda JC Kerkrade", "Utrecht": "FC Utrecht", "Vitesse": "Vitesse Arnhem", "Willem II": "Willem II Tilburg",
    "1.FC Nürnberg": "1.FC Nuremberg", "Braga": "SC Braga", "Fenerbahçe": "Fenerbahce", "Grasshoppers": "Grasshopper Club Zurich", "Larissa": "AE Larisa", "Monaco": "AS Monaco", "Olympiakos": "Olympiacos Piraeus", "Paços de Ferreira": "FC Paços de Ferreira",
    "Sevilla": "Sevilla FC", "Slovan Liberec": "FC Slovan Liberec", "Werder Bremen": "SV Werder Bremen", "Zenit St Petersburg": "Zenit St. Petersburg", "Split": "RNK Split", "Wisla Krakow": "Wisla Kraków", "Odense BK": "Odense Boldklub",
    "Arsenal": "Arsenal FC", "Blackburn": "Blackburn Rovers", "Blackpool": "Blackpool FC", "Bolton": "Bolton Wanderers", "Chelsea": "Chelsea FC", "Everton": "Everton FC", "Newcastle": "Newcastle United", "Port Vale": "Port Vale FC", "QPR": "Queens Park Rangers",
    "Stoke": "Stoke City", "Sunderland": "Sunderland AFC", "Swansea": "Swansea City", "Tottenham": "Tottenham Hotspur", "West Bromwich": "West Bromwich Albion", "Wigan": "Wigan Athletic", "Wolverhampton": "Wolverhampton Wanderers",
    "A.G.S Asteras Tripolis": "Asteras Tripolis", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Dnipro Dnipropetrovsk (-2020)": "Dnipro Dnipropetrovsk", "Panathinaikos Athlitikos Omilos": "Panathinaikos",
    "Società Sportiva Lazio S.p.A.": "SS Lazio", "Tromsø Idrettslag": "Tromsø IL",
    "Beijing Sinobo Guoan": "Beijing Guoan", "Cangzhou Xiong Shi": "Cangzhou Mighty Lions", "Dalian Ren": "Dalian Professional", "Henan Songshan Longmen": "Henan FC", "Qingdao": "Qingdao FC", "Shenzhen": "Shenzhen FC"}
OPP_D = {}
ADD_GAMES = []
MIN_EST = {"2004-04-24"}; MIN_OK = set()
MIN_FIX = {"2004-04-24": 12, "2013-03-14": 120}   # 데뷔전은 교체 투입, 시각 미상 → 이듬해 45분 미만 교체 출전 7경기 평균 / 인터 원정은 연장 풀타임
MINUTE_FIX = {("2006-08-26", "90"): "90+1", ("2007-01-23", "24?"): "24"}
SCORE_SET = {("2007-01-23", "goal"): (1, 0)}
SCORER = {"Cruz": "Daniel Cruz", "Kerim Frei": "Kerim Frei"}
A_NO = {("2006-10-19", 36): "슛 리바운드", ("2008-12-28", 75): "슛 리바운드", ("2011-01-30", 14): "페널티킥 유도", ("2012-09-16", 74): "데포가 수비수에게서 따낸 공", ("2013-03-14", 96): "슛 리바운드", ("2013-12-07", 50): "상대 자책골", ("2016-11-06", 51): "페널티킥 유도"}
ADD_EVENTS = []
# 목록의 도움 표시가 경기 단위라 골을 정해 넣은 것: 분, 골 전 스코어, 득점자. 2010-02-27은 기사로 확정, 나머지는 골 배정 추정(후보 가운데 SOC가 가장 작은 골)
A_SET = {"2004-11-06": ("82", 2, 1, "Kadu"), "2007-08-18": ("79", 3, 0, "Haris Medunjanin"), "2008-01-30": ("40", 0, 0, "Graziano Pellè"), "2008-02-10": ("87", 1, 5, "Mounir El Hamdaoui"),
         "2008-03-16": ("90+1", 1, 2, "Mounir El Hamdaoui"), "2010-02-27": ("56", 2, 0, "Mounir El Hamdaoui")}
A_DROP = {"2009-07-25", "2009-08-15", "2010-04-18"}   # 2009-10 시즌 합계(2)와 맞지 않고 골도 정해지지 않음
TIE = {"2006-05-09": [2, 1, 1, 0, 1, 1], "2006-09-14": [1, 1, 0, 0, 1, 1], "2006-09-28": [2, 0, 3, 2, 1, 1], "2007-04-12": [2, 0, 0, 0, 1, 1], "2013-02-21": [2, 0, 2, 1, 1, 1], "2013-04-04": [1, 1, 0, 0, 1, 1]}
TIE_L2 = {"2006-09-14": [1, 1, 0], "2013-04-04": [2, 2, -1]}
FIN_FIX = {"2007-05-06": [1, 1, -1]}
_X = "; 리그 수준 추정)"
LAB_D = {"2004-11-21": "벨기에 3부 2004-05 3위/16팀 (Derde Klasse B, 리그 수준 추정)", "2006-09-21": "네덜란드 3부 2006-07 9위/14팀 (Hoofdklasse (Saturday) Hoofdklasse B, 리그 수준 추정)",
         "2009-01-21": "네덜란드 3부 2008-09 2위/14팀 (Hoofdklasse (Sunday) Hoofdklasse C, 리그 수준 추정)", "2009-09-22": "네덜란드 3부 2009-10 순위 없음 (아약스 2군 팀(용 아약스), 리저브 리그 소속으로 리그 피라미드 밖; 리그 수준 추정)",
         "2006-05-09": "에이르스터 디비시(네덜란드 2부) 2005-06 5위/20팀 (Eerste Divisie)", "2007-01-23": "에이르스터 디비시(네덜란드 2부) 2006-07 13위/20팀 (Eerste Divisie)",
         "2004-11-06": "벨기에 1부 2004-05 13위/18팀 (Belgian First Division)", "2005-02-20": "벨기에 1부 2004-05 15위/18팀 (Belgian First Division)", "2005-05-15": "벨기에 1부 2004-05 14위/18팀 (Belgian First Division)",
         "2010-08-25": "잉글랜드 4부 2010-11 11위/24팀 (Football League Two, 리그 수준 추정)", "2011-12-14": "덴마크 1부 2011-12 10위/12팀 (Danish Superliga)", "2017-01-28": "잉글랜드 4부 2016-17 9위/24팀 (EFL League Two, 리그 수준 추정)"}
# 순위 도구(league_rank_apply.py)가 정한 값. 2009-09-22(2군)는 3부 기준값 1077.9 + 에레디비시 시즌 이동의 절반 16.2
MAN_ELO = {"2004-11-06": 1446, "2004-11-21": 1235, "2005-02-20": 1385, "2005-05-15": 1420, "2006-05-09": 1262, "2006-09-21": 786, "2007-01-23": 1212, "2009-01-21": 873, "2009-09-22": 1094}
ET = {("2009-09-22", 91), ("2009-09-22", 94)}   # 91~94분의 연장 골(후반 추가시간 골과 구분)
