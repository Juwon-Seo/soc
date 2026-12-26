# 마르코스 아쿠냐 — 손으로 정한 값. build_acuna.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"ARG1", "ARG2", "PO1", "ES1"}
def comp_of(g):
    c, r = g["comp"], g["round"]; q = r.lower()
    if c == "ARG1" and ("강" in r or "결승" in r): return "dsf" if "준결승" in r else "dk" if "8강" in r else "dc" if "16강" in r else "df"   # 아르헨티나 1부 플레이오프(다른 선수 자료와 같음)
    if c in LEAGUE: return "lg"
    if c in ("ARGC", "POPO", "POCP", "CDR"): return "dsf" if "준결승" in r or "semi" in q else "df" if "결승" in r or q == "final" else "dk" if "8강" in r or "quarter" in q else "dc"
    if c in ("ARGB", "ARGT", "POSU", "USC"): return "df"
    if c == "LIB": return "libsf" if "준결승" in r else "libk" if "8강" in r else "lib"
    if c == "CSA": return "csa"   # 16강까지
    if c == "CLQ": return "clq"
    if c == "CL": return "cl16" if "16" in q else "clg"
    if c == "EL": return "elsf" if "semi" in q else "elk" if "quarter" in q or "16" in q or "intermediate" in q else "elg"
    return {"KLUB": "cwc"}[c]
# 2015년 리베르타도레스 진출 플레이오프(리기야) 세 경기: 다른 선수 자료와 같이 국내컵 비중
COMP_D = {"2015-11-20": "dc", "2015-11-29": "dc", "2015-12-06": "dc"}
EXTRA_EVENTS = []
EXTRA_RANKS = {}
OPP_NAME = {"Chacarita Juniors": "CA Chacarita Juniors", "Tiro Federal (Rosario)": "CA Tiro Federal Argentino (Rosario)", "Gimnasia y Esgrima (Jujuy)": "Club Atlético Gimnasia y Esgrima (Jujuy)",
            "Sportivo Desamparados": "CS Desamparados (San Juan)", "Crucero del Norte": "CM Crucero del Norte", "CA Sarmiento (Junín)": "CA Sarmiento (Junin)", "CA Villa San Carlos": "Villa San Carlos",
            "CS Sportivo Belgrano": "Sportivo Belgrano (San Francisco)", "San Martín (San Juan)": "CA San Martín (San Juan)", "San Martín (Tucumán)": "Club Atlético San Martín (Tucumán)", "CA Tigre": "Club Atlético Tigre",
            "CA Belgrano": "Club Atlético Belgrano", "CA Independiente (Neuquén)": "CA Independiente de Neuquen", "Arsenal FC (Sarandí)": "Arsenal de Sarandí", "Club Gimnasia y Tiro (Salta)": "Club de Gimnasia y Tiro",
            "Deportivo Riestra": "Club Deportivo Riestra", "CD Cova da Piedade": "CD Cova Piedade", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Rosenborg Ballklub": "Rosenborg BK", "FK Krasnodar": "FC Krasnodar",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Portimonense SC": "Portimonense SAD", "Sporting Cristal": "Club Sporting Cristal", "Club Universitario de Deportes": "Universitario de Deportes",
            "Guillermo Brown (Puerto Madryn)": "Club Social y Atlético Guillermo Brown"}
SCORER = {"Israel Coll": "Israel Coll", "J. Correa": "Jorge Correa"}
# 기사로 확인한 분: 2014-09-18 후반 8분 교체 투입(La Gaceta). 2011-10-28(Página 12)·2012-04-22(La Gaceta)은 교체 명단에 없어 90분 확인
MIN = {"2014-09-18": 37}
MIN_EST = {"2012-09-22"}   # 퇴장 48분은 검색 요약에서만 본 값
MIN_OK = {"2014-09-18", "2011-10-28", "2012-04-22"}
MINUTE_FIX = {("2016-11-19", "39"): "38", ("2021-03-06", "91"): "90", ("2014-09-28", "91"): "90+1", ("2018-01-07", "91"): "90+1", ("2017-08-23", "59"): "60",   # 60분은 다른 선수 자료와 같은 값
              ("2011-10-08", ""): "45"}   # 시각을 적은 자료가 없어 경기 가운데로 추정
A_NO = {("2019-11-28", 64): "PK 유도", ("2015-09-30", 29): "골키퍼 굴절", ("2015-11-29", 37): "기사 두 곳은 로메로가 머리로 넘긴 공"}
RANK_OK = {"2016-03-21", "2016-05-25"}   # 2016년 라파엘라는 조별 15위/15팀, 히므나시아 이 티로는 기존 자료의 15위/25팀
KO1 = set()
KO0 = {"2017-12-20", "2017-12-29"}   # 타사 다 리가 조별 리그
TIE = {"2015-11-29": [1, 0, 0, 0, 0, 0], "2015-12-06": [2, 1, 2, 0, 0, 0], "2016-02-03": [1, 0, 0, 0, 1, 0], "2017-06-29": [1, 1, 0, 0, 1, 0], "2017-08-23": [2, 0, 0, 0, 1, 1], "2018-02-15": [1, 0, 0, 0, 1, 1],
       "2020-02-20": [1, 1, 0, 0, 1, 1], "2020-02-27": [2, 0, 3, 1, 1, 1], "2022-03-10": [1, 1, 0, 0, 0, 1], "2024-09-17": [1, 0, 0, 0, 0, 0]}
