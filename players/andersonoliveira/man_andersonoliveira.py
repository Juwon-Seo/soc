# 안데르송 — 손으로 정한 값. build_andersonoliveira.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {"2005-08-06": "2005-08-07", "2005-07-23": "2005-07-24"}   # RSSSF와 구단 글
COMP_D = {}
for _c, _ds in {
 "dk": "2006-03-15 2008-03-08 2008-12-03 2009-03-07 2009-12-01 2010-11-30 2013-12-18 2015-09-30",
 "dsf": "2009-01-07 2009-01-20 2009-04-19 2010-01-19 2011-04-16 2014-02-04 2016-10-26 2016-11-02",
 "df": "2006-05-14 2009-03-01", "elk": "2012-03-08", "cl16": "2008-02-20 2008-03-04 2009-03-11 2013-02-13",
 "clk": "2008-04-01 2008-04-09 2009-04-15", "clsf": "2009-04-29 2009-05-05 2011-04-26 2011-05-04", "clf": "2008-05-21 2009-05-27"}.items():
    for _d in _ds.split(): COMP_D[_d] = _c
def comp_of(g):
    if g["date"] in COMP_D: return COMP_D[g["date"]]
    return {"BRA1": "lg", "BRA2": "lg", "PO1": "lg", "GB1": "lg", "IT1": "lg", "TR2": "lg", "GAU": "dc", "PAR": "dc", "PRL": "dc", "BRC": "dc", "POPO": "dc", "CGB": "dc", "FAC": "dc", "CIT": "dc", "TKC": "dc",
            "POSU": "df", "USC": "df", "GBCS": "df", "KLUB": "cwc", "CL": "clg", "CLI": "lib"}[g["comp"]]
def ko_of(g, comp): return 0 if comp in ("lg", "clg", "lib") or g["comp"] in ("GAU", "PAR", "PRL") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2009-04-15": [2, 0, 2, 2, 1, 1], "2011-05-04": [2, 1, 2, 0, 1, 1], "2015-09-30": [2, 0, 1, 1, 1, 0], "2016-11-02": [2, 0, 1, 2, 1, 0],
       "2017-04-02": [1, 0, 0, 0, 0, 0], "2017-04-12": [2, 1, 5, 0, 0, 0]}
_CR, _CAP = "Cruzeiro Esporte Clube", "Club Athletico Paranaense|Atlético Paranaense"
OPP_NAME = {"Internacional": "Sport Club Internacional", "Cruzeiro": _CR, "Cruzeiro EC": _CR, "Vitória": "Esporte Clube Vitória", "EC Vitória": "Esporte Clube Vitória", "Atlético Paranaense": _CAP, "CA Paranaense": _CAP,
 "Santos": "Santos FC", "Guarani": "Guarani Futebol Clube (SP)", "Bahia": "Esporte Clube Bahia", "EC Bahia": "Esporte Clube Bahia", "Brasil de Pelotas": "GE Brasil (Pelotas)", "GE Brasil de Pelotas": "GE Brasil (Pelotas)",
 "Vila Nova": "Vila Nova Futebol Clube (GO)", "Caxias": "SER Caxias do Sul (RS)", "Fluminense": "Fluminense Football Club", "Fluminense FC": "Fluminense Football Club", "Gama": "Sociedade Esportiva do Gama (DF)", "Avaí": "Avaí FC",
 "Ituano": "Ituano Futebol Clube (SP)", "Criciúma": "Criciúma EC", "Náutico": "Clube Náutico Capibaribe", "Paulista": "Paulista FC (SP)", "União Barbarense": "União Barbarense FC (SP)", "Santa Cruz": "Santa Cruz FC (PE)", "Santa Cruz FC": "Santa Cruz FC (PE)",
 "União de Leiria": "UD Leiria", "AA Coimbra": "Académica Coimbra", "CF Estrela Amadora": "CF Estrela Amadora|Clube Futebol Estrela da Amadora", "Desportivo Aves (- 2020)": "Desportivo Aves|Desportivo Aves (- 2020)|CD Aves", "Naval 1º de Maio": "Naval 1º de Maio|Associação Naval 1893",
 "PFK CSKA Moskva": "CSKA Moscow", "Associazione Sportiva Roma": "AS Roma", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Società Sportiva Lazio S.p.A.": "SS Lazio", "SC Otelul Galati": "Otelul Galati",
 "Cruzeiro-RS": "EC Cruzeiro", "São Paulo-RS": "SC São Paulo (Rio Grande)", "SC São Paulo": "SC São Paulo (Rio Grande)", "Grêmio": "Grêmio Foot-Ball Porto Alegrense", "Grêmio FBPA": "Grêmio Foot-Ball Porto Alegrense", "Avenida": "EC Avenida", "Ypiranga": "Ypiranga FC",
 "CR Vasco da Gama": "Clube de Regatas Vasco da Gama", "São Paulo FC": "São Paulo Futebol Clube", "SE Palmeiras": "Sociedade Esportiva Palmeiras", "Palmeiras": "Sociedade Esportiva Palmeiras", "CA Mineiro": "Clube Atlético Mineiro",
 "Joinville EC": "Joinville Esporte Clube (SC)", "SC Recife": "Sport Club do Recife", "Coritiba": "Coritiba Foot Ball Club", "Coritiba FBC": "Coritiba Foot Ball Club", "EC São José": "Esporte Clube São José (RS)", "Veranópolis ECRC": "Veranópolis EC", "EC Juventude": "Esporte Clube Juventude",
 "Botafogo FR": "Botafogo de Futebol e Regatas", "Fortaleza EC": "Fortaleza Esporte Clube", "SC Corinthians Paulista": "Sport Club Corinthians Paulista", "AA Ponte Preta": "Associação Atlética Ponte Preta", "América FC": "América Futebol Clube (MG)",
 "Figueirense FC": "Figueirense Futebol Clube", "AC Goianiense": "Atlético Clube Goianiense", "J. Malucelli Futebol": "J. Malucelli", "Toledo Colonia Work": "Toledo Colônia Work", "PSTC": "PSTC (PR)", "FC Cascavel": "FC Cascavel (PR)",
 "Yeni Orduspor": "Yeni Orduspor", "Elazığspor": "Elazigspor", "Dersim 62 Spor": "Dersim Spor", "Afjet Afyonspor": "Afyonspor", "Medipol Başakşehir FK": "Basaksehir FK", "Gençlerbirliği SK": "Genclerbirligi Ankara", "Kardemir DÇ Karabükspor": "Kardemir Karabükspor", "Osmanlıspor FK": "Osmanlispor FK"}
