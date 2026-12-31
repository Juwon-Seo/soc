# 스티븐 아피아 — 손으로 정한 값. build_appiah.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("IT1", "TR1", "SER1", "ITPO"): return "lg"      # ITPO = 1999년 UEFA컵 출전권 결정전(인자기·앙리·다비즈 자료와 같게)
    if c == "CIT":
        if r.startswith("준결승"): return "dsf"
        if r.startswith("결승"): return "df"
        return "dk" if r.startswith("8강") else "dc"
    if c == "TRP": return {"Final": "df", "Yarı Final": "dsf", "Çeyrek Final": "dk", "Grup Eleme": "dc"}[r]
    if c == "SCI": return "df"
    if c == "UEFA": return "elq" if r.startswith("1라운드") else "elg" if r.startswith("조별") else "elk"
    if c == "CLQ": return "clq"
    if c == "CL":
        for k, v in (("조별", "clg"), ("16강", "cl16"), ("8강", "clk")):
            if k in r: return v
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or g["date"] in TIE or g["round"] == "Grup Eleme" else 1
# 두 경기 합산(골·도움이 있는 경기): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1998-09-09": [1, 0, 0, 0, 1, 1], "1998-09-23": [2, 1, 2, 2, 1, 1], "1998-12-01": [1, 1, 0, 0, 1, 1], "2000-09-28": [2, 1, 2, 0, 1, 1], "2000-11-23": [1, 1, 0, 0, 1, 1],
       "2000-11-29": [1, 1, 0, 0, 1, 1], "2003-12-18": [2, 1, 2, 1, 1, 1], "2006-03-08": [1, 1, 0, 0, 1, 1], "2006-03-22": [2, 0, 2, 1, 1, 1], "2006-07-26": [1, 1, 0, 0, 1, 1], "2006-08-23": [2, 1, 1, 3, 1, 1]}
FIN_FIX = {}
NOT_GOAL = set()
DATE_FIX = {}
RANKS_DATE = {}
OPP_NAME = {"SSC Bari": "AS Bari", "Piacenza Calcio": "Piacenza FC", "Radnički 1923 Kragujevac": "FK Radnicki 1923 Kragujevac", "Salernitana": "US Salernitana 1919"}
MIN_FIX = {}
MIN_EST = {"1998-09-09", "1998-09-23", "1998-10-28", "1998-11-11", "2010-10-27", "2012-05-20"}
MINUTE_FIX = {}
YES = set()
ADD_ASSISTS = [("2007-03-04", "Sivasspor", "67", "1", "2", "Mehmet Yozgatlı"), ("2006-04-09", "Sivasspor", "39", "1", "0", "Alex"),
               ("2000-11-29", "Inter Milan", "34", "2", "0", "Johnnier Montaño")]   # inter.it match_center/2927
SCORE_FIX = {("2012-05-20", "15"): ("0", "1")}   # 밀루노비치 11분 0-1 뒤 아피아 15분 1-1(mondo.rs)
# raw에 없던 경기: 공식 선발 명단(blitzquotidiano)으로 확인, 교체 기록이 없어 90분 추정
ADD_GAMES = [{"date": "2010-10-27", "season": "2010", "comp": "CIT", "round": "3라운드", "ha": "H", "team": "AC Cesena", "opp": "Novara Calcio 1908", "gf": "1", "ga": "3", "min": "", "goals": "0"},
    # 우디네세 구단 글(코파 6경기)과 위키 시즌표(1998-99 코파 6경기) = 구단이 그 시즌 치른 코파 6경기 전부. 분은 90분 추정
    {"date": "1998-10-28", "season": "1998", "comp": "CIT", "round": "16강 1차전", "ha": "H", "team": "Udinese Calcio", "opp": "Vicenza Calcio", "gf": "0", "ga": "0", "min": "", "goals": "0"},
    {"date": "1998-11-11", "season": "1998", "comp": "CIT", "round": "16강 2차전", "ha": "A", "team": "Udinese Calcio", "opp": "Vicenza Calcio", "gf": "1", "ga": "0", "min": "", "goals": "0"}]
A_NO = {("2006-04-09", 39): "상대 발밑 공을 건드려 알렉스 앞에 남음, 한 곳뿐이고 마지막 접촉이 분명하지 않음",
        ("1998-04-11", 59): "우디네세 구단 글이 비어호프의 두 골을 문전으로 흐른 공(palle vaganti)을 차 넣은 골로 적음, 도움은 한 곳뿐"}
SCORER = {}
LAB_D = {}
MAN_ELO = {"1998-09-09": 1186, "1998-09-23": 1186, "2005-11-06": 1500, "2006-04-09": 1500, "2006-12-08": 1498, "2007-11-11": 1606}   # tools/league_rank_apply.py 값(league_points_add.json 반영 뒤)
