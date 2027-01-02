# 다니엘 스터리지 — 손으로 정한 값. build_sturridge.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "TR1", "AUS1"): return "lg"
    if c in ("FAC", "EFLC", "TRP"):
        if r.startswith("Semi"): return "dsf"
        if r == "Final": return "df"
        return "dk" if r.startswith(("8강", "Sixth Round", "6th round", "Quarter")) else "dc"
    if c in ("GBCS", "USC"): return "df"
    if c == "UEFA": return "elg" if "Group" in r else "elk" if "8강" in r else "elq"
    if c == "EL":
        if "Group" in r: return "elg"
        return "elsf" if "Semi" in r else "elf" if r == "Final" else "elk"
    if c == "CL":
        for k, v in (("Group", "clg"), ("Last 16", "cl16"), ("Quarter", "clk"), ("Semi", "clsf")):
            if k in r: return v
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2016-03-10": [1, 1, 0, 0, 1, 1], "2016-05-05": [2, 1, 0, 1, 1, 1], "2019-12-04": [1, 0, 0, 0, 1, 1], "2019-12-19": [2, 1, 2, 1, 1, 1]}
FIN_FIX = {"2016-03-10": [2, 0, 0, 1, 1, 0], "2019-12-04": [2, 1, 0, 4, 1, 0]}
SKIP_GAMES = set()
GOAL_CREDIT = {}
DROP = {("2014-05-05", "53")}   # 딜레이니 자책골
YES = set()
ADD_ASSISTS = []
A_NO = {}
OPP_NAME = {"Olympique de Marseille": "Olympique Marseille", "FK Spartak Moskva": "Spartak Moscow", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara"}
MIN_FIX = {}
MIN_EST = set()
MINUTE_FIX = {("2008-10-26", "47"): "46", ("2011-11-26", "29"): "30"}   # 이미 수록된 동료의 같은 골 분(1분 차이)에 맞춤
SCORER = {}
LAB_D = {}
MAN_ELO = {}
