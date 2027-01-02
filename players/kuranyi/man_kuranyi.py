# 케빈 쿠라니 — 손으로 정한 값. build_kuranyi.py가 exec로 읽음. 근거는 judgments.md
# 2014-05-11 제니트전(중단 뒤 3-0 몰수) 71분 골은 세지 않음(출전만)
DROP_GAMES, DROP_EV, NOGOAL = set(), {("2014-05-11", "71")}, {"2014-05-11"}
_R = {"dk": ["2004-07-22", "2009-03-03", "2010-02-10", "2011-04-20", "2012-03-21", "2013-04-17"],
      "dsf": ["2003-07-21", "2004-07-29", "2005-07-27", "2007-07-24", "2010-03-24", "2012-04-11"], "df": ["2005-08-02", "2007-07-28", "2012-05-09"],
      "elk": ["2002-10-31", "2002-11-12", "2002-11-28", "2002-12-12", "2003-02-20", "2003-02-27", "2005-02-24", "2006-02-15", "2006-02-23", "2006-03-30", "2006-04-06",
              "2015-02-19", "2015-02-26", "2015-03-12", "2015-03-19"],
      "elsf": ["2006-04-20", "2006-04-27"], "elq": ["2002-09-19", "2002-10-03", "2004-09-16", "2006-09-14", "2006-09-28", "2008-10-02"],
      "cl16": ["2004-02-25", "2004-03-09", "2008-02-19", "2008-03-05"], "clk": ["2008-04-01", "2008-04-09"]}
CUP = {d: c for c, L in _R.items() for d in L}
def comp_of(g):
    if g["date"] in CUP: return CUP[g["date"]]
    return {"L1": "lg", "RU1": "lg", "DFB": "dc", "RUP": "dc", "CL": "clg", "EL": "elg", "UEFA": "elg", "CLQ": "clq", "ELQ": "elq", "UI": "elq"}[g["comp"]]
def ko_of(g, comp): return int(comp in ("dc", "dk", "dsf", "df", "elf", "clf") and g["date"] not in TIE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2002-08-27": [2, 1, 0, 1, 1, 1], "2002-11-12": [2, 1, 0, 0, 1, 1], "2002-09-19": [1, 1, 0, 0, 1, 1], "2002-11-28": [1, 0, 0, 0, 1, 1], "2003-02-20": [1, 0, 0, 0, 1, 1], "2004-09-16": [1, 0, 0, 0, 1, 1],
       "2006-02-23": [2, 0, 2, 1, 1, 1], "2006-04-06": [2, 1, 3, 1, 1, 1], "2006-09-14": [1, 1, 0, 0, 1, 1], "2008-02-19": [1, 1, 0, 0, 1, 1], "2012-08-02": [1, 0, 0, 0, 1, 1],
       "2014-07-31": [1, 1, 0, 0, 1, 1], "2014-08-07": [2, 0, 1, 1, 1, 1], "2014-08-21": [1, 1, 0, 0, 1, 1], "2015-02-26": [2, 1, 0, 0, 1, 1], "2015-03-12": [1, 0, 0, 0, 1, 1]}
FIN_FIX = {"2002-09-19": [4, 1, 0, 4, 1, 0], "2002-11-28": [2, 1, 0, 1, 0, 0], "2003-02-20": [1, 3, 0, 3, 2, 0], "2004-09-16": [3, 1, 0, 4, 0, 0], "2006-09-14": [1, 0, 0, 1, 3, 0], "2008-02-19": [1, 0, 0, 0, 1, 1],
           "2012-08-02": [2, 2, 0, 5, 0, 0], "2014-07-31": [1, 1, 0, 2, 1, 0], "2014-08-21": [2, 2, 0, 2, 1, 0], "2015-03-12": [1, 3, 0, 0, 0, 0]}
OPP_NAME = {"TSV 1860 München": "TSV 1860 Munich", "Panathinaikos FC": "Panathinaikos", "Panathinaikos Athlitikos Omilos": "Panathinaikos", "Eintracht Trier": "SV Eintracht Trier 05", "Twente Enschede FC": "FC Twente Enschede",
            "FK Rostov": "FC Rostov", "FK Krasnodar": "FC Krasnodar", "FK Ufa": "FC Ufa", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "FK Spartak Moskva": "Spartak Moscow", "FC Rubin Kazan": "Rubin Kazan",
            "PFK CSKA Moskva": "CSKA Moscow", "RFK Akhmat Grozny": "Terek Grozny|Akhmat Grozny", "Terek Grozny": "Terek Grozny|Akhmat Grozny", "Kuban Krasnodar (-2018)": "Kuban Krasnodar", "Mordovia Saransk (-2020)": "Mordovia Saransk",
            "PFK Krylya Sovetov Samara": "Krylya Sovetov Samara", "FC Khimki (-2025)": "FC Khimki", "Spartak Vladikavkaz (-2020)": "Spartak Vladikavkaz|Alania Vladikavkaz", "Spartak Vladikavkaz": "Spartak Vladikavkaz|Alania Vladikavkaz",
            "Футбольный клуб \"Локомотив\" Москва": "Lokomotiv Moscow", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "Volga Nizhniy Novgorod (- 2016)": "Volga Nizhniy Novgorod"}
