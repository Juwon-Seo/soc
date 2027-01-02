# 토르스텐 프링스 — 손으로 정한 값. build_frings.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "MLS"): return "lg"
    if c in ("DFB", "LPO", "CAC"):
        if r.startswith(("Finale", "결승")): return "df"
        if r.startswith(("Halbfinale", "준결승")): return "dsf"
        return "dk" if r.startswith("Viertelfinale") or c == "LPO" else "dc"
    if c in ("UI", "ELQ"): return "elq"
    if c == "CLQ": return "clq"
    if c == "CCL": return "ccck" if r.startswith("8강") else "ccc"
    if c == "CL":
        if r.startswith(("Gruppe", "Vorrunde", "Zwischenrunde")): return "clg"
        return "cl16" if r.startswith("Achtelfinale") else "clk"
    if c == "EL":
        if r.startswith("1. Runde"): return "elq"
        if r.startswith("Gruppe"): return "elg"
        return "elf" if r.startswith("Finale") else "elsf" if r.startswith("Halbfinale") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or "조별" in g["round"] or g["date"] in TIE or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1998-07-05": [1, 1, 0, 0, 1, 1], "1998-07-25": [2, 1, 3, 1, 1, 1], "1998-08-05": [2, 0, 3, 0, 1, 1], "1998-08-25": [2, 0, 1, 0, 1, 1], "1998-11-03": [2, 0, 1, 1, 1, 1], "1999-12-07": [2, 1, 0, 3, 1, 1], "2000-09-28": [2, 1, 0, 2, 1, 1], "2000-11-09": [2, 0, 4, 1, 1, 1], "2005-02-22": [1, 1, 0, 0, 1, 1], "2006-02-22": [1, 1, 0, 0, 1, 1], "2007-02-14": [1, 1, 0, 0, 1, 1], "2007-03-08": [1, 0, 0, 0, 1, 1], "2009-03-18": [2, 0, 1, 0, 1, 1], "2010-03-11": [1, 0, 0, 0, 1, 1], "2010-03-18": [2, 1, 1, 1, 1, 1], "2010-08-18": [1, 1, 0, 0, 1, 1], "2012-03-07": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {
    "Lommel SK": "KFC Lommel SK", "Inkaras Kaunas": "FK Inkaras Kaunas",
    "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln", "1. FC Nürnberg": "1.FC Nuremberg", "1. FC Union Berlin": "1.FC Union Berlin",
    "1. FSV Mainz 05": "1.FSV Mainz 05", "1899 Hoffenheim": "TSG 1899 Hoffenheim", "AC Mailand": "AC Milan", "Austria Wien": "Austria Vienna", "Bayern München": "FC Bayern Munich",
    "Energie Cottbus": "FC Energie Cottbus", "Espanyol Barcelona": "RCD Espanyol Barcelona", "FC Arsenal": "Arsenal FC", "FC Basel": "FC Basel 1893", "FC Chelsea": "Chelsea FC",
    "FC Valencia": "Valencia CF", "FK Bodö/Glimt": "FK Bodø/Glimt", "Girondins Bordeaux": "FC Girondins Bordeaux", "Hansa Rostock": "FC Hansa Rostock", "Inter Mailand": "Inter Milan",
    "Juventus Turin": "Juventus FC", "KFC Uerdingen": "KFC Uerdingen 05", "LA Galaxy": "Los Angeles Galaxy", "Lazio Rom": "SS Lazio", "Lewski Sofia": "Levski Sofia",
    "Lokomotive Moskau": "Lokomotiv Moskau", "Montréal Impact": "Montreal Impact", "Olympiakos Piräus": "Olympiacos Piraeus", "Panathinaikos Athen": "Panathinaikos",
    "Pumas UNAM": "UNAM Pumas", "Real Estelí": "Real Estelí FC", "Real Salt Lake": "Real Salt Lake City", "SK Brann Bergen": "SK Brann", "Sampdoria": "UC Sampdoria",
    "Schachtar Donezk": "Shakhtar Donetsk", "Seattle Sounders": "Seattle Sounders FC", "TSV 1860 München": "TSV 1860 Munich", "Vancouver Whitecaps": "Vancouver Whitecaps FC",
    "Vojvodina Novi Sad": "FK Vojvodina Novi Sad", "Werder Bremen": "SV Werder Bremen", "İstanbulspor": "Istanbulspor",
}
ADD_GAMES = []
# 명단을 직접 보지 못했거나(2011년 세 경기) 교체 여부를 확인하지 못한 경기(2012.7.18)
MIN_EST = {"2011-08-02", "2011-09-14", "2011-09-20", "2012-07-18"}
MIN_FIX = {}
MINUTE_FIX = {}
SCORE_FIX = {}
A_NO = {("2007-03-08", 84): "UEFA 사건표만 프링스. UEFA 경기 기사는 보메의 크로스를 우고 알메이다가 머리로 넣었다고 적고, 저장된 경기 기록도 보메",
        ("2009-04-19", 43): "저장된 경기 기록 한 곳만 프링스의 코너킥 도움. 경기 글은 헤르타 수비 두 명이 코너킥을 걷어내지 못해 나온 혼전 중 골로 적고, globalsportsarchive와 StatMuse 시즌 합계(3개)에는 이 도움이 없음"}
# schwatzgelb.de 경기 글에서 찾은 도르트문트 시절 도움(분은 DFB 기록)
ADD_ASSISTS = [
    ("2004-02-15", "TSV 1860 München", "59", 1, 0, "Ewerthon"), ("2004-02-22", "1. FC Köln", "26", 0, 0, "Ewerthon"),
    ("2004-03-13", "SC Freiburg", "45", 0, 1, "Dédé"), ("2004-04-04", "VfL Bochum", "9", 0, 0, "Jan Koller"),
    ("2004-04-04", "VfL Bochum", "30", 1, 1, "Salvatore Gambino"), ("2004-05-01", "Hansa Rostock", "11", 0, 0, "Ahmed Madouni"),
    ("2004-05-01", "Hansa Rostock", "75", 3, 1, "David Odonkor"), ("2004-05-15", "Borussia Mönchengladbach", "83", 2, 1, "Jan Koller")]
ADD_GOALS = []
SCORER = {}
LAB_D = {"1998-07-05": "리투아니아 1부 1998-99 5위/13팀 (A Lyga)", "1998-07-25": "벨기에 1부 1998-99 16위/18팀", "1998-08-25": "세르비아 1부 1998-99 4위/18팀 (First League of FR Yugoslavia)",
         "1998-08-29": "독일 3부 1998-99 9위/17팀 (Regionalliga West/Südwest, 리그 수준 추정)", "1998-10-28": "2. 분데스리가 1998-99 18위/18팀",
         "2012-08-01": "엘살바도르 1부 2012-13 7위/10팀 (Primera División de El Salvador, 연간 합산 순위, 리그 수준 추정)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1998-07-05": 1366, "1998-07-25": 1363, "1998-08-05": 1507, "1998-08-25": 1489, "1998-08-29": 1250, "1998-10-28": 1432, "2000-02-15": 1484, "2011-09-10": 1544, "2012-06-30": 1590, "2012-08-01": 1249}
