# 도움 개별 판정(build_cromero.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # TM 도움(유형 Header)이지만 두 번째 기록 출처 없음 — 경기 기사: 로메로의 헤더를 울브스 골키퍼 조세 사가 크로스바로 쳐 낸 뒤 히샬리송이 밀어 넣음 → 슈팅 리바운드
    "2025-04-13|85": (False, "슈팅 리바운드: 토트넘 공식 경기 보고서 'Romero's header was tipped onto the bar by Jose Sa and Richarlison was there to poke home from a yard out'(ESPN 기록 도움자 없음, 다른 경기 기사도 같은 장면)"),
    # TM 도움(Header) + UEFA 기록 ASSIST이나 골은 슬라비아 지마의 자책골 — 경기 기사(Sky Sports·토트넘 공식 보고서·ESPN): 포로 코너킥을 로메로가 머리로 돌려놓고 지마가 자기 골문에 헤더
    "2025-12-09|26": (False, "상대 자책골 유도: 26분 지마 자책골(ESPN·Sky Sports 기록 자책골, 토트넘 공식 경기 보고서 'Pedro Porro's corner was flicked on by Romero and Zima tried to clear but headed into his own net instead')"),
})
