# 크리스티안 로드리게스 — 손으로 정한 값. build_cristianrodriguez.py가 exec로 읽음. 근거는 judgments.md
LGS = {"URU", "FR1", "PO1", "ES1", "IT1", "BRRS", "ARG1"}
CUPS = {"FRC", "FRL", "POPO", "POCP", "CDR", "CIT", "URUC"}
COMP_D = {"2015-11-19": "dc", "2015-11-29": "dc", "2015-12-06": "dc", "2005-02-10": "libq"}   # 아르헨티나 리기야(출전권 플레이오프)는 탈리아피코 자료와 같은 대회 코드
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    c, r = g["comp"], g["round"]
    if c in LGS: return "lg"
    if c in ("POSU", "SUC", "SCU", "USC"): return "df"
    final = bool(re.search(r"^(Final|결승)$", r)); semi = bool(re.search(r"Semi|준결승", r)); qf = bool(re.search(r"Quarter|8강", r)); r16 = bool(re.search(r"(?i)last 16", r))
    if c in CUPS: return "df" if final else "dsf" if semi else "dk" if qf else "dc"
    if c == "UEFA" and r.startswith("First Round"): return "elq"
    if c in ("UEFA", "EL"): return "elf" if final else "elsf" if semi else "elg" if "Group" in r else "elk"
    if c == "CL": return "clsf" if semi else "clk" if qf else "cl16" if r16 else "clg"
    if c == "CLI": return "libq" if "예선" in r else "lib"
    if c == "CSA": return "csak" if qf else "csa"
    raise KeyError(c)
# 단판으로 승부를 낸 리그 경기: 2017 연간 1위 결정전, 2018 선수권 결승
KO1 = {"2017-12-06", "2018-11-11"}
def ko_of(g, comp):
    if g["date"] in KO1: return 1
    if comp in ("lg", "clg", "elg", "lib", "csa", "csak") or g["date"] in TIE: return 0
    return 0 if re.search(r"Group|조", g["round"]) else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2004-10-21": [2,0,1,3,0,0], "2005-01-03": [1,0,0,0,0,0], "2008-03-06": [1,1,0,0,1,1], "2009-04-07": [1,0,0,0,1,1], "2011-04-07": [1,1,0,0,1,1], "2011-04-14": [2,0,5,1,1,1], "2011-04-20": [2,0,0,2,1,1],
 "2014-01-29": [2,0,1,0,1,1], "2014-12-03": [1,0,0,0,1,1], "2015-12-06": [2,0,0,2,0,0], "2018-08-07": [2,1,0,2,1,0], "2020-11-04": [2,1,0,0,1,0]}
OPP_NAME = {"CD Colonia": "CD Colonia (Juan Lacaze, CO)", "CD Maldonado": "Club Deportivo Maldonado", "Olympique Lyonnais": "Olympique Lyon", "Toulouse FC": "FC Toulouse", "RC Strasbourg": "RC Strasbourg Alsace", "Le Mans UC": "Le Mans Union Club 72", "CS Sedan": "CS Sedan-Ardennes", "Mlada Boleslav": "FK Mlada Boleslav",
 "FC Sochaux": "FC Sochaux-Montbéliard", "Girondins Bordeaux": "FC Girondins Bordeaux", "FK Shakhtar Donetsk": "Shakhtar Donetsk", "FC Nürnberg": "1.FC Nuremberg", "Fenerbahçe SK": "Fenerbahce", "FK Dynamo Kyiv": "Dynamo Kyiv", "Club Atlético de Madrid": "Atlético de Madrid", "APÓEL": "APOEL Nicosia", "Portimonense SC": "Portimonense SAD",
 "FC Rubin Kazan": "Rubin Kazan", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Malmö Fotbollförening": "Malmö FF", "Associazione Sportiva Roma": "AS Roma", "Cruzeiro-RS": "EC Cruzeiro", "CSyD Defensa y Justicia": "Defensa y Justicia", "Estudiantes de La Plata": "Club Estudiantes de La Plata", "CA Belgrano": "Club Atlético Belgrano",
 "CA Sarmiento": "CA Sarmiento (Junin)", "CA Tigre": "Club Atlético Tigre", "Gimnasia y Esgrima de La Plata": "Club de Gimnasia y Esgrima La Plata", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "CCyD El Tanque Sisley": "El Tanque Sisley", "Defensor SC": "Defensor Sporting Club", "CA Atenas": "CA Atenas de San Carlos", "Club San José": "Club Deportivo San José",
 "AD Cali": "Deportivo Cali", "Fluminense FC": "Fluminense Football Club", "CSyD Villa Española": "CSD Villa Española", "Montevideo Wanderers FC": "Montevideo Wanderers", ("Liverpool FC", "URU"): "Liverpool FC Montevideo", ("CA River Plate Montevideo", "ARG1"): "CA River Plate", "Rapid Wien": "Rapid Vienna", "Atlético Paranaense": "Club Athletico Paranaense|Atlético Paranaense"}
