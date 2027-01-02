# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌, 라벨[, 손 값]). 출처는 judgments.md 4절.
# 우루과이 1부 2002(RSSSF uru02): 경기 날짜에 진행 중이던 단계 순위. 클라시피카토리오는 18팀 전체 표, 클라우수라는 상위 10팀 리그 표
man("Montevideo Wanderers FC", "2002", "우루과이 1부 2002 클라시피카토리오 8위/18팀 (Uruguayan Primera División 클라시피카토리오 2002, 경기 날짜에 진행 중이던 단계 순위)")
man("Juventud de Las Piedras", "2002", "우루과이 1부 2002 클라시피카토리오 17위/18팀 (Uruguayan Primera División 클라시피카토리오 2002, 경기 날짜에 진행 중이던 단계 순위)")
man("Club Deportivo Maldonado", "2002", "우루과이 1부 2002 클라우수라 9위/10팀 (Uruguayan Primera División 클라우수라 2002, 경기 날짜에 진행 중이던 단계 순위)")
# 같은 팀 두 번째 경기(2002.11.24)는 클라우수라 → 날짜별로 다르므로 MAN_D로 따로
MAN_D = {("Montevideo Wanderers FC", "2002-11-24"): "우루과이 1부 2002 클라우수라 8위/10팀 (Uruguayan Primera División 클라우수라 2002, 경기 날짜에 진행 중이던 단계 순위)"}
# 파라과이 1부 2015 클라우수라(es.wiki Torneo Clausura 2015 순위표): 경기 날짜에 진행 중이던 단계 순위
man("Club General Díaz de Luque", "2015", "파라과이 1부 2015 클라우수라 8위/12팀 (APF División de Honor 클라우수라 2015, 경기 날짜에 진행 중이던 단계 순위)")
man("Club Sol de América", "2015", "파라과이 1부 2015 클라우수라 6위/12팀 (APF División de Honor 클라우수라 2015, 경기 날짜에 진행 중이던 단계 순위)")
man("CD Santaní", "2015", "파라과이 1부 2015 클라우수라 7위/12팀 (APF División de Honor 클라우수라 2015, 경기 날짜에 진행 중이던 단계 순위)")
man("Club Libertad Asunción", "2015", "파라과이 1부 2015 클라우수라 4위/12팀 (APF División de Honor 클라우수라 2015, 경기 날짜에 진행 중이던 단계 순위)")
# 쉬페르리그 최종 순위(elo/league_points_other.json 위키백과 순위표)
man("Antalyaspor", "2006-07", "쉬페르리그 2006-07 16위/18팀")
man("Ankaraspor", "2006-07", "쉬페르리그 2006-07 8위/18팀")
man("Galatasaray", "2006-07", "쉬페르리그 2006-07 3위/18팀")
man("Antalyaspor", "2008-09", "쉬페르리그 2008-09 12위/18팀")
man("Eskisehirspor", "2009-10", "쉬페르리그 2009-10 7위/18팀")
man("Bursaspor", "2009-10", "쉬페르리그 2009-10 1위/18팀")
# 리베르타도레스 2006 결승 상대: 그해 브라질 리그 최종 순위
man("Sport Club Internacional", "2006", "브라질 세리에 A 2006 2위/20팀")
