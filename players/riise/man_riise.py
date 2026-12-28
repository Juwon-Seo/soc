# 욘 아르네 리세 — 손으로 정한 값. build_riise.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "FR1", "L1", "IT1", "ZYP1", "NO1", "IND1"): return "lg"
    if c in ("GBCS", "USC", "SCI", "FRCH"): return "df"
    if c == "UEFA": return "elq" if r.lower().startswith(("first round", "uefa cup 1st")) else "elk"
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg" if r == "Group stage" else "elk"
    if c == "KLUB": return "cwc"
    if c == "INDP": return "dsf"
    if c == "CL":
        if not r or "Group" in r: return "clg"
        if r in ("Round of 16", "First knock-out round") or "1st knockout" in r: return "cl16"
        if "Quarter" in r: return "clk"
        if "Semi" in r: return "clsf"
        if r.endswith("Final"): return "clf"
    if r.startswith("8강") or r in ("League Cup 5th round", "FA Cup 6th round"): return "dk"
    if "준결승" in r or "Semi-final" in r: return "dsf"
    if r.endswith("Final"): return "df"
    if r.startswith(("16강", "2라운드")) or re.search(r"(3rd|4th|5th|Third|Fourth) (r|R)ound", r): return "dc"
    raise KeyError((g["date"], c, r))
OPP_NAME = {"The New Saints": "Total Network Solutions", "Livorno Calcio": "AS Livorno", "Wisla Krakow": "Wisla Kraków", "Twente Enschede FC": "FC Twente Enschede", "Doxa Katokopias": "Doxa Katokopia", "Delhi Dynamos": "Delhi Dynamos FC"}
OPP_D = {}
DATE_FIX = {"2000-03-04": "2000-03-05"}  # 퐁티비 컵 16강: RSSSF와 지울리 파일이 3월 5일(위키백과만 4일)
COMP_FIX = {"2000-01-07": "dc", "2000-01-29": "dc", "2000-04-12": "dsf", "2001-01-31": "dc", "2001-02-24": "dk", "2008-12-17": "dc", "2009-01-21": "dk", "2010-05-05": "df", "2011-01-19": "dc", "2011-01-27": "dk",
            "2011-04-19": "dsf", "2011-05-11": "dsf", "2012-01-07": "dc", "2012-01-27": "dc", "2013-08-27": "dc", "2013-09-24": "dc", "2013-10-29": "dc", "2015-04-08": "dsf", "2015-05-20": "df"}
OTHER_GAME = set()
ADD_GAMES, ADD_EVENTS = [], []
MIN_EST = {"2000-03-05"}  # 풀타임으로 추정
MIN_OK = set(); MIN_FIX = {}
MINUTE_FIX = {("2003-09-24", "77"): "78"}  # 오언 파일과 같은 값
SCORER = {"Sami Hyypia": "Sami Hyypiä", "Luis Garcia": "Luis García", "Bolo Zenden": "Boudewijn Zenden"}
G_NO = {("1999-09-30", 25): "UEFA 공식 기록은 그리핀 자책골(24분)"}
A_NO = {
    ("2001-10-20", 5): "골키퍼 워커가 리세의 강슛을 막은 공을 파울러가 넣음",
    ("2010-02-25", 67): "골키퍼가 막은 공",
    ("2010-11-03", 26): "페널티킥 유도",
    ("2010-11-10", 45): "리세의 슛이 보리엘로 몸에 맞고 굴절돼 심플리시오에게 감",
    ("2011-02-06", 76): "인테르 구단 중계는 데로시의 프리킥이라고 적음(리세로 적은 곳은 한 곳)",
    ("2011-03-20", 28): "페널티킥 유도",
    ("2011-05-01", 95): "크로스를 보리엘로가 건드린 뒤 로시에게 감",
    ("2011-07-21", 19): "관전기는 더프의 패스를 자모라가 흘려 존슨이 넣었다고 적음(리세로 적은 곳은 한 곳)",
    ("2012-09-29", 10): "페널티킥 유도",
    ("2012-10-07", 69): "상대 자책골 유도",
    ("2013-04-01", 41): "상대 자책골 유도",
    ("2016-05-29", 12): "두 번째 출처 없음(2014년 8월 이후 단일 출처)",
}
TIE = {"2003-03-13": [1, 0, 0, 0, 1, 1], "2003-09-24": [1, 0, 0, 0, 1, 1], "2005-02-22": [1, 1, 0, 0, 1, 1], "2005-07-13": [1, 1, 0, 0, 1, 1], "2005-07-19": [2, 0, 3, 0, 1, 1],
       "2007-02-21": [1, 0, 0, 0, 1, 1], "2007-04-03": [1, 0, 0, 0, 1, 1], "2009-08-27": [2, 1, 3, 3, 1, 1], "2010-02-25": [2, 1, 2, 3, 1, 1], "2015-04-08": [1, 1, 0, 0, 1, 1]}
TIE_L2 = {"2003-03-13": [0, 2, 0], "2003-09-24": [3, 0, 0], "2005-02-22": [3, 1, 0], "2005-07-13": [3, 0, 0], "2007-02-21": [0, 1, 0], "2007-04-03": [1, 0, 0], "2015-04-08": [0, 0, 0]}
FIN_FIX = {"2005-05-25": [3, 3, 1]}  # 승부차기 승
CY = "키프로스 1부 2014-15 "; CYS = "/12팀 (Cypriot First Division, 플레이오프·스플릿 뒤 최종 순위)"
LAB_D = {"2011-07-21": "북아일랜드 1부 2010-11 2위/12팀 (IFA Premiership, 플레이오프·스플릿 뒤 최종 순위)", "2016-05-29": "노르웨이 1부 2016 순위 없음 (뺀 도움이라 순위를 확인하지 않음)",
         "2000-03-05": "프랑스 4부 1999-00 9위/18팀 (CFA Groupe D, 리그 수준 추정)", "2005-07-13": "웨일스 1부 2004-05 1위/18팀 (Welsh Premier League)", "2005-07-19": "웨일스 1부 2004-05 1위/18팀 (Welsh Premier League)",
         "2014-09-20": CY + "10위" + CYS, "2015-02-07": CY + "7위" + CYS, "2015-02-14": CY + "11위" + CYS, "2015-03-07": CY + "5위" + CYS, "2015-04-08": CY + "4위" + CYS}
# 순위 도구 값(league_points_add.json의 승점 표 연결 뒤)
MAN_ELO = {"2000-03-05": 1090, "2014-09-20": 1362, "2015-02-07": 1396, "2015-02-14": 1354, "2015-03-07": 1442, "2015-04-08": 1455}
