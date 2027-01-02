# 도움 개별 판정(build_alderweireld.py가 exec로 읽음). key "현지 날짜|TM 분" -> (넣음 여부, 근거). 자세한 근거는 judgments.md 도움 절.
_PL = "벨기에 프로리그 공식 사이트 문자 중계 "
A_CHECK.update({
    "2010-04-25|6": (True, "TM(Pass)만 — 구단 기록 사이트는 도움 선수 표시 없음, 경기 기사에 장면 없음(2014.8 이전 TM 도움, 선례대로 넣음)"),
    "2012-04-01|53": (True, "TM(Header) — 경기 기사 '에릭센이 페널티지역 가장자리에서 공을 받아 찬 강한 슛이 크게 굴절': 굴절된 것은 득점자의 슛이라 도움 인정"),
    "2015-12-05|15": (True, "TM + ESPN 해설, Sky Sports 'long ball', 구단 기사 'pinpoint pass'"),
    "2016-01-03|46": (True, "TM + ESPN 해설 'through ball', 구단 기사"),
    "2017-09-26|39": (True, "TM + ESPN 해설, UEFA 공식 기록, Sky Sports 'through-ball'"),
    "2019-09-14|10": (True, "TM + ESPN 해설, 구단 기사 'deep ball', 프리미어리그 공식 사이트"),
    "2019-11-30|50": (True, "TM + ESPN 해설, 구단 기사 'superb long pass'"),
    "2022-03-06|57": (True, "TM(Pass) + goal.com 문자 중계 'Assisted by Toby Alderweireld'(무스타파의 페널티지역 밖 왼발 슛), 골 장면은 The Peninsula 기사와 같음"),
    "2022-03-18|5": (True, "TM + The Peninsula 'received a long ball from Toby Alderweireld', goal.com 문자 중계"),
    "2022-07-24|31": (True, "TM + voetbalkrant 'Na een diepe bal van Alderweireld', voetbalprimeur"),
    "2022-10-07|8": (True, "TM + voetbalkrant 'schitterende lange bal', 구단 영상 기사, voetbalprimeur"),
    "2023-10-21|56": (True, "TM + " + _PL + "'Passe décisive de Toby Alderweireld d'une passe en profondeur', voetbalkrant"),
    "2023-11-04|39": (True, "TM + " + _PL + "'Passe décisive de Toby Alderweireld d'une passe en profondeur', voetbalkrant"),
    "2023-12-17|89": (True, "빗맞은 슛을 동료가 바로 이어받아 넣음(도움 인정 규칙): walfoot 'manque sa reprise mais dévie vers Ilenikhena', anderlecht-online '실패한 시도가 일레니케나에게', " + _PL + "도움, voetbalkrant 도움 표기"),
    "2024-01-21|76": (True, "빗나가던 헤더를 동료가 바로 밀어 넣음(도움 인정 규칙): voetbalkrant 'kopbal lijkt net naast te gaan', " + _PL + "도움, footmercato"),
    "2024-07-28|10": (True, "TM(Header) + " + _PL + "'d'une passe de la tête sur corner', voetbalkrant"),
    "2024-12-08|91": (False, "PK 유도: " + _PL + "'Penalty remporté par Toby Alderweireld', voetbalkrant"),
    "2025-02-02|86": (True, "TM(Pass) + " + _PL + "'Passe décisive de Toby Alderweireld', voetbalkrant"),
    "2025-05-29|86": (False, "TM에만 있는 도움: " + _PL + "는 도움 없이 'Mohamed Bayo marque du pied droit'(다른 두 골은 도움 선수를 적음), ESPN·footmercato·fichajes도 도움 없음, voetbalnieuws '어수선한 상황에 관여'뿐"),
})