NAME_D = {d: "Atlético Paranaense" for d in ("2018-07-25", "2018-07-26", "2018-08-07")}
# 원자료에 없던 경기: 2002~2005년 페냐롤 공식 경기 59(페냐롤 역사위원회 경기 기록), 2022년 코파 우루과이 2(엘 아콘테세르·몬테비데오 포르탈)
ADD_GAMES = [(r["date"], r["comp"], r["round"], r["ha"], r["team"], r["opp"], int(r["gf"]), int(r["ga"]), r["min"]) for r in rd("add_games.csv")] + [
 ("2022-08-31", "URUC", "32강", "A", "Plaza Colonia", "Durazno FC", 3, 1, 90), ("2022-09-21", "URUC", "16강", "H", "Plaza Colonia", "Cerro Largo FC", 1, 0, 90)]
ADD_GOALS = [("2022-09-21", "Cerro Largo FC", "73", 0, 0, "")]
ADD_ASSISTS = [("2020-08-27", "Cerro Largo FC", "84", 1, 0, "Matías Britos"), ("2020-11-08", "CD Maldonado", "3", 0, 0, "David Terans"), ("2020-12-13", "Club Nacional", "38", 1, 0, "David Terans"),
 ("2018-09-16", "Danubio FC", "59", 0, 0, "Gabriel Fernández"), ("2020-09-05", "Liverpool FC", "35", 1, 1, "David Terans"), ("2021-06-28", "Cerro Largo FC", "2", 0, 0, "Leonai")]
NOMIN = {}
# 날짜 고침: 구단 경기 기록·다른 선수 자료는 2017-09-09
for _l in (GAMES, EVENTS):
    for _x in _l:
        if _x["date"] == "2017-09-10": _x["date"] = "2017-09-09"
RANKS["2017-09-09"] = RANKS.pop("2017-09-10", "")
for _g in GAMES:
    if _g["date"] == "2017-12-06": _g["round"] = "연간 1위 결정전"
    if _g["date"] == "2017-12-10": _g["round"] = "선수권 준결승"
    if _g["date"] == "2004-10-21": _g["ha"] = "A"
# 뺀 도움 (날짜, 분) → 까닭
_one = "2014년 8월 이후 도움으로 적은 곳이 한 곳뿐"
A_NO = {("2006-01-15", 47): "PK 유도", ("2006-10-25", 58): "PK 유도", ("2008-02-10", 41): "PK 유도", ("2010-11-14", 90): "PK 유도", ("2011-02-17", 86): "막힌 슛 리바운드",
 ("2007-02-04", 74): "구단 글은 로드리게스, 다른 기록은 로텐(로텐 자료에 이미 도움)", ("2008-04-26", 41): "수비가 걷어내지 못한 공", ("2009-03-22", 39): "수비가 잘못 걷어낸 공", ("2013-05-08", 86): "여러 번 튕겨 흘러나온 공",
 ("2017-03-19", 94): _one, ("2017-05-14", 88): _one, ("2017-07-08", 11): "한 곳은 로드리게스, 다른 글은 아리아스", ("2018-05-20", 31): _one, ("2018-09-16", 59): _one, ("2020-09-05", 35): _one, ("2021-06-28", 2): _one}
A_NO_D = {}
PK_FIX = {("2019-04-20", 52): 1, ("2018-03-10", 7): 0, ("2018-03-10", 75): 0, ("2019-09-14", 39): 0, ("2017-12-03", 90): 0}
MIN_FIX = {"2003-06-14": 29, "2003-09-14": 90, "2004-03-16": 72, "2004-05-05": 90, "2004-05-30": 90, "2004-10-21": 90, "2004-11-02": 90, "2005-01-03": 83, "2003-12-04": 90, "2019-04-20": 90, "2020-08-19": 80}
MIN_EST = {"2022-09-21"}
for _g in GAMES: _g["min"] = _g["min"] or MIN_FIX.get(_g["date"], "")
MINUTE_FIX = {("2009-12-04", "88"): "87", ("2011-04-14", "45+2"): "45+1"}   # 이미 실린 선수 자료의 분
FIN_FIX = {"2019-02-03": [1,1,-1], "2005-01-03": [2,0,0,1,1,0], "2008-03-06": [1,2,0,0,1,0], "2009-04-07": [2,2,0,0,1,0], "2010-01-20": [2,2,1], "2011-04-07": [5,1,0,5,2,0], "2014-12-03": [3,0,0,2,2,0]}   # 1차전 + 2차전 결과, 승부차기
SCORER = {"Amara Diané": "Amara Diané"}
LAB_D = {"2004-03-16": "볼리비아 1부 2004 10위/12팀 (Liga de Fútbol Profesional Boliviano, 경기 날짜에 진행 중이던 단계 순위)", "2004-10-21": "파라과이 1부 2004 클라우수라 1위/10팀 (Torneo Clausura 2004, 경기 날짜에 진행 중이던 단계 순위)"}
RANKS.update({"2022-09-21": "우루과이 1부 2022 연간 11위/16팀", "2020-08-27": "우루과이 1부 2020 아페르투라 5위/16팀", "2020-09-05": "우루과이 1부 2020 아페르투라 9위/16팀", "2020-11-08": "우루과이 1부 2020 인테르메디오 6위/8팀", "2020-12-13": "우루과이 1부 2020 인테르메디오 1위/8팀",
 "2018-09-16": "-", "2021-06-28": "우루과이 1부 2021 아페르투라 8위/16팀"})
