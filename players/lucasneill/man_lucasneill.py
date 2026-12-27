# 루카스 닐 — 손으로 정한 값. build_lucasneill.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("PL", "CH", "L1E", "SL", "UAE", "AL", "J1"): return "lg"   # 승격 플레이오프 준결승 포함(케이힐 선례)
    if c in ("FAC", "LC"): return "dk" if r.startswith("8강") else "dsf" if r.startswith("준결승") else "dc"
    if c == "FLT": return {"남부 준결승": "dk", "남부 결승 1차전": "dsf", "남부 결승 2차전": "dsf"}.get(r, "dc")   # 남부 결승 = 대회 전체 준결승(케이힐 선례)
    if c == "TC": return "dk" if r.startswith("8강") else "dc"
    if c == "UAELC": return "dc"   # 에티살랏컵 조별리그(리그식)
    if c == "UAEPC": return "dk" if r.startswith("8강") else {"준결승": "dsf", "결승": "df"}.get(r, "dc")
    if c == "UAESC": return "df"
    if c == "ELQ": return "elq"
    if c == "EL": return "elq" if r.startswith("1라운드") else "elg" if r == "조별리그" else "elk"
    if c == "ACL": return "acl"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식 0
    return 0 if g["comp"] == "UAELC" or (g["comp"] == "ACL" and g["round"] == "조별리그") or comp in ("lg", "elg") else 1
OPP_NAME = {
    "Arsenal": "Arsenal FC", "Atlético Madrid": "Atlético de Madrid", "Barnsley": "Barnsley FC", "Basel": "FC Basel 1893", "Birmingham": "Birmingham City", "Blackburn": "Blackburn Rovers",
    "Blackpool": "Blackpool FC", "Bolton": "Bolton Wanderers", "Bournemouth": "AFC Bournemouth", "Brentford": "Brentford FC", "Brighton": "Brighton & Hove Albion", "Bristol C": "Bristol City",
    "Bristol R": "Bristol Rovers", "Bucaspor K": "Bucaspor", "Burnley": "Burnley FC", "Bury": "Bury FC", "C Palace": "Crystal Palace", "Cambridge U": "Cambridge United", "Cardiff": "Cardiff City",
    "Carlisle": "Carlisle United", "Celtic": "Celtic FC", "Charlton": "Charlton Athletic", "Chelsea": "Chelsea FC", "Chesterfield": "Chesterfield FC", "Colchester": "Colchester United",
    "Coventry": "Coventry City", "Crewe": "Crewe Alexandra", "Derby": "Derby County", "Diyarbakırspor": "Diyarbakirspor", "Eskişehirspor": "Eskisehirspor", "Everton": "Everton FC",
    "Fenerbahçe SK": "Fenerbahce", "Fulham": "Fulham FC", "Genclerbirligi": "Genclerbirligi Ankara", "Gençlerbirliği SK": "Genclerbirligi Ankara", "Gillingham": "Gillingham FC", "Hartlepool": "Hartlepool United",
    "Huddersfield": "Huddersfield Town", "Hull": "Hull City", "Ipswich": "Ipswich Town", "Kardemir DÇ Karabükspor": "Kardemir Karabükspor", "Kasımpaşa SK": "Kasimpasa", "Leeds": "Leeds United",
    "Leicester": "Leicester City", "Lincoln": "Lincoln City", "Liverpool": "Liverpool FC", "Luton": "Luton Town", "Macclesfield": "Macclesfield Town FC", "Man City": "Manchester City", "Man Utd": "Manchester United",
    "Medical Park Antalyaspor": "Antalyaspor", "Melbourne Heart": "Melbourne Heart FC", "Middlesbrough": "Middlesbrough FC", "Millwall": "Millwall FC", "Nancy": "AS Nancy-Lorraine", "Newcastle": "Newcastle United",
    "Northampton": "Northampton Town", "Norwich": "Norwich City", "Notts Co": "Notts County", "Oldham": "Oldham Athletic", "Oxford": "Oxford United", "Peterborough": "Peterborough United", "Plymouth": "Plymouth Argyle",
    "Port Vale": "Port Vale FC", "Portsmouth": "Portsmouth FC", "Preston": "Preston North End", "QPR": "Queens Park Rangers", "RB Salzburg": "Red Bull Salzburg", "Reading": "Reading FC", "Rotherham": "Rotherham United",
    "Scunthorpe": "Scunthorpe United", "Sheff Utd": "Sheffield United", "Shrewsbury": "Shrewsbury Town", "Southampton": "Southampton FC", "Stockport": "Stockport County", "Stoke": "Stoke City", "Sunderland": "Sunderland AFC",
    "Swansea": "Swansea City", "Swindon": "Swindon Town", "Tottenham": "Tottenham Hotspur", "Walsall": "Walsall FC", "Watford": "Watford FC", "West Brom": "West Bromwich Albion", "West Ham": "West Ham United",
    "Wigan": "Wigan Athletic", "Wisla Krakow": "Wisla Kraków", "Wolves": "Wolverhampton Wanderers", "Wrexham": "Wrexham AFC", "Wycombe": "Wycombe Wanderers", "Hereford Utd": "Hereford United", "Woking": "Woking FC", "York": "York City", "İstanbul BBSK": "Büyüksehir Belediyespor",
    "Al Ahli FC": "Al-Ahli Dubai Club", "Al Ain FC": "Al-Ain FC", "Al Dhafra SCC": "Al-Dhafra FC", "Al Ittihad Kalba SCC": "Kalba FC", "Al Jazira SCC": "Al-Jazira Club", "Al Nasr CSC": "Al-Nasr SC (UAE)",
    "Al Shabab Al Arabi Club": "Al-Shabab Al-Arabi Club", "Al Wahda FC": "Al-Wahda FC", "Al Wahda SCC": "Al-Wahda FC", "Al Wasl SC": "Al-Wasl SC", "Al-Ahli Saudi": "Al-Ahli SFC", "Baniyas SCC": "FC Baniyas",
    "Emirates CSC": "Emirates Club", "Sharjah SCC": "Sharjah FC"}
