# 조 콜 — 손으로 정한 값. build_joecole.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "GB3", "FR1", "NASL", "USL"):
        return "mlp" if g["date"] in ("2017-10-21", "2017-10-28") else "lg"   # USL 플레이오프 동부 8강·4강
    if c == "GBCS": return "df"
    if c in ("FAC", "CGB", "FRC", "FRL", "USOC"):
        return "df" if r == "결승" else "dsf" if r.startswith("4강") else "dk" if r.startswith("8강") else "dc"
    if c == "UI": return "elq"
    if c == "UEFA": return "elk"          # UEFA컵 2라운드
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    if c == "CL": return "clg" if r == "조별" else "cl16" if r.startswith("16강") else "clk" if r.startswith("8강") else "clsf" if r.startswith("4강") else "clf"
    if c == "EL": return "elg" if r == "조별" else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2005-03-08": [2, 1, 1, 2, 1, 1], "2005-04-06": [1, 1, 0, 0, 1, 1], "2005-04-12": [2, 0, 4, 2, 1, 1], "2007-04-25": [1, 1, 0, 0, 1, 1],
       "2008-01-23": [2, 0, 2, 1, 1, 1], "2010-08-19": [1, 1, 0, 0, 1, 1]}
SKIP_GAMES = {"1999-12-15"}   # 리그컵 8강 빌라전: 자격 없는 선수 기용으로 무효(재경기 2000-01-11). 퍼디난드·램파드 자료와 같이 넣지 않음
OPP_NAME = {"Evian Thonon Gaillard": "FC Évian Thonon Gaillard", "Carolina RailHawks": "Carolina RailHawks FC", "Minnesota United FC": "Minnesota United FC (NASL)", "Rochester Rhinos": "Rochester New York FC", "Real Monarchs": "Real Monarchs SLC"}
MIN_FIX = {"2007-09-15": 90, "2007-10-07": 90,   # soccerbase의 88·84분 교체는 애슐리 콜(이미 수록된 자료와 같음)
           "2007-08-05": 78}                     # 저장된 경기 기록(글렌 존슨 자료의 78분과 같은 원본). soccerbase는 82분
MINUTE_FIX = {}
SCORE_FIX = {}
FIN_FIX = {"2005-04-06": [4, 2, 0, 2, 3, 0], "2007-04-25": [1, 0, 0, 0, 1, -1], "2010-08-19": [1, 0, 0, 2, 1, 0]}   # 1차전 + 2차전 결과
ADD_ASSISTS = [("2004-10-27", "West Ham United", "57", 0, 0, "Mateja Kezman")]
ADD_CAND = [("2016-01-02", "Crewe Alexandra", "45", 3, 0, "Adam Armstrong")]
A_YES = {("2002-03-06", 59)}   # 콜의 슛을 같은 팀 싱클레어가 맞고 방향만 바뀐 골
A_NO = {
    ("2001-02-24", 75): "콜의 돌파가 수비에 막힌 뒤 램파드가 넣음(soccer-europe), StatMuse 도움 1개",
    ("2001-04-14", 5): "콜의 슛을 골키퍼가 쳐낸 공이 카누테에게 맞음(soccer-europe)",
    ("2002-01-26", 83): "캐릭이 다시 넣은 공에서 나온 골(mychelseafc), 카누테 자료에도 도움자 없음",
    ("2005-03-08", 17): "콜의 슛을 발데스가 쳐낸 공을 램파드가 넣음",
    ("2006-03-25", 33): "델 오르노의 헤더 연결을 드로그바가 넣음(soccer-europe)",
    ("2007-11-28", 8): "콜의 슛을 골키퍼가 쳐냄(mychelseafc)",
    ("2008-03-01", 64): "콜의 슛이 막힌 뒤 애슐리 콜이 넣음(soccer-europe)",
    ("2008-03-23", 82): "프리킥 뒤 아넬카가 연결(soccer-europe), 아넬카 자료에 도움 있음",
    ("2008-09-13", 16): "테리의 헤더가 콜에게 맞고 카르발류 앞에 떨어짐(soccer-europe). 아이리시타임스는 'corner dropped to Carvalho'",
    ("2008-11-01", 27): "콜의 슛이 골키퍼 밑으로 새어 알렉스가 넣음(soccer-europe·mychelseafc)",
    ("2010-05-09", 80): "콜의 슛이 막힌 뒤 드로그바가 넣음(soccer-europe)",
    ("2011-10-02", 7): "콜의 슛이 막힌 뒤 소가 넣음(maxifoot 'dont la frappe est contrée', stade-rennais-online)",
    ("2011-11-22", 64): "슛 뒤 흘러나온 공",
    ("2015-12-19", 49): "저장된 경기 기록(코너킥) 한 곳뿐, 두 번째 독립 출처 없음",
    ("2016-02-13", 12): "저장된 경기 기록(프리킥) 한 곳뿐, 두 번째 독립 출처를 직접 확인하지 못함",
    ("2017-05-19", 82): "구단 글 한 곳뿐, 두 번째 독립 출처 없음",
    ("2017-07-13", 21): "구단 글 한 곳뿐, 두 번째 독립 출처 없음",
    ("2017-10-04", 45): "구단 글 한 곳뿐(다른 글은 구단 글을 옮긴 것), 두 번째 독립 출처 없음",
    ("2016-01-02", 45): "암스트롱이 상대에게서 공을 빼앗아 넣음, 도움을 적은 곳 한 곳",
    ("2016-01-12", 34): "콜의 프리킥을 암스트롱이 머리로 흘린 뒤 스토크스가 넣음(스카이스포츠)",
}
SCORER = {}
LAB_D = {"2018-04-21": "USL 서부 2018 4위/33팀 (USL Western Conference)", "2018-09-19": "USL 서부 2018 4위/33팀 (USL Western Conference)"}
MAN_ELO = {   # 순위 도구가 정한 값(순위표 기준)
 ('Birmingham City', '1999-00'): 1568,
 ('Colchester United', '2005-06'): 1427,
 ('CS Sedan-Ardennes', '2011-12'): 1415,
 ('Oldham Athletic', '2015-16'): 1300,
 ('Peterborough United', '2015-16'): 1336,
 ('Minnesota United FC (NASL)', '2016'): 1187,
 ('Ottawa Fury FC', '2016'): 1146,
 ('Jacksonville Armada FC', '2016'): 1136,
 ('Puerto Rico FC', '2016'): 1149,
 ('New York Cosmos', '2016'): 1282,
 ('Fort Lauderdale Strikers', '2016'): 1175,
 ('Rayo OKC', '2016'): 1206,
 ('Indy Eleven', '2016'): 1241,
 ('Miami FC', '2016'): 1177,
 ('Toronto FC II', '2017'): 1107,
 ('Charleston Battery', '2017'): 1235,
 ('Louisville City FC', '2017'): 1266,
 ('Rochester New York FC', '2017'): 1222,
 ('FC Cincinnati', '2017'): 1192,
 ('Orlando City B', '2017'): 1183,
 ('New York Red Bulls II', '2017'): 1185,
 ('Ottawa Fury FC', '2018'): 1168,
 ('Real Monarchs SLC', '2018'): 1226,
 ('Pittsburgh Riverhounds SC', '2018'): 1236,
 ('Toronto FC II', '2018'): 1073,
 ('Richmond Kickers', '2018'): 1072,
}
