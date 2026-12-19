# 하베르츠 수동 판정 표 (build_havertz.py 가 exec). 근거 원문은 judgments.md.
# ---- 도움 판정(키 = TM gameId|분). (True, 근거) = 넣음, (False, 근거) = 뺌.
# 규칙으로 빠지는 것(PK 유도 5개, 상대 자책골 유도 1개, 상대 팀 골에 붙은 'Handball (opponent)' 표기 1개)은 빌드가 처리.
A_CHECK = {
    # 2017.2.17 아우크스부르크전 65분 치차리토 - TM만(Pass), ESPN 도움자 없음
    "2704530|65": (True, "바이어 04 공식 경기 기사('after wonderful work by Havertz the Mexican rounded off a counter-attack') · "
                          "AFP 기사(The Peninsula 게재 'another Havertz assist') — 독립 출처 2곳, 규칙 (b)"),
    # 2018.9.29 도르트문트전 39분 타 - TM 하베르츠, ESPN·Sky Sports(같은 Opta 계열) 스벤 벤더
    "3058462|39": (False, "ESPN·Sky Sports는 스벤 벤더 도움. 하베르츠로 적은 다른 출처는 바이어 04 공식 기사('Havertz ... laid the ball off to the left for Jonathan Tah') 1곳뿐이라 "
                           "2014.8 이후 단일 출처 규칙(다른 출처 2곳)을 채우지 못함"),
    # 2024.12.11 챔스 모나코전 78분 사카 - TM 유형 빈칸, ESPN 도움자 없음
    "4445091|78": (False, "살리수의 백패스 실수를 하베르츠가 압박해 골키퍼 마예츠키가 놓친 공을 사카가 빈 골문에 넣음(NBC Sports·Sports Mole 등 경기 기사, 도움 표기 없음) — "
                           "패스가 아닌 상대 실수에서 흘러나온 공이라 도움 아님"),
}
# ---- 기존 표에 없는 팀×시즌: 순위 라벨(raw/ranks.txt = Transfermarkt 최종 순위표) → tools/league_rank_apply.py 값
FORCE = {
    "3098660": "불가리아 1부 2018-19 1위/14팀 (First Professional Football League, 플레이오프·스플릿 뒤 최종 순위)",   # 루도고레츠(유로파 조별)
    "3729267": "잉글랜드 3부 2021-22 7위/24팀 (EFL League One, 리그 수준 추정)",   # 플리머스(FA컵 4라운드)
}
