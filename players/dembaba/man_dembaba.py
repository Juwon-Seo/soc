# 뎀바 바 — 손으로 정한 값. build_dembaba.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"].replace("리그컵 ", "")
    if c in ("FR4", "BE1", "L2", "L1", "GB1", "TR1", "CSL", "SUI1"): return "lg"
    if c == "TSC": return "df"
    if c == "CLQ": return "clq"
    if c == "ELQ": return "elq"
    if c == "EL": return "elg" if r.lower().startswith("group") else "elk"
    if c == "CL": return "clg" if r.startswith("Group") else "clk" if r.startswith("Quarter") else "clsf" if r.startswith("Semi") else None
    if r.startswith(("8강", "Quarter", "quarter", "Sixth Round", "6th round")): return "dk"
    if r.startswith(("준결승", "Semi")): return "dsf"
    if r.startswith("결승"): return "df"
    if c in ("FRC", "DFB", "FAC", "LC", "TRC", "CFAC"): return "dc"
    raise KeyError((c, r))
OPP_NAME = {
    "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Nürnberg": "1.FC Nuremberg", "1. FSV Mainz 05": "1.FSV Mainz 05", "1. FC Köln": "1.FC Köln", "A.G.S Asteras Tripolis": "Asteras Tripolis", "APS Atromitos Athinon": "Atromitos Athens",
    "Associazione Sportiva Roma": "AS Roma", "Beijing Enterprises (北控)": "Beijing Enterprises", "Beijing Sinobo Guoan": "Beijing Guoan", "Beşiktaş": "Beşiktaş JK", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Energie Cottbus": "FC Energie Cottbus",
    "Erzgebirge Aue": "FC Erzgebirge Aue", "FC Ingolstadt": "FC Ingolstadt 04", "FC St. Gallen": "FC St. Gallen 1879", "Fenerbahçe": "Fenerbahce", "Gaziantepspor (- 2020)": "Gaziantepspor", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara",
    "Hansa Rostock": "FC Hansa Rostock", "Hekimoğlu Trabzon": "Hekimoglu Trabzon", "Jiangsu Guoxin-Sainty": "Jiangsu Guoxin Sainty", "KSV Roeselare": "KSV Roeselare (-2020)", "Liaoning Hongyun": "Liaoning FC", "Lierse": "Lierse SK (-2018)",
    "Lokeren": "KSC Lokeren (-2020)", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Servette": "Servette FC", "Sint-Truiden": "Sint-Truidense VV", "TSV 1860 München": "TSV 1860 Munich", "Bayern München": "FC Bayern Munich",
    "Werder Bremen": "SV Werder Bremen", "Arsenal": "Arsenal FC", "Everton": "Everton FC", "Fulham": "Fulham FC", "Liverpool": "Liverpool FC", "Chelsea": "Chelsea FC", "Burnley": "Burnley FC", "Sunderland": "Sunderland AFC",
    "Kayseri Erciyesspor": "Kayseri Erciyesspor (1966-2018)", "Mersin Talimyurdu SK": "Mersin Idmanyurdu", "Qingdao Jonoon": "Qingdao Hainiu", "Chongqing Lifan": "Chongqing Dangdai Lifan", "Guingamp B": "EA Guingamp B", "FUSC Bois-Guillaume": "FUSC de Bois-Guillaume",
    "Pacy Vallée d'Eure": "Pacy Vallée d'Eure Football", "Sarıyer": "Sariyer", "Kırklarelispor": "Kirklarelispor"}
NEW_OK = {"AS Poissy", "Sainte-Geneviève Sports", "US Sénart-Moissy", "AL Césaire-Levillain", "USON Mondeville", "CS Beaumont-le-Roger", "FC Mantois 78", "Paris SG B", "Villemomble Sports", "EA Guingamp B", "FC Dieppe", "Olympique Noisy-le-Sec",
          "Stade rennais FC B", "Sariyer", "Kirklarelispor", "Turgutluspor"}
