# 마르셀로 살라스 — 손으로 정한 값. build_salas.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c == "CHI1": return "mlpf" if "Final" in r else "mlpsf" if " SF" in r else "mlp" if "QF" in r or "Repechaje" in r else "lg"
    if c in ("IT1", "AR1"): return "lg"
    if c in ("SUC", "USC"): return "df"
    if c in ("CIT", "CHIC"): return "dsf" if r.startswith("Semi") else "dk" if r.startswith("Quarter") else "df" if r.startswith("Final") else "dc"
    if c == "ICC": return "cwc"
    if c == "CL": return "clk" if r.startswith("Quarter") else "clg"
    if c == "CWC": return {"F": "elf", "S": "elsf"}.get(r[0] if not r.startswith("First") else "", "elk")
    s = "k" if r.startswith("Quarter") else "sf" if r.startswith("Semi") else "f" if r.startswith("Final") else ""
    if c == "LIB": return "lib" + s
    if c in ("SCS", "CONM", "CSA"): return "csa" + s
    raise KeyError((c, r))
def ko_of(g, comp): return int(comp not in ("lg", "clg") and "roup stage" not in g["round"] and g["date"] not in TIE)
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {
 "1994-06-19": [2, 1, 0, 0, 0, 0], "1994-06-26": [1, 1, 0, 0, 0, 0], "1994-07-26": [1, 0, 0, 0, 0, 0], "1994-08-04": [2, 1, 3, 3, 0, 0], "1994-11-09": [2, 0, 4, 1, 0, 0], "1994-11-15": [1, 0, 0, 0, 0, 0], "1994-11-22": [2, 1, 0, 1, 0, 0], "1994-12-07": [2, 1, 0, 2, 0, 0],
 "1996-05-01": [1, 1, 0, 0, 0, 0], "1996-05-08": [2, 0, 3, 2, 0, 0], "1996-05-15": [1, 1, 0, 0, 0, 0], "1996-05-22": [2, 0, 2, 0, 0, 0], "1996-06-06": [1, 1, 0, 0, 0, 0], "1996-06-12": [2, 0, 2, 2, 0, 0], "1996-07-17": [2, 1, 0, 0, 0, 0],
 "1996-09-18": [2, 0, 2, 2, 0, 0], "1997-05-07": [2, 1, 3, 3, 0, 0], "1997-11-05": [1, 1, 0, 0, 0, 0], "1997-11-26": [2, 0, 2, 0, 0, 0], "1997-12-04": [1, 0, 0, 0, 0, 0], "1997-12-17": [2, 1, 0, 0, 0, 0],
 "1998-09-09": [1, 1, 0, 0, 1, 1], "1998-09-23": [2, 0, 2, 1, 1, 1], "1998-09-17": [1, 1, 0, 0, 1, 1], "1998-10-01": [2, 0, 1, 1, 1, 1], "1998-10-29": [1, 1, 0, 0, 1, 1], "1998-11-11": [2, 0, 3, 1, 1, 1], "1998-11-05": [2, 0, 0, 0, 1, 1],
 "1998-12-03": [1, 1, 0, 0, 1, 1], "1999-01-27": [2, 0, 2, 1, 1, 1], "1999-03-04": [1, 0, 0, 0, 1, 1], "1999-04-08": [1, 0, 0, 0, 1, 1], "1999-12-15": [2, 1, 1, 1, 1, 1], "2000-04-05": [1, 0, 0, 0, 1, 1], "2000-04-18": [2, 1, 2, 5, 1, 1],
 "2000-04-12": [1, 1, 0, 0, 1, 1], "2000-05-18": [2, 0, 2, 1, 1, 1], "2000-09-16": [1, 0, 0, 0, 1, 1], "2000-11-29": [1, 1, 0, 0, 1, 1], "2002-12-05": [1, 0, 0, 0, 1, 1], "2002-12-18": [2, 1, 2, 0, 1, 1], "2003-01-15": [1, 1, 0, 0, 1, 1], "2003-01-23": [2, 0, 1, 2, 1, 1],
 "2003-12-10": [1, 1, 0, 0, 0, 0], "2003-12-19": [2, 0, 3, 3, 0, 0], "2004-05-04": [1, 0, 0, 0, 0, 0], "2004-05-11": [2, 1, 1, 0, 0, 0], "2004-06-17": [2, 1, 0, 1, 0, 0], "2005-05-26": [2, 1, 1, 2, 1, 0], "2005-06-16": [2, 1, 1, 1, 1, 0], "2005-06-22": [1, 0, 0, 0, 1, 0], "2005-06-29": [2, 1, 0, 2, 1, 0], "2005-08-25": [2, 0, 1, 2, 1, 0],
 "2005-12-04": [2, 1, 2, 1, 0, 0], "2005-12-08": [1, 0, 0, 0, 0, 0], "2005-12-14": [2, 1, 1, 2, 0, 0], "2005-12-18": [1, 1, 0, 0, 0, 0], "2005-12-22": [2, 0, 0, 1, 0, 0], "2006-06-13": [1, 0, 0, 0, 0, 0], "2006-06-18": [2, 1, 2, 2, 0, 0], "2006-06-22": [1, 1, 0, 0, 0, 0], "2006-06-28": [1, 1, 0, 0, 0, 0], "2006-07-02": [2, 0, 1, 2, 0, 0], "2006-11-26": [1, 1, 0, 0, 0, 0],
 "2007-12-01": [1, 0, 0, 0, 0, 0], "2008-05-14": [2, 0, 4, 2, 1, 0], "2008-05-18": [1, 1, 0, 0, 1, 0], "2008-05-24": [2, 0, 1, 3, 1, 0], "2008-11-15": [1, 0, 0, 0, 1, 0], "2008-11-23": [2, 1, 0, 3, 1, 0]}
