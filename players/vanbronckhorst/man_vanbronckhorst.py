# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌(이 선수 시즌 구분), 라벨[, 손 값]). 출처는 judgments.md.
# 순위: 그 시즌 최종 순위(위키백과 시즌 문서 = elo/league_points_*.json 표가 있으면 그 표, 감점 전 경기장 성적 순).
# 1993-94 에레디비시 승강 플레이오프(나콤페티티) 상대 — 영어 위키백과 1993–94 Eerste Divisie 최종 순위(18팀): AZ 3위(42점), ADO 덴하흐 7위(38점)
man("AZ Alkmaar", "1993-94", "에이르스터 디비시(네덜란드 2부) 1993-94 3위/18팀")
man("ADO Den Haag", "1993-94", "에이르스터 디비시(네덜란드 2부) 1993-94 7위/18팀")
# KNVB컵 1995-96 8강 MVV(1995-96 에이르스터 디비시 11위/18팀, league_points_other 표)
man("MVV Maastricht", "1995-96", "에이르스터 디비시(네덜란드 2부) 1995-96 11위/18팀")
# 챔스 예선 1997-98 재즈 포리: 핀란드 1부 1997 최종 7위/10팀(달력 연도 시즌, 경기 1997.8.13은 시즌 중 → 최종 순위, league_points_other 표)
man("FC Jazz Pori", "1997-98", "핀란드 1부 1997 7위/10팀 (Veikkausliiga)")
# 에레디비시 1997-98(league_points_big5 밖 — league_points_other 표): 더흐라프스합 11위, 헤이렌베인 6위, 로다 14위
man("De Graafschap Doetinchem", "1997-98", "에레디비시 1997-98 11위")
man("SC Heerenveen", "1997-98", "에레디비시 1997-98 6위")
man("Roda JC Kerkrade", "1997-98", "에레디비시 1997-98 14위")
# UEFA컵 예선 1998.7.22 셸본(중립 Prenton Park): 1998-99 리그는 8월 개막 → 끝난 1997-98 시즌 최종 2위/12팀(같은 달 세인트 패트릭스 1997-98 라벨 선례)
man("Shelbourne FC", "1998-99", "아일랜드 1부 1997-98 2위/12팀 (League of Ireland Premier Division)")
# SPL 1998-99(10팀): 셀틱 2위, 킬마녹 4위. 1999-2000: 셀틱 2위
man("Celtic FC", "1998-99", "스코틀랜드 1부 1998-99 2위/10팀 (Scottish Premier League)")
man("Kilmarnock FC", "1998-99", "스코틀랜드 1부 1998-99 4위/10팀 (Scottish Premier League)")
man("Celtic FC", "1999-00", "스코틀랜드 1부 1999-00 2위/10팀 (Scottish Premier League)")
