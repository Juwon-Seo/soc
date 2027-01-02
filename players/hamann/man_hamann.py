# 디트마어 하만 — 손으로 정한 값. build_hamann.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "GB1", "GB3"): return "lg"
    if c in ("DSC", "GBCS", "USC"): return "df"
    if c in ("LP", "DFB", "CGB", "FAC"):
        return "df" if r == "결승" else "dsf" if r.startswith("준결승") else "dk" if "8강" in r else "dc"
    if c == "KLUB": return "cwc"
    if c == "CL":
        if r.startswith("예선"): return "clq"
        if "조별리그" in r: return "clg"
        return "cl16" if r.startswith("16강") else "clk" if r.startswith("8강") else "clsf" if r.startswith("준결승") else "clf"
    if c == "UEFA":
        if r.startswith(("예선", "1라운드")): return "elq"
        if "조별리그" in r: return "elg"
        return "elf" if r.startswith("결승") else "elsf" if r.startswith("준결승") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2004-03-03": [2, 0, 2, 0, 1, 1], "2004-08-10": [1, 0, 0, 0, 1, 1], "2005-02-22": [1, 1, 0, 0, 1, 1], "2005-07-19": [2, 0, 3, 0, 1, 1], "2008-07-17": [1, 0, 0, 0, 1, 1]}
OPP_NAME = {
    "1. FC Dynamo Dresden": "SG Dynamo Dresden", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Köln": "1.FC Köln", "1. FC Nürnberg": "1.FC Nuremberg", "Alaves": "Deportivo Alavés", "Anderlecht": "RSC Anderlecht",
    "Arsenal": "Arsenal FC", "Auxerre": "AJ Auxerre", "Barcelona": "FC Barcelona", "Bayer Leverkusen": "Bayer 04 Leverkusen", "Bayern Munich": "FC Bayern Munich", "Benfica": "SL Benfica", "Benfica Lissabon": "SL Benfica",
    "Beşiktaş Istanbul": "Beşiktaş JK", "Blackpool": "Blackpool FC", "Boavista": "Boavista FC", "Brighton & Hove Albion": "Brighton & Hove Albion", "Celtic": "Celtic FC", "Chelsea": "Chelsea FC", "Chesterfield": "Chesterfield FC",
    "Deportivo La Coruna": "Deportivo de La Coruña", "Dynamo Kiev": "Dynamo Kyiv", "Dynamo Kiew": "Dynamo Kyiv", "Everton": "Everton FC", "FC Basel": "FC Basel 1893", "FC Bayer 05 Uerdingen": "Bayer 05 Uerdingen", "FC Valencia": "Valencia CF",
    "Fulham": "Fulham FC", "Girondins Bordeaux": "FC Girondins Bordeaux", "Haka": "FC Haka", "Hansa Rostock": "FC Hansa Rostock", "Liverpool": "Liverpool FC", "Lokomotive Moskau": "Lokomotiv Moskau",
    "Marseille": "Olympique Marseille", "Middlesbrough": "Middlesbrough FC", "Olympiacos": "Olympiacos Piraeus", "Portsmouth": "Portsmouth FC", "Raith Rovers": "Raith Rovers FC", "Reading": "Reading FC", "Real Betis": "Real Betis Balompié",
    "Roma": "AS Roma", "Slovan Liberec": "FC Slovan Liberec", "Southampton": "Southampton FC", "Spartak Moskau": "Spartak Moscow", "Sunderland": "Sunderland AFC", "TSV 1860 München": "TSV 1860 Munich", "Valencia": "Valencia CF", "Walsall": "Walsall FC",
    "Watford": "Watford FC", "Werder Bremen": "SV Werder Bremen", "Wimbledon": "Wimbledon FC", "Wolverhampton": "Wolverhampton Wanderers",
}
ADD_GAMES = []
MIN_EST = set()
# 교체 분이 갈리는 경기: 교체 상대인 동료 자료, 또는 세 출처 중 두 곳이 같은 쪽
MIN_FIX = {"2002-05-08": 81, "2002-08-11": 67, "2004-11-20": 56, "2005-05-03": 73, "2005-05-08": 68, "2005-08-02": 75, "2005-08-10": 25, "2006-01-02": 64}
MINUTE_FIX = {("2001-08-18", "78"): "77", ("2004-08-10", "23"): "22"}   # 득점자(오언·제라드) 자료와 같은 분
SCORE_FIX = {("2000-11-26", 78): (0, 2)}   # 1-2 패: 솔라노 4분, 다이어 70분, 헤스키 78분
A_NO = {"1999-02-06": "당시 신문 글 한 곳만 하만의 연결로 적음. 리즈 팬들의 경기 글은 리즈 수비수의 태클에 맞은 공이 솔라노에게 갔다고 적고, 프리미어리그 기록(StatMuse)도 도움 없음",
        "2005-07-19": "리버풀 기록 사이트 한 곳만 도움, 저장된 경기 기록은 도움 없음, UEFA 기사는 제라드 개인 기량"}
ADD_ASSISTS, ADD_GOALS = [], []
SCORER = {}
LAB_D = {"2008-07-17": "페로 제도 1부 2008 1위/10팀 (Formuladeildin)"}
# 순위 도구(league_rank_apply.py)가 정한 값
MAN_ELO = {"2008-07-17": 1405}
