# 도움 개별 판정(build_laporte.py가 exec로 읽음). 근거 기사는 judgments.md 도움 절.
# 자동 판정: 2014.8 이후 도움은 TM + ESPN 경기 기록 도움자(keyEvents)·UEFA 경기 기록 도움이면 넣음, PK 유도('Penalty: Fouled player')는 뺌.
A_CHECK.update({
    # 2023-09-22 알아흘리 홈(사우디 프로리그, 4-3 승) 17분 탈리스카 헤더 골: TM 도움 유형 'Header', ESPN 경기 기록에는 도움자 없음.
    # 경기 기사 3곳이 장면 묘사: The National(2023-09-22, 알렉스 텔리스의 긴 프리킥을 라포르트가 머리로 떨궈 탈리스카가 헤더),
    # Saudi Gazette(라포르트가 먼 쪽에서 머리로 탈리스카에게), es.soccerway 경기 기사(텔리스 코너킥을 라포르트가 먼 쪽에서 따내 탈리스카에게) — 세트피스 종류만 다름
    "2023-09-22|17": (True, "TM 'Header' + 경기 기사 3곳 장면 묘사(The National·Saudi Gazette·es.soccerway: 텔리스 세트피스를 라포르트가 머리로 떨궈 탈리스카 헤더)"),
})
