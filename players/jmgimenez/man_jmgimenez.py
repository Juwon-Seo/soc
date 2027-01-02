# 호세 히메네스 — 손으로 정한 값. build_jmgimenez.py가 exec로 읽음.
LEAGUE = {"ES1", "URU1"}
# 원자료 상대 이름 → 저장소 표기(같은 경기 자료가 있으면 그 표기가 먼저)
OPP_NAME = {
    'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio",
    "Fotballklubben Bodø/Glimt": "FK Bodø/Glimt", "AC Sparta Prague": "AC Sparta Praha",
    "Espanyol": "RCD Espanyol Barcelona", "Málaga": "Málaga CF", "Olympiacos": "Olympiacos Piraeus", "Deportivo": "Deportivo A Coruña", "Hospitalet": "CE L'Hospitalet",
    "Elche": "Elche CF", "Juventus": "Juventus FC", "Athletic Club": "Athletic Bilbao", "Levante": "Levante UD", "Barcelona": "FC Barcelona", "Granada": "Granada CF",
    "Eibar": "SD Eibar", "Valencia": "Valencia CF", "Bayer Leverkusen": "Bayer 04 Leverkusen", "Getafe": "Getafe CF", "Córdoba": "Córdoba CF",
    "Villarreal": "Villarreal CF", "Sevilla": "Sevilla FC", "Real Betis": "Real Betis Balompié", "Osasuna": "CA Osasuna", "Alavés": "Deportivo Alavés",
    "Atlético Madrid": "Atlético de Madrid", "Mirandés": "CD Mirandés", "Bayern Munich": "FC Bayern Munich",
    # 다누비오 시절 우루과이 상대(카바니·고딘·수아레스 자료 표기)
    "Central Español": "Central Español FC", "River Plate": "CA River Plate Montevideo", "Bella Vista": "CA Bella Vista", "Fénix": "CA Fénix", "Cerro Largo": "Cerro Largo FC",
    "Juventud": "Juventud de Las Piedras", "Peñarol": "CA Peñarol", "Nacional": "Club Nacional", "Defensor Sporting": "Defensor Sporting Club", "Cerro": "CA Cerro", "Racing (Montevideo)": "Racing Club de Montevideo",
}
# 같은 경기 자료가 없는 컵 경기의 대회 코드(코파 델 레이 16강까지 dc)
COMP = {"2026-12-16": "dc"}
_OK = "공개 데이터셋 + ESPN 문자 중계 도움자 + "
A_CHECK = {
    ("2014-10-19", 71): (True, _OK + "ESPN 스페인어 기사 '코케 코너킥을 히메네스가 먼 쪽 포스트에서 머리로 건드리고 마리오 수아레스가 골라인 1m 안에서 밀어 넣음', 몬테비데오 포르탈·구단 기사도 히메네스 헤더. 골키퍼·수비를 맞은 리바운드라는 서술 없음"),
    ("2015-04-04", 39): (True, _OK + "Vozpópuli '스로인을 히메네스가 머리로 흘려 줌'"),
    ("2015-04-18", 5): (True, _OK + "LaLiga 공식 사이트 도움 표기, 구단 영어 기사 '히메네스 헤더 뒤 그리즈만 오버헤드킥'"),
    ("2016-03-06", 72): (True, _OK + "몬테비데오 포르탈 '히메네스가 코너킥을 머리로 연결해 먼 쪽 포스트의 토레스가 자유로웠음', 구단 기사 '코케 코너킥, 히메네스 헤더'"),
    ("2017-01-19", 28): (True, _OK + "FourFourTwo '코케 프리킥을 골키퍼보다 먼저 머리로'"),
    ("2017-10-25", 17): (True, _OK + "Libertad Digital '히메네스가 오른쪽에서 먼 쪽 포스트로 크로스'"),
    ("2018-03-11", 44): (True, _OK + "FourFourTwo '코너킥을 머리로 그리즈만에게 떨궈 줌'"),
    ("2019-09-18", 70): (True, _OK + "UEFA 도움 기록, AFP '완벽한 헤더 패스'"),
    ("2022-02-06", 58): (True, _OK + "EFE '코너킥을 히메네스가 머리로 먼 쪽 포스트로 연장', 몬테비데오 포르탈 '데파울 코너킥을 히메네스가 먼저 머리로', Expreso '히메네스의 헤더 패스'. 구단 스페인어 기사만 쿠냐의 헤더로 적음"),
    ("2023-04-30", 20): (True, _OK + "Soccerway 기사 '히메네스의 길고 정확한 패스'"),
    ("2023-11-07", 47): (True, _OK + "UEFA 도움 기록, TNT Sports '히메네스가 골문 앞으로 머리로 되돌려 줌'"),
    ("2025-02-15", 81): (True, _OK + "The Objective '히메네스가 자기 진영에서 긴 패스, 상대 수비수가 바운드를 잘못 계산'"),
    ("2026-03-07", 5): (True, _OK + "beIN '긴 스로인을 히메네스가 머리로 흘려 줌'"),
}
