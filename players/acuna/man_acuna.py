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
# 추가 조사(2026-12-26)에서 찾은 페로 도움 두 개. 근거는 judgments.md 7절
_xe = lambda d, opp, mi, gf, ga, sc, desc, fin, url: dict.fromkeys('date comp team opp type minute min_capped minute_fixed minute_note gf_before ga_before score_ok same_minute pk_word scorer assister description final game_id flags source1 source1_url source2 source2_url source3 source3_url'.split(), "") | {"date": d, "comp": "ARG2", "team": "Club Ferro Carril Oeste", "opp": opp, "type": "assist", "minute": mi, "minute_fixed": mi, "min_capped": "0",
    "gf_before": gf, "ga_before": ga, "same_minute": "0", "pk_word": "0", "scorer": sc, "assister": "Marcos Acuña", "description": desc, "final": fin, "source1": "soloascenso.com.ar", "source1_url": url}
EXTRA_EVENTS = [_xe("2011-11-21", "Sportivo Desamparados", "59", "0", "0", "Schunke", "프리킥 → 헤더", "1-0", "https://www.soloascenso.com.ar/notas/ferro-carril-oeste/esta-vez-no-lo-dejo-pasar/42725"),
                _xe("2012-04-06", "CA Huracán", "49", "0", "1", "Miranda", "코너킥 → 헤더", "1-1", "https://www.soloascenso.com.ar/notas/huracan/se-quedo-sin-aire/46147")]
EXTRA_RANKS = {("2011-11-21", "Sportivo Desamparados"): ("아르헨티나 2부 2011-12", "17/20"), ("2012-04-06", "CA Huracán"): ("아르헨티나 2부 2011-12", "12/20")}
OPP_NAME = {"Chacarita Juniors": "CA Chacarita Juniors", "Tiro Federal (Rosario)": "CA Tiro Federal Argentino (Rosario)", "Gimnasia y Esgrima (Jujuy)": "Club Atlético Gimnasia y Esgrima (Jujuy)",
            "Sportivo Desamparados": "CS Desamparados (San Juan)", "Crucero del Norte": "CM Crucero del Norte", "CA Sarmiento (Junín)": "CA Sarmiento (Junin)", "CA Villa San Carlos": "Villa San Carlos",
            "CS Sportivo Belgrano": "Sportivo Belgrano (San Francisco)", "San Martín (San Juan)": "CA San Martín (San Juan)", "San Martín (Tucumán)": "Club Atlético San Martín (Tucumán)", "CA Tigre": "Club Atlético Tigre",
            "CA Belgrano": "Club Atlético Belgrano", "CA Independiente (Neuquén)": "CA Independiente de Neuquen", "Arsenal FC (Sarandí)": "Arsenal de Sarandí", "Club Gimnasia y Tiro (Salta)": "Club de Gimnasia y Tiro",
            "Deportivo Riestra": "Club Deportivo Riestra", "CD Cova da Piedade": "CD Cova Piedade", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Rosenborg Ballklub": "Rosenborg BK", "FK Krasnodar": "FC Krasnodar",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Portimonense SC": "Portimonense SAD", "Sporting Cristal": "Club Sporting Cristal", "Club Universitario de Deportes": "Universitario de Deportes",
            "Guillermo Brown (Puerto Madryn)": "Club Social y Atlético Guillermo Brown"}
SCORER = {"Israel Coll": "Israel Coll", "J. Correa": "Jorge Correa"}
# 기사로 확인한 분: 2014-09-18 후반 8분 교체 투입(La Gaceta). 2011-10-28(Página 12)·2012-04-22(La Gaceta)은 교체 명단에 없어 90분 확인
# 2012-03-02(전반 뒤 교체 투입)·2012-05-05(후반 시작 때 교체 투입)은 45분. 나머지 추가 확인 경기는 신테시스 교체 명단에 없어 90분(judgments.md 7절)
MIN = {"2014-09-18": 37, "2012-03-02": 45, "2012-05-05": 45}
MIN_EST = {"2012-09-22", "2013-03-30"}   # 퇴장 48분은 검색 요약에서만 본 값(기사는 후반 이른 시간이라고만). 2013-03-30은 코레아와 교체됐지만 시각 미확인
MIN_OK = {"2014-09-18", "2011-10-28", "2012-04-22", "2011-05-22", "2011-10-08", "2011-11-25", "2012-03-02", "2012-03-10", "2012-03-31", "2012-04-06", "2012-05-05", "2012-05-20",
          "2012-06-23", "2012-09-01", "2013-02-02", "2013-02-10", "2013-05-20"}
MINUTE_FIX = {("2016-11-19", "39"): "38", ("2021-03-06", "91"): "90", ("2014-09-28", "91"): "90+1", ("2018-01-07", "91"): "90+1", ("2017-08-23", "59"): "60",   # 60분은 다른 선수 자료와 같은 값
              ("2011-10-08", ""): "21"}   # 솔로아센소 신테시스 "Gol: 21´ Acuña"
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
    "2012-04-06": (1475, "아르헨티나 2부 2011-12 12위/20팀 (추정)"),   # Huracán (승점 표에 CA Huracán을 이었을 때의 값)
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