# 출전 분을 추정한 경기(교체 여부를 적은 명단을 못 찾음)
# 같은 팀의 다른 표기(순위를 찾을 때만 씀)
SAME = {"Shijiazhuang Ever Bright": "Cangzhou Mighty Lions", "Hangzhou Greentown": "Zhejiang FC", "Tianjin Quanjian": "Tianjin Tianhai", "Ankaraspor": "Osmanlispor FK", "Tianjin Teda": "Tianjin Jinmen Tiger", "Chongqing Dangdai Lifan": "Chongqing Liangjiang Athletic", "Hebei China Fortune": "Hebei FC", "Guangzhou R&F": "Guangzhou City"}
MIN_FIX = {}
MIN_EST = {"2006-07-29", "2006-08-05", "2006-08-19", "2007-08-11", "2007-08-25"}
MINUTE_FIX = {}
A_NO = {
    ("2008-02-26", 38): "페널티킥 유도", ("2008-11-29", 88): "페널티킥 유도", ("2009-02-13", 31): "페널티킥 유도", ("2010-10-17", 82): "페널티킥 유도", ("2010-11-06", 6): "페널티킥 유도",
    ("2020-02-20", 77): "페널티킥 유도", ("2020-02-24", 43): "페널티킥 유도", ("2020-03-12", 88): "페널티킥 유도",
    ("2008-10-26", 13): "바의 슛을 골키퍼 로스트가 막은 뒤 흐른 공(기록 유형 Shot on goal)",
    ("2011-11-05", 29): "바를 향한 스로인이 바의 머리를 넘어 튄 뒤 상대 로드웰이 걷어 낸 공(nufc.com 경기 보고)",
    ("2011-11-19", 89): "바의 슛을 골키퍼 하트가 막아 흐른 공(nufc.com 경기 보고)",
    ("2012-10-21", 3): "바의 슛을 골키퍼 미뇰레가 다리로 막은 공", ("2012-11-28", 47): "바의 슛을 골키퍼 베고비치가 흘린 공", ("2012-12-26", 4): "바의 슛을 골키퍼 데헤아가 쳐낸 공",
    ("2013-05-19", 7): "바의 슛을 골키퍼 하워드가 쳐낸 공", ("2013-12-01", 55): "바가 돌린 공이 골대에 맞고 나옴", ("2013-12-04", 84): "상대(바즐리) 자책골 유도",
    ("2015-03-01", 53): "두 번째 출처 없음(2014년 8월 이후, 연 기사들은 패스한 선수를 적지 않음)",
    ("2016-05-15", 86): "두 번째 출처 없음(2014년 8월 이후 한 곳)", ("2016-07-03", 94): "두 번째 출처 없음(2014년 8월 이후 한 곳)",
    ("2018-08-15", 63): "두 번째 출처 없음(2014년 8월 이후 한 곳)", ("2018-10-28", 86): "두 번째 출처를 직접 열지 못함(Goal 기사 404, 검색 발췌만)",
}
SCORER = {}
TIE = {"2014-04-08": [2, 1, 1, 3, 1, 1], "2014-08-06": [2, 1, 2, 1, 1, 1], "2015-02-26": [2, 1, 0, 1, 1, 1], "2015-09-30": [1, 1, 0, 0, 1, 1], "2015-10-21": [2, 0, 3, 2, 1, 1],
       "2016-07-13": [1, 1, 0, 0, 1, 1], "2019-12-04": [1, 0, 0, 0, 1, 1], "2019-12-19": [2, 1, 1, 0, 1, 1]}
TIE_L2 = {"2015-09-30": [4, 1, 0], "2016-07-13": [1, 0, 0], "2019-12-04": [2, 0, 0]}
FIN_FIX = {"2015-02-26": [1, 0, 1], "2015-08-19": [3, 3, 1]}
_F4 = "프랑스 4부 2005-06 "
_F4S = "위/18팀 (CFA Groupe D, 리그 수준 추정)"
LAB_D = {"2005-10-01": "프랑스 6부 2005-06 순위 없음 (노르망디 지역 리그, 단계 미확인; 리그 수준 추정)",
         "2015-09-30": "중국 2부 2015 4위/16팀 (China League One, 리그 수준 추정)", "2015-10-21": "중국 2부 2015 4위/16팀 (China League One, 리그 수준 추정)",
         "2016-05-11": "중국 2부 2016 15위/16팀 (China League One, 리그 수준 추정)", "2016-07-13": "중국 2부 2016 1위/16팀 (China League One, 리그 수준 추정)",
         "2014-10-23": "세르비아 1부 2014-15 1위/16팀 (리그 수준 추정)", "2014-11-06": "세르비아 1부 2014-15 1위/16팀 (리그 수준 추정)",
         "2019-12-04": "튀르키예 3부 2019-20 3위/18팀 (TFF Second League White Group, 리그 수준 추정)", "2019-12-19": "튀르키예 3부 2019-20 3위/18팀 (TFF Second League White Group, 리그 수준 추정)",
         "2020-12-17": "튀르키예 3부 2020-21 9위/20팀 (TFF Second League Red Group, 리그 수준 추정)", "2021-01-13": "튀르키예 2부 2020-21 9위/18팀 (TFF 1. Lig)",
         "2006-08-05": "벨기에 1부 2006-07 4위/18팀", "2007-04-14": "벨기에 1부 2006-07 16위/18팀", "2007-04-29": "벨기에 1부 2006-07 2위/18팀", "2007-05-19": "벨기에 1부 2006-07 3위/18팀",
         "2008-05-07": "2. 분데스리가 2007-08 8위/18팀 (감점 전 순위)", "2015-01-21": "튀르키예 2부 2014-15 4위/18팀 (TFF 1. Lig)", "2015-07-19": "중국 슈퍼리그 2015 8위/16팀"}
# 순위 도구 값(league_points_add.json의 승점 표 연결 뒤)
MAN_ELO = {"2005-10-01": 895, "2005-10-08": 1000, "2005-10-21": 1173, "2006-04-22": 1118, "2006-05-06": 1073, "2006-05-13": 1057, "2006-05-20": 1071, "2006-08-05": 1588, "2007-04-14": 1361, "2007-04-29": 1689, "2007-05-19": 1625, "2008-05-07": 1507, "2010-10-27": 1502, "2014-10-23": 1512, "2014-11-06": 1512, "2015-01-21": 1250, "2015-07-19": 1292, "2016-04-03": 1300, "2016-05-27": 1331, "2016-06-15": 1352, "2016-06-19": 1321, "2016-07-13": 1313, "2018-02-10": 1403, "2019-12-04": 1130, "2019-12-19": 1130, "2020-12-17": 1083, "2021-01-13": 1182, "2021-03-03": 1455}