# 원자료 상대 이름 -> 기존 자료에 쓰인 이름(같은 날짜·같은 시즌에 많이 쓰인 것을 고름)
OPP_NAME = {"Alianza Lima": "Club Alianza Lima", "Almagro": "Club Almagro", "Anderlecht": "RSC Anderlecht", "Antofagasta": "Deportes Antofagasta", "Argentinos Juniors": "AA Argentinos Juniors", "Arsenal": "Arsenal FC", "Arsenal de Sarandí": "Arsenal de Sarandí|Arsenal FC", "Atalanta": "Atalanta BC", "Atlético Rafaela": "AMSD Atlético de Rafaela",
 "Banfield": "CA Banfield", "Barcelona SC": "Barcelona SC Guayaquil", "Bari": "SSC Bari|AS Bari", "Basel": "FC Basel 1893", "Boca Juniors": "CA Boca Juniors", "Bologna": "Bologna FC 1909", "Botafogo": "Botafogo de Futebol e Regatas", "Brescia": "Brescia Calcio", "Cagliari": "Cagliari Calcio", "Celtic": "Celtic FC", "Chelsea": "Chelsea FC", "Chievo": "Chievo Verona", "Cienciano": "Club Cienciano",
 "Club América": "CF América", "Cobreloa": "CD Cobreloa", "Cobresal": "CD Cobresal", "Colo-Colo": "CSD Colo-Colo", "Colón": "CA Colón", "Como": "Como Calcio|Como 1907", "Corinthians": "Sport Club Corinthians Paulista", "Cosenza": "Cosenza Calcio|AS Cosenza Calcio", "Defensor Sporting": "Defensor Sporting Club", "Deportivo Español": "Club Deportivo Español",
 "Empoli": "FC Empoli", "Estudiantes": "Club Estudiantes de La Plata", "Everton": "CD Everton", "Ferro": "Club Ferro Carril Oeste", "Feyenoord": "Feyenoord Rotterdam", "Fiorentina": "AC Fiorentina|ACF Fiorentina", "Gimnasia Jujuy": "Club Atlético Gimnasia y Esgrima (Jujuy)", "Gimnasia LP": "Club de Gimnasia y Esgrima La Plata", "Gimnasia y Tiro": "Club de Gimnasia y Tiro",
 "Huachipato": "Huachipato FC", "Huracán": "CA Huracán", "Huracán TA": "CA Huracán (Tres Arroyos)", "Independiente": "CA Independiente", "Instituto": "Instituto ACC", "Inter": "Inter Milan", "Junior": "Junior FC", "Juventus": "Juventus FC", "La Serena": "Deportes La Serena", "Lanús": "CA Lanús", "Lausanne": "FC Lausanne-Sport", "Lazio": "SS Lazio", "Lecce": "US Lecce", "Leverkusen": "Bayer 04 Leverkusen",
 "Libertad": "Club Libertad Asunción", "Lokomotiv Moscow": "Lokomotiv Moskau|Lokomotiv Moscow", "Mallorca": "RCD Mallorca", "Maribor": "NK Maribor", "Marseille": "Olympique Marseille", "Melipilla": "Deportes Melipilla", "Milan": "AC Milan", "Millonarios": "Millonarios FC", "Modena": "Modena FC", "Nacional": "Club Nacional", "Napoli": "SSC Napoli", "Newell's": "CA Newell's Old Boys", "Nueva Chicago": "CA Nueva Chicago",
 "O'Higgins": "CD O'Higgins", "Olimpo": "Club Olimpo", "Olmedo": "CD Olmedo", "Oriente Petrolero": "Club Deportivo Oriente Petrolero", "Palestino": "CD Palestino", "Panionios": "Panionios FC", "Parma": "AC Parma|Parma Calcio 1913", "Partizan": "FK Partizan Belgrade", "Peñarol": "CA Peñarol", "Perugia": "AC Perugia|AC Perugia Calcio", "Piacenza": "Piacenza FC|Piacenza Calcio 1919", "Platense": "Club Atlético Platense",
 "Porto": "FC Porto", "Puerto Montt": "CD Puerto Montt", "Quilmes": "Quilmes AC", "Racing": "Racing Club", "Rangers": "Rangers de Talca", "Ravenna": "US Ravenna", "Reggina": "Reggina Calcio|Reggina 1914", "River Plate": "CA River Plate", "Roma": "AS Roma", "Rosario Central": "CA Rosario Central", "Rosenborg": "Rosenborg BK", "Salernitana": "US Salernitana 1919|US Salernitana", "Sampdoria": "UC Sampdoria", "San Felipe": "Unión San Felipe",
 "San Lorenzo": "CA San Lorenzo de Almagro", "Santos": "Santos FC", "Sparta Prague": "AC Sparta Praha", "São Paulo": "São Paulo Futebol Clube", "Talleres": "CA Talleres", "Torino": "Torino Calcio", "Udinese": "Udinese Calcio", "Unión": "CA Unión (Santa Fe)", "Universidad Católica": "CD Universidad Católica", "Valencia": "Valencia CF", "Vasco da Gama": "Clube de Regatas Vasco da Gama", "Venezia": "AC Venezia 1907|SSC Venezia", "Verona": "Hellas Verona", "Vicenza": "LR Vicenza|Vicenza Calcio", "Vélez Sarsfield": "CA Vélez Sarsfield", "Ñublense": "CD Ñublense"}
