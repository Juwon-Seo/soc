# 도움 개별 판정(build_lucasleiva.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거는 judgments.md 도움 절.
A_CHECK.update({
    "2010-04-08|82": (False, "다른 선수의 도움 — UEFA·lfchistory 마스체라노, AP(Fox Sports) 'Mascherano sent Torres through on goal', AFP(SGGP) 'he ran onto Mascherano's pass'(RTÉ 중계: 루카스는 그 전에 태클)"),
    "2011-10-26|54": (False, "다른 선수의 도움 — lfchistory 스피어링, Bleacher Report 'Suarez expertly controlled a Jay Spearing pass'; 신문 6곳 이상 루카스 패스 언급 없음"),
    "2017-12-14|24": (True, "TM + Foot Mercato 경기 기록 'PD Lucas Leiva' + Lance! 'recebeu um passe de Lucas Leiva para ampliar aos 24' + Football Italia(검색 발췌) 스루패스"),
    "2017-12-14|87": (True, "TM + Foot Mercato 경기 기록 'PD Lucas Leiva' + Football Italia(검색 발췌) 'running on to another inspired Lucas Leiva through ball'"),
    "2019-05-15|82": (True, "TM 코너킥 + laziostories 'Lucas Leiva swung a corner in from the left' + The42(AFP) 'powering home Lucas Leiva's corner' + Bleacher Report·Forza Italian Football"),
})
ADD_A.update({
    ("1041206", "17"): "2010.7.29 유로파리그 예선 라보트니치키 원정 은고그 — lfchistory + 신문 여러 곳(Irish Times·Independent 계열 등 lfchistory 신문 모음) 'clip home a Lucas free-kick', 'Lucas quickly took a free-kick … misjudged the bounce … Ngog lifted the ball over the goalkeeper'. TM은 요바노비치 도움, UEFA 도움 없음",
    ("1053832", "89"): "2010.11.4 유로파리그 나폴리전 제라드 — UEFA + lfchistory + Sky Sports·RTÉ 'cleverly dinking the ball over De Sanctis from substitute Lucas Leiva's through-ball'",
    ("2897315", "20"): "2018.1.28 밀란 원정 마루시치 — ESPN + 라치오 구단 중계 'Passaggio di @LucasLeiva87' + Quotidiano.net·Blitz Quotidiano 'Lucas Leiva serve con precisione Marusic'·FourFourTwo",
})
