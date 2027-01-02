# 브렛 에머턴 — 손으로 정한 값. build_emerton.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2003-06-02": "2003-06-01"}   # KNVB컵 결승(위트레흐트 1-4): 팬 사이트 주소·카위트 자료 2003-06-01
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("NSL", "ED", "PL", "AL"): return "lg"
    if c in ("NSLPO", "ALPO"): return "mlp"   # 호주 결선 토너먼트(비두카·델 피에로 선례). 그랜드 파이널 바로 앞 단계(예선 결승)·그랜드 파이널은 뛰지 않음
    if c in ("NSLC", "KNVB", "LC", "FAC"):
        if g["date"] == "2003-06-01": return "df"
        return "dk" if r.startswith("8강") else "dsf" if r.startswith("준결승") else "dc"
    if c == "USC": return "df"
    if c == "CLQ": return "clq"
    if c == "CL": return "clg"
    if c == "EL":
        if r.startswith(("예선", "1라운드")): return "elq"
        return "elg" if r == "조별리그" else "elsf" if r.startswith("준결승") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2000-05-14": [1, 1, 0, 0, 0, 1], "2003-09-24": [1, 0, 0, 0, 1, 1], "2010-01-20": [2, 0, 0, 1, 1, 1]}
OPP_NAME = {
    "AZ": "AZ Alkmaar", "Adelaide Force": "Adelaide City", "Adelaide Sharks": "West Adelaide", "Adelaide United FC": "Adelaide United", "Ajax": "Ajax Amsterdam", "Arsenal": "Arsenal FC", "B Leverkusen": "Bayer 04 Leverkusen",
    "Basel": "FC Basel 1893", "Bayern München": "FC Bayern Munich", "Birmingham": "Birmingham City", "Blackpool": "Blackpool FC", "Bolton": "Bolton Wanderers", "Bournemouth": "AFC Bournemouth", "Brisbane Roar FC": "Brisbane Roar",
    "Burnley": "Burnley FC", "C Palace": "Crystal Palace", "Cardiff": "Cardiff City", "Carlton": "Carlton SC", "Central Coast Mariners FC": "Central Coast Mariners", "Charlton": "Charlton Athletic", "Chelsea": "Chelsea FC",
    "Colchester": "Colchester United", "Coventry": "Coventry City", "De Graafschap": "De Graafschap Doetinchem", "Den Bosch": "FC Den Bosch", "Derby": "Derby County", "Everton": "Everton FC", "Excelsior": "Excelsior Rotterdam",
    "FC Twente": "FC Twente Enschede", "Fenerbahçe": "Fenerbahce", "Feyenoord": "Feyenoord Rotterdam", "Fulham": "Fulham FC", "Genclerbirligi": "Genclerbirligi Ankara", "Gold Coast United FC": "Gold Coast United", "Grimsby": "Grimsby Town",
    "Heerenveen": "SC Heerenveen", "Huddersfield": "Huddersfield Town", "Hull": "Hull City", "Inter": "Inter Milan", "Juventus": "Juventus FC", "Larissa": "AE Larisa", "Leeds": "Leeds United",
    "Leicester": "Leicester City", "Liverpool": "Liverpool FC", "Luton": "Luton Town", "Man City": "Manchester City", "Man Utd": "Manchester United", "Marconi-Fairfield": "Marconi Stallions", "Melbourne Victory FC": "Melbourne Victory",
    "Middlesbrough": "Middlesbrough FC", "MyPa-47": "Myllykosken Pallo -47", "NAC": "NAC Breda", "NEC": "NEC Nijmegen", "Newcastle": "Newcastle United", "Newcastle United Jets FC": "Newcastle United Jets", "Norwich": "Norwich City",
    "Nottm Forest": "Nottingham Forest", "PSV": "PSV Eindhoven", "Perth Glory FC": "Perth Glory", "Peterborough": "Peterborough United", "Portsmouth": "Portsmouth FC", "RB Salzburg": "Red Bull Salzburg", "RBC": "RBC Roosendaal",
    "Rangers": "Rangers FC", "Reading": "Reading FC", "Roda JC": "Roda JC Kerkrade", "Sheff Utd": "Sheffield United", "Sheff Wed": "Sheffield Wednesday", "South Melbourne": "South Melbourne FC", "Southampton": "Southampton FC",
    "Sparta": "Sparta Rotterdam", "Sparta Praha": "AC Sparta Praha", "Spartak Moskva": "Spartak Moscow", "Stoke": "Stoke City", "Sturm Graz": "SK Sturm Graz", "Stuttgart": "VfB Stuttgart", "Sunderland": "Sunderland AFC",
    "Tottenham": "Tottenham Hotspur", "Vitesse": "Vitesse Arnhem", "Watford": "Watford FC", "Wellington Phoenix FC": "Wellington Phoenix", "West Brom": "West Bromwich Albion", "West Ham": "West Ham United", "Western Sydney Wanderers FC": "Western Sydney Wanderers",
    "Wigan": "Wigan Athletic", "Willem II": "Willem II Tilburg", "Wisla Krakow": "Wisla Kraków", "Wollongong": "Wollongong Wolves", "Wollongong City": "Wollongong Wolves", "Wolves": "Wolverhampton Wanderers",
}
ADD_GAMES = []
# 출전은 확인됐지만 투입 시각이 없어 추정: 2001-11-28 RKC전 스몰라레크(76분 득점) 대신 투입 → 76~90분의 가운데 83분 투입
# 2000-11-29 스파르타전·2000-12-10 아약스전: 명단에 우리 쪽 교체가 하나도 적혀 있지 않아 교체 여부를 알 수 없음(90분 추정)
MIN_EST = {"2001-11-28", "2000-11-29", "2000-12-10"}
MIN_FIX = {"2001-11-28": 7}
MINUTE_FIX = {("2003-04-12", "18"): "19", ("2003-12-26", "91"): "90+1", ("2004-10-30", "47"): "45+2", ("2008-10-25", "94"): "90+4", ("2008-10-29", "94"): "90+4", ("2010-09-25", "93"): "90+3"}
A_NO = {("1997-03-15", 59): "라운드 기록은 포이머·레페네스의 크로스, 다른 보고는 에머턴의 크로스", ("1998-11-01", 30): "세 골 모두 관여했다고만 적혀 마지막 패스인지 알 수 없음",
        ("1998-11-29", 44): "토머스와 패스를 주고받은 뒤의 골, 마지막 패스가 누구인지 엇갈림", ("2004-01-10", 24): "두 기록이 앤디 콜의 도움, 기사 한 편은 에머턴과 콜이 함께 만들었다고 적음",
        ("2004-03-20", 36): "에머턴 코너킥을 앤디 토드가 이어 준 골(기록은 토드의 도움)", ("2005-10-29", 44): "쿠키의 헤더 패스를 벨라미가 마무리(기사·기록 일치)",
        ("2007-09-26", 90): "스카이스포츠가 굴절된 크로스로 적음", ("2007-12-15", 50): "크로스가 스티븐 리드에게 맞고 흐른 공", ("2008-12-20", 18): "크로스를 상대 수비 쇼크로스가 되돌려 보낸 공",
        ("2013-01-19", 26): "시드니 FC와 A리그의 경기 기사 모두 알리 아바스의 크로스로 적음(다른 기록 한 곳만 에머턴)"}