MIN_FIX = {"1994-09-16": 90, "1994-11-09": 34, "1994-11-22": 45, "1994-12-04": 81, "1995-02-10": 90, "1995-03-24": 90, "1995-09-10": 18, "1996-06-29": 78, "2002-12-18": 45, "2003-01-15": 90, "2003-01-23": 90}
MIN_SURE = {"1994-12-04", "1994-11-09", "1995-02-10", "1995-03-24", "1995-09-10", "1996-06-29", "2002-12-18", "2003-01-15", "2003-01-23"}   # 분을 몰랐다가 확인한 경기(나머지는 90분 추정)
# 우리 팀 득점자 순서(solofutbol.cl·chuncho.com) — 시각을 모르는 리그 골을 고르게 나눌 때 씀. S=살라스
ORDER = {"1994-05-07": "SSxxx", "1994-05-15": "xSS", "1994-05-29": "xSxxx", "1994-06-05": "S", "1994-06-11": "SSS", "1994-07-31": "Sx", "1994-09-07": "S", "1994-09-11": "xS", "1994-09-24": "xSSSx", "1994-10-12": "xSSxx", "1994-10-29": "xxxSx", "1994-11-13": "Sxx", "1994-11-19": "SSx", "1994-11-26": "SSSx", "1994-12-14": "xSS",
 "1995-04-02": "xxSSx", "1995-04-16": "Sxxx", "1995-05-06": "xSx", "1995-06-03": "xxSSS", "1995-08-06": "xS", "1995-08-13": "xxS", "1995-08-26": "S", "1995-09-03": "SSS", "1995-09-30": "xSx", "1995-10-08": "xS", "1995-10-22": "xS", "1996-03-30": "S", "1996-06-23": "xxSx", "1996-08-10": "SSx"}
# (날짜, 순서) 대신 직접 정한 추정: 1994-12-04 '경기 막판' 골인데 81분에 두 번째 경고로 퇴장, 1995-09-10 18분 퇴장 전, 1996-06-29 77분 골키퍼 퇴장 뒤 PK·78분 살라스 퇴장
EST_FIX = {"1994-12-04": ("78", 0, 0), "1995-09-10": ("9", 0, 0), "1996-06-29": ("77", 2, 0)}
SCORE_FIX = {("1994-11-09", 81): (3, 0), ("1998-02-20", 42): (1, 0)}
MINUTE_FIX = {}
PK_YES = {("2006-06-22", 34), ("1995-04-02", 60)}
A_NO = {("1999-09-19", 45): "살라스가 찔러 준 공을 S. 인자기가 슛했고 부치가 막은 공을 S. 인자기가 다시 넣음(본인 슛 리바운드)",
        ("2005-12-14", 77): "살라스가 얻은 프리킥을 폰세가 직접 넣음(파울 유도)"}
