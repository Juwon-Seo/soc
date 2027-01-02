# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름(괄호 연도 뺀 것), 시즌(이 선수 시즌 구분), 라벨[, 손 값]). 출처는 judgments.md 5절.
# 순위: 그 시즌 최종 순위(RSSSF arme06~09 최종표, en.wiki 시즌 문서 = elo/league_points_other.json 표). 달력 연도 시즌 진행 중 경기도 최종 순위.
_ARM = "Armenian Premier League"
# 2006(RSSSF arme06): 시라크 7위/8팀
man("FC Shirak Gyumri", "2006", f"아르메니아 1부 2006 7위/8팀 ({_ARM})")
# 2007(RSSSF arme07): 바난츠(현 우라르투) 2, 미카 3, 아라라트 4, 간자사르 5, 시라크 6, 킬리키아 8
for _o, _r in [("FC Urartu Yerevan", 2), ("MIKA Ashtarak", 3), ("FC Ararat Yerevan", 4), ("Gandzasar Kapan", 5), ("FC Shirak Gyumri", 6), ("FC Kilikia Yerevan", 8)]:
    man(_o, "2007", f"아르메니아 1부 2007 {_r}위/8팀 ({_ARM})")
# 2008(RSSSF arme08): 아라라트·퓨니크 59점 동률 → 우승 플레이오프(2008.11.19 퓨니크 2-1) 뒤 최종 순위. 간자사르 3, 미카 4, 율리시스 6, 시라크 7
for _o, _r in [("Gandzasar Kapan", 3), ("MIKA Ashtarak", 4), ("FC Ulisses Yerevan", 6), ("FC Shirak Gyumri", 7)]:
    man(_o, "2008", f"아르메니아 1부 2008 {_r}위/8팀 ({_ARM})")
# 2008 2부(First League, RSSSF arme08): 파타니 예레반(아르메니아 U-17 대표 팀이 리그에 참가) 8위/8팀
man("FC Patani", "2008", "아르메니아 2부 2008 8위/8팀 (Armenian First League, Patani Yerevan — U-17 대표 팀)")
# 2009(en.wiki 2009 Armenian Premier League = 승점 표): 율리시스 3, 바난츠(현 우라르투) 4, 간자사르 5
for _o, _r in [("FC Ulisses Yerevan", 3), ("FC Urartu Yerevan", 4), ("Gandzasar Kapan", 5)]:
    man(_o, "2009", f"아르메니아 1부 2009 {_r}위/8팀 ({_ARM})")
# 유로파 예선 2009-10 2차 예선 파르티잔 민스크(2009년 당시 이름 MTZ-RIPO 민스크, 2010년 개명): 벨라루스 1부 2009(달력 연도) 최종 11위/14팀
man("Partizan Minsk", "2009-10", "벨라루스 1부 2009 11위/14팀 (Belarusian Premier League, 당시 MTZ-RIPO 민스크)")
# 유로파 예선 2009-10 3차 예선 인테르블록 류블랴나: 슬로베니아 1부 2009-10(7월 개막, 경기는 시즌 중) 최종 9위/10팀
man("NK Interblock Ljubljana", "2009-10", "슬로베니아 1부 2009-10 9위/10팀 (PrvaLiga)")
# 우크라이나 1부(en.wiki 시즌 순위표 = 승점 표): 일리치베츠 마리우폴 2009-10 12위, 아르세날 키이우 2012-13 8위, 카르파티 2012-13 14위
man("FC Mariupol", "2009-10", "우크라이나 1부 2009-10 12위/16팀 (Ukrainian Premier League)")
man("Arsenal Kyiv", "2012-13", "우크라이나 1부 2012-13 8위/16팀 (Ukrainian Premier League)")
man("Karpaty Lviv", "2012-13", "우크라이나 1부 2012-13 14위/16팀 (Ukrainian Premier League)")
# 코파 이탈리아 2021-22 16강 레체: 세리에B 2021-22 1위(en.wiki = 승점 표)
man("US Lecce", "2021-22", "세리에B 2021-22 1위/20팀")
# 챔스 2026-27 리그 단계 샤흐타르(2026.10.21): 우크라이나 1부 2026-27 진행 중 → 현재 순위(en.wiki 2026–27 Ukrainian Premier League, 2026.12.14 갱신) 2위/16팀
man("Shakhtar Donetsk", "2026-27", "우크라이나 1부 2026-27 2위/16팀 (2026년 12월 14일 현재 순위)")
