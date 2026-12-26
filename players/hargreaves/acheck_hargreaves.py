# 도움 개별 판정(build_hargreaves.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거는 judgments.md 도움 절.
# 도움 28개 모두 2014.8 전: TM 경기 기록 기준(선례). 제외 유형(PK 유도)은 뺌. 경기 기사로 장면을 확인한 것은 근거를 적고,
# 기사가 혼자 만든 골로 적은 것은 뺌(보완 조사).
A_CHECK.update({
    "2001-08-24|57": (True, "TM(Corner) + Irish Times 경기 기사·UEFA 슈퍼컵 2001 역사 기사 '살리하미지치가 하그리브스의 코너킥을 머리로 넣어 1-3'"),
    # 보완 조사(분데스리가·포칼 TM 단독 도움 20개를 경기 기사로 다시 찾음)
    "2000-09-16|37": (True, "TM + Tagesspiegel 2000.9.19 기사 '엘베르의 동점골을 하그리브스가 준비(Vorarbeit)' · 하그리브스 '나는 패스만 했다' (tagesspiegel.de/sport/fc-bayern-munchen-neuer-spieler-beim-urlaub-in-kanada-entdeckt-714013.html)"),
    "2001-11-03|70": (True, "TM(Free kick) + Berliner Zeitung 2001.11.5 경기 기사 '하그리브스의 감아 찬 프리킥을 파울루 세르지우가 머리카락으로 스쳐 1-0' (berliner-zeitung.de/archiv/…-wer-mit-den-gaensen-fliegt-li.731094)"),
    "2002-03-09|72": (True, "TM(Pass) + Tagesspiegel 2002.3.9 경기 기사 '하그리브스의 패스(Zuspiel)를 받은 세르지우가 골키퍼 옌치 쪽으로 달려가 차 넣음' (tagesspiegel.de/sport/der-zwang-zum-sieg-881503.html)"),
    "2002-03-23|88": (True, "TM(Cross) + Tagesspiegel 2002.3.23 경기 기사 '하그리브스의 크로스를 엘베르가 6m에서 머리로' (tagesspiegel.de/sport/meister-der-schmerzen-883579.html)"),
    "2004-11-10|69": (True, "TM(Free kick) + Tagesspiegel 2004.11.11 경기 기사 '하그리브스가 프리킥을 페널티 지역으로 띄우고 발라크가 머리로 2-0' (tagesspiegel.de/sport/ein-tierisches-vergnugen-1169623.html); Berliner Zeitung 2004.11.12 발라크 헤더 70분"),
    "2003-09-20|64": (False, "경기 기사가 혼자 만든 골로 적음 — Tagesspiegel 2003.9.21 '산타크루스가 멋진 단독 돌파 뒤(nach feinem Solo) 동점골(64분)' (tagesspiegel.de/sport/was-furs-herz-1045390.html), TM(유형 빈칸) 말고 하그리브스 도움 근거 없음"),
})
