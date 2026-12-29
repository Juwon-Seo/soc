# 마르코 마테라치 — 손으로 정한 값. build_materazzi.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 컵·유럽 대회 단계. 이미 수록된 인테르 동료·상대 선수 자료의 같은 경기와 같음(빌드가 대조)
STAGE = {"1994-08-21": "dc", "1994-08-31": "dc", "2000-08-26": "dc", "2000-09-06": "dc", "1999-10-13": "dc", "1999-10-27": "dc", "2001-11-12": "dc", "2005-02-16": "dk", "2005-05-12": "dsf", "2005-05-18": "dsf", "2005-06-12": "df", "2005-06-15": "df", "2005-11-30": "dc", "2006-01-12": "dc",
         "2006-01-24": "dk", "2006-02-02": "dk", "2006-04-11": "dsf", "2006-05-11": "df", "2007-01-09": "dk", "2007-05-09": "df", "2007-12-19": "dc", "2008-01-23": "dk", "2008-04-16": "dsf", "2008-05-07": "dsf",
         "2009-03-04": "dsf", "2009-04-23": "dsf", "2010-01-28": "dk", "2010-02-03": "dsf", "2010-04-13": "dsf", "2010-05-05": "df", "2011-01-12": "dc", "1999-03-07": "dk",
         "2003-04-09": "clk", "2003-04-22": "clk", "2003-05-07": "clsf", "2003-05-13": "clsf", "2005-02-23": "cl16", "2005-03-15": "cl16", "2005-04-12": "clk", "2006-03-14": "cl16", "2006-03-29": "clk", "2006-04-04": "clk",
         "2007-02-21": "cl16", "2007-03-06": "cl16", "2008-02-19": "cl16", "2010-03-16": "cl16", "2010-03-31": "clk", "2010-05-22": "clf",
         "2001-09-20": "elq", "2001-09-27": "elq", "2002-04-04": "elsf", "2002-04-11": "elsf"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if d in STAGE: return STAGE[d]
    if c == "CIT": raise KeyError(d)
    return {"L1": "lg", "L2": "lg", "L3": "lg", "L3 승격 PO": "lg", "LC": "dc", "FAC": "dc", "UIC": "elq", "UEFA": "elk", "CLQ": "clq", "CL": "clg", "SCI": "df", "ISLP": "dsf"}[c]
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1998-09-23": [2, 1, 1, 1, 1, 1], "2002-03-14": [1, 1, 0, 0, 1, 1], "2014-12-16": [2, 1, 0, 3, 0, 1]}
OPP_NAME = {"Siracusa": "Unione Sportiva Siracusa", "Chieti": "Chieti Calcio", "Turris": "Football Club Turris 1944", "Ischia": "AS Ischia Isolaverde", "Nola": "SS Nola 1925", "Lodigiani": "AS Lodigiani Calcio 1972",
            "Juve Stabia": "SS Juve Stabia", "Empoli FC": "FC Empoli", "Barletta": "Barletta Calcio Sport", "Gualdo": "AS Gualdo Calcio", "Alessandria": "US Alessandria Calcio", "Brescello": "US Brescello", "Modena": "Modena FC",
            "Carrarese": "Carrarese Calcio 1908", "Novara Calcio": "Novara FC", "Fiorenzuola": "US Fiorenzuola 1922", "Spezia": "Spezia Calcio", "Saronno": "FBC Saronno 1910", "Pistoiese": "AC Pistoiese",
            "Artmedia Bratislava": "FC Artmedia Bratislava", "Delhi Dynamos": "Delhi Dynamos FC", "Kerala Blasters": "Kerala Blasters FC", "Treviso FBC": "Treviso FBC 1993"}
# 코파 이탈리아 2000-01 살레르니타나 두 경기: dbscalcio.it 명단(출전 분은 없음 → 90분 추정)
ADD_GAMES = [("2000-08-26", "CIT", "1회전 1차전", "A", "AC Perugia", "US Salernitana 1919", 0, 1, ""),
             ("2000-09-06", "CIT", "1회전 2차전", "H", "AC Perugia", "US Salernitana 1919", 2, 1, "")]
ADD_ASSISTS, ADD_GOALS = [], []
MIN_EST, MIN_FIX = {"2000-08-26", "2000-09-06"}, {}
MINUTE_FIX = {("2006-10-28", "68"): "69"}   # 구단 경기 페이지의 골 표시 후반 24분, 이미 수록된 피구의 같은 도움 69분
FIN_FIX = {"2002-03-14": [1, 1, 0, 1, 0, 0]}
A_NO = {}
SCORER = {"Dejan Stanković": "Dejan Stankovic"}
LAB_D = {"1997-09-14": "세리에B 1997-98 16위/20팀"}   # 44점 동률인 몬차가 맞대결(3-1, 0-0)·골득실 모두 앞서 15위
MAN_ELO = {"1996-09-15": 1321, "1996-10-27": 1232, "1996-11-03": 1181, "1996-12-15": 1279, "1996-12-22": 1263, "1996-12-29": 1220, "1995-05-14": 1239, "1995-04-30": 1244,
           "1997-08-31": 1506, "1997-09-14": 1483, "1997-10-18": 1451, "1998-02-01": 1506, "1998-04-11": 1515}   # 순위 도구가 정한 값
# 하부 리그(카르피 1996-97·트라파니 1994-95): raw/lower_league_candidates.csv. 최종 순위는 RSSSF·이탈리아어 위키백과(감점 팀 아벨리노·모데나는 골 상대가 아님)
LOWER_LS = {"Trapani": ("이탈리아 3부 1994-95", "Serie C1 Girone B, 리그 수준 추정"), "AC Carpi": ("이탈리아 3부 1996-97", "Serie C1 Girone A, 리그 수준 추정")}
