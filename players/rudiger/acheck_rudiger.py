# 도움 개별 판정(build_rudiger.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 4절.
A_CHECK.update({
    # 2017.4.4 코파 이탈리아 준결승 2차전 라치오전 43분 엘샤라위: TM 'Cross', ESPN keyEvent 도움자 없음, UEFA·soccerbase 도움 자료 없음
    "2017-04-04|43": (False, "굴절: Eurosport.it 경기 기사 '뤼디거의 크로스를 데 브레이가 빗맞혀(svirgola) 엘샤라위가 오른발로 1-1' — 상대 수비 굴절, ESPN 도움자 없음"),
    # 2021.11.23 챔스 조별 유벤투스전 25분 찰로바: TM 도움 유형 빈칸, ESPN 'following a corner', UEFA 경기 기록 도움자 없음
    "2021-11-23|25": (False, "의도하지 않은 몸 맞음(굴절): Irish Examiner 경기 기사 '코너킥 공이 뤼디거의 어깨에 맞고 골문 앞으로 튀어(bounced back across goal from Rudiger's shoulder)', Irish Times 경기 기사 '라비오에 스친 공이 뤼디거의 팔뚝에 맞고(cannoned into the forearm) 찰로바 앞으로 — 반응할 시간이 없었음', NBC Sports 경기 기사 '코너킥이 거의 알아채지 못한 뤼디거에 맞고 굴절(deflected off a hardly-aware Antonio Rudiger)' 찰로바 하프발리 — UEFA 기록 도움자 없음, TM 유형 빈칸(ESPN만 도움)"),
    # 2014년 8월 뒤 TM + ESPN 한 곳 도움 6개: 경기 기사로 패스 장면 확인(넣음)
    "2014-11-28|31": (True, "TM + ESPN 도움자·해설(코너킥 뒤) + 슈투트가르트 구단 공식 경기 보고(vfb.de) '코너킥에서 뤼디거가 머리로 넘겨 준 공(nod-on)에 하르니크가 가장 빨리 반응해 근거리 헤더' + Sport1 경기 기사 '뤼디거가 프라이부르크 페널티 지역에서 머리로 연결(verlängerte per Kopf), 하르니크가 골잡이답게 마무리'"),
    "2017-01-22|55": (True, "TM + ESPN 도움자·해설(크로스) + AFP 경기 기사(차이나 데일리) 뤼디거 크로스를 제코가 무루를 제치고 발리 + FourFourTwo 경기 기사 '무루를 힘으로 이기고 뤼디거의 크로스를 가까이서 발리(volley in Antonio Rudiger's cross)' · AS 로마 공식 인터뷰 기사"),
    "2017-04-01|12": (True, "TM + ESPN 도움자·해설(코너킥 뒤 헤더 패스) + AS 로마 공식 경기 보고 '파레데스 코너킥을 뤼디거가 니어포스트에서 머리로 넘겨(flicked it on) 제코가 무릎으로' + FourFourTwo 경기 기사 '파레데스 코너킥을 뤼디거가 머리로 넘겨(flicked on) 제코가 무릎으로'"),
    "2017-09-09|50": (True, "TM + ESPN 도움자·해설 + FourFourTwo 경기 기사 '뤼디거가 내준 공(teed up)을 캉테가 오른발로 왼쪽 아래 구석' + Bola.com 경기 기사 '캉테가 뤼디거의 패스(umpan Antonio Rudiger)를 살려 골'"),
    "2017-09-20|13": (True, "TM + ESPN 해설 도움 + Yahoo(텔레그래프) 경기 기사 '뤼디거가 수비에서 공을 몰고 나와 휘어 차 준 크로스를 케네디가 먼 쪽 포스트에서 원터치로' + Evening Standard 경기 기사(Yahoo 게재) '케네디가 뤼디거의 대각선 패스(diagonal)를 침착하게 마무리'"),
    "2023-11-29|84": (True, "TM + ESPN 도움자·해설 + Yardbarker 경기 기사 '골문 40야드 앞에서 뤼디거의 짧은 패스를 받아 돌아서 카이우스테를 제치고' 중거리 슛 + Football Italia 경기 기사 득점 기록 '도움 뤼디거(Assist: Antonio Rüdiger)'(본문 서술은 중거리 슛만, 굴절·리바운드 묘사 없음)"),
})
