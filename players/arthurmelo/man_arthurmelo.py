# 아르투르 멜루 — 손으로 정한 값. build_arthurmelo.py가 exec로 읽음. 근거는 judgments.md
QCOMP = {"GAU", "PRL", "CLI", "CSA", "BRC"}
def GROUP(g):   # 컵 대회 가운데 조별·리그식 경기(무승부 1점)
    return g["comp"] in ("GAU", "PRL") and g["round"].startswith(("조별", "1단계"))
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("BRA1", "ES1", "IT1"): return "lg"
    if c in ("GAU", "PRL"): return "dc"
    if c == "SUC": return "df"
    if c == "SCI": return "df" if r == "Final" else "dsf"
    if c in ("BRC", "CDR", "CIT"):
        if r == "Final": return "df"
        if r.startswith(("준결승", "Semi")): return "dsf"
        if r.startswith(("8강", "Quarter")): return "dk"
        if r.startswith(("16강", "5라운드", "intermediate", "last 16", "Third", "Round of 16")): return "dc"
    if c == "CLI":
        return "libf" if r.startswith("결승") else "libsf" if r.startswith("준결승") else "libk" if r.startswith("8강") else "lib"
    if c == "CSA": return "csak" if r.startswith("8강") else "csa"
    if c == "ECLQ": return "ecq"
    if c == "ECL": return "ecf" if r == "결승" else "ecsf" if r.startswith("준결승") else "eck" if r.startswith("8강") else "ecg"
    if c == "CL": return "clsf" if r.startswith("Semi") else "clk" if r.startswith("Quarter") else "cl16" if r.startswith("last 16") else "clg"
    raise KeyError((c, r))
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Associazione Sportiva Roma": "AS Roma", "Barcelona SC": "Barcelona SC Guayaquil", "Bologna Football Club 1909": "Bologna FC 1909",
 "Botafogo FR": "Botafogo de Futebol e Regatas", "CD Iquique": "Club Deportes Iquique", "CD Riestra": "Club Deportivo Riestra", "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "EC Juventude": "Esporte Clube Juventude",
 "EC São José": "Esporte Clube São José (RS)", "FC Viktoria Plzeň": "FC Viktoria Plzen", "Fortaleza EC": "Fortaleza Esporte Clube", "GE Brasil (Pelotas)": "Grêmio Esportivo Brasil (RS)", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense",
 "Malmö Fotbollförening": "Malmö FF", "Mirassol FC": "Mirassol Futebol Clube (SP)", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Società Sportiva Lazio S.p.A.": "SS Lazio",
 "São Paulo FC": "São Paulo Futebol Clube", "EC Cruzeiro (RS)": "EC Cruzeiro", "Clube do Remo": "Clube do Remo (PA)"}
OPP_FIX = {}
PK_NO = set()
ADD = set()
# 승부차기 골이 섞인 스코어를 실제 스코어로
SCORE_FIX = {"2023-12-06": [2, 2], "2024-01-09": [0, 0]}
# 2015-02-04 아이모레전은 경기 뒤 명단이 없음: 선수 문서의 "하프타임 교체"에 따라 45분
MIN = {"2015-02-04": 45}
MIN_EST = {"2015-02-04", "2017-04-27"}
MIN_TXT = {("2024-05-23", "90"): "90+13"}
A_NO = {("2023-12-03", 6): "PK 유도"}
# 두 경기 합산: [차전, 홈 1/원정 0, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2017-05-17": [1, 1, 0, 0, 1, 0], "2018-03-18": [1, 1, 0, 0, 0, 0], "2018-03-25": [1, 0, 0, 0, 0, 0], "2018-03-28": [2, 1, 3, 0, 0, 0],
 "2019-01-30": [2, 1, 0, 2, 1, 1], "2026-04-21": [1, 1, 0, 0, 0, 0], "2026-09-16": [2, 0, 2, 0, 0, 0]}
TIE_L2 = {"2017-05-17": [2, 0], "2018-03-18": [0, 2], "2018-03-25": [1, 1], "2026-04-21": [3, 0]}
PENS = {"2026-09-16": -1}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
 "2017-04-20": (1607, "파라과이 1부 2017 아페르투라 2위/12팀 (APF División de Honor 아페르투라 2017, 경기 날짜에 진행 중이던 단계 순위)"),
 "2018-03-25": (1129, "브라질 5부 2018 순위 없음 (Campeonato Gaúcho 2018 (state league); 리그 수준 추정)"),
 "2018-03-28": (1129, "브라질 5부 2018 순위 없음 (Campeonato Gaúcho 2018 (state league); 리그 수준 추정)"),
 "2018-05-06": (1632, "브라질 세리에 A 2018 10위/20팀"),
 "2018-04-04": (1356, "베네수엘라 1부 2018 아페르투라 15위/18팀 (Venezuelan Primera División 아페르투라 2018, 경기 날짜에 진행 중이던 단계 순위)"),
 "2026-01-10": (1146, "브라질 5부 2026 순위 없음 (Campeonato Gaúcho 2026 (state league); 리그 수준 추정)"),
 "2026-05-26": (1519, "우루과이 1부 2026 인테르메디오 5위/16팀 (Torneo Intermedio 2026, 두 조 통합 순위, 경기 날짜에 진행 중이던 단계 순위)"),
}
