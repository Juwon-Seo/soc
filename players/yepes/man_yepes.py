# 마리오 예페스 — 손으로 정한 값. build_yepes.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2001-05-30": "2001-05-29"}   # 크루스 아술 원정: 이미 수록된 사비올라 자료와 같은 날짜
COMP_D = {}
for _c, _ds in {
 "lib": "1999-02-24 1999-03-04 1999-04-06 1999-04-14 1999-04-22 2000-02-23 2000-03-01 2000-03-08 2000-03-15 2000-04-06 2000-04-20 2000-05-04 2000-05-10 2001-02-28 2001-05-03 2001-05-09 2001-05-17 2015-03-18 2015-04-01 2015-04-16 2015-04-22",
 "libk": "2000-05-17 2000-05-24 2001-05-23 2001-05-29", "libsf": "1999-05-19 1999-05-26", "libf": "1999-06-02 1999-06-16",
 "csa": "1998-09-29 2000-08-01 2000-08-22 2001-09-20 2001-09-26 2001-10-16", "csak": "2000-10-31 2000-11-08", "csasf": "2000-11-22 2000-11-30",
 "elq": "2003-07-26 2003-07-30", "elg": "2006-10-19 2006-11-30 2006-12-13", "cl16": "2011-02-15",
 "dk": "2004-01-14 2008-01-16 2011-01-26", "dsf": "2004-02-03 2004-04-28 2006-04-20 2008-02-26 2008-05-06", "df": "2004-04-17 2006-04-29 2008-05-24 2004-07-31 2006-07-30"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    c = g["comp"]
    if c in ("ARG1", "ARGC", "COL1", "FR1", "IT1"): return "lg"
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"CL": "clg", "KLUB": "cwc", "FRL": "dc", "FRC": "dc", "CIT": "dc", "CDR": "dc"}[c]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg", "csa") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2000-11-08": [2, 1, 2, 1, 1, 0], "2001-05-17": [2, 1, 0, 2, 0, 0], "2003-07-26": [2, 0, 2, 1, 1, 1]}
OPP_NAME = {"AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "US Vermelloise": "US Vermeloise", "Istres": "FC Istres Ouest Provence",
 "Club Atlas": "Atlas Guadalajara", "Bologna Football Club 1909": "Bologna FC 1909"}
NAME_D = {"2012-12-13": "Reggina 1914"}
# (날짜, 대회, 라운드, 홈·원정, 팀, 상대, 득점, 실점, 분): 데포르티보 칼리에서 골을 넣은 리그 4경기(RSSSF 콜롬비아 1996/97·1998). 골로 출전만 확인, 90분은 추정
ADD_GAMES = [("1997-08-10", "COL1", "Torneo Adecuación 6R", "H", "Deportivo Cali", "Envigado FC", 1, 1, 90),
             ("1997-11-01", "COL1", "Torneo Adecuación 준결승 조 5R", "H", "Deportivo Cali", "Independiente Medellín", 2, 2, 90),
             ("1998-02-08", "COL1", "3R", "H", "Deportivo Cali", "Envigado FC", 4, 2, 90),
             ("1998-04-05", "COL1", "11R", "H", "Deportivo Cali", "Unión Magdalena", 2, 1, 90)]
ADD_GOALS = [("1997-08-10", "Envigado FC", "54", 0, 1, "0"), ("1997-11-01", "Independiente Medellín", "45", 0, 0, "0"), ("1998-02-08", "Envigado FC", "43", 2, 1, "0"), ("1998-04-05", "Unión Magdalena", "28", 0, 0, "0")]
ADD_ASSISTS = []
GOAL_EST = {}
MIN_FIX, MIN_EST = {}, set()
# 골 시각: 이미 수록된 로텐 자료의 도움과 같은 분, 퐁트네전은 RSSSF, 낭트-PSG 준결승은 추가시간(RSSSF 90+1, 보고문 93분)
MINUTE_FIX = {("2004-01-25", "62"): "63", ("2004-04-28", "90"): "90+3", ("2005-05-14", "89"): "90", ("2005-05-21", "57"): "58"}
FIN_FIX = {"2004-04-28": [1, 1, -1]}
A_NO = {("2000-11-08", 87): "상대 아드리아누에게 맞고 흘러나온 공", ("2006-02-04", 82): "상대가 잘못 걷어 낸 헤더"}
SCORER = {}
LAB_D = {"1997-08-10": "콜롬비아 1부 1997 13위/16팀 (Torneo Adecuación, 준결승 조까지 22경기 합산 순위)", "1997-11-01": "콜롬비아 1부 1997 16위/16팀 (Torneo Adecuación, 준결승 조까지 22경기 합산 순위)",
 "1998-02-08": "콜롬비아 1부 1998 11위/16팀 (연간 합산 순위)", "1998-04-05": "콜롬비아 1부 1998 15위/16팀 (연간 합산 순위)", "1998-11-22": "콜롬비아 1부 1998 2위/16팀 (연간 합산 순위)",
 "1998-09-29": "에콰도르 1부 1998 6위/12팀 (Ecuadorian Serie A, 연간 합산 순위)", "2001-10-16": "칠레 1부 2001 3위/16팀", "2003-07-26": "스위스 1부 2003-04 10위/10팀", "2003-12-17": "리그2 2003-04 14위/20팀",
 "2004-01-25": "프랑스 4부 2003-04 5위/18팀 (CFA Groupe D, 리그 수준 추정)", "2001-05-17": "에콰도르 1부 2001 아페르투라 6위/10팀 (1단계 Torneo Apertura, 경기 날짜에 진행 중이던 단계 순위)"}
# 순위 도구(league_rank_apply.py)가 league_points_add.json을 넣은 뒤 정한 값
MAN_ELO = {"1997-08-10": 1619, "1997-11-01": 1554, "1998-02-08": 1620, "1998-04-05": 1554, "1998-09-29": 1593, "1998-11-22": 1734, "2001-10-16": 1604, "2003-07-26": 1341, "2003-12-17": 1371, "2004-01-25": 1128}
# 측정용(VARIANT 환경 변수)
ONE = [("2009-02-01", "72"), ("2009-10-18", "82"), ("2009-11-22", "80")]
_dg = "for g in GAMES:\n    if g['date'] in _S: g['goals'] = 0\nEVENTS[:] = [e for e in EVENTS if e['date'] not in _S]"
VARIANTS = {
 "noone": "EVENTS[:] = [e for e in EVENTS if (e['date'], e['minute']) not in ONE]",
 "nofio": "EVENTS[:] = [e for e in EVENTS if (e['date'], e['minute']) != ('2009-02-22', '13')]",
 "fla": "A_NO.pop(('2000-11-08', 87))", "ste": "A_NO.pop(('2006-02-04', 82))",
 "norsssf": "_S = {'1997-08-10', '1997-11-01', '1998-02-08', '1998-04-05'}\nGAMES[:] = [g for g in GAMES if g['date'] not in _S]\n" + _dg,
 "no97": "_S = {'1997-08-10', '1997-11-01'}\nGAMES[:] = [g for g in GAMES if g['date'] not in _S]\n" + _dg,
 "nocali": "EVENTS[:] = [e for e in EVENTS if e['date'] > '1999-07-01']; GAMES[:] = [g for g in GAMES if g['date'] > '1999-07-01']",
}
