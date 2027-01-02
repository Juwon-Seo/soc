# 아사모아 기안 — 손으로 정한 값. build_gyan.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
COMP_D = {}
for _c, _ds in {"df": "2009-05-09 2012-09-17 2013-08-30 2014-05-18 2015-03-27 2016-09-13 2017-04-01", "dsf": "2013-05-05 2014-01-30", "dk": "2009-03-18 2014-01-13 2015-05-23 2015-08-19 2018-02-07",
 "elq": "2008-08-14", "aclk": "2014-08-19 2014-08-26", "aclsf": "2014-09-16 2014-09-30"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"세리에A": "lg", "세리에B": "lg", "리그1": "lg", "프리미어리그": "lg", "UAE 프로리그": "lg", "중국 슈퍼리그": "lg", "쉬페르리그": "lg", "인도 슈퍼리그": "lg", "가나 1부": "lg", "ACL": "acl",
            "코파 이탈리아": "dc", "쿠프 드 라 리그": "dc", "쿠프 드 프랑스": "dc", "잉글랜드 리그컵": "dc", "FA컵": "dc", "UAE 리그컵": "dc", "UAE 대통령컵": "dc", "튀르키예컵": "dc"}[g["comp"]]
# UAE 리그컵은 결승(2017-04-01) 말고는 모두 조별리그
def ko_of(g, comp): return 0 if comp in ("lg", "acl") or g["date"] in TIE or g["comp"] == "UAE 리그컵" and comp == "dc" else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2014-05-06": [1, 0, 0, 0, 1, 1], "2014-05-13": [2, 1, 2, 1, 1, 1], "2014-08-19": [1, 1, 0, 0, 1, 1], "2014-08-26": [2, 0, 2, 0, 1, 1], "2015-05-27": [2, 1, 0, 0, 1, 1], "2017-05-29": [2, 1, 1, 1, 1, 1], "2018-02-07": [2, 1, 0, 1, 1, 1]}
OPP_NAME = {"Parma": "Parma FC", "Juventus": "Juventus FC",
 "Al Ahli FC": "Al-Ahli Dubai Club", "Al Ain FC": "Al-Ain FC", "Al Dhafra SCC": "Al-Dhafra FC", "Al Hilal Saudi Club": "Al-Hilal SFC", "Al Ittihad Kalba SCC": "Kalba FC", "Al Ittihad Saudi Club": "Al-Ittihad Club", "Al Jazira SCC": "Al-Jazira Club",
 "Al Nasr CSC": "Al-Nasr SC (UAE)", "Al Shaab CSC": "Al-Shaab CSC", "Al Shabab Al Arabi Club": "Al-Shabab Al-Arabi Club", "Al Shabab Saudi Club": "Al-Shabab FC", "Al Taawoun Saudi Club": "Al-Taawoun FC", "Al Ahli Saudi Club": "Al-Ahli SFC",
 "Al Wahda SCC": "Al-Wahda FC", "Al Wahda FC": "Al-Wahda FC", "Al Wasl SC": "Al-Wasl SC", "Baniyas SCC": "FC Baniyas", "Dibba SCC": "Dibba Al-Fujairah Club", "Emirates CSC": "Emirates Club", "Fujairah SCC": "Al-Fujairah SC", "Hatta SCSC": "Hatta Club", "Sharjah SCC": "Sharjah FC",
 "Lekhwiya SC": "Lekhwiya SC", "Tractor Sazi FC": "Tractor FC", "San'ate Naft Tehrān SCI": "Naft Novin Tehran", "Esteghlal Tehrān FC": "Esteghlal FC", "PFK Lokomotiv": "Lokomotiv Tashkent",
 "SCG Muangthong United FC": "Muangthong United", "Melbourne Victory FC": "Melbourne Victory", "Gamba Ōsaka": "Gamba Osaka",
 "JSW Bengaluru FC": "Bengaluru FC", "Van BB": "Van Spor FK", "Yeşil Bursa AŞ": "Yesil Bursa", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Akhisar Belediyespor": "Akhisarspor",
 "Medeama SC": "Medeama SC", "Asante Kotoko SC": "Asante Kotoko"}
