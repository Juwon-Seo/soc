# 마르코 아르나우토비치 — 손으로 정한 값. build_arnautovic.py가 exec로 읽음. 근거는 judgments.md
_C = {"NL1": "lg", "IT1": "lg", "L1": "lg", "GB1": "lg", "SER1": "lg", "NLEUPO": "lg", "CLQ": "clq", "ELQ": "elq", "UCOL": "ecg", "ACLQ": "acl", "AFCL": "aclk"}
def comp_of(g):
    c, r, d = g["comp"], g["round"].lower(), g["date"]
    if c in _C: return _C[c]
    if c == "CSL": return "mlpsf" if "준결승" in r else "mlp" if "우승 단계" in r or "3위" in r else "lg"
    if c == "UC": return "elq" if "1라운드" in r else "elg" if "조별" in r else "elk"
    if c == "EL": return "elk" if "intermediate" in r else "elg"
    if c == "CL": return "cl16" if "last 16" in r else "clg"
    if c == "SCI": return "df" if r == "final" else "dsf"
    if c in ("NLP", "DFB", "CGB", "FAC", "CIT", "CHFA", "SERC"):
        if "준결승" in r or "semi" in r: return "dsf"
        if "결승" in r or r == "final": return "df"
        return "dk" if "8강" in r or "quarter" in r else "dc"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    if comp in ("lg", "clg", "elg", "ecg") or g["date"] in TIE: return 0
    return 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2009-02-19": [1, 0, 0, 0, 1, 1], "2016-01-26": [2, 0, 0, 1, 1, 1], "2024-02-20": [1, 1, 0, 0, 0, 1], "2026-07-29": [2, 1, 4, 0, 0, 1]}
FIN_FIX = {"2009-02-19": [1, 0, 0, 0, 1, -1], "2016-01-26": [1, 0, -1], "2024-02-20": [1, 0, 0, 1, 2, -1], "2013-10-29": [4, 4, 1], "2026-05-13": [2, 2, 1]}
SKIP_GAMES = {"2020-09-19"}   # 충칭과의 중국 FA컵: 아르나우토비치의 출전을 직접 적은 글이 없음
OPP_NAME = {"ChievoVerona": "Chievo Verona", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Associazione Sportiva Roma": "AS Roma", "Bologna Football Club 1909": "Bologna FC 1909",
    "Lech Poznan": "Lech Poznań", "Sportklub Puntigamer Sturm Graz": "SK Sturm Graz", "Malmö Fotbollförening": "Malmö FF"}
MIN_FIX = {"2011-10-02": 78, "2015-02-14": 45, "2019-07-24": 34, "2019-08-20": 90}
MIN_EST = {"2019-08-20"}   # 선발 확인, 교체 여부 자료 없음
MINUTE_FIX = {("2022-09-04", "7"): "6", ("2026-10-28", "67"): "68"}
SCORE_FIX = {}
A_YES = set()
A_NO = {
    ("2014-03-23", 42): "상대 수비 베이커가 건드린 공이 은존지에게 감. 경기 기록 두 곳도 이 경기 도움 1개",
    ("2015-01-04", 88): "voetbalkrant 한 곳(경기 도움 수). 스포츠몰 등은 크라우치가 떨궈 준 공",
    ("2018-05-13", 39): "패스가 아르나우토비치를 지나쳐 란시니에게 갔다는 글이 여러 곳",
    ("2019-10-27", 93): "globalsportsarchive 한 곳",
    ("2022-09-11", 59): "상대 이고르의 실수가 사이에 있음, 경기 기록 두 곳은 도움 없음",
}
SCORER = {}
LAB_D = {
    "2015-01-04": "잉글랜드 5부 2014-15 11위/24팀 (Football Conference, 리그 수준 추정)", "2015-01-26": "잉글랜드 3부 2014-15 8위/24팀 (Football League One, 리그 수준 추정)",
}
MAN_ELO = {}
