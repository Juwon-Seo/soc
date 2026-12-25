# 니콜라스 타글리아피코 — 손으로 정한 값. build_tagliafico.py가 exec로 읽음.
LEAGUE = {"AR1", "AR2", "ES2", "NL1", "FR1"}
COMP = {("NLP", "Second Round"): "dc", ("NLP", "Third Round"): "dc", ("NLP", "Round of 16"): "dc", ("NLP", "Quarter-Finals"): "dk", ("NLP", "Semi-Finals"): "dsf", ("NLP", "Final"): "df",
        ("NLSC", "*"): "df", ("CDR", "*"): "dc", ("ARC", "*"): "dc", ("CLQ", "*"): "clq"}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c == "AR1" and "리귀야" in r: return "dc"
    if c in LEAGUE: return "lg"
    if c == "CDF": return "df" if r.endswith(" 결승") else "dsf" if "준결승" in r else "dk" if "8강" in r else "dc"
    if c == "CSA": return "csasf" if "준결승" in r else "csaf" if "결승" in r else "csak" if "8강" in r else "csa"
    if c == "CL": return "clg" if r.startswith("Group") else "cl16" if "16" in r else "clk" if "Quarter" in r else "clsf"
    if c == "EL": return "elk" if "Quarter" in r or "intermediate" in r or "Last 16" in r or "last 16" in r else "elg"
    return COMP.get((c, r)) or COMP[(c, "*")]