# 원자료(all_games.csv)에 없지만 경기 단위 출전 근거가 있어 넣는 경기: 날짜, 대회, 라운드, 홈·원정, 팀, 상대, 우리, 상대 득점, 분
# 밀월 경기는 millwall-history.org.uk 시즌별 명단·교체 표(1995-96~2001-02)
ADD_GAMES = [("1996-02-17", "CH", "", "A", "Millwall", "Luton", 0, 1, 90), ("1996-02-24", "CH", "", "H", "Millwall", "Norwich", 2, 1, 90),
             ("1996-02-27", "CH", "", "A", "Millwall", "Barnsley", 1, 3, 70), ("1996-03-02", "CH", "", "H", "Millwall", "Wolves", 0, 1, 14),
             ("1996-03-09", "CH", "", "A", "Millwall", "Charlton", 0, 2, 19), ("1996-03-16", "CH", "", "H", "Millwall", "Sheff Utd", 1, 0, 12),
             ("1996-03-23", "CH", "", "A", "Millwall", "Leicester", 1, 2, 90), ("1996-03-30", "CH", "", "H", "Millwall", "C Palace", 1, 4, 70),
             ("1996-04-06", "CH", "", "A", "Millwall", "West Brom", 0, 1, 15), ("1996-04-13", "CH", "", "A", "Millwall", "Huddersfield", 0, 3, 17),
             ("1996-04-20", "CH", "", "H", "Millwall", "Oldham", 0, 1, 27), ("1996-04-27", "CH", "", "H", "Millwall", "Stoke", 2, 3, 23),
             ("1996-05-05", "CH", "", "A", "Millwall", "Ipswich", 0, 0, 14),
             ("1996-11-15", "FAC", "1라운드", "A", "Millwall", "Woking", 2, 2, 90), ("1996-11-26", "FAC", "1라운드 재경기", "H", "Millwall", "Woking", 0, 1, 61),
             ("1996-12-07", "FLT", "1라운드", "A", "Millwall", "Hereford Utd", 4, 0, 76), ("1999-03-09", "FLT", "남부 결승 1차전", "H", "Millwall", "Walsall", 1, 0, 90),
             ("2012-03-20", "ACL", "조별리그", "H", "Al Jazira", "Al-Rayyan SC", 3, 2, 90),
             ("2012-05-02", "ACL", "조별리그", "H", "Al Jazira", "Nasaf Qarshi", 4, 1, 90)]
