# 도움·골 개별 판정(build_miranda.py가 exec로 읽음). key "현지 날짜|TM 분" -> (넣음 여부, 근거). 근거는 judgments.md 4·5절.
A_CHECK.update({
    "2007-10-13|51": (False, "다른 선수의 헤더 뒤 리바운드 — Tribuna do Paraná 기사: 브레누의 헤더를 골키퍼가 쳐낸 공을 안드레 지아스가 넣음"),
    "2008-11-02|29": (False, "골키퍼가 쳐낸 리바운드 — Jornal de Brasília 기사(미란다 헤더 → 골키퍼 → 보르제스)"),
    "2009-03-05|49": (False, "골키퍼가 쳐낸 리바운드 — Jornal de Brasília 기사(미란다 헤더 → 골키퍼 → 보르제스)"),
    "2010-04-04|44": (True, "TM + Tribuna do Paraná 'O zagueiro recuperou a bola no meio-campo, avançou e tocou para Marlos'"),
    "2013-02-10|89": (True, "TM + ESPN 해설 'Assisted by Miranda following a corner'(구단 글은 아르다 투란의 코너킥이라고만 적음)"),
    "2013-09-18|64": (False, "막힌 슈팅 뒤 리바운드 — Fox Sports(Omnisport) 'Miranda, whose shot was blocked. The ball then fell to Arda', Público. UEFA·ESPN 도움 없음"),
    "2016-02-03|48": (True, "TM 패스 + ESPN 경기 기록 도움자 미란다"),
    "2020-08-09|22": (True, "TM + ESPN 도움 + China Daily 'Miranda nodded the ball into the box' + South China Morning Post(검색 발췌) 'following a Joao Miranda header from a corner'"),
    "2021-05-16|57": (True, "TM + ESPN 'headed pass following a corner' + Gazeta Esportiva 'Benítez cobrou escanteio, Miranda desviou no primeiro pau e … Gabriel Sara chegou a tempo para completar'"),
    "2021-12-06|67": (True, "TM + ESPN + Gazeta Esportiva 'após lançamento de Miranda para completar de primeira'"),
    "2022-02-03|25": (True, "TM + ESPN 도움 + Gazeta Esportiva 'Após cobrança de escanteio, Miranda desviou no primeiro pau, e Alisson completou' + ABCdoABC"),
})
ADD_A.update({
    ("2242977", "47"): "2013.5.8 셀타 원정 디에고 코스타 — ESPN 'Assisted by Miranda with a headed pass following a corner' + AP(Fox Sports) \"connected with Miranda's back-header\" + 구단 경기 글(검색 발췌). TM은 도움을 득점자 본인으로 적음",
    ("2603978", "90+3"): "2015.8.23 아탈란타 요베티치 — ESPN 'Assisted by Miranda' + 인테르 구단 글 'Jovetic received a throw-in from Miranda on the left' + Sky Sports(검색 발췌)",
})
# 골 시각: 다른 출처 다수 쪽(TM -> 고친 값)
EV_MIN_FIX.update({
    ("2243011", "89", "33357"): "90+2",   # 2012.11.25 세비야
    ("2243108", "89", "39152"): "90+4",   # 2013.2.10 라요 원정 팔카오(도움)
    ("2299544", "99", "33357"): "98",     # 2013.5.17 코파 델 레이 결승
    ("2367040", "1", "33357"): "11",      # 2013.11.6 아우스트리아 빈
    ("86077", "48", "33357"): "49",       # 2007.10.31 아메리카-RN
})
PK_FIX.update({("3477613", "63", "33357"): 1})   # 2004.11.28 비토리아: Tribuna do Paraná "outro pênalti … Miranda se apresentou, cobrou"