A_YES = {("1999-12-15", 51), ("2006-04-09", 45), ("2006-05-14", 74), ("2006-09-09", 5)}
# 새로 찾은 골·도움: (날짜, 종류, 분, 골 전 우리, 상대, 득점자)
EV_ADD = [("2003-01-15", "assist", "43", 0, 0, "Marcelo Zalayeta"), ("2005-06-29", "goal", "84", 1, 3, "Marcelo Salas")]
SCORER = {"Dejan Stankovic": "Dejan Stanković"}
LAB_D = {"1994-11-09": "볼리비아 1부 1994 순위 없음 (순위표를 찾지 못해 그 시즌 리그 평균 수준)", "1995-03-24": "콜롬비아 1부 1995-96 5위/16팀 (1995년 상반기 단축 대회 표가 없어 바로 뒤 시즌 순위)", "1996-04-12": "브라질 세리에 A 1996 17위/24팀", "1996-05-01": "우루과이 1부 1996 연간 2위/12팀 (연간 합산 순위)", "1996-05-15": "에콰도르 1부 1996 3위/12팀 (Ecuadorian Serie A)",
 "1997-09-04": "브라질 세리에 A 1997 7위/26팀", "1997-11-05": "콜롬비아 1부 1996-97 2위/16팀 (연간 합산 순위, 가장 가까운 정규 시즌)", "2002-11-13": "우크라이나 1부 2002-03 1위/16팀", "2004-05-11": "리가MX 2003-04 14위/20팀 (Liga MX 클라우수라 2004, 경기 날짜에 진행 중이던 단계의 전체 순위)", "1998-11-05": "세르비아 1부 1998-99 1위/18팀",
 "1997-09-24": "브라질 세리에 A 1997 1위/26팀", "1997-10-30": "브라질 세리에 A 1997 1위/26팀", "2003-08-24": "아르헨티나 1부 아페르투라 2003 15위/20팀 (감점 전 순위)", "1994-12-07": "우루과이 1부 1994 연간 1위/13팀 (연간 합산 순위)", 
 "2005-06-29": "브라질 세리에 A 2005 11위/22팀", "1997-12-17": "브라질 세리에 A 1997 12위/26팀"}
SUF = {"칠레 1부 2006 연간 합산": "/19팀 (리그 수준 추정)", "칠레 1부 2007 클라우수라": "/21팀 (Primera División 클라우수라 2007, 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)", "칠레 1부 2008 클라우수라": "/19팀 (Primera División 클라우수라 2008, 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)",
 "칠레 1부 2008": "/20팀 (Chilean Primera División (Apertura 2008), 경기 날짜에 진행 중이던 단계 순위)", "칠레 1부 2005 클라우수라": "/20팀 (Primera División 클라우수라 2005, 네 조 표를 합친 정규 단계 순위, 경기 날짜에 진행 중이던 단계)", "칠레 1부": "/16팀 (Chilean Primera División)", "칠레 2부": "/16팀 (Primera B de Chile, 리그 수준 추정)",
 "아르헨티나": "/20팀", "세리에B": "/20팀"}
# 리버 1기 리그 상대(단계별 순위): 1996 아페르투라, 1997 클라우수라·아페르투라, 1998 클라우수라
def arg_stage(d): return "아페르투라 1996" if d < "1997-02" else "클라우수라 1997" if d < "1997-08-20" else "아페르투라 1997" if d < "1998-01" else "클라우수라 1998"
AR_RANK = {"아페르투라 1996": {"Platense": 15, "Ferro": 14, "Vélez Sarsfield": 13, "San Lorenzo": 7, "Boca Juniors": 10}, "클라우수라 1997": {"San Lorenzo": 6, "Racing": 7, "Ferro": 10},
 "아페르투라 1997": {"Rosario Central": 3, "Ferro": 12, "Deportivo Español": 17, "Gimnasia LP": 6, "Gimnasia y Tiro": 20, "Newell's": 18, "Independiente": 7, "Gimnasia Jujuy": 14, "Colón": 15, "Argentinos Juniors": 8, "Boca Juniors": 2}, "클라우수라 1998": {"Ferro": 10, "Deportivo Español": 20, "Rosario Central": 13, "Boca Juniors": 6}}
