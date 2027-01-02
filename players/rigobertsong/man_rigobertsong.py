# 리고베르 송 — 손으로 정한 값. build_rigobertsong.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "IT1", "GB1", "L1", "TR1"): return "lg"
    if c == "TRSC": return "df"
    if c in ("FRL", "FRC", "CGB", "FAC", "TRC", "DFB"):
        if "준결승" in r or r == "Halbfinale": return "dsf"
        if "결승" in r: return "df"
        return "dk" if "8강" in r else "dc"
    if c == "CL": return "clq" if r.startswith("Third qualifying") else "clg"
    if c == "EL":
        if r.startswith(("First round", "Qualifying round", "Second qualifying", "Play-Offs")): return "elq"
        return "elg" if r.startswith("Group stage") else "elk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식(튀르키예컵 조별 포함)·두 경기 합산 0
    return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE or "차전" in g["round"] or "조별" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"1996-09-24": [2, 1, 0, 0, 1, 1], "2002-12-12": [2, 1, 0, 3, 1, 1], "2006-08-09": [1, 1, 0, 0, 1, 1], "2009-08-20": [1, 1, 0, 0, 1, 1]}
OPP_NAME = {"Mouscron": "Excelsior Mouscron", "Le Mans UC 72": "Le Mans Union Club 72", "1. FC Nürnberg": "1.FC Nuremberg", "Beauvais": "AS Beauvais Oise", "Cementarnica": "Cementarnica Skopje",
            "Çaykur Rizespor": "Caykur Rizespor", "Diyarbakırspor": "Diyarbakirspor", "Gençlerbirliği": "Genclerbirligi Ankara", "Tromsø": "Tromsø IL", "Mersin İdman Yurdu": "Mersin Idmanyurdu",
            "Kasımpaşa": "Kasimpasa", "KARDEMİR D.Ç. KARABÜKSPOR": "Kardemir Karabükspor"}
# 르망전(프랑스컵 64강): 승부차기 명단으로 출전 확인, 선발·교체 기록 없음 → 연장 포함 120분 추정
ADD_GAMES = [("1998-01-17", "FRC", "프랑스컵 64강", "A", "Metz", "Le Mans UC 72", 1, 1, 120)]
MIN_EST = {"1998-01-17"}
MIN_FIX = {"1999-05-08": 45, "1994-11-19": 45, "1998-09-26": 45, "2004-10-17": 45}   # 하프타임 교체(원자료 44·46)는 기존 선수처럼 45분
MINUTE_FIX, A_NO = {}, {}
FIN2 = {"2006-08-09": [0, 1, 1, 0], "2009-08-20": [0, 1, 0, 0]}   # 합산 1차전: 승부차기, 2차전 우리·상대·승부차기
ADD_ASSISTS, ADD_GOALS = [], []
SCORER, LAB_D = {}, {}
# 순위 도구(league_rank_apply.py)가 정한 값. league_points_add.json의 팀 연결을 넣은 뒤의 값
MAN_ELO = {"2005-02-04": 1474, "2005-05-28": 1513}
