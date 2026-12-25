# 밀란 슈크리니아르 — 손으로 정한 값. build_skriniar.py가 exec로 읽음.
LEAGUE = {"SK1", "IT1", "FR1", "TR1"}
# 원자료 상대 이름 → 저장소 표기(같은 경기 자료가 있으면 그 표기가 먼저)
OPP_NAME = {
    "FC ViOn Zlaté Moravce": "FC ViOn Zlate Moravce-Vrable", "FC Spartak Trnava": "Spartak Trnava", "MFK Dukla Banská Bystrica": "Dukla Banska Bystrica", "FK Dukla Banská Bystrica": "Dukla Banska Bystrica",
    "MFK Ružomberok": "MFK Ruzomberok", "AS Trenčín": "AS Trencin", "FK DAC 1904 Dunajská Streda": "DAC Dunajska Streda", "ŠK Slovan Bratislava futbal": "Slovan Bratislava", "FC VSS Košice": "MFK Kosice",
    "1. FC TATRAN Prešov": "FC Tatran Presov", "FK Železiarne Podbrezová": "FK Zeleziarne Podbrezova", "MFK Zemplín Michalovce": "MFK Zemplin Michalovce", "FK Rača Bratislava": "FK Raca Bratislava",
    "TJ ISKRA Borčice": "TJ Iskra Borcice", "ŠK Báhoň": "SK Bahon", "TJ Baník Ružiná": "TJ Banik Ruzina",
    "Associazione Sportiva Roma": "AS Roma", "Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Bologna Football Club 1909": "Bologna FC 1909", "Bayern Munich": "FC Bayern Munich",
    "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Besiktas JK": "Beşiktaş JK", "Genclerbirligi": "Genclerbirligi Ankara", "Gençlerbirliği Spor Kulübü": "Genclerbirligi Ankara", "Goztepe": "Göztepe", "Eyupspor": "Eyüpspor",
    "Slavia Praha": "SK Slavia Prague", "Shakhtar": "Shakhtar Donetsk", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "Liverpool": "Liverpool FC", "Lyon": "Olympique Lyon", "Sturm Graz": "SK Sturm Graz",
    "LOSC Lille": "LOSC Lille", "Sportsklubben Brann": "SK Brann", "Delfino Pescara 1936": "Delfino Pescara 1936",
}
# 도움 판정 (날짜, 분) → (넣음, 근거)
A_CHECK = {
    ("2014-03-01", 30): (True, "질리나 구단 경기 보고 '슈크리니아르가 앞으로 긴 공을 보냈고 룬디치가 볼레샤크와 의사소통이 안 돼 윌리앙이 쉽게 득점' — 상대가 공을 건드렸다는 서술 없음(2014년 8월 이전 단일 출처)"),
    ("2015-07-02", 59): (False, "슈팅 리바운드(데이터셋 Shot on goal)"),
    ("2019-02-17", 78): (False, "코너 뒤 흘러나온 공을 나잉골란이 슛, 그 슛이 슈크리니아르에게 살짝 굴절(Sky Sport Italia)·인테르 구단 '비켜 줌' — 슛 앞의 패스가 아님"),
    ("2019-04-14", 37): (False, "PK 유도"),
    ("2019-11-02", 75): (False, "슈팅 리바운드(스코룹스키가 막은 공을 루카쿠가 득점)"),
    ("2020-06-24", 41): (False, "PK 유도"),
    ("2023-01-18", 77): (True, "데이터셋 + 인테르 구단 보고 '슈크리니아르의 긴 패스' + Sportmediaset '슈크리니아르가 라우타로에게 길게 참'. Sky Sport Italia만 바스토니로 적음"),
    ("2025-02-02", 53): (False, "PK 유도"),
    ("2025-02-20", 63): (True, "데이터셋 + UEFA 공식 기록 + Habertürk '뒤쪽 포스트에서 머리로 안쪽으로 돌려 놓음'"),
    ("2025-10-23", 34): (False, "PK 유도"),
    ("2026-10-20", 4): (True, "UEFA 공식 기록 + Türkiye Today '도움 슈크리니아르'"),
}
_S = " (Slovak First Football League)"
# 같은 팀·시즌 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구(승점 표 포함)가 정한 값
MAN_ELO = {}
_L = {"2012-11-23": "슬로바키아 1부 2012-13 8위/12팀" + _S, "2014-03-01": "슬로바키아 1부 2013-14 2위/12팀" + _S, "2014-05-10": "슬로바키아 1부 2013-14 6위/12팀" + _S,
      "2014-07-20": "슬로바키아 1부 2014-15 6위/12팀" + _S, "2014-08-23": "슬로바키아 1부 2014-15 10위/12팀" + _S, "2014-09-20": "슬로바키아 1부 2014-15 4위/12팀" + _S,
      "2014-09-28": "슬로바키아 1부 2014-15 7위/12팀" + _S, "2014-10-22": "슬로바키아 3부 2014-15 3위/16팀 (3. Liga 브라티슬라바 조, 리그 수준 추정)", "2014-11-30": "슬로바키아 1부 2014-15 8위/12팀" + _S,
      "2015-05-05": "슬로바키아 1부 2014-15 11위/12팀" + _S, "2015-08-23": "슬로바키아 1부 2015-16 10위/12팀" + _S, "2015-09-15": "슬로바키아 1부 2015-16 8위/12팀" + _S,
      "2015-09-23": "슬로바키아 1부 2015-16 1위/12팀" + _S, "2015-10-03": "슬로바키아 1부 2015-16 8위/12팀" + _S, "2015-10-28": "슬로바키아 2부 2015-16 1위/12팀 (2. Liga 서부 정규 단계, 리그 수준 추정)"}
ELO_V = {"2012-11-23": 1358, "2014-03-01": 1464, "2014-05-10": 1372, "2014-07-20": 1354, "2014-08-23": 1304, "2014-09-20": 1426, "2014-09-28": 1351, "2014-10-22": 1033, "2014-11-30": 1341, "2015-05-05": 1300, "2015-08-23": 1307, "2015-09-15": 1343, "2015-09-23": 1527, "2015-10-03": 1343, "2015-10-28": 1234}
MAN_ELO = {d: (ELO_V.get(d, 0), l) for d, l in _L.items()}
