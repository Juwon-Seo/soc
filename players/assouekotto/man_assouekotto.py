# 브누아 아수에코토 — 손으로 정한 값. build_assouekotto.py가 exec로 읽음. 근거는 judgments.md
COMP_D = {"2005-07-23": "elq", "2005-09-15": "elq", "2006-10-19": "elg", "2006-11-02": "elg", "2006-12-14": "elg", "2008-09-18": "elq", "2010-09-29": "clg", "2010-12-07": "clg",
          "2011-08-18": "elq", "2014-01-04": "dc", "2015-07-30": "elq", "2015-09-17": "elg", "2015-10-22": "elg", "2015-11-05": "elg", "2015-11-26": "elg",
          "2016-03-02": "dk", "2017-01-08": "dc", "2017-10-25": "dc", "2017-12-12": "dc", "2018-01-07": "dc"}  # 다른 선수 자료에 없는 경기의 대회 단계
def comp_of(g):
    if g["comp"] in ("FR1", "GB1", "GB2"): return "lg"
    c = {r[2] for p, r in M_BY_DATE[g["date"]] if r[1] == OPP_NAME.get(g["opp"], g["opp"])}
    return c.pop() if len(c) == 1 else COMP_D[g["date"]]
def ko_of(g, comp): return 0 if comp in ("lg", "elg", "clg") or g["date"] in TIE else 1
# 두 경기 합산(골·도움이 있는 경기): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2005-07-03": [1, 1, 0, 0, 1, 1], "2005-08-03": [2, 1, 0, 0, 1, 1], "2005-09-15": [1, 1, 0, 0, 1, 1], "2007-09-20": [1, 1, 0, 0, 1, 1], "2009-01-21": [2, 0, 4, 1, 1, 1]}
FIN_FIX = {"2005-07-03": [2, 1, 0, 1, 0, 0], "2005-09-15": [1, 1, 0, 4, 2, 0], "2007-09-20": [6, 1, 0, 1, 1, 0]}  # 1차전 + 2차전 결과
OPP_NAME = {"Besiktas JK": "Beşiktaş JK", "Dinamo 1948 Bucharest": "FC Dinamo 1948", "Wisla Krakow": "Wisla Kraków", "Heart of Midlothian": "Heart of Midlothian FC", "Rosenborg Ballklub": "Rosenborg BK",
            "Dnipro Dnipropetrovsk (-2020)": "Dnipro Dnipropetrovsk", "FC Twente": "FC Twente Enschede"}
# 프랑스컵 3경기: lensdatabase.fr 선수 경기 목록(나머지 랑스 85경기의 출전·분·스코어가 모두 같음)
ADD_GAMES = [("2005-01-08", "FRC", "A", "RC Lens", "CO Saint-Dizier", 4, 0, 90), ("2005-02-12", "FRC", "A", "RC Lens", "LOSC Lille", 2, 3, 90), ("2006-01-07", "FRC", "A", "RC Lens", "Le Mans FC", 1, 0, 6)]
# lensdatabase.fr 도움 목록에만 있는 도움(2014년 8월 이전)
ADD_ASSISTS = [("2004-05-15", "AC Ajaccio", "41", 0, 0, "Papa Bouba Diop"), ("2005-07-03", "Lech Poznań", "19", 0, 0, "Jussiê"), ("2005-10-23", "ESTAC Troyes", "21", 0, 0, "Daniel Cousin")]
MINUTE_FIX = {("2011-09-18", "90+3"): "90+3", ("2012-03-27", "90+3"): "90+4"}
A_NO = {}
SCORER = {"Hilton": "Vitorino Hilton"}
LAB_D = {"2005-07-03": "엑스트라클라사 2005-06 16위/16팀 (시즌 뒤 합병으로 맨 아래에 적힘, 승점 42로는 6위)", "2005-09-15": "엑스트라클라사 2005-06 7위/16팀", "2004-05-15": "리그1 2003-04 15위", "2005-10-23": "리그1 2005-06 17위"}
MAN_ELO = {"2005-07-03": 1395, "2005-09-15": 1365}  # 순위 도구가 정한 값
