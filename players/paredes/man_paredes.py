# 레안드로 파레데스 — 손으로 정한 값. build_paredes.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"IT1", "RU1", "FR1", "ARG1"}
COMP = {("CIT", "Round of 16"): "dc", ("CIT", "Quarter-Finals"): "dk", ("CIT", "*"): "dsf", ("RUP", "*"): "dc", ("FRCH", "*"): "df", ("ARGS", "*"): "df", ("CLQ", "*"): "clq", ("ELQ", "*"): "elq", ("LIB", "*"): "lib"}
def comp_of(g):
    c, r = g["comp"], g["round"]; q = r.lower()
    if c == "ARG1" and "강" in r or c == "ARG1" and "결승" in r: return "dsf" if "준결승" in r else "dk" if "8강" in r else "dc"   # 아르헨티나 1부 플레이오프(다른 선수 자료와 같음)
    if c in LEAGUE: return "lg"
    if c in ("FRC", "FRL", "ARGC"): return "dsf" if "준결승" in r else "df" if "결승" in r else "dk" if "8강" in r else "dc"
    if c == "CSA": return "csasf" if "준결승" in r else "csaf" if "결승" in r else "csak" if "8강" in r else "csa"
    if c == "CL": return "clf" if q == "final" else "clsf" if "semi" in q else "clk" if "quarter" in q else "cl16" if "16" in q else "clg"
    if c == "EL": return "elsf" if "semi" in q else "elk" if "quarter" in q or "16" in q or "intermediate" in q else "elg"
    return COMP.get((c, r)) or COMP[(c, "*")]
COMP_D = {}
# 원자료에 없던 경기: 2013-03-10 라파엘라 원정(후반 32분 레데스마와 교체. infobae 2013-03-10, El Eco de Tandil)
EXTRA_GAMES = [{"date": "2013-03-10", "comp": "ARG1", "round": "피날 2013 5라운드", "ha": "A", "team": "Boca Juniors", "opp": "AMSD Atlético de Rafaela", "min": "13", "goals": "0", "assists": "0", "score_real_club_opp": "1-1"}]
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"San Martín (San Juan)": "CA San Martín (San Juan)", "Godoy Cruz Antonio Tomba": "CD Godoy Cruz Antonio Tomba", "CA Belgrano": "Club Atlético Belgrano", "CA Tigre": "Club Atlético Tigre",
            "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Bologna Football Club 1909": "Bologna FC 1909", "FC Rubin Kazan": "Rubin Kazan", "FC Tosno (-2018)": "FC Tosno",
            "FK Spartak Moskva": "Spartak Moscow", "RFK Akhmat Grozny": "Akhmat Grozny", "FK Rostov": "FC Rostov", "FK Ufa": "FC Ufa", "FK Krasnodar": "FC Krasnodar", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala",
            "Rosenborg Ballklub": "Rosenborg BK", "PFK CSKA Moskva": "CSKA Moscow", "Molde Fotballklubb": "Molde FK", "PFK Krylya Sovetov Samara": "Krylya Sovetov Samara", "FK Dinamo Moskva": "Dinamo Moscow",
            "Футбольный клуб \"Локомотив\" Москва": "Lokomotiv Moscow", "Dinamo St. Petersburg (-2018)": "Dinamo St. Petersburg", "Idrottsföreningen Elfsborg": "IF Elfsborg", "Deportivo Riestra": "Club Deportivo Riestra",
            "Barcelona SC (Guayaquil)": "Barcelona SC Guayaquil", "O'Higgins FC": "CD O'Higgins", "São Paulo FC": "São Paulo Futebol Clube", "CR Vasco da Gama": "Clube de Regatas Vasco da Gama"}
SCORER = {"Leandro Caruso": "Matías Caruzzo"}   # 2012-11-25 라싱전 12분 득점자
# 교체 분을 기사로 확인한 경기
MIN = {"2012-11-03": 64, "2012-11-15": 73, "2012-12-02": 84, "2013-04-27": 24}
MIN_EST = {"2013-04-27"}
RANK_OK = {"2026-07-23"}   # 정규 시즌 13위(기존 자료), 원자료 표는 12위
MINUTE_FIX = {("2012-08-25", "30"): "18", ("2013-11-10", "84"): "85"}
A_NO = {("2015-01-20", 114): "PK 유도", ("2017-12-02", 31): "자책골 유도", ("2018-04-01", 21): "자책골 유도", ("2018-08-30", 21): "본인 프리킥을 골키퍼가 막은 뒤 리바운드",
        ("2018-09-23", 57): "드리우시의 패스"}
KO1 = set()
KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2018-02-22": [2, 1, 0, 1, 1, 1], "2018-08-16": [2, 1, 0, 4, 1, 1], "2021-02-16": [1, 0, 0, 0, 1, 1], "2024-03-07": [1, 1, 0, 0, 0, 1],
       "2024-05-09": [2, 0, 0, 2, 0, 1], "2025-03-13": [2, 0, 2, 1, 0, 1], "2026-07-23": [1, 1, 0, 0, 0, 0], "2026-10-20": [2, 0, 0, 1, 0, 0]}
FIN_X = {"2021-02-16": [0, 1, 1, 0], "2024-03-07": [0, 0, 1, 0], "2026-07-23": [0, 0, 1, 1]}
LAB_NAME = {}
LAB_FMT = {"러시아 1부": "Russian Premier League", "러시아 2부": "Football National League", "벨라루스 1부": "Belarusian Premier League", "칠레 1부 2026": "정규 시즌 최종 순위"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2012-11-03": (1712, "아르헨티나 1부 이니시알 2012 11위/20팀"),   # San Lorenzo
    "2012-11-25": (1776, "아르헨티나 1부 이니시알 2012 5위/20팀"),   # Racing Club
    "2017-09-21": (1242, "러시아 2부 2017-18 6위/20팀 (Russian Football National League, 리그 수준 추정)"),   # Dinamo St. Petersburg
    "2018-04-18": (1562, "러시아 1부 2017-18 8위/16팀 (Russian Premier League)"),   # Dinamo Moscow
    "2018-04-22": (1564, "러시아 1부 2017-18 7위/16팀 (Russian Premier League)"),   # Arsenal Tula
    "2018-08-16": (1487, "벨라루스 1부 2018 3위/16팀 (Belarusian Premier League)"),   # Dinamo Minsk
    "2025-07-18": (1680, "아르헨티나 1부 클라우수라 2025 6위/30팀"),   # Unión
    "2025-08-09": (1673, "아르헨티나 1부 클라우수라 2025 7위/30팀"),   # Racing Club
    "2025-08-31": (1582, "아르헨티나 1부 클라우수라 2025 25위/30팀"),   # Aldosivi
    "2025-09-27": (1601, "아르헨티나 1부 클라우수라 2025 22위/30팀"),   # Defensa y Justicia
    "2026-01-25": (1565, "아르헨티나 1부 아페르투라 2026 28위/30팀"),   # Deportivo Riestra
    "2026-02-08": (1676, "아르헨티나 1부 아페르투라 2026 6위/30팀"),   # Vélez Sarsfield
    "2026-04-07": (1574, "칠레 1부 2026 3위/16팀 (정규 시즌 최종 순위)"),   # Universidad Católica
    "2026-04-19": (1700, "아르헨티나 1부 아페르투라 2026 4위/30팀"),   # River Plate
    "2026-07-23": (1468, "칠레 1부 2026 13위/16팀 (정규 시즌 최종 순위)"),   # O'Higgins
}
