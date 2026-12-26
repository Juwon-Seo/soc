# 막시 페레이라 — 손으로 정한 값. build_maxipereira.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("PO1", "URU"): return "lg"   # 우루과이 리기야(대륙 대회 진출 결정)도 리그
    if c in ("POPO", "POCP"):
        if "Final" in r or r == "결승": return "df"
        if r.startswith("MF") or "준결승" in r: return "dsf"
        if r.startswith("QF") or "8강" in r: return "dk"
        return "dc"
    if c == "POSU": return "df"
    if c == "CL": return "cl16" if "1/8" in r or "last 16" in r else "clk" if "QF" in r or "Quarter" in r else "clg"
    if c == "CLQ": return "clq"
    if c == "UEFA": return "elq" if "1ª Elim" in r else "elk" if "/" in r else "elg"
    if c == "EL": return "elf" if r == "Final" else "elsf" if r.startswith(("MF", "Semi")) else "elg" if r.startswith("FG") else "elk"
    if c == "LIB": return "lib"
    if c == "CS": return "csa"
    raise KeyError((c, r))
COMP_D = {}
EXACT = {"URU", "LIB", "CS"}
SCORER = {}
MIN = {}
MIN_OK = {}
RANK_OK = {"2005-01-06", "2007-02-13"}
MINUTE_FIX = {}
# 골은 없지만 출전 명단이 확인된 데펜소르 경기(분은 90분 추정)
def _x(d, opp, f, r): return {"date": d, "d": d, "season": "", "comp": "URU", "round": r, "ha": "", "team": "Defensor Sporting Club", "opp": opp, "min": "", "goals": "0", "score_real_club_opp": f}
EXTRA_GAMES = [_x("2005-01-16", "CA Peñarol", "1-2", "리기야 결승 1차전"), _x("2007-04-25", "Club Nacional", "3-0", "클라우수라")]
A_NO = {
    ("2010-04-05", 15): "슈팅 리바운드", ("2010-09-14", 68): "슈팅 리바운드", ("2014-12-21", 30): "골대 맞고 나온 공의 리바운드", ("2015-05-23", 59): "슈팅 리바운드", ("2017-12-10", 40): "슈팅 리바운드", ("2018-02-18", 87): "슈팅 리바운드",
    ("2012-11-24", 25): "PK 유도", ("2014-01-04", 58): "PK 유도", ("2016-02-21", 41): "PK 유도", ("2016-05-14", 85): "PK 유도", ("2016-02-28", 18): "상대 자책골 유도",
    ("2012-01-03", 65): "출처 엇갈림(문자 중계는 브루누 세자르의 패스)", ("2017-02-17", 54): "출처 엇갈림(리그 공식·공개 데이터셋에 도움 없음)",
}
KO1, KO0 = set(), {"2012-01-03", "2014-12-30"}   # 타사 다 리가 조별 경기는 리그식
TIE = {"2010-03-11": [1, 1, 0, 0, 1, 1], "2010-03-18": [2, 0, 1, 1, 1, 1], "2011-03-10": [1, 1, 0, 0, 1, 1], "2011-04-07": [1, 1, 0, 0, 1, 1], "2012-02-15": [1, 0, 0, 0, 1, 1], "2012-03-06": [2, 1, 2, 3, 1, 1]}
OPP_NAME = {"Associazione Sportiva Roma": "AS Roma", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "FK Spartak Moskva": "Spartak Moscow", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki",
            "Cuiabá-MT": "Cuiabá Esporte Clube (MT)", "Racing Club(아르헨티나)": "Racing Club", 'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "Club River Plate (Asunción)": "River Plate Asunción",
            "Corinthians": "Sport Club Corinthians Paulista", "Racing CM": "Racing Club de Montevideo", "CF União Madeira (-2021)": "CF União Madeira", "Olympiacos FC": "Olympiacos Piraeus", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Olympique Lyonnais": "Olympique Lyon"}
FIN_X = {"2010-03-11": [0, 2, 1, 0], "2011-03-10": [0, 1, 1, 0], "2011-04-07": [0, 2, 2, 0], "2012-02-15": [0, 2, 0, 0]}   # 두 경기 합산 1차전: 승부차기 표시, 2차전 스코어
LAB_NAME = {}
LAB_FMT = {}
LAB_D = {}
# 기존 라벨이 없거나 단계를 골라야 하는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
_CL = "Uruguayan Primera División %s 2004, 경기 날짜에 진행 중이던 단계 순위"
_ES = "Torneo Uruguay Especial 2005, 경기 날짜에 진행 중이던 단계 순위"
_AN = "우루과이 1부 2005-06 연간 %d위/18팀"
MAN_LAB = {
    "2003-12-15": "우루과이 1부 2003 3위/18팀 (Uruguayan Primera División, 연간 합산 순위)",
    "2004-05-02": "우루과이 1부 2004 2위/18팀 (%s)" % (_CL % "클라시피카토리오"),
    "2004-09-29": "우루과이 1부 2004 아페르투라 5위/10팀 (%s)" % (_CL % "아페르투라"),
    "2004-10-03": "우루과이 1부 2004 아페르투라 9위/10팀 (%s)" % (_CL % "아페르투라"),
    "2004-11-06": "우루과이 1부 2004 클라우수라 9위/10팀 (%s)" % (_CL % "클라우수라"),
    "2004-11-09": "우루과이 1부 2004 클라우수라 3위/10팀 (%s)" % (_CL % "클라우수라"),
    "2004-11-28": "우루과이 1부 2004 클라우수라 8위/10팀 (%s)" % (_CL % "클라우수라"),
    "2005-01-06": "우루과이 1부 2004 8위/18팀 (Uruguayan Primera División 클라시피카토리오 2004)",
    "2005-03-06": "우루과이 1부 2005 10위/18팀 (%s)" % _ES, "2005-03-13": "우루과이 1부 2005 15위/18팀 (%s)" % _ES, "2005-04-10": "우루과이 1부 2005 9위/18팀 (%s)" % _ES,
    "2005-11-02": _AN % 6, "2005-11-26": _AN % 11, "2005-12-04": _AN % 1, "2005-12-07": _AN % 15, "2005-12-11": _AN % 8, "2006-02-25": _AN % 13, "2006-04-09": _AN % 5,
    "2006-04-22": _AN % 4, "2006-05-07": _AN % 14, "2006-05-10": _AN % 6, "2006-05-20": _AN % 11,
    "2006-08-27": "우루과이 1부 2006 아페르투라 15위/16팀 (추정)", "2006-12-06": "우루과이 1부 2006 아페르투라 1위/16팀 (추정)",
    "2007-02-13": "아르헨티나 1부 클라우수라 2007 18위/20팀 (경기 날짜에 진행 중이던 단계 순위)",
    "2007-03-24": "우루과이 1부 2007 5위/16팀 (Primera División – Torneo Clausura 2007, 경기 날짜에 진행 중이던 단계 순위)",
    "2013-01-02": "포르투갈 2부 2012-13 5위/22팀",
    "2016-10-15": "포르투갈 3부 2016-17 1위/10팀 (Campeonato de Portugal Série D 1단계, 경기 날짜에 진행 중이던 단계 순위, 리그 수준 추정)",
    "2021-10-09": "우루과이 1부 2021 클라우수라 14위/16팀 (Torneo Clausura 2021, 경기 날짜에 진행 중이던 단계 순위)",
    "2023-03-31": "우루과이 1부 2023 아페르투라 13위/16팀 (Torneo Apertura 2023, 경기 날짜에 진행 중이던 단계 순위)",
}
MAN_VAL = {"2003-12-15": 1575, "2004-05-02": 1578, "2004-09-29": 1502, "2004-10-03": 1442, "2004-11-06": 1442, "2004-11-09": 1544, "2004-11-28": 1462, "2005-01-06": 1525, "2005-03-06": 1481, "2005-03-13": 1444, "2005-04-10": 1489, "2005-11-02": 1508, "2005-11-26": 1489, "2005-12-04": 1612, "2005-12-07": 1459, "2005-12-11": 1503, "2006-02-25": 1470, "2006-04-09": 1539, "2006-04-22": 1547, "2006-05-07": 1470, "2006-05-10": 1508, "2006-05-20": 1489, "2006-08-27": 1429, "2006-12-06": 1617, "2007-02-13": 1607, "2007-03-24": 1534, "2013-01-02": 1482, "2016-10-15": 1220, "2021-10-09": 1422, "2023-03-31": 1474}
MAN_ELO = {d: (MAN_VAL.get(d, 1500), l) for d, l in MAN_LAB.items()}
