# 에마뉘엘 에부에 — 손으로 정한 값. build_eboue.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 컵·유럽 대회 단계(국내컵 dc 16강까지 · dk 8강 · dsf 준결승 · df 결승)
CUP = {"2004-01-21": "dk", "2004-02-04": "dk", "2004-03-17": "dsf", "2004-03-26": "dsf", "2004-05-23": "df",
       "2004-08-12": "elq", "2004-08-26": "elq", "2004-09-16": "elq", "2004-09-30": "elq", "2004-10-21": "elg", "2004-11-04": "elg", "2004-12-02": "elg",
       "2005-12-21": "dk", "2007-01-24": "dsf", "2007-02-25": "df", "2009-03-17": "dk", "2009-04-18": "dsf", "2009-12-02": "dk", "2010-11-30": "dk", "2011-01-12": "dsf", "2011-01-25": "dsf",
       "2006-02-21": "cl16", "2006-03-08": "cl16", "2006-03-28": "clk", "2006-04-05": "clk", "2006-04-19": "clsf", "2006-04-25": "clsf", "2006-05-17": "clf",
       "2006-08-08": "clq", "2006-08-23": "clq", "2007-08-15": "clq", "2008-08-13": "clq", "2008-08-27": "clq", "2009-08-26": "clq",
       "2008-02-20": "cl16", "2008-03-04": "cl16", "2008-04-02": "clk", "2008-04-08": "clk", "2009-02-24": "cl16", "2009-03-11": "cl16", "2009-04-07": "clk", "2009-04-15": "clk", "2009-05-05": "clsf",
       "2010-02-17": "cl16", "2010-03-09": "cl16", "2010-03-31": "clk", "2010-04-06": "clk", "2011-02-16": "cl16", "2013-02-20": "cl16", "2013-03-12": "cl16", "2013-04-03": "clk", "2013-04-09": "clk", "2014-02-26": "cl16", "2014-03-18": "cl16"}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if c in ("BE1", "GB1", "TR1"): return "lg"
    if c == "TRS": return "df"                        # 튀르키예 슈퍼컵
    return CUP.get(d) or ("clg" if c == "CL" else "dc")
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2009-08-26": [2, 1, 2, 0, 1, 1], "2010-03-09": [2, 1, 1, 2, 1, 1], "2013-04-09": [2, 1, 0, 3, 1, 1]}
OPP_NAME = {"KVV Bocholt": "Bocholt VV", "KFC Verbroedering Hamme": "KFC VW Hamme", "Germinal Beerschot": "Germinal Beerschot Antwerpen", "Sint-Truiden": "Sint-Truidense VV", "Sporting Lokeren": "KSC Lokeren (-2020)",
 "FC Brussels": "FC Molenbeek Brüssel", "Dinamo Zagreb": "GNK Dinamo Zagreb", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Gaziantepspor (- 2020)": "Gaziantepspor",
 "MKE ANKARAGÜCÜ": "MKE Ankaragücü", "Mersin Talimyurdu SK": "Mersin Idmanyurdu", "Akhisarspor": "Akhisar Belediyespor", "Steaua Bucharest": "FCSB"}
NAME_D = {"2011-09-11": "Büyüksehir Belediyespor", "2012-01-03": "Büyüksehir Belediyespor", "2012-11-02": "Istanbul Büyüksehir Belediyespor", "2013-03-30": "Istanbul Büyüksehir Belediyespor"}
# 데뷔전(베베런 선수 기록 누리집: 리그 첫 경기 2002.10.19 헹크 원정). 선발·교체 여부는 모름
ADD_GAMES = [("2002-10-19", "BE1", "9라운드", "A", "KSK Beveren", "KRC Genk", 1, 4, 90),
    # voetbalkrant.com 경기 글: 59분께 샤를레가 에부에를 밀어 퇴장(출전 확인, 교체 여부 모름)
    ("2004-09-12", "BE1", "5라운드", "A", "KSK Beveren", "Excelsior Mouscron", 0, 1, 90)]
ADD_GOALS = []
# 2005-12-21 리그컵 8강 돈캐스터전(아스널 구단 경기 글 · 아이리시이그재미너) / 2012-04-28 트라브존전(갈라타사라이 구단 글 · 블룸버그HT)
ADD_ASSISTS = [("2005-12-21", "Doncaster Rovers", "120", 1, 2, "Gilberto Silva"), ("2012-04-28", "Trabzonspor", "41", 2, 0, "Necati Ateş")]
# 분을 모르는 경기: 90분 추정. 2004-10-03은 60분 페널티킥 조금 뒤 퇴장이라 65분, 2004-05-15는 85분께 교체
MIN_FIX = {"2004-10-03": 65}
MIN_EST = {"2002-10-19", "2002-11-16", "2003-02-09", "2003-04-05", "2003-04-12", "2003-12-07", "2004-05-15", "2004-08-15", "2004-08-29", "2004-09-12", "2004-10-03", "2004-10-24", "2004-10-30"}
MINUTE_FIX = {}
FIN_FIX = {"2005-12-21": [2, 2, 1]}   # 승부차기 승
A_NO = {("2007-12-01", 23): "에부에의 크로스를 로시츠키가 건드린 뒤 플라미니가 넣음(아스널 구단 글), StatMuse도 로시츠키 도움"}
SCORER = {}
LAB_D = {}
MAN_ELO = {"2003-11-29": 1639, "2012-12-08": 1480, "2013-05-05": 1480}   # 순위 도구가 정한 값
