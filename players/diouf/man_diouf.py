# 엘하지 디우프 — 손으로 정한 값. build_diouf.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "GB1", "GB2", "SC1"): return "lg"
    if c == "GBCS": return "df"
    if c in ("CDF", "CDL", "CGB", "FAC", "SFA", "SLC"):
        return "df" if r == "결승" else "dsf" if r.startswith("준결승") else "dk" if r.startswith("8강") else "dc"
    if c == "UIC": return "elq"           # 인터토토컵(기존 선수 유벤투스 1999-08 자료와 같음)
    if c == "CL" and "조별리그" in r: return "clg"
    if c in ("UEFA", "EL"):
        if r.startswith("1라운드"): return "elq"
        return "elg" if "조별리그" in r else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1999-07-17": [1, 0, 0, 0, 1, 1], "1999-08-24": [2, 1, 0, 2, 1, 1], "2003-01-21": [2, 1, 1, 2, 1, 1], "2005-09-15": [1, 1, 0, 0, 1, 1], "2008-02-14": [1, 1, 0, 0, 1, 1], "2011-02-24": [2, 0, 1, 1, 1, 1]}
OPP_NAME = {"AS Monaco FC": "AS Monaco", "Besiktas JK": "Beşiktaş JK", "Dundee United": "Dundee United FC", "FK Austria Wien": "Austria Vienna", "Hamilton Academical": "Hamilton Academical FC", "Heart of Midlothian": "Heart of Midlothian FC",
    "Les Herbiers": "Vendée Les Herbiers Football", "Olimpija Ljubljana": "NK Olimpija Ljubljana", "Paris Saint-Germain FC": "Paris Saint-Germain", "Toulouse FC": "FC Toulouse", "Wolverhampton": "Wolverhampton Wanderers"}
ADD_GAMES = [("1999-04-17", "CDL", "준결승", "A", "FC Sochaux-Montbéliard", "RC Lens", 0, 2, 120)]   # madeinlens.com 명단: 선발, 교체 없음, 연장
MIN_EST = {"2001-01-20"}
MIN_FIX = {"1999-07-28": 71}    # deux-zero.com 교체 71분(7.17·7.24는 교체 없음 = 90분)
MINUTE_FIX = {("2003-03-08", "43"): "44", ("2007-04-07", "44"): "43"}   # 오언·아넬카 자료와 같은 분
SCORE_FIX = {}
PK_NO = {"2001-01-07"}    # 막힌 뒤 본인이 다시 넣음
A_YES = {("2008-08-27", 86), ("2006-12-26", 57)}
A_NO = {
    ("2001-04-07", 15): "바스티아 수비 실수로 흐른 공을 푸에르테스가 넣음. 도움 근거 없음(StatMuse 숫자는 PK 칸)",
    ("2001-08-26", 60): "사코의 첫 슛이 막힌 뒤 본인이 다시 넣음",
    ("2001-11-28", 44): "모레이라 단독 골. 도움 근거 없음(StatMuse 숫자는 PK 칸)",
    ("2003-02-08", 74): "디우프가 몸싸움하다 흘러나온 공을 리세가 넣음(lfchistory 게재 신문 글)",
    ("2005-05-15", 61): "저장된 경기 기록의 도움은 지아나코풀로스, StatMuse 디우프 도움 0",
    ("2007-09-01", 55): "수비수가 걷어내려다 만 공",
    ("2009-04-04", 89): "골키퍼가 코너킥을 처리하지 못한 뒤 혼전, StatMuse 도움 0",
    ("2010-12-28", 3): "페데르센의 패스",
    ("2011-02-06", 3): "코너킥이 걷어내진 뒤의 중거리 슛",
    ("2011-04-30", 90): "마더웰 구단 경기 중계·보고에 도움자 이름이 없음",
    ("2012-02-18", 54): "디우프의 패스라고 적은 문서를 직접 확인하지 못함(팬 글은 good work라고만 적음)",
    ("2012-03-10", 73): "질레트를 거친 공",
    ("2012-09-25", 70): "디우프가 내준 공을 퓨가 슛, 오스틴 맞고 들어감",
    ("2012-12-15", 19): "디우프 코너킥 → 리스의 헤더 → 토머스",
}
ADD_ASSISTS, ADD_GOALS = [], []
SCORER = {"Yoann Bucher": "Matthieu Bucher"}
LAB_D = {"1999-07-17": "오스트리아 분데스리가 1999-00 10위/10팀", "2000-02-12": "프랑스 5부 1999-00 10위/16팀 (CFA 2 Groupe F, 29경기까지의 순위, 리그 수준 추정)", "2001-12-14": "프랑스 4부 2001-02 2위/18팀 (CFA Groupe A, 리그 수준 추정)",
    "2011-04-02": "스코틀랜드 1부 2010-11 4위/12팀 (Scottish Premier League, 스플릿 뒤 최종 순위)", "2012-08-28": "잉글랜드 4부 2012-13 9위/24팀 (Football League Two, 리그 수준 추정)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"1999-07-17": 1244, "2000-02-12": 955, "2001-12-14": 1141, "2002-12-04": 1557, "2008-08-27": 1520, "2011-04-02": 1419, "2012-08-28": 1202, "2012-12-15": 1500}
