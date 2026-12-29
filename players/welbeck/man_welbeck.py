# 대니 웰벡 — 손으로 정한 값. build_welbeck.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("GB1", "GB2"): return "lg"
    if c == "GBCS": return "df"
    if c in ("FAC", "CGB"):
        if r in ("결승", "final"): return "df"
        if "준결승" in r or "semi" in r: return "dsf"
        if "8강" in r or "quarter" in r or r.startswith(("sixth", "6th")): return "dk"
        return "dc"
    if c == "CL":
        if "조 " in r or "group" in r: return "clg"
        return "cl16" if "last 16" in r else {"quarter": "clk", "semi": "clsf"}[r.split("-")[0]]
    if c == "EL":
        if "group" in r: return "elg"
        return "elsf" if "semi" in r else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    r = g["round"].lower()
    return 0 if comp in ("lg", "clg", "elg") or "차전" in r or "leg" in r else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2009-01-20": [2, 1, 0, 1, 1, 1], "2012-03-15": [2, 0, 2, 3, 1, 1], "2013-02-13": [1, 0, 0, 0, 1, 1], "2014-01-22": [2, 1, 1, 2, 1, 1],
       "2018-03-15": [2, 1, 2, 0, 1, 1], "2018-04-12": [2, 0, 4, 1, 1, 1], "2024-03-14": [2, 1, 0, 4, 0, 1]}
SKIP_GAMES = set()
OPP_NAME = {"Besiktas JK": "Beşiktaş JK", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "PFK CSKA Moskva": "CSKA Moscow", "Athlitiki Enosi Konstantinoupoleos": "AEK Athens", "Associazione Sportiva Roma": "AS Roma"}
MIN_FIX = {}
MINUTE_FIX = {}
SCORE_FIX = {}
FIN_FIX = {"2013-02-13": [1, 1, 0, 1, 2, 0], "2014-01-22": [2, 1, -1]}   # 1차전 + 2차전 결과, 승부차기 패
ADD_ASSISTS = []
ADD_CAND = []
A_YES = {("2012-11-24", 64), ("2014-01-22", 37), ("2017-05-21", 8)}
A_NO = {
    ("2013-12-26", 26): "웰벡과 상대 수비수 데이비스를 거쳐 돌아온 공(NBC는 데이비스의 걷어내기 실패로 적음)",
    ("2017-04-23", 101): "웰벡은 헛쳤고 코시엘니가 머리로 떨군 공을 산체스가 넣음(포포투·FA)",
    ("2019-09-24", 79): "웰벡이 이어 줬다는 글은 스카이스포츠 검색 요약뿐, 스완지 구단 글은 데울로페우의 공을 바로 넣은 것으로 적음",
    ("2024-09-18", 85): "웰벡의 슛을 골키퍼가 쳐낸 공",
}
SCORER = {}
LAB_D = {"2026-08-27": "잉글랜드 3부 2026-27 4위/24팀 (EFL League One, 2026년 12월 26일 현재 순위, 리그 수준 추정)"}
MAN_ELO = {("Luton Town", "2026-27"): 1448}   # 순위 도구가 정한 값
