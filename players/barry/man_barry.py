# 가레스 배리 — 손으로 정한 값. build_barry.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "GB2"): return "lg"
    if c in ("FAC", "EFLC"):
        if r.startswith(("준결승", "Semi")): return "dsf"
        if r in ("결승", "Final"): return "df"
        return "dk" if r.startswith(("8강", "Sixth Round")) else "dc"
    if c == "GBCS": return "df"
    if c in ("UIC", "ELQ"): return "elq"                      # 인터토토컵·유로파리그 예선
    if c == "UEFA":
        if r.startswith(("예선", "1라운드")): return "elq"
        return "elg" if r.startswith("조별") else "elk"
    if c == "EL": return "elg" if r.startswith(("조별", "Group")) else "elk"
    if c == "CL": return "clg"
    raise KeyError((c, r))
SKIP = {"2018-11-13"}      # 웨스트브롬 21세 이하 팀의 풋볼리그 트로피 경기(1군 기록 아님)
OPP_NAME = {"Strömsgodset IF": "Strømsgodset IF", "Chester City (- 2010)": "Chester City", "FK Marila Pribram (Dukla Pribram)": "FK Marila Pribram",
            "NK Slaven Belupo": "Slaven Belupo Koprivnica", "Politehnica Timisoara (- 2012)": "Politehnica Timisoara", "FK Krasnodar": "FC Krasnodar"}
SCORER = {"Edin Džeko": "Edin Dzeko"}
# 뺀 도움(수집 자료의 도움·도움 후보 가운데)
A_NO = {
    ("2003-01-28", 90): "사무엘의 크로스(장면을 적은 Irish Examiner). 세 출처가 모두 다름",
    ("2007-10-01", 22): "코너킥을 골키퍼가 떨어뜨린 공",
    ("2009-04-12", 33): "배리가 건드린 뒤 아그본라호르가 한 번 더 건드림(Irish Times·MLSsoccer.com, 기록 자료 세 곳도 아그본라호르)",
    ("2010-03-14", 91): "코너킥이 흘러나와 떨어진 공",
    ("2012-11-28", 69): "배리 슛을 골키퍼가 흘린 공",
    ("2013-11-30", 49): "공을 제대로 잡지 못해 흐른 공",
    ("2015-02-19", 39): "크로스가 상대 선수에 맞고 굴절",
    ("2015-12-07", 81): "데울로페우의 크로스가 다리에 스침",
    ("2018-12-26", 69): "한 출처뿐(2014년 8월 이후), 경기 보고 두 곳에 배리 언급 없음",
}
# 시각을 고친 골
MIN_FIX = {("2004-04-24", 45): "45+1"}      # 전반 추가시간(soccer-europe), 몇 분째인지는 추정
TIE = {"2000-08-02": [2, 1, 0, 1, 1, 1], "2008-08-14": [1, 0, 0, 0, 1, 1], "2008-09-18": [1, 0, 0, 0, 1, 1], "2015-02-19": [1, 0, 0, 0, 1, 1], "2016-01-06": [1, 1, 0, 0, 1, 1]}
TIE_L2 = {"2008-08-14": [1, 1, 0], "2008-09-18": [1, 1, 0], "2015-02-19": [3, 1, 0], "2016-01-06": [1, 3, 0]}
LAB_X = {"2008-09-18": " (A Group)", "2002-11-06": " (Division Three, 리그 수준 추정)", "2005-09-20": " (Football League Two, 리그 수준 추정)", "2007-08-28": " (Football League Two, 리그 수준 추정)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2007-08-28": 1158, "2008-09-18": 1483, "2018-12-14": 1673}
