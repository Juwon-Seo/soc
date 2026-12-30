# 마시모 암브로시니 — 손으로 정한 값. build_ambrosini.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"1996-11-12": "1996-11-13"}   # 기존 수록 선수(바조·다비즈) 행과 같은 날짜
# 컵·유럽 대회 단계
CUP = {"1994-08-31": "dc", "1996-11-13": "dk", "1998-09-08": "dc",
       "1997-10-02": "elk", "1997-10-23": "elk", "1997-11-06": "elk", "1998-03-05": "elk", "1998-03-19": "elk", "1998-04-02": "elsf", "1998-04-16": "elsf"}   # 컵위너스컵은 유로파 비중
RND = [("Semifinale", "sf"), ("Quarti", "k"), ("Ottavi", "o"), ("Sedicesimi", "s"), ("Trentaduesimi", "t"), ("Primo Turno", "t"), ("Finale", "f")]
def comp_of(g):
    c, d, r = g["comp"], g["date"], g["round"]
    if c in ("IT1", "IT2"): return "lg"
    if c in ("SCI", "USC"): return "df"
    if c in ("WEPO", "KLUB"): return "cwc"
    if d in CUP: return CUP[d]
    if c in ("CLQ", "ELQ"): return {"CLQ": "clq", "ELQ": "elq"}[c]
    if c == "EL": return "elg" if r.startswith("Group") else "elk"
    k = next((v for t, v in RND if t in r), None) or ("k" if d == "2005-04-12" else "g")
    return {"CIT": {"f": "df", "sf": "dsf", "k": "dk"}, "CL": {"f": "clf", "sf": "clsf", "k": "clk", "o": "cl16", "g": "clg"}, "UEFA": {"sf": "elsf", "k": "elk", "o": "elk", "s": "elk", "t": "elq", "g": "elg"}}[c].get(k, "dc")
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2001-01-25": [1, 1, 0, 0, 1, 1], "2003-04-23": [2, 1, 0, 0, 1, 1], "2003-05-20": [1, 0, 0, 0, 1, 1], "2004-01-14": [1, 1, 0, 0, 1, 1], "2005-01-26": [1, 1, 0, 0, 1, 1], "2005-05-04": [2, 0, 2, 0, 1, 1],
       "2007-01-25": [1, 1, 0, 0, 1, 1], "2007-03-07": [2, 1, 0, 0, 1, 1], "2007-05-02": [2, 1, 2, 3, 1, 1], "2012-02-08": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"AC Perugia Calcio": "AC Perugia", "AS Arezzo": "AC Arezzo", "SS Arezzo": "AC Arezzo", "LR Vicenza": "Vicenza Calcio", "Novara FC": "Novara Calcio 1908", "Palermo FC": "US Palermo", "SSC Bari": "AS Bari",
 "Brescia Calcio (- 2025)": "Brescia Calcio", "Dnipro Dnipropetrovsk (-2020)": "Dnipro Dnipropetrovsk", "Torino FC": "Torino FC", "Cosenza Calcio": "Cosenza Calcio 1914"}
def name_of(g):
    o, d = g["opp"], g["date"]
    if "Parma" in o: return "AC Parma" if d < "2004-07-01" else "Parma FC"
    if o in ("AC Fiorentina", "ACF Fiorentina"): return "AC Fiorentina" if d < "2002-07-01" else "ACF Fiorentina"
    if o.startswith("Torino"): return "Torino Calcio" if d < "2005-07-01" else "Torino FC"
    if "Pescara" in o: return "Pescara Calcio" if d < "2009-07-01" else "Delfino Pescara 1936"
    return OPP_NAME.get(o, o)
ADD_GAMES, ADD_GOALS = [], []
ADD_ASSISTS = [("2009-05-10", "Juventus FC", "57", "0", "0", "Clarence Seedorf")]   # 헛맞힌 공이 세도르프에게 곧바로 이어진 골
MIN_FIX = {"2012-01-18": 120, "2005-04-12": 90}   # 연장까지 뜀(교체 없음) · 중단 경기는 수록된 밀란·인테르 선수와 같게
MIN_EST = {"1994-08-31"}
MINUTE_FIX = {}
FIN_FIX = {"2001-01-25": [2, 2, 0, 0, 2, 0], "2003-05-20": [4, 1, 0, 2, 2, 0], "2004-01-14": [2, 1, 0, 2, 1, 0], "2005-01-26": [3, 2, 0, 1, 4, 0], "2007-01-25": [2, 2, 0, 1, 3, 0], "2012-02-08": [1, 2, 0, 2, 2, 0]}   # 1차전 + 2차전 결과
A_NO = {}
SCORER = {}
LAB_D = {}
MAN_ELO = {"1995-02-26": 1448}   # US Lecce 1994-95: 순위 도구 값
EXC_GAMES = {"2002-08-28"}   # 리베레츠 원정: UEFA 기록과 저장된 경기 기록은 60분에 세르지뉴 투입(암브로시니는 벤치)
