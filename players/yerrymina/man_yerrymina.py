# 예리 미나 — 손으로 정한 값. build_yerrymina.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2014-01-25": "2014-01-24"}   # 산타페 글이 금요일 밤 경기로 적음
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("COL1", "BRA1", "GB1", "IT1", "ES1"): return "mlp" if "8강" in r else "mlpsf" if "준결승" in r else "mlpf" if "결승" in r else "lg"
    if c == "SUPCOL": return "df"
    if c == "UCOL": return "ecg"
    if c == "CS": return "csasf" if "준결승" in r else "csaf" if "결승" in r else "csak" if r.startswith("8강") else "csa"
    if c == "CLI": return "libk" if r.startswith("8강") else "lib"
    if c == "BCP": return "dc"
    return "dsf" if "준결승" in r or "Semi" in r else "df" if "결승" in r else "dk" if r.startswith("8강") or "Quarter" in r else "dc"
def ko_of(g, comp): return 0 if comp in ("lg", "ecg") or g["date"] in TIE or "조별" in g["round"] or g["round"] == "1단계" else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2014-05-04": [2, 1, 4, 1, 0, 0], "2015-01-27": [2, 1, 1, 2, 0, 0], "2016-02-04": [1, 0, 0, 0, 1, 0], "2016-02-11": [2, 1, 3, 1, 1, 0], "2017-04-02": [1, 0, 0, 0, 0, 0]}
FIN_FIX = {"2016-02-04": [3, 1, 0, 3, 0, 0], "2017-04-02": [3, 1, 0, 3, 0, 0]}
OPP_NAME = {"Ponte Preta": "Associação Atlética Ponte Preta", "Atlético Huila": "Club Deportivo Atlético Huila", "Itagüí (Águilas Doradas)": "Rionegro Águilas", "Águilas Doradas": "Rionegro Águilas",
 "Águilas Doradas Rionegro": "Rionegro Águilas", "La Equidad": "CD La Equidad", "Cúcuta Deportivo FC": "Cúcuta Deportivo", "Atlas FC": "Atlas Guadalajara", "CA Mineiro": "Clube Atlético Mineiro",
 "Patriotas Boyacá FC": "Boyacá Patriotas FC", "Jaguares de Córdoba FC": "Jaguares de Córdoba", "Estudiantes de La Plata": "Club Estudiantes de La Plata", "SC Internacional": "Sport Club Internacional",
 "Club Nacional de Football": "Club Nacional", "Uniautónoma FC": "Uniautónoma", "CS Luqueño": "Sportivo Luqueño", "CD Oriente Petrolero": "Club Deportivo Oriente Petrolero",
 "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "Sheffield Wednesday FC": "Sheffield Wednesday", "Leicester City FC": "Leicester City", "Manchester United FC": "Manchester United",
 "Bologna Football Club 1909": "Bologna FC 1909", "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio"}
NAME_D = {"2013-03-20": "Depor FC"}   # 원자료의 데포르티보 칼리가 아니라 같은 도시의 2부 팀
SFE = "Independiente Santa Fe"
# 2014년 산타페: 팬 기록 사이트 경기 글의 명단·교체 시각(날짜, 대회, 단계, 홈·원정, 상대, 스코어, 출전 분)
ADD_GAMES = [(d, c, r, ha, SFE, o, gf, ga, mi) for d, c, r, ha, o, gf, ga, mi in [
 ("2014-01-28", "CLI", "예선(1라운드) 1차", "A", "Monarcas Morelia", 1, 2, 45),
 ("2014-02-05", "COL1", "아페르투라", "H", "Boyacá Patriotas FC", 1, 0, 2),
 ("2014-02-08", "COL1", "아페르투라", "A", "Independiente Medellín", 2, 0, 90),
 ("2014-02-11", "CLI", "조별 리그", "H", "Club Nacional Asunción", 3, 1, 9),
 ("2014-02-19", "COL1", "아페르투라", "A", "Alianza Petrolera", 2, 1, 90),
 ("2014-03-06", "COL1", "아페르투라", "A", "Deportes Tolima", 0, 0, 77),
 ("2014-03-22", "COL1", "아페르투라", "H", "Boyacá Chicó FC", 0, 0, 90),
 ("2014-03-29", "COL1", "아페르투라", "A", "Atlético Nacional", 2, 2, 90),
 ("2014-04-01", "COL1", "아페르투라", "H", "Deportivo Pasto", 3, 2, 70),
 ("2014-04-13", "COL1", "아페르투라", "H", "Atlético Huila", 2, 1, 13),
 ("2014-04-16", "COL1", "아페르투라", "H", "Uniautónoma", 2, 2, 52),
 ("2014-04-20", "COL1", "아페르투라", "A", "Junior FC", 1, 2, 90),
 ("2014-04-26", "COL1", "아페르투라 8강 1차", "A", "Once Caldas", 4, 1, 11),
 ("2014-05-11", "COL1", "아페르투라 준결승 2차", "A", "Atlético Nacional", 0, 2, 20),
 ("2014-09-03", "COL1", "피날리사시온", "A", "Águilas Doradas", 1, 2, 90),
 ("2014-09-20", "COL1", "피날리사시온", "A", "Envigado FC", 2, 2, 90),
 ("2014-09-24", "COL1", "피날리사시온", "H", "La Equidad", 2, 0, 90),
 ("2014-09-28", "COL1", "피날리사시온", "A", "Boyacá Chicó FC", 2, 1, 90),
 ("2014-10-02", "COCO", "8강 1차", "A", "Deportes Quindío", 2, 0, 9),
 ("2014-10-05", "COL1", "피날리사시온", "H", "Atlético Nacional", 0, 1, 90),
 ("2014-10-08", "COCO", "8강 2차", "H", "Deportes Quindío", 2, 2, 90),
 ("2014-10-11", "COL1", "피날리사시온", "A", "Deportivo Pasto", 2, 1, 90),
 ("2014-10-18", "COL1", "피날리사시온", "H", "Once Caldas", 0, 0, 90),
 ("2014-10-25", "COL1", "피날리사시온", "A", "Uniautónoma", 0, 1, 90),
 ("2014-11-02", "COL1", "피날리사시온", "A", "Atlético Huila", 0, 1, 90),
 ("2014-11-16", "COL1", "피날리사시온 4팀 조", "H", "Atlético Nacional", 3, 2, 45),
 ("2014-11-19", "COL1", "피날리사시온 4팀 조", "A", "Once Caldas", 1, 0, 2),
 ("2014-11-29", "COL1", "피날리사시온 4팀 조", "H", "Atlético Huila", 0, 0, 31),
 ("2014-12-14", "COL1", "피날리사시온 4팀 조", "A", "Atlético Nacional", 1, 0, 90),
 ("2014-12-17", "COL1", "피날리사시온 결승 1차", "A", "Independiente Medellín", 2, 1, 11),
 ("2014-12-21", "COL1", "피날리사시온 결승 2차", "H", "Independiente Medellín", 1, 1, 5)]]
