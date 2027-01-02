# 도움 개별 판정(build_emerson.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거는 judgments.md 도움 절.
A_CHECK.update({
    "2003-10-15|63": (True, "TM 도움(패스), UEFA 경기 기록에는 도움 없음 — 2014.8 이전 TM 단일 출처 도움 선례대로 넣음(반박하는 장면 기사 없음)"),
    "1999-10-19|12": (False, "슈팅 리바운드 — TM 도움 유형 'Shot on goal'(키르스텐 12분 1-1 동점골), UEFA 경기 기록 도움 없음, DFB 데이터센터는 득점자만(도움·장면 없음)"),
})
ADD_A.update({})