# 원자료 상대 이름 → 저장소 표기
_N = {
 "CA Colón": ["A. Civil Club Atlético Colón", "Asoc. Civil Club Atlético Colón", "Club Atlético Colón", "Colón", "Colón (Santa Fe)"],
 "AMSD Atlético de Rafaela": ["AMSyD Atlético de Rafaela", "Atlético Rafaela"], "CM Crucero del Norte": ["AMd Personal de Crucero del Norte", "Crucero del Norte"],
 "CA Aldosivi": ["Aldosivi", "Club Atlético Aldosivi"], "Club Alianza Lima": ["Alianza Lima"], "CA All Boys": ["All Boys"], "Club Almirante Brown": ["Almirante Brown"],
 "AA Argentinos Juniors": ["Argentinos Juniors", "Asociación A. Argentinos Juniors"], "Arsenal de Sarandí": ["Arsenal", "Arsenal Fútbol Club"], "AS Roma": ["Associazione Sportiva Roma"],
 "AEK Athens": ["Athlitiki Enosi Konstantinoupoleos"], "PAOK Thessaloniki": ["Panthessalonikios Athlitikos Omilos Konstantinoupoliton"], "Olympiacos Piraeus": ["Olympiakos Syndesmos Filathlon Peiraios"],
 "Club Atlético Tucumán": ["Atlético Tucumán", "Club Atlético Tucumán Sociedad C. Libertadores de América, Avellaneda, B"], "CA Vélez Sarsfield": ["Atlético Vélez Sarsfield", "Club Atlético Vélez Sarsfield", "Club Atlético Vélez Sarsfield AC", "Vélez Sarsfield"],
 "Club Atlético Belgrano": ["Belgrano (Córdoba)", "Belgrano"], "Bergerac Périgord FC": ["Bergerac Périgord"], "Beşiktaş JK": ["Beşiktaş Jimnastik Kulübü"], "CA Boca Juniors": ["Boca Juniors", "Club Atlético Boca Juniors", "Club Atlético Boca Juniors AC"],
 "CA Boca Unidos": ["Boca Unidos"], "CA Brown (Adrogué)": ["Brown (Adrogué)"], "CD Godoy Cruz Antonio Tomba": ["C. Dep. Godoy Cruz Antonio Tomba", "Godoy Cruz AT", "Godoy Cruz"],
 "Club de Gimnasia y Esgrima La Plata": ["C. de Gimnasia y Esgrima La Plata", "C. de Gimnasia y Esgrima La Plata (Libertadores de América)", "C. de Gimnasia y Esgrima La Plata Libertadores de América, Avellaneda, B", "Gimnasia La Plata"],
 "CA Patronato": ["CA Patronato de la Juv. Católica", "CA Patronato dl Juventud Católica", "Patronato de la Juventud Católica"], "CE Sabadell FC": ["CE Sabadell"],
 "Defensa y Justicia": ["CS y Deportivo Defensa y Justicia", "CS y Deportivo Defensa y Justicia (Libertadores de América)"], "Chambéry Savoie Football": ["Chambéry SF"],
 "CA San Lorenzo de Almagro": ["Club A. San Lorenzo de Almagro", "Club Atl. San Lorenzo de Almagro", "San Lorenzo", "San Lorenzo de Almagro"], "CA Banfield": ["Club Atlético Banfield", "Club Atlético Banfield SC", "Club Atlético Banfield Soc. Civ."],
 "CA Chacarita Juniors": ["Club Atlético Chacarita Juniors"], "CA Huracán": ["Club Atlético Huracán", "Huracán", "Huracán (Buenos Aires)"], "CA Independiente": ["Club Atlético Independiente", "Independiente", "Independiente (Avellaneda)"],
 "CA Lanús": ["Club Atlético Lanús", "Lanús"], "CA Newell's Old Boys": ["Club Atlético Newell's Old Boys", "Newell's Old Boys"], "CA River Plate": ["Club Atlético River Plate", "Club Atlético River Plate AC", "River Plate"],
 "CA Rosario Central": ["Club Atlético Rosario Central"], "CA San Martín (San Juan)": ["Club Atlético San Martín", "San Martín (San Juan)"], "CA Sarmiento (Junin)": ["Club Atlético Sarmiento", "Sarmiento (Junín)"],
 "CA Temperley": ["Club Atlético Temperley"], "Club Atlético Tigre": ["Club Atlético Tigre Sociedad C.", "Tigre"], "CA Unión (Santa Fe)": ["Club Atlético Unión", "Unión (Santa Fe)"], "CA Talleres": ["Club Atlético Talleres", "Talleres (Córdoba)"],
 "Club Deportes Iquique": ["Deportes Iquique"], "Club Deportivo Español": ["Deportivo Español"], "CA Douglas Haig": ["Douglas Haig"], "Club Estudiantes de La Plata": ["Estudiantes LP"], "Club Ferro Carril Oeste": ["Ferro Carril Oeste (Buenos Aires)"],
 "Fortuna Sittard": ["Fortuna Sittardia Combinatie"], "Red Bull Salzburg": ["Fußballclub Red Bull Salzburg"], "Club Atlético Gimnasia y Esgrima (Jujuy)": ["Gimnasia (San Salvador de Jujuy)"], "CS Independiente Rivadavia": ["Independiente Rivadavia"],
 "Instituto ACC": ["Instituto"], "Club Libertad Asunción": ["Libertad"], "Club Nacional Asunción": ["Nacional (Asunción)"], "Club Olimpia": ["Olimpia"], "Club Olimpo": ["Olimpo"], "Quilmes AC": ["Quilmes", "Quilmes Atlético Club"],
 "Racing Club": ["Racing Club Asociación Civil"], "Recreativo Huelva": ["Recreativo de Huelva"], "Independiente Santa Fe": ["Santa Fe"], "SK Sturm Graz": ["Sportklub Puntigamer Sturm Graz"],
 "Associação Chapecoense de Futebol": ["Chapecoense"], "CR Flamengo": ["Flamengo"], "Fenerbahce": ["Fenerbahçe"],
}
OPP_NAME = {v: k for k, l in _N.items() for v in l}
# 출전은 확인됐지만 교체 여부를 확인하지 못한 경기(없음)
MIN_EST = set()
MIN = {"2013-11-04": 51, "2013-11-25": 82}   # 구단 경기 기록(후반 6분 퇴장, 후반 37분 교체)
# 출처로 다시 확인한 추가시간 분·골 전 스코어
EV_FIX = {("2018-12-12", "goal"): ("90+5", 2, 3), ("2019-03-31", "assist"): ("90+6", 2, 1)}
# 원자료 표에 없던 도움: 날짜, 분, 우리, 상대, 득점자
EXTRA_ASSIST = [("2012-03-31", "67", 2, 1, "Cristian Chávez")]
_P = "PK 유도"
A_NO = {("2019-08-13", 85): _P, ("2021-02-18", 87): _P, ("2023-09-03", 74): _P, ("2025-03-16", 22): _P, ("2025-03-28", 96): _P}
# 두 경기 합산
TIE = {"2018-08-14": [2, 1, 2, 2, 1, 1], "2018-08-22": [1, 1, 0, 0, 1, 1], "2019-08-13": [2, 1, 2, 2, 1, 1], "2025-03-06": [1, 0, 0, 0, 0, 1], "2025-04-17": [2, 0, 2, 2, 0, 1]}
TIE_L2 = {"2018-08-22": [0, 0, 0], "2025-03-06": [4, 0, 0]}   # 1차전 기록에 붙이는 2차전 스코어
# 상대 Elo를 새로 정한 경기: 순위표 + 순위 도구
MAN_ELO = {
 "2011-05-28": (1720, "아르헨티나 1부 2010-11 클라우수라 15위/20팀 (리그 수준 추정)"),
 "2012-03-31": (1612, "아르헨티나 1부 클라우수라 2012 19위/20팀"),
 "2012-04-22": (1703, "아르헨티나 1부 클라우수라 2012 12위/20팀"),
 "2014-05-03": (1482, "아르헨티나 2부 2013-14 11위/22팀 (Primera B Nacional)"),
 "2014-08-12": (1584, "아르헨티나 1부 트란시시온 2014 20위/20팀"),
 "2014-10-12": (1675, "아르헨티나 1부 트란시시온 2014 13위/20팀"),
 "2016-03-12": (1594, "아르헨티나 1부 2016 13위/15팀 (Primera División Zone 1)"),
 "2022-01-20": (1075, "네덜란드 3부 2021-22 10위/18팀 (Tweede Divisie, 리그 수준 추정)"),
 "2025-03-06": (1523, "루마니아 1부 2024-25 1위/16팀 (SuperLiga, 플레이오프·스플릿 뒤 최종 순위)"),
}