ADD_ASSISTS, ADD_GOALS = [], []
SCORER = {"Van Hooijdonk": "Pierre van Hooijdonk", "Bosvelt": "Paul Bosvelt", "Connoly": "David Connolly", "Tomasson": "Jon Dahl Tomasson", "Elmander": "Johan Elmander", "Buffel": "Thomas Buffel",
          "Ono": "Shinji Ono", "Van Persie": "Robin van Persie", "Trajanovski": "Kris Trajanovski", "Poimer": "Derek Poimer", "Tome": "Norman Tome", "Bayhan": "Huseyin Bayhan",
          "Cardozo": "Pablo Cardozo", "Cervinski": "David Cervinski", "Kalinic": "Nikola Kalinic"}
_L1 = " (Football League One, 리그 수준 추정)"
_TR = "쉬페르리그 2003-04 10위/18팀 (추정, 다른 선수 자료 쉬페르리그 2005-06 10위 1406과 같음)"
_AL, _NSL = " (A-League, 정규 리그 최종 순위)", " (National Soccer League)"
LAB_D = {"2004-09-22": "잉글랜드 3부 2004-05 8위/24팀" + _L1, "2005-09-21": "잉글랜드 3부 2005-06 4위/24팀" + _L1, "2011-08-24": "잉글랜드 3부 2011-12 2위/24팀" + _L1,
         "2008-08-27": "잉글랜드 4부 2008-09 23위/24팀 (감점 전 순위; Football League Two, 리그 수준 추정)", "2003-09-24": _TR,
         "2001-10-10": "분데스리가 2001-02 3위", "2001-10-31": "러시아 1부 2001 1위/16팀 (Russian Top Division)", "2012-01-04": "호주 A리그 2011-12 4위/10팀" + _AL,
         "2012-12-27": "호주 A리그 2012-13 2위/10팀" + _AL}
NSL_RANK = lambda r: r["league_season"].replace(" (National Soccer League)", "") + f' {r["rank"].split("/")[0]}위/{r["rank"].split("/")[1]}팀' + _NSL
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1996-11-03": 1211, "1997-02-08": 1089, "1997-03-10": 1291, "1997-04-06": 1266, "1997-10-26": 1319, "1997-11-22": 1312, "1997-12-14": 1263, "1998-01-18": 1230, "1998-01-25": 1215,
           "1998-02-22": 1296, "1998-03-13": 1312, "1998-11-01": 1105, "1999-01-10": 1206, "1999-01-31": 1286, "1999-02-22": 1105, "1999-11-21": 1269, "1999-12-19": 1252, "2000-02-06": 1183, "2000-02-13": 1310,
           "2000-02-27": 1186, "2000-05-07": 1111, "2000-05-14": 1289, "2004-09-22": 1376, "2008-08-27": 1174, "2011-08-24": 1441, "2012-01-04": 1360, "2012-12-27": 1412}
