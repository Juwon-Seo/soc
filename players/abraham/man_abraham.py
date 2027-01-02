# 타미 에이브러햄 — 손으로 정한 값. build_abraham.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("GB1", "GB2", "IT1", "TR1"): return "lg"          # 챔피언십 승격 플레이오프는 리그 비중(기존 선수와 같음)
    if c in ("GBCS", "USC"): return "df"
    if c == "SCI": return "df" if r == "Final" else "dsf"
    if c in ("EFLC", "FAC", "CIT", "TRP"):
        if r == "Final": return "df"
        if r.startswith("Semi"): return "dsf"
        return "dk" if r.startswith(("Quarter", "Sixth")) else "dc"
    if c == "ELQ": return "elq"
    if c == "ECLQ": return "ecq"
    if c == "CL":
        if r.startswith("Group") or r == "리그 페이즈": return "clg"
        return {"last 16": "cl16", "interme": "cl16"}[r[:7]]
    if c == "EL":
        if r.startswith("Group"): return "elg"
        return "elf" if r == "Final" else "elsf" if r.startswith("Semi") else "elk"
    if c == "ECL":
        if r.startswith("조별"): return "ecg"
        return "ecf" if r == "결승" else "ecsf" if r.startswith("준결승") else "eck"
    raise KeyError((c, r))
OPP_NAME = {"FK Krasnodar": "FC Krasnodar", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Zorya Luhansk": "Zorya Lugansk", "Bologna Football Club 1909": "Bologna FC 1909", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg",
            "Associazione Sportiva Roma": "AS Roma", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Football Club Lausanne-Sport": "FC Lausanne-Sport", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara",
            "Barnsley": "Barnsley FC", "Bodø/Glimt": "FK Bodø/Glimt", "Vitesse": "Vitesse Arnhem", "Fenerbahçe": "Fenerbahce", "Viking": "Viking FK"}
NEW_OK = {"Ankara Keçiörengücü"}
SAME = {}
MIN_FIX = {}
MIN_EST = set()
MINUTE_FIX = {}
A_NO = {("2025-08-14", 43): "라시차의 땅볼 패스가 에이브러햄에게 맞고 튀어(sekerek) 트크나즈 앞에 떨어짐(star.com.tr·ahaber.com.tr 같은 통신사 글), Yeni Asır는 건드려 벌어진 공. 의도한 패스로 적은 장면 묘사는 The Journal 한 곳"}
SCORER = {}
TIE = {"2019-05-11": [1, 1, 0, 0, 0, 1], "2020-08-08": [2, 0, 0, 3, 1, 1], "2022-03-17": [2, 1, 1, 0, 0, 1], "2022-04-14": [2, 1, 1, 2, 0, 1], "2022-05-05": [2, 1, 1, 1, 0, 1],
       "2023-03-09": [1, 1, 0, 0, 0, 1], "2023-04-20": [2, 1, 0, 1, 0, 1], "2025-04-02": [1, 1, 0, 0, 0, 1], "2025-07-24": [1, 1, 0, 0, 0, 1], "2025-08-07": [1, 0, 0, 0, 0, 1], "2025-08-14": [2, 1, 4, 1, 0, 1], "2026-04-16": [2, 1, 3, 1, 0, 1]}
TIE_L2 = {"2019-05-11": [0, 1, 1], "2023-03-09": [0, 0, 0], "2025-04-02": [3, 0, 0], "2025-07-24": [0, 2, 0], "2025-08-07": [3, 2, 0]}
FIN_FIX = {}
LAB_D = {}
# 이미 수록된 같은 시즌 튀르키예 2부 라벨 형식을 따름
# 순위 도구(league_rank_apply.py) 값(league_points_add.json의 승점 표 연결 뒤)
MAN_ELO = {"2017-08-22": 1299, "2019-01-01": 1518, "2025-08-07": 1379, "2025-08-14": 1379, "2026-01-15": 1264}