FIN_X = {"2015-11-29": [0, 1, 2, 0], "2016-02-03": [0, 1, 0, 0], "2017-06-29": [0, 3, 2, 0], "2018-02-15": [0, 3, 3, 0], "2019-01-23": [1], "2020-02-20": [0, 1, 4, 0], "2022-03-10": [0, 0, 2, 0], "2023-08-16": [-1], "2024-09-17": [0, 1, 0, 0], "2026-05-10": [1]}
LAB_NAME = {}
LAB_FMT = {}
MAN_ELO = {
    "2016-02-03": (1576, "리가MX 2015-16 누적 10위/18팀"),   # Puebla (기존 값)
    "2016-03-21": (1520, "아르헨티나 1부 2016 15위/15팀 (Primera División Zone 2)"),   # Rafaela (기존 값)
    "2012-09-16": (1480, "아르헨티나 2부 2012-13 11위/20팀"),   # Douglas Haig
    "2012-10-21": (1455, "아르헨티나 2부 2012-13 16위/20팀"),   # Aldosivi
    "2013-05-10": (1434, "아르헨티나 2부 2012-13 19위/20팀"),   # Deportivo Merlo
    "2013-05-20": (1527, "아르헨티나 2부 2012-13 5위/20팀"),   # Sarmiento
    "2013-05-26": (1468, "아르헨티나 2부 2012-13 14위/20팀"),   # Boca Unidos
    "2013-05-31": (1504, "아르헨티나 2부 2012-13 8위/20팀"),   # Huracán
    "2013-08-18": (1526, "아르헨티나 2부 2013-14 5위/22팀 (Primera B Nacional)"),   # Atlético Tucumán
    "2013-11-18": (1578, "아르헨티나 2부 2013-14 2위/22팀 (Primera B Nacional)"),   # Defensa y Justicia
    "2014-03-19": (1476, "아르헨티나 2부 2013-14 12위/22팀 (Primera B Nacional)"),   # Sarmiento
    "2014-03-24": (1434, "아르헨티나 2부 2013-14 20위/22팀 (Primera B Nacional)"),   # Talleres
    "2014-05-19": (1578, "아르헨티나 2부 2013-14 2위/22팀 (Primera B Nacional)"),   # Defensa y Justicia
    "2014-07-27": (1535, "아르헨티나 2부 2014 A조 2위/11팀 (추정)"),   # San Martín SJ
    "2014-09-28": (1682, "아르헨티나 1부 트란시시온 2014 10위/20팀"),   # Belgrano
    "2015-03-01": (1623, "아르헨티나 1부 2015 25위/30팀"),   # Temperley
    "2015-03-06": (1585, "아르헨티나 1부 2015 29위/30팀"),   # Rafaela
    "2015-04-11": (1626, "아르헨티나 1부 2015 23위/30팀"),   # Huracán
    "2015-05-31": (1667, "아르헨티나 1부 2015 15위/30팀"),   # Aldosivi
    "2015-10-18": (1782, "아르헨티나 1부 2015 1위/30팀"),   # Boca Juniors
    "2015-11-20": (1717, "아르헨티나 1부 2015 7위/30팀"),   # Estudiantes
    "2016-08-27": (1658, "아르헨티나 1부 2016-17 15위/30팀"),   # Talleres
    "2016-09-18": (1686, "아르헨티나 1부 2016-17 10위/30팀"),   # Defensa y Justicia
    "2016-09-24": (1624, "아르헨티나 1부 2016-17 19위/30팀"),   # Vélez Sarsfield
    "2016-10-29": (1724, "아르헨티나 1부 2016-17 3위/30팀"),   # Estudiantes
    "2017-06-25": (1703, "아르헨티나 1부 2016-17 5위/30팀"),   # Banfield
    "2017-06-29": (1694, "콜롬비아 1부 2017 2위/20팀 (Torneo Apertura 2017 1단계, 경기 날짜 직전에 끝난 단계 순위)"),   # Medellín
    "2017-12-20": (1369, "포르투갈 2부 2017-18 17위/20팀 (추정)"),   # União da Madeira
    "2025-03-29": (1738, "아르헨티나 1부 아페르투라 2025 통합 1위/30팀 (추정)"),   # Rosario Central
    "2025-05-12": (1660, "아르헨티나 1부 아페르투라 2025 통합 11위/30팀 (추정)"),   # Barracas Central
    "2026-05-10": (1627, "아르헨티나 1부 아페르투라 2026 14위/30팀"),   # San Lorenzo
    "2026-10-10": (1551, "아르헨티나 1부 클라우수라 2026 30위/30팀 (두 조 통합 순위, 조별 단계 종료 뒤)"),   # Estudiantes RC
}