def relabel(l): return l
MAN_ELO = {"2003-06-14": 1454, "2003-09-14": 1500, "2004-03-16": 1406, "2004-05-30": 1458, "2004-10-21": 1658, "2005-01-03": 1437, "2011-10-15": 991, "2015-11-19": 1721, "2015-12-06": 1750, "2017-02-25": 1558, "2017-03-11": 1522, "2017-04-22": 1471, "2017-06-24": 1471, "2017-07-08": 1657, "2017-09-09": 1558, "2017-09-17": 1654, "2017-11-19": 1471, "2017-11-22": 1529, "2017-12-06": 1657, "2018-03-10": 1444, "2018-08-26": 1444, "2018-09-16": 1564, "2019-04-20": 1426, "2019-09-14": 1464, "2019-11-09": 1500, "2020-03-07": 1428, "2020-08-27": 1521, "2020-09-05": 1473, "2020-11-04": 1619, "2020-11-08": 1456, "2020-12-13": 1641, "2021-06-12": 1467, "2021-06-22": 1515, "2021-06-28": 1476, "2021-10-16": 1435, "2021-10-30": 1503, "2022-09-21": 1469}
# 우루과이 1부 2017~2019는 이미 실린 우루과이 선수 자료처럼 연간 합산 순위를 쓴다
_AN = {"2017": {"Montevideo Wanderers FC": 4, "CA Fénix": 11, "Rampla Juniors FC": 7, "Club Plaza Colonia": 16, "Racing Club de Montevideo": 10, "Liverpool FC": 12, "Defensor SC": 2, "CCyD El Tanque Sisley": 13, "Club Nacional": 3, "CA River Plate Montevideo": 9, "CA Cerro": 5},
 "2018": {"CA River Plate Montevideo": 8, "CA Boston River": 14, "CA Fénix": 12, "Club Nacional": 2, "Liverpool FC": 6, "Danubio FC": 3}, "2019": {"Club Nacional": 1, "CA Boston River": 9, "CA Cerro": 15, "Defensor SC": 11, "CA River Plate Montevideo": 7}}
for _g in GAMES:
    _y = _g["date"][:4]
    if _g["comp"] in ("URU", "SCU") and _y in _AN and _g["date"] in RANKS and _g["opp"] in _AN[_y]:
        RANKS[_g["date"]] = f"우루과이 1부 {_y}{'' if _y == '2017' else ' 연간'} {_AN[_y][_g['opp']]}위/16팀 (Uruguayan Primera División, 연간 합산 순위)"
# 도움을 적은 곳이 한 곳뿐이거나 갈리는 것(2014년 8월 전, 넣음)
ONE = {("2006-01-07", 51), ("2007-01-20", 66), ("2007-10-07", 16), ("2008-11-15", 88), ("2009-05-03", 64), ("2009-05-03", 83), ("2010-03-06", 80), ("2011-04-20", 74)}
_rm = "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], mins(e['minute'])[0]) in _S)]"
def _keep(*k): return f"for _k in {list(k)!r}: A_KEEP.add(tuple(_k))"
def _drop(*k): return f"_S = {set(k)!r}\n" + _rm
VARIANTS = {"early": "GAMES[:] = [g for g in GAMES if g['date'] > '2005-06']; EVENTS[:] = [e for e in EVENTS if e['date'] > '2005-06']", "noadd": "GAMES[:] = [g for g in GAMES if not (g['date'] < '2005-06' and not int(g['goals']) and g['date'] != '2003-12-04')]", "noone": "_S = ONE\n" + _rm, "allone": "A_KEEP |= {k for k, v in A_NO.items() if v == _one}", "nokalou": _drop(("2006-12-13", 54)), "norolando": _drop(("2010-09-16", 26)), "nofalcao": _drop(("2011-04-07", 84)),
 "marseille": _keep(("2007-02-04", 74)), "luisao": _keep(("2008-04-26", 41)), "meireles": _keep(("2009-03-22", 39)), "celta": _keep(("2013-05-08", 86)), "nandez": _keep(("2017-07-08", 11)),
 "nouruc": "GAMES[:] = [g for g in GAMES if g['comp'] != 'URUC']; EVENTS[:] = [e for e in EVENTS if e['date'] != '2022-09-21']", "cerropk0": "PK_FIX[('2019-04-20', 52)] = 0", "racingpk": "PK_FIX[('2017-12-03', 90)] = 1", "libertad": _drop(("2018-04-18", 47)), "lucero": _drop(("2015-09-19", 14))}
