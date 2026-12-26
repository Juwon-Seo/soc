# 도움 개별 판정(build_mertesacker.py가 exec로 읽음). key "현지 날짜|TM 분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    "2004-11-13|34": (True, "TM(Pass) + hannover96online.de 경기 기사 'Vorarbeit Mertesacker', '메르테자커가 바로 최전방 공격수에게 연결'"),
    "2005-10-01|8": (True, "TM(Header) + hannover96online.de 경기 기사 'Vorarbeit Mertesacker', '코너킥에서 헤더로 델루라 발 앞에 떨어뜨림'"),
    "2005-11-26|83": (False, "슈팅 리바운드: TM 유형 빈칸, hannover96online.de 경기 기사 '메르테자커의 헤더를 골키퍼 마호가 막았으나 하셰미안이 튀어나온 공(Abpraller)을 차 넣음'"),
    "2007-10-06|57": (True, "TM(Header) + ESPN 해설 'Assisted by Per Mertesacker with a headed pass'"),
    "2008-09-13|83": (True, "TM(Pass) + ESPN 해설 'Assisted by Per Mertesacker following a set piece situation'"),
    "2008-11-01|42": (True, "TM(Header) + ESPN 해설 'Assisted by Per Mertesacker following a corner'"),
    "2009-04-05|80": (True, "TM(Header) + ESPN 해설 'Assisted by Per Mertesacker with a headed pass following a corner'"),
    "2009-04-16|73": (True, "TM(Header) + UEFA 공식 기록 도움, piir.ch 기사 모음 '피사로가 메르테자커의 헤더를 골로 연결해 3:3'"),
    "2009-09-23|82": (True, "TM(Header)만 — 열 수 있는 두 번째 출처 못 찾음(2014.8 이전 TM 도움, 선례대로 넣음)"),
    "2009-12-03|34": (True, "TM(Header) + UEFA 공식 기록 도움, piir.ch 기사 모음 '옌센 코너킥, 메르테자커 헤더'"),
    "2010-03-06|75": (True, "TM(Pass) + ESPN 해설 'Assisted by Per Mertesacker'"),
    "2014-01-24|27": (True, "TM(Header) + 경기 기사(Sports Mole 'Per Mertesacker flicks the ball on from a corner ... Podolski to nod home', FourFourTwo, Bleacher Report)"),
    "2014-10-18|13": (True, "TM(유형 빈칸) + ESPN 경기 기록·해설 도움 + 경기 기사(Camden New Journal 'Alexis Sanchez picked up a pass from Per Mertesacker', Bleacher Report 'Per Mertesacker won possession just inside Hull's half and quickly passed to Sanchez')"),
    "2017-09-28|25": (True, "TM(Header) + ESPN 경기 기록·해설·UEFA 공식 기록 도움 + 경기 기사(Sky Sports 'Walcott's corner was glanced on by Per Mertesacker', Sports Mole 'heads the ball into the path of Holding')"),
})