OPP_NAME.update({"Albinoleffe": "UC AlbinoLeffe", "Arezzo": "AC Arezzo", "Avellino": "US Avellino", "Bari": "AS Bari", "Brescia": "Brescia Calcio", "Catania": "Calcio Catania", "Catanzaro": "US Catanzaro", "Cesena": "AC Cesena", "Chievo": "Chievo Verona",
 "Cremonese": "US Cremonese", "Crotone": "FC Crotone", "Empoli": "FC Empoli", "Livorno": "AS Livorno", "Palermo": "US Palermo", "Perugia": "AC Perugia", "Pescara": "Pescara Calcio", "Piacenza": "Piacenza FC", "Reggina": "Reggina Calcio", "Salernitana": "US Salernitana", "Siena": "AC Siena",
 "Ternana": "Ternana Calcio", "Torino": "Torino Calcio|Torino FC", "Treviso": "Treviso FBC 1993", "Triestina": "US Triestina", "Venezia": "AC Venezia 1907", "Verona": "Hellas Verona", "Vicenza": "Vicenza Calcio", "Ascoli": "Ascoli Calcio 1898|Ascoli Calcio", "Genoa": "Genoa CFC", "Atalanta": "Atalanta BC",
 "AS Monaco FC": "AS Monaco", "FC Girondins de Bordeaux": "FC Girondins Bordeaux", "FC Lorient Bretagne Sud": "FC Lorient", "LOSC Lille Métropole": "LOSC Lille", "Lille OSC": "LOSC Lille", "Olympique Lyonnais": "Olympique Lyon", "Olympique de Marseille": "Olympique Marseille",
 "Paris Saint-Germain FC": "Paris Saint-Germain", "Racing Club de Lens": "RC Lens", "Toulouse FC": "FC Toulouse", "US Boulogne Côte d'Opale": "US Boulogne", "Stabæk": "Stabæk Fotball",
 "Beijing Guoan FC": "Beijing Guoan", "Changchun Yatai FC": "Changchun Yatai", "Chongqing Lifan FC": "Chongqing Dangdai Lifan", "Guangzhou Evergrande Taobao FC": "Guangzhou Evergrande Taobao", "Guangzhou R&F FC": "Guangzhou R&F", "Hangzhou Greentown FC": "Hangzhou Greentown",
 "Henan Jianye FC": "Henan Jianye", "Jiangsu Suning FC": "Jiangsu Suning", "Liaoning Hongyun FC": "Liaoning FC", "Shandong Luneng Taishan FC": "Shandong Luneng Taishan", "Shanghai Greenland Shenhua FC": "Shanghai Greenland Shenhua", "Shijiazhuang Ever Bright FC": "Shijiazhuang Ever Bright",
 "Tianjin Teda FC": "Tianjin Teda", "Yanbian Funde FC": "Yanbian Funde", "Asante Kotoko SC": "Asante Kotoko SC"})
OPP_NAME.update({"Blackpool": "Blackpool FC", "Cagliari": "Cagliari Calcio", "Everton": "Everton FC", "Fiorentina": "ACF Fiorentina", "Fulham": "Fulham FC", "Inter": "Inter Milan", "Lazio": "SS Lazio", "Messina": "FC Messina Peloro", "Milan": "AC Milan", "Napoli": "SSC Napoli", "Roma": "AS Roma",
 "Sampdoria": "UC Sampdoria", "Chelsea": "Chelsea FC", "Arsenal": "Arsenal FC", "Liverpool": "Liverpool FC"})
NAME_D = {}
# 날짜·출전을 추정으로만 아는 ACL 3경기, 접속이 금지된 매체 글에만 있던 가나 FA컵 1경기
DROP_GAMES = {"2013-03-13", "2013-04-03", "2013-04-30", "2021-06-03"}
# 렌 팬 누리집(Stade Rennais Online)의 경기 기록으로 더한 4경기(시즌 합계 53경기 14골과 일치)
ADD_GAMES = [("2008-08-14", "UEFA컵", "예선 2라운드 1차전", "A", "Stade Rennais", "Stabæk", 1, 2, 45), ("2009-03-18", "쿠프 드 프랑스", "8강", "H", "Stade Rennais", "Rodez AF", 2, 0, 2),
             ("2009-05-09", "쿠프 드 프랑스", "결승", "N", "Stade Rennais", "EA Guingamp", 1, 2, 3), ("2010-02-09", "쿠프 드 프랑스", "16강", "A", "Stade Rennais", "US Quevilly", 0, 1, 90)]
ADD_GOALS = []
# 알이티하드 신문 경기 글에서 더한 도움
ADD_ASSISTS = [("2012-05-11", "Al Shabab Al Arabi Club", "38", 0, 1, "Yasser Al-Qahtani"), ("2012-10-21", "Dibba SCC", "67", 4, 0, "Alex Brosque"),
               ("2012-12-10", "Al Wahda FC", "6", 0, 0, "Alex Brosque"), ("2013-11-07", "Al Jazira SCC", "36", 0, 0, "Ibrahim Diaky")]
