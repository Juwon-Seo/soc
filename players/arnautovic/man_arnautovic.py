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
    "Tianjin Quanjian": "Tianjin Tianhai", "Lech Poznan": "Lech Poznań", "Sportklub Puntigamer Sturm Graz": "SK Sturm Graz", "Malmö Fotbollförening": "Malmö FF", "Bayern Munich": "FC Bayern Munich"}
MIN_FIX = {"2011-10-02": 78, "2015-02-14": 45, "2019-07-24": 34, "2019-08-20": 90}
MIN_EST = {"2019-08-20"}   # 선발 확인, 교체 여부 자료 없음
MINUTE_FIX = {("2022-09-04", "7"): "6", ("2026-10-28", "67"): "68"}
SCORE_FIX = {}
A_YES = set()
A_NO = {
    ("2014-03-23", 42): "경기 기록 두 곳이 이 경기 도움 1개이고 90분 캐머런 골의 도움은 중계로 확인됨. 상대 수비가 건드렸다는 글은 검색 결과로만 봄",
    ("2015-01-04", 88): "voetbalkrant 한 곳(경기 도움 수). 크라우치가 떨궈 준 공이라는 글은 검색 결과로만 봄",
    ("2018-05-13", 39): "패스가 아르나우토비치를 지나쳐 란시니에게 갔다는 글이 여러 곳",
    ("2019-10-27", 93): "globalsportsarchive 한 곳",
    ("2022-09-11", 59): "상대 이고르의 실수가 사이에 있음, 경기 기록 두 곳은 도움 없음",
}
SCORER = {}
LAB_D = {
    "2015-01-04": "잉글랜드 5부 2014-15 11위/24팀 (Football Conference, 리그 수준 추정)", "2015-01-26": "잉글랜드 3부 2014-15 8위/24팀 (Football League One, 리그 수준 추정)",
}
MAN_ELO = {('Wrexham AFC', '2014-15'): 1077, ('Rochdale AFC', '2014-15'): 1324, ('FK Novi Pazar', '2025-26'): 1381, ('FK Zeleznicar Pancevo', '2025-26'): 1411, ('Celtic FC', '2025-26'): 1604,
    ('FK Radnicki 1923 Kragujevac', '2025-26'): 1370, ('FK IMT Belgrade', '2025-26'): 1375, ('Malmö FF', '2025-26'): 1478, ('FK Partizan Belgrade', '2025-26'): 1452, ('FK Napredak Krusevac', '2025-26'): 1279,
    ('FK Vojvodina Novi Sad', '2025-26'): 1461, ('Larne FC', '2026-27'): 1379, ('FK Radnicki Nis', '2026-27'): 1341, ('FK Radnicki 1923 Kragujevac', '2026-27'): 1408, ('FK Mladost Lucani', '2026-27'): 1368,
    ('FK Jedinstvo Ub', '2026-27'): 1259, ('FK Novi Pazar', '2026-27'): 1382}   # 순위 도구가 정한 값
_S25 = {"FK Novi Pazar": 5, "FK Zeleznicar Pancevo": 4, "FK Radnicki 1923 Kragujevac": 12, "FK IMT Belgrade": 9, "FK Partizan Belgrade": 3, "FK Napredak Krusevac": 16, "FK Vojvodina Novi Sad": 2}
_S26 = {"FK Radnicki Nis": 12, "FK Radnicki 1923 Kragujevac": 6, "FK Mladost Lucani": 10, "FK Novi Pazar": 8}
for _d, _t in [("2025-08-31", "FK Novi Pazar"), ("2025-09-14", "FK Zeleznicar Pancevo"), ("2025-09-28", "FK Radnicki 1923 Kragujevac"), ("2025-10-19", "FK IMT Belgrade"), ("2026-02-14", "FK Zeleznicar Pancevo"),
               ("2026-02-22", "FK Partizan Belgrade"), ("2026-03-08", "FK Napredak Krusevac"), ("2026-03-15", "FK IMT Belgrade"), ("2026-04-18", "FK Vojvodina Novi Sad"), ("2026-05-09", "FK Novi Pazar"), ("2026-05-13", "FK Vojvodina Novi Sad")]:
    LAB_D[_d] = f"세르비아 1부 2025-26 {_S25[_t]}위/16팀 (Serbian SuperLiga, 플레이오프·스플릿 뒤 최종 순위)"
for _d, _t in [("2026-09-20", "FK Radnicki Nis"), ("2026-10-10", "FK Radnicki 1923 Kragujevac"), ("2026-10-18", "FK Mladost Lucani"), ("2026-11-29", "FK Novi Pazar")]:
    LAB_D[_d] = f"세르비아 1부 2026-27 {_S26[_t]}위/14팀 (Serbian SuperLiga, 2026년 12월 10일 현재 순위)"
LAB_D.update({"2025-09-24": "스코틀랜드 1부 2025-26 1위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)", "2026-01-22": "스웨덴 1부 2025 6위/16팀 (Allsvenskan)",
    "2026-07-29": "북아일랜드 1부 2026-27 3위/12팀 (NIFL Premiership, 2026년 12월 26일 현재 순위, 리그 수준 추정)",
    "2026-10-28": "세르비아 2부 2026-27 12위/16팀 (Serbian First League, 2026년 12월 16일 현재 순위, 리그 수준 추정)"})
NAME_D = {"2021-04-22": "Tianjin Jinmen Tiger"}
