# 도움 개별 판정(build_ldiarra.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    "2009-12-08|80": (True, "TM(Pass) + UEFA 경기 기사 'Ronaldo latched on to a Lassana Diarra pass'(UEFA 경기 기록·ESPN 경기 기록은 도움자 없음, ESPN 해설 'following a fast break')"),
    "2011-02-02|93": (True, "TM(Pass) + Libertad Digital 문자 중계 '라스가 오른쪽에서 올린 공을 아데바요르가 가슴으로 받아 골'(ESPN 경기 기록 도움자 없음)"),
    "2013-11-24|65": (True, "TM(2014.8 전 선례, Pass) — ESPN 경기 기록 도움자 없음, Sports.ru 문자 중계는 '은도예가 페널티 지역 앞에서 공을 받아 수비수를 제치고 골'(패스한 선수 이름 없음), Sport-Express·SBS(AFP) 기사도 도움자 없음"),
})
