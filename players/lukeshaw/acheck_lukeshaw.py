# 도움 개별 판정(build_lukeshaw.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 2014.8 이후 TM 도움 가운데 ESPN 경기 기록에 도움자가 없는 것 — 경기 기사 2곳으로 장면 확인(넣음)
    "2020-03-05|41": (True, "TM(Pass) + Irish Times 경기 기사 'Shaw dazzled … before feeding Ighalo', RTÉ 경기 기사 'Shaw then provided the assist for Ighalo to muscle through and poke home', TNT Sports 문자 중계 'Now Shaw has an assist! He cuts in from the left and finds Ighalo neat the penalty spot'(ESPN 기록은 도움자 없음)"),
    # TM 도움이지만 상대 자책골 유도(TM 유형 'Shot on goal') — 뺌
    "2022-11-06|45": (False, "상대 자책골 유도: 제이컵 램지 자책골(TM 유형 'Shot on goal'), ESPN 기록은 자책골·도움자 없음"),
})