MIN_EST = {"2012-03-20", "2012-05-02"}   # 출전은 확인됐지만 교체 여부를 못 찾아 풀타임으로 추정
MIN_FIX = {"1999-02-16": 97, "2000-11-22": 11}   # 연장 골든골(97분)로 끝난 경기 / 60분 투입, 71분 다시 교체(soccerbase 60-71)
MINUTE_FIX = {("2010-04-11", "50"): "51", ("2012-04-23", "6"): "7", ("2007-12-22", "90"): "90+1"}
A_NO = {("2003-05-03", 12): "경기 기사 두 편이 데이비드 던의 침투 패스로 적음", ("2010-08-29", 4): "튀르키예축구협회 기사: 세르칸의 패스, 골키퍼에게 맞고 나온 공"}
# 날짜, 상대, 분, 골 전 스코어, 득점자
# 2000-01 밀월 8개: millwall-history.org.uk 2000-01 골별 장면 설명
ADD_ASSISTS = [("2012-05-02", "Nasaf Qarshi", "6", 0, 0, "Baré"),
               ("2000-09-30", "Peterborough", "89", 3, 1, "Tim Cahill"), ("2000-10-14", "Bury", "28", 0, 0, "Neil Harris"),
               ("2000-10-17", "Bristol C", "3", 0, 0, "Sam Parkin"), ("2000-10-21", "Stoke", "44", 1, 2, "Neil Harris"),
               ("2000-10-28", "Cambridge U", "21", 1, 0, "Richard Sadlier"), ("2001-02-03", "Bristol R", "31", 0, 0, "Tim Cahill"),
               ("2001-03-06", "Bury", "4", 0, 0, "Neil Harris"), ("2001-03-10", "Luton", "41", 0, 0, "Stuart Nethercott")]
# 원자료(all_events.csv)에 없던 골: 날짜, 상대, 분, 골 전 스코어
ADD_GOALS = [("1996-09-10", "Peterborough", "73", 1, 2)]
SCORER = {}
_S2 = " (Football League Second Division, 리그 수준 추정)"
LAB_D = {"2000-10-17": "잉글랜드 3부 2000-01 9위/24팀" + _S2, "1996-09-10": "잉글랜드 3부 1996-97 21위/24팀" + _S2, "1996-08-31": "잉글랜드 3부 1996-97 9위/24팀" + _S2, "1996-09-14": "잉글랜드 3부 1996-97 24위/24팀" + _S2, "1996-10-12": "잉글랜드 3부 1996-97 10위/24팀" + _S2,
         "1998-09-09": "잉글랜드 3부 1998-99 23위/24팀" + _S2, "1998-09-26": "잉글랜드 3부 1998-99 16위/24팀" + _S2, "1998-10-21": "잉글랜드 3부 1998-99 21위/24팀" + _S2,
         "1998-12-12": "잉글랜드 3부 1998-99 11위/24팀" + _S2, "1998-12-19": "잉글랜드 3부 1998-99 12위/24팀" + _S2, "2012-05-02": "우즈베키스탄 1부 2012 4위/14팀 (리그 수준 추정)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1996-09-10": 1221, "2000-10-17": 1349, "1996-08-31": 1292, "1996-09-14": 1188, "1996-10-12": 1283, "1998-09-09": 1259, "1998-09-26": 1293, "1998-10-21": 1274, "1998-12-12": 1309, "1998-12-19": 1302, "2012-05-02": 1272}
