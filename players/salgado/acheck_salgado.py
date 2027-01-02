# 도움 개별 판정(build_salgado.py가 exec로 읽음). key "현지 날짜|TM 분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 경기 기사로 장면 확인(넣음)
    "2000-02-26|52": (True, "TM(Pass) + El País 경기 기록 '살가도가 박스 안으로 넣어 준 공을 모리엔테스가 아벨라르도 앞에서 돌아서며 마무리'"),
    "2004-02-07|23": (True, "TM(Cross) + El País 경기 기록 '베컴의 긴 패스를 받은 살가도가 골라인까지 가서 뒤로 내준 공을 호나우두가 밀어 넣음', ESPN 24분 호나우두 골"),
    "2006-12-03|82": (True, "TM(유형 빈칸) + ESPN 선수 통계 도움 1(82분 호베르투 카를루스 골)"),
    "2011-05-22|22": (True, "TM(유형 빈칸) + ESPN 해설 'Assisted by Míchel Salgado'·ESPN 선수 통계 도움 1(22분 로버츠 골)"),
    # 슈팅 리바운드로 확인(뺌)
    "2000-03-18|33": (False, "슈팅 리바운드: TM 유형 'Shot on goal'(모리엔테스 문전 밀어 넣기), El País 기사는 '라울이 살가도에게 띄워 준 패스가 골의 시작'으로 적어 살가도의 슈팅 뒤 리바운드 골과 맞음(살가도가 직접 내준 패스라는 기록 없음)"),
    "2003-09-13|75": (False, "슈팅 리바운드: TM 'Shot on goal', Irish Times 경기 기사 '비사리가 살가도의 슈팅을 잡지 못하자 라울이 해트트릭 완성'·soccer-spain.com 경기 기록 'following up after Michel Salgado shot spilled by keeper'"),
    "2002-01-08|81": (False, "슈팅 리바운드: TM 'Shot on goal'(지단 골), 장면을 적은 경기 기사·다른 기록 못 찾음 — 규칙대로 뺌"),
})
