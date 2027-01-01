# 니클라스 벤트너 — 손으로 정한 값. build_bendtner.py가 exec로 읽음. 근거는 judgments.md
CUP = {"dk": ["2005-12-21", "2007-12-18", "2008-12-02", "2009-03-17", "2010-11-30", "2012-03-17", "2012-03-27", "2015-04-07", "2017-08-27"],
       "dsf": ["2008-01-09", "2008-01-22", "2009-04-18", "2011-01-12", "2011-01-25", "2018-11-01"],
       "df": ["2011-02-27", "2015-08-01", "2017-03-29", "2018-04-26", "2018-12-02"],
       "cl16": ["2008-02-20", "2009-02-24", "2009-03-11", "2010-02-17", "2010-03-09", "2011-02-16", "2011-03-08"],
       "clk": ["2008-04-02", "2009-04-15", "2010-03-31", "2010-04-06"], "clsf": ["2009-04-29", "2009-05-05"],
       "elk": ["2015-03-12", "2015-03-19", "2015-04-16", "2015-04-23"]}
CUPD = {d: k for k, v in CUP.items() for d in v}
def comp_of(g):
    c, d = g["comp"], g["date"]
    if c in ("GB1", "GB2", "IT1", "L1", "NO1", "DK1"): return "lg"
    if d in CUPD: return CUPD[d]
    return {"CL": "clg", "EL": "elg", "CLQ": "clq", "ELQ": "elq"}.get(c, "dc")   # 나머지 컵은 16강까지
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2008-08-27": [2, 1, 2, 0, 1, 1], "2010-03-09": [2, 1, 1, 2, 1, 1], "2010-03-31": [1, 1, 0, 0, 1, 1], "2010-04-06": [2, 0, 2, 2, 1, 1],
       "2011-01-25": [2, 1, 0, 1, 1, 1], "2015-03-19": [2, 0, 3, 1, 1, 1], "2015-04-16": [1, 1, 0, 0, 1, 1], "2017-08-24": [2, 1, 1, 0, 1, 1],
       "2018-07-18": [2, 1, 0, 1, 1, 1], "2018-07-25": [1, 0, 0, 0, 1, 1], "2018-08-23": [1, 1, 0, 0, 1, 1]}
FIN_FIX = {"2010-03-31": [2, 2, 0, 1, 4, 0], "2015-04-16": [1, 4, 0, 2, 2, 0], "2018-07-25": [1, 3, 0, 0, 0, 0], "2018-08-23": [3, 1, 0, 2, 0, 0], "2015-08-01": [1, 1, 1]}
OPP_NAME = {"Burnley": "Burnley FC", "Southampton": "Southampton FC", "Aalesund": "Aalesunds FK", "Barnsley": "Barnsley FC", "Bodø/Glimt": "FK Bodø/Glimt", "Bologna": "Bologna FC 1909", "Brann": "SK Brann", "Brøndby": "Bröndby IF",
            "Haugesund": "FK Haugesund", "Kristiansund": "Kristiansund BK", "Lillestrøm": "Lillestrøm SK", "Midtjylland": "FC Midtjylland", "Molde": "Molde FK", "Nordsjælland": "FC Nordsjælland",
            "Odd": "Odds BK", "Sandefjord": "Sandefjord Fotball", "Sarpsborg 08": "Sarpsborg 08 FF", "Sogndal": "Sogndal IL", "Stabæk": "Stabæk Fotball", "Start": "IK Start",
            "Strømsgodset": "Strømsgodset IF", "Tromsø": "Tromsø IL", "Twente": "FC Twente Enschede", "Vålerenga": "Vålerenga Fotball Elite", "Wrexham": "Wrexham AFC"}
# 2007-12-18 블랙번전 6분: 스카이스포츠 — 벤트너가 오른쪽에서 풀려나 올린 크로스를 디아비가 왼발 하프발리로 마무리
ADD_ASSISTS = [("2007-12-18", "Blackburn Rovers", "6", 0, 0, "Abou Diaby")]
# 자책골로 보는 골(넣을 때의 값은 judgments.md): 2009-01-03 50분, 2011-01-30 22분 — all_events.csv의 goal_disputed는 읽지 않음
DISPUTED = {"2009-01-03": "Plymouth Argyle", "2011-01-30": "Huddersfield Town"}
A_NO = {("2018-04-29", 32): "기록 사이트 한 계열뿐(구단 글은 30m 중거리 슛만 적음)", ("2018-12-02", 18): "구단 글 한 곳뿐"}
SCORER = {"Andrei Arshavin": "Andrey Arshavin", "Denilson": "Denílson", "Cesc Fabregas": "Cesc Fàbregas", "Tomas Rosicky": "Tomáš Rosický", "Emmanuel Eboue": "Emmanuel Eboué",
          "Sebastien Squillaci": "Sébastien Squillaci", "Stephane Sessegnon": "Stéphane Sessègnon", "Milan Jevtovic": "Milan Jevtović", "Anders Agnes Konradsen": "Anders Konradsen",
          "Pal Andre Helland": "Pål André Helland", "Vegar Hedenstad": "Vegar Eggen Hedenstad"}
LAB_D = {"2006-09-19": "잉글랜드 4부 2006-07 19위/24팀 (Football League Two, 리그 수준 추정)", "2018-07-18": "아이슬란드 1부 2018 1위/12팀 (Úrvalsdeild)", "2019-10-31": "덴마크 1부 2019-20 6위/14팀 (Superliga, 챔피언십 라운드 뒤 최종 순위)"}
MAN_ELO = {"2006-08-19": 1571, "2006-09-19": 1189, "2006-11-25": 1544, "2006-11-29": 1613, "2007-04-14": 1613, "2017-03-29": 1458, "2017-04-02": 1414, "2017-04-05": 1393, "2017-05-01": 1471, "2017-05-20": 1406, "2017-07-03": 1418, "2017-07-08": 1393, "2017-08-05": 1418, "2017-08-12": 1482, "2017-09-10": 1461, "2017-09-17": 1418, "2017-09-24": 1406, "2017-10-14": 1406, "2017-10-22": 1458, "2017-11-05": 1381, "2017-11-19": 1342, "2018-04-08": 1512, "2018-04-26": 1384, "2018-04-29": 1389, "2018-05-16": 1384, "2018-06-24": 1423, "2018-07-18": 1481, "2018-08-26": 1389, "2018-10-28": 1496, "2018-11-01": 1360, "2018-11-04": 1422, "2018-12-02": 1389, "2019-10-31": 1452}   # 순위 도구가 정한 값
