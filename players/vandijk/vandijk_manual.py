# 판다이크 수동 판정 표 (build_vandijk.py 가 exec). 근거 원문은 judgments.md.
# ---- 도움 판정(키 = TM gameId|분). (True, 근거) = 넣음, (False, 근거) = 뺌. 규칙으로 빠지는 것('Shot on goal' 등)은 빌드가 처리.
A_CHECK = {
    # 2022.2.16 챔스 16강 1차전 인터 밀란전 83분 살라 - TM(헤더) + 캐시 FotMob(피르미누 폴더) 도움자 판다이크, ESPN 도움자 빈칸
    "3714220|83": (True, "Transfermarkt·FotMob(다른 선수 폴더에 저장된 경기 기록)이 같이 판다이크 도움(코너킥 뒤 헤더 패스)으로 적음 — 두 출처 일치, ESPN은 도움자 빈칸"),
    # 셀틱 2014.8 이후 Transfermarkt 단일 출처 도움
    "2505111|57": (True, "2015.2.22 해밀턴전 57분 커먼스: The Scotsman·Sports Mole·Hello Rayo(라디오 클라이드) 경기 기사가 판다이크의 돌파 뒤 패스를 커먼스가 마무리했다고 적음"),
    "2529638|45+1": (False, "2015.3.21 던디 유나이티드전 45+1분 드나이어르: Sky Sports·Hello Rayo 기사 — 판다이크 슈팅이 상대 수비에 막혀 드나이어르에게 감(굴절·막힌 슈팅) → 도움 아님"),
    "2552233|32": (True, "2015.4.22 던디전 32분 매케이스티븐: Hello Rayo·Sports Mole 기사 — 암스트롱 프리킥을 판다이크가 머리로 떨궈 줌(헤더 패스)"),
    "2557597|65": (False, "2015.4.26 던디 유나이티드전 65분 그리피스: Sky Sports·Hello Rayo 기사 — 판다이크 헤더가 골대를 맞고 나온 것을 그리피스가 밀어 넣음(골대 리바운드) → 도움 아님"),
    "2557620|5": (True, "2015.5.24 인버네스전 5분: Sky Sports(도움 판다이크 표기)·Hello Rayo·The Scotsman·ESPN 문자 중계 — 요한센 프리킥을 판다이크가 머리로 떨궈 줌. 득점자는 공식 기록(경기장 발표·Sky·ESPN)대로 셰포비치"),
}
# ---- ESPN에만 판다이크 도움(TM 도움자는 다른 선수) — 다른 독립 출처 둘이 확인하면 넣음
ESPN_ADD = {
    "2579908|67": "2015.8.29 세인트 존스톤전 67분 멀그루 헤더: ESPN 문자 중계 '판다이크의 헤더 패스(코너킥 뒤)', Sky Sports·Hello Rayo(라디오 클라이드) 기사 — 판다이크가 골문 앞으로 다시 머리로 넘겨 멀그루가 마무리(TM은 커먼스 코너킥)",
}
# ---- 도움 행의 득점자 이름(공식 기록과 TM이 다른 경우)
NAME_FIX = {"2557620|5": "Stefan Šćepović"}
# ---- 새 팀-시즌 순위 라벨. 키 = TM gameId 또는 (상대, 8월 기준 시즌). 값은 tools/league_rank_apply.py 가 라벨로 계산(승점 표 있으면 승점 방식)
SP14 = "스코틀랜드 1부 2014-15 {}위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)"
FORCE = {
    ("Ross County FC", "2013-14"): "스코틀랜드 1부 2013-14 7위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)",
    "2460604": "아이슬란드 1부 2014 3위/12팀 (Úrvalsdeild karla (Pepsideild))",   # KR 레이캬비크(달력 연도 시즌 진행 중 7월 예선, 최종 3위)
    ("Heart of Midlothian FC", "2014-15"): "스코틀랜드 2부 2014-15 1위/10팀 (Scottish Championship, 리그 수준 추정)",
    ("Aberdeen FC", "2014-15"): SP14.format(2),
    ("Inverness Caledonian Thistle FC", "2014-15"): SP14.format(3),
    ("Dundee United FC", "2014-15"): SP14.format(5),
    ("Dundee FC", "2014-15"): SP14.format(6),
    ("Hamilton Academical FC", "2014-15"): SP14.format(7),
    ("Partick Thistle FC", "2014-15"): SP14.format(8),
    ("Motherwell FC", "2014-15"): SP14.format(11),
    ("St. Johnstone FC", "2015-16"): "스코틀랜드 1부 2015-16 4위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)",
}