NAME_D = {}
DATE_FIX, MIN_FIX, MIN_EST = {}, {}, set()
# 2007-01-27 두 번째 골: 협회 기록 90분, 주심 추가시간 3분의 마지막 장면 → 90+3분 추정
MINUTE_FIX = {("2007-01-27", "90"): "90+3"}
# 91분 이상이면서 연장인 것은 2007-10-30 119분 골과 2011-09-21 102분 도움뿐(추가시간 골은 모두 90+x로 적음)
STOPPAGE = False
SCORER = {}
LAB_D = {"2002-09-19": "라트비아 1부 2002 2위/8팀 (Virsliga)", "2006-04-06": "불가리아 1부 2005-06 1위/15팀 (A PFG)", "2012-08-02": "스코틀랜드 1부 2012-13 6위/12팀 (Scottish Premier League)",
         "2009-08-01": "독일 5부 2009-10 순위 없음 (NRW-Liga, 리그 수준 추정)", "2012-10-31": "러시아 2부 2012-13 16위/17팀 (Football National League)", "2010-08-22": "러시아 1부 2010 5위/16팀 (Russian Premier League)",
         "2010-09-18": "러시아 1부 2010 10위/16팀 (Russian Premier League)", "2014-07-31": "이스라엘 1부 2014-15 2위/14팀 (Ligat ha'Al)", "2014-08-07": "이스라엘 1부 2014-15 2위/14팀 (Ligat ha'Al)"}
MAN_ELO = {"2002-11-12": 1522, "2001-08-26": 1020, "2002-08-31": 1272, "2002-09-19": 1459, "2004-08-21": 920, "2006-04-06": 1596, "2006-09-09": 1068, "2009-08-01": 1095, "2010-02-10": 1426, "2010-08-22": 1628, "2010-09-18": 1566, "2012-08-02": 1394, "2012-10-31": 1176, "2014-07-31": 1475, "2014-08-07": 1475}
A_NO = {("2003-11-04", 67): "상대 자책골 유도", ("2005-02-27", 88): "PK 유도", ("2008-11-22", 23): "PK 유도", ("2012-03-21", 73): "PK 유도", ("2008-09-13", 54): "골키퍼가 쳐낸 공",
        ("2010-04-17", 45): "골키퍼가 쳐낸 공", ("2013-04-21", 35): "막힌 슛의 리바운드", ("2014-08-10", 2): "상대에 맞고 나온 공"}
ADD_GAMES, ADD_GOALS = [], []
ADD_ASSISTS = [("2002-11-12", "Ferencvárosi TC", "65", 0, 0, "Ioannis Amanatidis"), ("2003-05-03", "Hannover 96", "37", 1, 0, "Sean Dundee"),
               ("2004-01-31", "FC Hansa Rostock", "60", 0, 0, "Alexander Hleb"), ("2004-10-16", "Borussia Dortmund", "68", 1, 0, "Cacau"),
               ("2006-12-10", "Borussia Dortmund", "47", 2, 0, "Peter Løvenkrands"), ("2007-01-27", "Eintracht Frankfurt", "17", 0, 0, "Gustavo Varela")]
# 한 곳뿐인 도움(2014년 8월 이전)
ONE = [("2003-12-17", "68"), ("2004-09-16", "25"), ("2005-01-22", "54"), ("2005-09-21", "65"), ("2006-09-14", "86"), ("2007-02-04", "73"), ("2007-04-07", "57"), ("2007-04-14", "71"), ("2007-07-24", "43"),
       ("2007-08-05", "49"), ("2007-08-05", "69"), ("2009-08-01", "85"), ("2012-08-02", "90+3")]
def _noass(L): EVENTS[:] = [e for e in EVENTS if not (e["type"] != "goal" and (e["date"], e["minute"]) in L)]
def _noadd(*D): ADD_ASSISTS[:] = [a for a in ADD_ASSISTS if a[0] not in D]
VARIANTS = {"noone": "_noass(ONE); _noadd('2004-01-31', '2002-11-12', '2003-05-03')", "kob": "_noass([('2007-07-24', '38')])", "ion": "_noass([('2014-09-22', '82')])", "sch": "_noass([('2010-01-30', '49')])", "kok": "_noass([('2011-09-21', '102')])",
            "lin": "_noass([('2007-04-14', '71')])", "new2": "_noadd('2002-11-12', '2003-05-03')", "new": "_noadd('2004-01-31', '2004-10-16', '2006-12-10', '2007-01-27')", "zen": "DROP_EV.clear(); NOGOAL.clear(); EVENTS.append(next(dict(e, minute='71', gf_before='3', ga_before='1') for e in rd('all_events.csv') if e['date'] == '2014-05-11')); [g.update(score_real_club_opp='4-2', goals='1') for g in GAMES if g['date'] == '2014-05-11']",
            "allno": "_noass(ONE + [('2007-07-24', '38'), ('2014-09-22', '82'), ('2010-01-30', '49'), ('2011-09-21', '102')]); _noadd('2004-01-31', '2002-11-12', '2003-05-03')"}
