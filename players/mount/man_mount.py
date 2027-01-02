# 메이슨 마운트 — 손으로 정한 값. build_mount.py가 exec로 읽음.
LEAGUE = {"NL1", "NL1PO", "GB1", "GB2", "GB2PO"}
# 원자료 상대 이름 → 저장소 표기(같은 경기 자료가 있으면 그 표기가 먼저)
OPP_NAME = {"Società Sportiva Lazio S.p.A.": "SS Lazio", "Fußballclub Red Bull Salzburg": "Red Bull Salzburg", "Bayern Munich": "FC Bayern Munich",
            "Sociedade Esportiva Palmeiras": "SE Palmeiras", "Al-Hilal Saudi Football Club": "Al-Hilal SFC", "Malmö Fotbollförening": "Malmö FF",
            "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki",
            "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "FC Viktoria Plzen": "FC Viktoria Plzeň"}
# 골 시각 고침(문자 중계·soccerbase가 함께 적은 분): (날짜, 원자료 분) → 분
MINFIX = {("2018-04-29", "68"): "67", ("2021-12-01", "29"): "30", ("2018-02-11", "44"): "43"}
# 상대 Elo를 손으로 정한 경기(새 상대): 승점 표로 계산한 값
MAN_ELO = {
    "2018-08-14": (1245, "잉글랜드 4부 2018-19 14위/24팀 (EFL League Two, 리그 수준 추정)"),
    "2019-05-15": (1644, "챔피언십 2018-19 3위/24팀"),
}
# 뺀 도움 (날짜, 분) → 까닭
A_NO = {
    ("2019-09-28", 50): "PK 유도(조르지뉴 PK)",
    ("2022-10-11", 21): "PK 유도(조르지뉴 PK)",
    ("2018-01-20", 13): "상대 자책골 유도(회그 자책골)",
    ("2020-09-26", 93): "골키퍼가 막은 슈팅의 리바운드(에이브러햄)",
    ("2022-11-02", 30): "하베르츠에게 보낸 크로스가 중간에 다른 선수에게 맞고 방향이 바뀌어 자카리아에게 감(구단 기사), 문자 중계·UEFA 모두 도움 없음",
}