NAME_D = {}
SUB, OFF = 24, 68   # 시각을 모르는 교체 투입·선발 뒤 교체: 안데르송의 시각이 있는 교체 투입 89경기 평균 24분, 선발 뒤 교체 146경기 평균 68분
MIN_FIX = {"2004-11-28": 69, "2015-02-11": SUB, "2007-04-01": 1, "2008-05-21": 1, "2009-05-16": 1}
MIN_EST = {"2004-11-28", "2015-02-11"}   # 11-28: 대신 들어온 선수가 70분에 골 → 그 전 교체
MINUTE_FIX = {}
FIN_FIX = {"2017-04-02": [5, 0, 0, 4, 0, 0]}
YES = {("2012-10-31", 22)}   # 후보 가운데 넣은 것
A_NO = {("2012-11-07", 80): "마지막 패스가 긱스라는 자료(muss.se 시즌 기록, 이미 수록된 긱스·판 페르시)와 안데르송이라는 자료(uefa.com 경기 글)가 갈림",
 ("2015-11-07", 88): "독립 출처 한 곳(globalsportsarchive)", ("2016-02-20", 68): "독립 출처 한 곳(이스타당 통신 글)", ("2016-03-26", 25): "독립 출처 한 곳(이스타당 통신 글)",
 ("2017-04-02", 84): "독립 출처 한 곳(radardabola)", ("2017-04-12", 43): "독립 출처 한 곳(radardabola)"}
SCORER = {"Carlos Tevez": "Carlos Tévez"}
_g = "브라질 5부 {0} 순위 없음 (Campeonato {1} {0} (state league); 리그 수준 추정)".format
_d4 = "브라질 4부 {} {}위/68팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)".format
LAB_D = {"2005-03-06": _g(2005, "Gaúcho"), "2016-02-20": _g(2016, "Gaúcho"), "2016-03-26": _d4(2016, 41), "2016-04-10": _d4(2016, 35), "2017-03-23": _d4(2017, 61), "2017-04-02": _g(2017, "Paranaense"), "2017-04-12": _g(2017, "Paranaense")}
# 순위 도구(league_rank_apply.py)가 league_points_add.json을 넣은 뒤 정한 값
MAN_ELO = {"2005-03-06": 1146, "2005-04-23": 1329, "2005-04-29": 1372, "2005-06-11": 1345, "2005-08-07": 1312, "2005-08-13": 1432, "2005-11-26": 1369, "2016-02-20": 1135, "2016-03-26": 1115, "2016-03-31": 1345, "2016-04-10": 1123, "2017-03-23": 1084, "2017-04-02": 1140, "2017-04-12": 1140}
# 측정용(VARIANT 환경 변수)
_rm = "EVENTS[:] = [e for e in EVENTS if e['type'] == 'goal' or (e['date'], int(e['minute_fixed'])) not in _S]"
ONE = {("2006-08-25", 45), ("2006-09-10", 88), ("2006-10-14", 85), ("2005-08-07", 69), ("2005-08-13", 38)}
VARIANTS = {"noone": "_S = ONE\n" + _rm, "nogig": "_S = {('2012-10-31', 22)}\n" + _rm, "noayl": "_S = {('2016-04-10', 44)}\n" + _rm, "noone3": "_S = ONE | {('2012-10-31', 22), ('2016-04-10', 44)}\n" + _rm,
 "braga": "A_NO.pop(('2012-11-07', 80))", "all5": "[A_NO.pop(k) for k in list(A_NO) if k[0] > '2014']",
 "state": "_S = {g['date'] for g in GAMES if g['comp'] in ('GAU', 'PAR', 'PRL')}\nGAMES[:] = [g for g in GAMES if g['date'] not in _S]\nEVENTS[:] = [e for e in EVENTS if e['date'] not in _S]"}
for _k in list(A_NO): VARIANTS["y" + _k[0].replace("-", "")] = f"A_NO.pop({_k!r})"
