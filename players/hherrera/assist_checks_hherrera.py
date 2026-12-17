# 2014.8 이후 Transfermarkt 단일 도움(ESPN keyEvent에 에레라 도움 없음) 개별 판정: key "현지 날짜|분" -> (넣음 여부, 근거). judgments.md 4절.
A_CHECK = {
    "2014-10-25|24": (False, "ESPN 문자 중계가 킨테로 골 도움을 카세미루로 적음(반대 출처), 에레라 도움 기사 없음"),
    "2014-12-06|24": (False, "EFE 경기 기사(elespectador.com): 잭슨 두 골은 올리베르 왼쪽 크로스·중거리 슛, 에레라는 47분 골 — 반대 출처"),
    "2015-01-10|10": (True, "TM + Bola na Rede 경기 기사('Herrera … serviu com precisão o aparecimento voraz de Jackson')"),
    "2015-02-07|28": (True, "TM + Bola na Rede 경기 기사(알레스 산드루 → 에레라 → 잭슨, '두 개의 훌륭한 도움')·Mediotiempo 기사"),
    "2015-02-07|60": (True, "TM + Bola na Rede 경기 기사(에레라 왼쪽 크로스를 카세미루가 먼 쪽 골대에서 밀어 넣음)"),
    "2015-03-01|82": (True, "TM + RTP 경기 중계(에레라가 수비 뒤로 넣은 패스)·로이터(Yahoo·Eurosport) 'set up by Hector Herrera's defence-splitting pass'"),
    "2015-05-03|90": (True, "TM + EFE 경기 기사(ESPN Deportes 게재 '아프로베초 운 헤니알 파세 엔트레 리네아스 델 멕시카노 엑토르 에레라')"),
    "2016-02-21|77": (True, "TM + Lance! 경기 기사(에레라가 살려 가운데로 보낸 공을 에반드루가 헤더)·Bola na Rede 기사"),
    "2016-05-22|91": (True, "TM + La Jornada 기사('vistosa chilena a pase de Herrera')·Gazeta Esportiva 기사(에레라 크로스)"),
    "2016-12-29|49": (True, "TM + Bola na Rede 경기 기사(코너킥 뒤 남아 있던 마르카누가 에레라 크로스를 마무리)"),
    "2017-12-21|11": (False, "경기 기사(Sábado·Bola na Rede)에 도움자 없음(Bola na Rede는 브라이미가 소아르스에게 여러 번 공을 줬다고만 적음) — 두 번째 출처 없음"),
    "2018-02-21|58": (False, "경기 기사(Sábado): 마레가 슛을 골키퍼가 쳐내고 세르지우 올리베이라 재차 슛 뒤 소아르스 골 — 에레라 도움 아님(반대 출처)"),
    "2019-05-25|41": (True, "TM + Lance!·Gazeta Esportiva·Sky Sport Italia 경기 기사(에레라 크로스를 소아르스가 헤더)"),
    "2024-09-14|48": (True, "TM + 휴스턴 다이너모 공식 경기 기사(에레라가 왼쪽에서 찔러 준 공을 도시가 방향만 바꿔 골, '에레라의 시즌 4번째 도움')"),
}
