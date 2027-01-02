# 누누 고메스 — 손으로 정한 값. build_nunogomes.py가 exec로 읽음. 근거는 judgments.md
# 팀 기록 사이트의 날짜가 하루 어긋난 4경기: 영문 위키백과 시즌 문서·이미 수록된 동료 자료(·블로그 게시 시각)와 맞춤
DATE_FIX = {"2007-04-22": "2007-04-21", "2007-09-30": "2007-09-29", "2007-11-04": "2007-11-03", "2007-12-08": "2007-12-09"}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c == "챔피언스리그": return "clq" if "예선" in r else "cl16" if r.startswith("16강") else "clg"
    if c == "UEFA컵": return "elq" if r.startswith(("1라운드", "1 라운드")) else "elg" if r.startswith("조별") else "elk"
    if c == "유로파리그": return "elq" if r.startswith("플레이오프") else "elg" if r.startswith("조별") else "elk"
    if c in ("포르투갈 슈퍼컵", "이탈리아 슈퍼컵"): return "df"
    if c in ("포르투갈컵", "코파 이탈리아", "FA컵", "포르투갈 리그컵"): return "df" if r.startswith("결승") else "dsf" if r.startswith("준결승") else "dk" if r.startswith("8강") else "dc"
    return {"포르투갈 1부": "lg", "세리에A": "lg", "챔피언십": "lg"}[c]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE or g["round"].startswith("조별") else 1
# 두 경기 합산: [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장] — raw/two_leg_ties.csv에서 만듦
TIE = {}
for _r in rd("two_leg_ties.csv"):
    _a, _b = [int(x) for x in _r["leg1"].split(" ")[0].split("-")]
    TIE[_r["leg1_date"]] = [1, int("(H)" in _r["leg1"]), 0, 0, 1, 1]
    TIE[_r["leg2_date"]] = [2, int("(H)" in _r["leg2"]), _a, _b, 1, 1]
OPP_NAME = {"CF Estrela da Amadora": "CF Estrela Amadora|Clube Futebol Estrela da Amadora", "CF União da Madeira": "CF União Madeira|CF União da Madeira|CF União Madeira (-2021)", "FC Felgueiras": "FC Felgueiras 1932", "Vitória Guimarães": "Vitória Guimarães SC",
 "Odense BK": "Odense Boldklub", "Vitória Setúbal": "Vitória Setúbal FC", "Parma": "Parma Calcio 1913|AC Parma|Parma FC", "Venezia": "Venezia FC|AC Venezia 1907", "Beşiktaş": "Beşiktaş JK", "Portimonense SC": "Portimonense SAD", "FK Austria Wien": "Austria Vienna",
 "PAOK": "PAOK Thessaloniki", "Dukla Banská Bystrica": "Dukla Banska Bystrica", "Dinamo Bucureşti": "FC Dinamo 1948", "Perugia Calcio": "AC Perugia|AC Perugia Calcio", "Piacenza Calcio": "Piacenza FC|Piacenza Calcio 1919",
 "RAA Louviéroise": "RAA La Louvière", "Clube Oriental": "Clube Oriental Lissabon"}
SCORER = {"Simão": "Simão Sabrosa"}
# 도움으로 세지 않는 것(근거 judgments.md): PK 유도·막힌 슛 리바운드·첫 슛 뒤 골·출처 충돌
A_NO = {}
for _e in rd("all_events.csv"):
    if _e["type"] == "assist" and re.search("도움 아님|세지 않음", _e["flags"]): A_NO[(_e["date"], int(_e["minute"].split("+")[0]))] = _e["flags"]
SC_FIX = {}
NOT_PK = set()
MINUTE_FIX = {}
def est_of(g): return "90분 추정" in g["note"]
LAB_D = {}
MAN_ELO = {"1994-11-20": 1532, "1995-10-22": 1593, "1996-03-17": 1474, "1996-09-10": 1503, "1996-09-24": 1503, "1997-03-09": 1139, "1997-12-21": 1398, "1998-02-04": 1415, "1998-02-11": 1415, "1998-02-15": 1529, "1999-10-21": 1667, "1999-10-31": 1492, "2000-01-12": 1033, "2001-10-18": 1677, "2001-11-01": 1677, "2003-11-06": 1432, "2004-02-26": 1605, "2004-03-03": 1605, "2005-04-20": 1476, "2005-10-22": 1584, "2006-01-11": 1186, "2011-01-30": 1447}
TAG = {}
def relabel(l): return l
ONE = {(DATE_FIX.get(e["date"], e["date"]), int(e["minute"].split("+")[0])) for e in rd("single_source_events.csv")}
def _rm(*k): return f"EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], int(e['minute'].split('+')[0])) in {set(k)!r})]"
def _set(d, m, k, v): return f"next(e for e in EVENTS if e['date'] == '{d}' and e['minute'] == '{m}' and e['type'] != 'x')['{k}'] = '{v}'"
def _in(d, m): return f"A_NO.pop(('{d}', {m}))"
VARIANTS = {"noone": _rm(*ONE), "nopk98": _set("1998-12-20", "61", "pk_word", 0), "nopkch": _set("1998-03-15", "24", "pk_word", 0), "ven21": _set("2001-09-30", "67", "minute", 21),
 "leca70": "_e = next(e for e in EVENTS if e['date'] == '1998-01-18'); _e['minute'] = '70'; _e['gf_before'] = _e['ga_before'] = '1'", "noleca": _rm(("1998-01-18", 38)), "nohertha": _rm(("2008-10-23", 51)), "noespanyol": _rm(("2007-04-05", 65)),
 "noliv": _rm(("2006-03-08", 36)), "nofch": _rm(("2007-08-29", 17)), "bir6": _in("2011-09-15", 6), "bir59": _in("2011-09-15", 59), "fyssas": _in("2004-05-16", 58), "alverca": _in("2003-11-09", 73), "reb": _in("2006-11-21", 37) + ";" + _in("2008-01-19", 51) + ";" + _in("2008-09-22", 31)}