DROP = set()
NOT_PK = set()
# 경기 기록 한 곳은 일반 골, 알이티하드 신문과 다른 기록은 PK
IS_PK = {("2012-09-23", "71")}
SC_FIX = {}
MIN_FIX = {"2010-09-21": 90, "2011-01-08": 90, "2011-08-23": 12, "2014-01-13": 120, "2015-08-19": 90}
MIN_EST = {"2015-08-19", "2013-02-27"}
MINUTE_FIX = {("2017-10-30", "91"): "90+5", ("2019-05-19", "91"): "90+3", ("2013-12-15", "76"): "77"}
FIN_FIX = {}
A_NO = {}
SCORER = {}
LAB_D = {"2017-09-19": "튀르키예 4부 2017-18 순위 없음 (TFF Third League Group 2, 최종 순위 확인 못 함, 리그 수준 추정)", "2017-10-26": "튀르키예 4부 2017-18 순위 없음 (TFF Third League Group 2, 최종 순위 확인 못 함, 리그 수준 추정)",
         "2018-10-31": "튀르키예 4부 2018-19 8위/18팀 (TFF Third League Group 2, 리그 수준 추정)"}
def relabel(l):
    l = re.sub(r"^(UAE 2부 2014-15 1위/11팀) \(Division 1\)", r"\1 (UAE First Division League, 리그 수준 추정)", l)
    if re.match(r"인도 슈퍼리그 \S+ \d+위/\d+팀$", l): l += " (Indian Super League, 정규 리그 최종 순위)"
    return l
MAN_ELO = {"2004-10-02": 1499, "2005-02-13": 1499, "2005-05-06": 1469, "2005-10-14": 1455, "2005-10-25": 1379, "2005-12-03": 1560, "2006-04-08": 1550, "2011-12-22": 1381, "2012-09-23": 1392, "2012-10-29": 1370, "2012-11-30": 1276, "2013-02-27": 1559, "2013-03-03": 1370, "2013-05-05": 1392, "2014-02-26": 1343, "2014-03-12": 1373, "2014-03-18": 1404, "2014-03-23": 1468, "2014-04-01": 1404, "2014-04-15": 1343, "2014-05-18": 1468, "2014-08-19": 1474, "2014-08-26": 1474, "2014-09-24": 1327, "2014-11-30": 1419, "2014-12-05": 1312, "2014-12-14": 1377, "2014-12-18": 1336, "2015-02-28": 1369, "2015-03-03": 1477, "2015-04-02": 1387, "2015-04-16": 1312, "2015-04-22": 1395, "2015-05-06": 1477, "2015-05-14": 1371, "2015-05-27": 1387, "2015-08-19": 1326, "2015-08-23": 1326, "2016-09-29": 1342, "2016-10-22": 1304, "2017-02-15": 1324, "2017-03-08": 1370, "2017-05-09": 1318, "2017-05-13": 1281, "2017-05-29": 1526, "2017-09-19": 999, "2017-10-26": 999, "2018-10-31": 989, "2019-10-26": 1076, "2019-11-01": 1246, "2019-11-27": 1091, "2019-12-02": 1051, "2019-12-28": 1065}
# 도움을 적은 곳이 한 곳(또는 한 계열)뿐인 것
ONE = {("2006-09-17", 25), ("2006-09-24", 40), ("2007-03-18", 34), ("2007-09-22", 5), ("2009-12-19", 40), ("2010-02-21", 26), ("2010-02-27", 70), ("2012-05-11", 38), ("2012-05-26", 32), ("2012-10-21", 67), ("2012-12-10", 6), ("2013-11-07", 36)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in _S)]"
def _add(d, o, m, a, b, s): return f"EVENTS.append(dict(date='{d}', opp='{o}', type='assist', minute='{m}', minute_fixed='{m}', gf_before={a}, ga_before={b}, scorer='{s}', pk_word=0))"
VARIANTS = {"noone": "_S = ONE\n" + _rm, "nopazar": "_S = {('2018-10-31', 59), ('2018-10-31', 60)}\n" + _rm, "nolekh": "_S = {('2014-04-15', 56)}\n" + _rm, "nobro83": "_S = {('2013-05-05', 83)}\n" + _rm,
 "nojam": "_S = {('2019-12-02', 90)}\n" + _rm, "mangane": _add("2009-11-08", "Toulouse FC", 84, 1, 2, "Kader Mangane"),
 "nowahda": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2011-10-21']\nnext(g for g in GAMES if g['date'] == '2011-10-21')['goals'] = 0", "ahlinopk": "IS_PK.clear()", "bri90": "MIN_FIX['2011-08-23'] = 90"}
