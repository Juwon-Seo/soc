# 알바로 아르벨로아 — 손으로 정한 값. build_arbeloa.py가 exec로 읽음. 근거는 judgments.md
G_NO = set()   # 2005-01-19 바야돌리드는 realmadrid.dk 경기 기록(40분 경고, 교체 명단에 없음)으로 출전 확인 → 넣음
DATE_FIX = {"2006-12-17": "2006-12-16"}   # 빌바오전 현지 날짜(하비 마르티네스·아두리스 자료와 같음)
def comp_of(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("GB1", "ES1"): return "lg"
    if c in ("FAC", "CGB", "CDR"):
        if r.startswith("semi-finals"): return "dsf"
        if r == "final": return "df"
        if r.startswith("quarter-finals"): return "dk"
        if r.split()[0] in ("third", "fourth", "round", "4th", "last"): return "dc"
    if c == "SUC": return "df"
    if c == "KLUB": return "cwc"
    if c == "CLQ": return "clq"
    if c == "CL":
        if r.startswith("group"): return "clg"
        if r.startswith("last 16"): return "cl16"
        if r.startswith("quarter"): return "clk"
        if r.startswith("semi"): return "clsf"
        if r == "final": return "clf"
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"Club Atlético San Lorenzo de Almagro": "CA San Lorenzo de Almagro", "Malmö Fotbollförening": "Malmö FF"}
SCORER = {}
MIN = {}; MIN_OK = {"2004-11-10": 120, "2005-01-19": 90}; RANK_OK = set()
MINUTE_FIX = {("2012-11-17", "71"): "72",   # 케디라 자료·Sports Mole 72분, 데이터셋 71분
    ("2014-12-09", "77"): "80"}   # UEFA.com 80분, Sports Mole 79분, 데이터셋만 77분
A_NO = {("2008-05-11", 69): "마지막 패스는 토레스의 헤더(토레스 자료에서 이미 셈)",
        ("2009-04-25", 89): "골키퍼가 쳐 낸 아르벨로아 슛의 리바운드",
        ("2007-08-28", 49): "베나윤 코너킥을 바로 헤더로 넣은 골(한 곳만 아르벨로아 도움)"}
KO1 = set(); KO0 = {"2013-01-09"}   # 두 경기 합산(2차전)
TIE = {"2009-04-08": [1, 1, 0, 0, 1, 1], "2013-01-09": [2, 1, 1, 2, 1, 1]}
FIN_X = {}
MAN_ELO = {}