MIN_FIX = {"2014-05-04": 45, "2014-05-07": 15, "2014-09-06": 90, "2014-09-13": 90, "2014-11-12": 90}
MIN_EST = {"2013-03-20", "2013-09-15", "2013-09-25", "2013-10-18", "2013-10-22"}   # 분을 몰라 90분으로 둔 경기
ADD_GOALS = []
ADD_ASSISTS = []   # 후보: ("2015-11-15", "Jaguares de Córdoba FC", "90+2", 1, 2, "Daniel Angulo")
MINUTE_FIX = {}
A_NO = {}
SCORER = {"Willian Bigode": "Willian Bigode"}
_c = "경기 날짜에 진행 중이던 단계 순위)"
LAB_D = {"2013-10-18": "콜롬비아 1부 2013 피날리사시온 14위/18팀 (Torneo Finalización 2013 1단계, " + _c,
 "2014-05-04": "콜롬비아 1부 2014 아페르투라 5위/18팀 (Torneo Apertura 2014 1단계, " + _c,
 "2014-09-06": "콜롬비아 1부 2014 피날리사시온 7위/18팀 (Torneo Finalización 2014 1단계, " + _c,
 "2014-09-13": "콜롬비아 1부 2014 피날리사시온 15위/18팀 (Torneo Finalización 2014 1단계, " + _c,
 "2015-01-27": "콜롬비아 1부 2014 피날리사시온 3위/18팀 (Torneo Finalización 2014 1단계, 2015 리그 개막 전 경기라 직전에 끝난 단계 순위)",
 "2015-04-15": "칠레 1부 2014-15 1위/18팀 (Campeonato Nacional Primera División, 아페르투라·클라우수라 합산 순위)",
 "2015-05-17": "콜롬비아 1부 2015 아페르투라 5위/20팀 (Torneo Apertura 2015 1단계, " + _c,
 "2015-09-09": "콜롬비아 1부 2015 피날리사시온 16위/20팀 (Torneo Finalización 2015 1단계, " + _c,
 "2016-02-04": "볼리비아 1부 2015-16 6위/12팀 (Liga de Fútbol Profesional Boliviano, 연간 합산 순위)",
 "2016-02-11": "볼리비아 1부 2015-16 6위/12팀 (Liga de Fútbol Profesional Boliviano, 연간 합산 순위)",
 "2016-04-28": "콜롬비아 1부 2016 아페르투라·피날리사시온 합산 15위/20팀 (리그 수준 추정)",
 "2016-05-22": "콜롬비아 1부 2016 아페르투라·피날리사시온 합산 2위/20팀 (리그 수준 추정)",
 "2017-03-15": "볼리비아 1부 2016-17 5위/12팀 (Liga de Fútbol Profesional Boliviano, 연간 합산 순위)",
 "2017-04-02": "브라질 5부 2017 순위 없음 (Campeonato Paulista (São Paulo state); 리그 수준 추정)",
 "2025-05-18": "세리에A 2024-25 19위"}
MAN_ELO = {"2013-10-18": 1599, "2014-05-04": 1700, "2014-09-06": 1669, "2014-09-13": 1603, "2015-01-27": 1710, "2015-04-15": 1694, "2015-05-17": 1699, "2015-09-09": 1577, "2016-02-04": 1455, "2016-02-11": 1455, "2016-04-28": 1566, "2016-05-22": 1687, "2016-09-07": 1650, "2017-03-15": 1427, "2017-04-02": 1140}   # 순위 도구가 정한 값
