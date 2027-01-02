# 프레디 과린 — 손으로 정한 값. build_guarin.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
# 국내컵·대륙 대회 단계(적지 않은 경기: 국내컵 16강까지·포르투갈 리그컵 조별·카리오카 dc, 챔스 조별 clg, 유로파 조별 elg·토너먼트 elk)
CUP = {"2006-12-19": "dk", "2009-01-28": "dk", "2009-02-04": "dsf", "2009-04-22": "dsf", "2009-05-31": "df", "2010-02-10": "dsf", "2010-03-09": "cl16", "2010-03-24": "dsf", "2010-04-14": "dsf", "2010-05-16": "df",
       "2011-01-12": "dk", "2011-02-02": "dsf", "2011-04-28": "elsf", "2011-05-05": "elsf", "2011-05-18": "elf", "2011-05-22": "df", "2013-01-15": "dk", "2013-01-23": "dsf", "2015-02-04": "dk",
       "2016-07-27": "dk", "2016-08-17": "dsf", "2017-09-29": "dsf", "2017-11-19": "df", "2017-11-26": "df"}
def comp_of(g):
    c, d, rn = g["comp"], g["date"], g["round"]
    if d in CUP: return CUP[d]
    if c in ("IT1", "FR1", "PO1", "CSL", "BRA1", "COL1"): return "lg"
    if c == "EL": return "elg" if "조별" in rn or "Group" in rn else "elk"
    return {"CL": "clg", "ELQ": "elq", "USC": "df", "POSU": "df", "CHSC": "df", "AFCL": "acl", "POCP": "dc", "POPO": "dc", "CIT": "dc", "FRL": "dc", "FRC": "dc", "CHFA": "dc", "BRC": "dc", "BRRJ": "dc"}[c]
# 골·도움이 있는 단판 경기
SINGLE = {"2008-12-13", "2010-05-16", "2010-12-11", "2011-01-12", "2011-05-18", "2012-12-18", "2013-01-15", "2013-08-18", "2013-12-04", "2016-05-11", "2017-05-02", "2017-06-21", "2018-02-26"}
def ko_of(g, comp): return int(g["date"] in SINGLE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2010-03-24": [1, 0, 0, 0, 1, 1], "2010-04-14": [2, 1, 3, 1, 1, 1], "2011-02-17": [1, 0, 0, 0, 1, 1], "2011-03-10": [1, 0, 0, 0, 1, 1], "2011-03-17": [2, 1, 1, 0, 1, 1], "2011-04-14": [2, 0, 5, 1, 1, 1],
       "2011-04-28": [1, 1, 0, 0, 1, 1], "2011-05-05": [2, 0, 5, 1, 1, 1], "2012-08-30": [2, 1, 2, 0, 1, 1], "2013-02-14": [1, 1, 0, 0, 1, 1], "2013-02-21": [2, 0, 2, 0, 1, 1], "2015-02-26": [2, 1, 3, 3, 1, 1], "2017-09-29": [2, 0, 1, 0, 1, 1]}
OPP_NAME = {"AA Coimbra": "Académica Coimbra", "ABC FC": "ABC Futebol Clube (RN)", "AD Pasto": "Deportivo Pasto", "APÓEL": "APOEL Nicosia", "AS Monaco FC": "AS Monaco", "Associacão Naval 1° de Maio": "Naval 1º de Maio",
 "Associazione Sportiva Roma": "AS Roma", "Beijing Renhe FC": "Beijing Renhe", "Beijing Sinobo Guoan FC": "Beijing Guoan", "Bologna Football Club 1909": "Bologna FC 1909", "Botafogo FR": "Botafogo de Futebol e Regatas",
 "CD La Equidad Seguros": "CD La Equidad", "CDP Junior FC": "Junior FC", "CF Estrela da Amadora": "CF Estrela Amadora", "CS Alagoano": "Centro Sportivo Alagoano (AL)", "CS Sedan Ardennes": "CS Sedan-Ardennes",
 "Ceará SC": "Ceará Sporting Club", "Changchun Yatai FC": "Changchun Yatai", "Chongqing Dangdai Lifan FC": "Chongqing Dangdai Lifan", "Chongqing Lifan FC": "Chongqing Dangdai Lifan", "Club Atlético de Madrid": "Atlético de Madrid",
 "Cruzeiro EC": "Cruzeiro Esporte Clube", "Dalian Yifang FC": "Dalian Yifang", "Dnipro Dnipropetrovsk (-2020)": "Dnipro Dnipropetrovsk", "FC Girondins de Bordeaux": "FC Girondins Bordeaux", "FC Nantes Atlantique": "FC Nantes",
 "FC Rubin Kazan": "Rubin Kazan", "Fenerbahçe SK": "Fenerbahce", "Fluminense FC": "Fluminense Football Club", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Guangzhou City (1995-2023)": "Guangzhou R&F",
 "Guangzhou Evergrande Taobao FC": "Guangzhou Evergrande Taobao", "Guangzhou FC (1954 - 2024)": "Guangzhou Evergrande Taobao", "Guangzhou R&F FC": "Guangzhou R&F", "Guizhou Hengfeng FC": "Guizhou Hengfeng", "Guizhou FC": "Guizhou Hengfeng Zhicheng",
 "Hebei China Fortune FC": "Hebei China Fortune", "Hebei FC (2010-2023)": "Hebei China Fortune", "Henan Jianye FC": "Henan Jianye", "Jiangsu FC (1994 - 2021)": "Jiangsu Suning", "Jiangsu Suning FC": "Jiangsu Suning",
 "Le Mans UC 72": "Le Mans Union Club 72", "Liaoning FC (- 2019)": "Liaoning FC", "Liaoning Hongyun FC": "Liaoning FC", "Neftchi Baku": "Neftchi PFK", "Olympique de Marseille": "Olympique Marseille", "Paris Saint-Germain FC": "Paris Saint-Germain",
 "SC Internacional": "Sport Club Internacional", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Shandong Luneng Taishan FC": "Shandong Luneng Taishan", "Shandong Taishan": "Shandong Luneng Taishan", "Shanghai SIPG FC": "Shanghai SIPG", "Shanghai Port": "Shanghai SIPG",
 "Shanghai Shenxin (-2019)": "Shanghai Shenxin", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Sport Lisboa e Benfica": "SL Benfica", "Stade Rennais FC 1901": "Stade Rennais FC", "São Paulo FC": "São Paulo Futebol Clube",
 "Tianjin Quanjian FC": "Tianjin Quanjian", "Tianjin Teda FC": "Tianjin Teda", "Tianjin Jinmen Tiger": "Tianjin Teda", "Tianjin Tianhai FC": "Tianjin Tianhai", "Toulouse FC": "FC Toulouse", "Vitória FC": "Vitória Setúbal FC", "Vitória SC": "Vitória Guimarães SC",
 "Yanbian Funde FC": "Yanbian Funde", "Águilas Doradas Rionegro": "Rionegro Águilas", "Cangzhou Mighty Lions": "Shijiazhuang Ever Bright", "Zhejiang FC": "Hangzhou Greentown"}
