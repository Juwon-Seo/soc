# 도움 개별 판정(build_moutinho.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 2014.8 이후 ESPN keyEvent·UEFA 경기 기록에 도움자가 없는 Transfermarkt 도움 — 경기 기사로 판정
    "2016-01-03|28": (False, "Transfermarkt 단독(쿠프 드 프랑스 64강 생장보리외전 라지 골, 프리킥) — ESPN·Foot Mercato·Maxifoot·FourFourTwo·Sky 기사에 도움자·장면 서술 없음"),
    "2016-01-03|47": (False, "Transfermarkt 단독(같은 경기 발룰리 골, 패스) — 경기 기사에서 장면을 찾지 못함"),
    "2016-01-20|102": (True, "Transfermarkt 크로스 + Maxifoot 경기 기사 '무티뉴의 크로스 뒤 파샬리치 골(1-2, 103분)'"),
    "2016-02-09|38": (True, "Transfermarkt 프리킥 + AP 경기 기사(Fox News) '무티뉴의 크로스를 바카요코가 헤더' + Maxifoot 경기 기사 '무티뉴-바카요코 콤비'"),
    "2017-01-06|66": (True, "Transfermarkt 프리킥 + ESPN 문자 중계 도움자 무티뉴 + Maxifoot 경기 기사 '무티뉴의 프리킥에 제르맹 헤더(2-1)'(Corse Net Infos 기사는 베르나르두 실바 프리킥으로 적음 — 다수 쪽)"),
    "2017-02-01|103": (True, "Transfermarkt 코너킥 + ESPN 문자 중계 '글리크 골, 무티뉴 도움'"),
    "2019-07-25|93": (False, "상대 골키퍼 실책(굴절) — Express & Star '무티뉴의 크로스를 오닐 골키퍼가 놓쳐 비나그르가 밀어 넣음', Sportsmole·Irish Times도 골키퍼 실수로 서술(Sporting Life 문자 중계는 도움으로 적음)"),
    "2023-10-19|62": (False, "Transfermarkt 단독(유형 빈칸) — A Bola·DN 경기 기사는 '상대 진영에서 공을 빼앗은 뒤(레보르두자의 볼 실수) 알바루 자알루가 감아 찬 골'로 서술, ESPN 도움자 없음"),
})
