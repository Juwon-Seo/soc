# 이나모토 준이치 — 손으로 정한 값. build_inamoto.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "L2", "L3"): return "lg"
    if c == "LC" and ("予選" in r or "グループ" in r or "回戦" in r): return "dc"      # J리그컵 조별·1·2회전
    if c == "LC" and "準々決勝" in r: return "dk"
    if c == "LC" and "準決勝" in r: return "dsf"
    if c == "LC": return "dk" if r == "8강" else "dc"                                 # 잉글랜드 리그컵
    if c == "TRC": return "dk" if r.startswith("8강") else "dc"
    if c in ("FAC", "DFB", "EC"): return "dc"                                          # 16강 이하만 출전
    if c == "CL": return "clg"
    if c == "UIC": return "elq"                                                        # 인터토토컵(결승 포함, 기존 선수와 같음)
    if c == "UEFA": return "elq" if r.startswith("1라운드") else "elk"
    if c == "ACL": return "acl"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    r = g["round"]
    return 0 if comp in ("lg", "clg", "acl") or g["date"] in TIE or "予選" in r or "グループ" in r or r == "조별" else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2002-08-13": [1, 0, 0, 0, 1, 1], "2002-08-27": [2, 1, 2, 2, 1, 1], "2000-07-12": [2, 0, 0, 1, 0, 1], "2002-10-31": [1, 0, 0, 0, 1, 1]}
OPP_NAME = {"Consadole Sapporo": "Hokkaido Consadole Sapporo", "Gençlerbirliği": "Genclerbirligi Ankara", "Çaykur Rizespor": "Caykur Rizespor", "Fenerbahçe": "Fenerbahce",
            "1. FC Union Berlin": "1.FC Union Berlin", "1. FC Nürnberg": "1.FC Nuremberg", "FC Bayern München": "FC Bayern Munich", "Energie Cottbus": "FC Energie Cottbus",
            "Thespakusatsu Gunma": "Thespa Gunma",
            "Arsenal": "Arsenal FC", "Burnley": "Burnley FC", "Chelsea": "Chelsea FC", "Everton": "Everton FC", "Fulham": "Fulham FC", "Liverpool": "Liverpool FC", "Middlesbrough": "Middlesbrough FC", "Millwall": "Millwall FC", "Portsmouth": "Portsmouth FC", "Reading": "Reading FC", "Southampton": "Southampton FC", "Sunderland": "Sunderland AFC", "Watford": "Watford FC", "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)"}
# 2010 ACL 5경기: 팬 사이트 Kawasaki Frontale UK의 경기별 출전 명단(4.28 베이징 원정은 부상 결장)
ADD_GAMES = [("2010-02-23", "ACL", "조별", "A", "Kawasaki Frontale", "Seongnam Ilhwa Chunma", 0, 2, 90), ("2010-03-09", "ACL", "조별", "H", "Kawasaki Frontale", "Beijing Guoan", 1, 3, 90),
             ("2010-03-23", "ACL", "조별", "H", "Kawasaki Frontale", "Melbourne Victory", 4, 0, 78), ("2010-03-31", "ACL", "조별", "A", "Kawasaki Frontale", "Melbourne Victory", 0, 1, 90),
             ("2010-04-14", "ACL", "조별", "H", "Kawasaki Frontale", "Seongnam Ilhwa Chunma", 3, 0, 82)]
ADD_GOALS = []
# 2015-05-03: 원자료에는 어느 골인지 모르는 도움. 신문 보도(都倉の２点目演出)로 71분 골 확정
# 2002-10-31 uefa.com, 2005-10-25 Mail & Guardian, 2010-03-06 Kawasaki Frontale UK
ADD_ASSISTS = [("2015-05-03", "Júbilo Iwata", "71", 1, 0, "Ken Tokura"), ("2002-10-31", "GNK Dinamo Zagreb", "59", 1, 0, "Steve Marlet"),
               ("2005-10-25", "Fulham", "3", 0, 0, "Robert Earnshaw"), ("2010-03-06", "Albirex Niigata", "22", 1, 0, "Masaru Kurotsu")]
MIN_EST, MIN_FIX = set(), {}
MINUTE_FIX = {}
FIN_FIX = {"2002-08-13": [2, 2, 0, 3, 1, 0], "2000-07-12": [2, 1, -1]}
A_NO = {("2007-09-01", 85): "크로스를 상대 수비수가 걷어낸 공을 동료가 넣음", ("2008-05-07", 62): "패스를 받은 동료가 드리블하다 놓친 공을 다른 동료가 넣음"}
SCORER = {"川上(Kawakami)": "Kawakami"}
LAB_D = {"2019-04-14": "일본 3부 2019 8위/18팀 (J3 League, 리그 수준 추정)", "2019-06-15": "일본 3부 2019 17위/18팀 (J3 League, 리그 수준 추정)"}
MAN_ELO = {"1997-04-19": 1553, "1997-09-27": 1487, "1998-03-25": 1500, "1998-05-09": 1492, "1999-09-15": 1697, "2000-04-08": 1498, "2000-04-15": 1530, "2000-07-12": 1609, "2000-08-12": 1388, "2000-08-19": 1498, "2001-07-07": 1439, "2002-10-31": 1689, "2011-06-22": 1556, "2015-05-03": 1332, "2015-05-17": 1222, "2015-06-01": 1291, "2016-04-23": 1292, "2019-04-14": 1151, "2019-06-15": 1090}   # 순위 도구가 정한 값