NAME_D = {}
# (날짜, 대회, 라운드, 홈·원정, 팀, 상대, 득점, 실점, 분): 중국 FA컵 2경기(티탄스포츠 경기 글의 명단·교체)
ADD_GAMES = [("2016-07-27", "CHFA", "8강 2차전", "A", "Shanghai Shenhua", "Tianjin Quanjian FC", 1, 0, 45),
             ("2019-05-01", "CHFA", "4라운드", "A", "Shanghai Shenhua", "Shenzhen FC", 1, 0, 90)]
ADD_GOALS = [("2013-12-04", "Trapani Calcio", "4", 0, 0, "0")]
ADD_ASSISTS = []
GOAL_EST = {}
MIN_FIX, MIN_EST = {"2017-06-21": 90, "2019-05-29": 45}, set()
MINUTE_FIX = {("2010-04-24", "58"): "56", ("2016-04-03", "59"): "58", ("2017-06-21", "56"): "53"}
# 합산 1차전은 [우리, 상대, 승부차기 0, 2차전 우리, 2차전 상대, 연장]
FIN_FIX = {"2010-03-24": [3, 1, 0, 4, 0, 0], "2011-02-17": [2, 1, 0, 0, 1, 0], "2011-03-10": [1, 0, 0, 2, 1, 0], "2011-04-28": [5, 1, 0, 2, 3, 0], "2013-02-14": [2, 0, 0, 3, 0, 0]}
A_NO = {("2013-12-04", 4): "과린 본인 골로 넣음", ("2012-04-01", 85): "PK 유도", ("2013-12-04", 44): "PK 유도", ("2015-02-15", 3): "PK 유도",
        ("2012-10-04", 42): "수비수 베르투치가 건드린 뒤의 골", ("2012-11-03", 75): "막힌 슛의 리바운드", ("2015-03-08", 72): "막힌 슛의 리바운드", ("2016-06-19", 74): "막힌 슛의 리바운드",
        ("2017-05-05", 50): "과린 프리킥을 골키퍼 쩡청이 쳐 낸 공", ("2013-09-22", 33): "상대 자책골 유도", ("2013-05-19", 12): "알바레스 슛 뒤 혼전", ("2016-04-03", 6): "모레노가 마지막으로 건드림",
        ("2019-06-14", 90): "상대가 걷어 낸 공, 다른 기록은 도움 없음"}
SCORER = {}
LAB_D = {"2011-01-29": "포르투갈 2부 2010-11 1위/16팀 (추정)", "2019-10-30": "브라질 세리에 A 2019 4위/20팀", "2021-02-07": "콜롬비아 1부 2021 아페르투라 14위/19팀 (Torneo Apertura 2021 1단계, 경기 날짜에 진행 중이던 단계 순위)"}
MAN_ELO = {"2011-01-29": 1524, "2019-10-30": 1700, "2021-02-07": 1544}
# 측정용(VARIANT 환경 변수): 쟁점 골을 뺀 값, 한 곳뿐인 도움을 뺀 값
ONE = [("2008-01-19", "84"), ("2009-12-04", "87"), ("2010-03-28", "51"), ("2011-01-12", "77"), ("2012-04-25", "37")]
VARIANTS = {
 "notrapani": "EVENTS[:] = [e for e in EVENTS if not (e['date'] == '2013-12-04' and e['type'] == 'goal')]; next(g for g in GAMES if g['date'] == '2013-12-04')['goals'] = 0",
 "nobenfica": "EVENTS[:] = [e for e in EVENTS if e['date'] != '2011-04-03']; next(g for g in GAMES if g['date'] == '2011-04-03')['goals'] = 0",
 "noone": "EVENTS[:] = [e for e in EVENTS if (e['date'], e['minute']) not in ONE]",
 "nothird": "EVENTS[:] = [e for e in EVENTS if not (e['type'] == 'assist' and (e['date'], e['minute']) in [('2009-12-08', '76'), ('2015-12-12', '86')])]",
}
