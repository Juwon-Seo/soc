# 도움 개별 판정(build_marchisio.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 두 번째 기록 출처가 없는 Transfermarkt 도움 — 경기 기사로 장면 확인(넣음)
    "2007-05-19|19": (True, "TM(Pass) + ANTARA 경기 기사(2007.5.19) '델 피에로가 19분 마르키시오의 스루패스를 마무리'"),
    "2007-09-20|44": (True, "TM(Corner) 단독 — 2014.8 전 선례대로 넣음. UEFA.com 경기 기사 '피콜로가 오른쪽 코너킥을 헤더로'(코너킥 골은 같으나 찬 선수 이름 없음), Goal.com 회고 기사는 피콜로 골만 적음"),
    "2012-08-11|101": (True, "TM(Pass) + LaPresse 경기 기사 '아사모아의 패스를 받은 마르키시오가 오른발 바깥쪽으로 부치니치에게 멋진 도움', 유벤투스 공식 회고 기사 '마르키시오가 공을 잡아 부치니치에게 바로 내줌'"),
    "2012-12-01|67": (True, "TM(Pass) + AP 경기 기사(SI.com) '마르키시오의 크로스를 지오빈코가 대각선 슛으로'(ESPN 해설만 부치니치 도움)"),
    "2013-04-28|86": (True, "TM(Pass) + Arab News 경기 기사 '마르키시오가 옆으로 내준 공을 비달이 한 번 잡고 슛', Sports Mole 경기 기사도 마르키시오 패스"),
    "2015-04-07|59": (True, "TM(Corner) + Sports Mole 문자 중계 '마르키시오의 코너킥을 보누치가 발리로'"),
    # 뺌
    "2015-02-07|14": (False, "도움자 출처 충돌: 유벤투스 공식 경기 기사 '모라타의 스루패스를 받은 테베스'·ESPN 해설과 경기 기사 모라타 도움·Libero 경기 기사 'al 14', servito da Morata' — Transfermarkt만 마르키시오"),
    "2015-02-07|65": (False, "슈팅 리바운드: 마르키시오의 중거리 슛이 골대를 맞고 나온 공을 모라타가 넣음(유벤투스 공식 경기 기사·Sports Mole)"),
    "2011-10-22|6": (False, "슈팅 굴절: 마르키시오의 낮은 슛을 마트리가 가까이서 방향만 바꿔 넣음(Fox Sports(AP)·Al Jazeera·Sports Mole 경기 기사, Blitz Quotidiano 경기 기록 'tiro al volo e Matri si inserisce sporcando la traiettoria'·문자 중계 'Marchisio che tira da fuori area al volo ma Matri di punta devia in rete'). ESPN 기록만 도움으로 셈"),
    "2012-09-02|53": (False, "슈팅 리바운드: 마르키시오의 왼발 슛을 파델리가 막고 나온 공을 지오빈코가 넣음(LaPresse 경기 기사)"),
    "2010-03-14|7": (False, "슈팅 굴절: 마르키시오의 슛이 수비수 맞고 델 피에로에게(경기 기록 블로그), 다른 기록 출처 도움 없음"),
    "2013-01-06|24": (False, "PK 유도: 베라르디가 마르키시오를 넘어뜨려 얻은 PK(Sky Sports 경기 기사)"),
    "2014-04-10|68": (False, "상대 자책골 유도: 마르키시오의 중거리 슛이 움티티 맞고 들어감(UEFA·ESPN 움티티 자책골)"),
    "2017-04-23|17": (False, "상대 자책골 유도(무뇨스 자책골, ESPN·TM)"),
})
