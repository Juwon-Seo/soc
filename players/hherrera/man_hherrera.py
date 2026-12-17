# 직접 라벨: man(TM 상대 이름, 시즌, 라벨) / mand(TM 상대 이름, 경기 날짜, 라벨). 출처는 judgments.md 5절.
# 리가MX: 경기 날짜에 진행 중이던 단계(아페르투라·클라우수라)의 정규리그 최종 순위(raw/ligamx_stage_tables.csv, en.wiki 시즌 문서·단계별 순위표).
# 리길라(플레이오프)는 같은 단계 정규리그 순위, 리그스컵 멕시코 상대는 경기 날짜에 진행 중이던 아페르투라 순위.
_MX = "경기 날짜에 진행 중이던 단계의 정규리그 순위"
mand("Tecos FC", "2012-02-11", f"리가MX 2011-12 18위/18팀 (Liga MX 클라우수라 2012, {_MX})")      # 에스투디안테스 테코스 클라우수라 2012 18위
mand("CF América", "2012-05-05", f"리가MX 2011-12 3위/18팀 (Liga MX 클라우수라 2012, {_MX})")     # 리길라 8강 2차전, 클라우수라 2012 정규 3위
mand("CF Atlante", "2013-01-05", f"리가MX 2012-13 18위/18팀 (Liga MX 클라우수라 2013, {_MX})")     # 클라우수라 2013 1라운드, 최종 18위
mand("Santos Laguna", "2013-02-10", f"리가MX 2012-13 6위/18팀 (Liga MX 클라우수라 2013, {_MX})")
mand("Santos Laguna", "2023-07-25", f"리가MX 2023-24 9위/18팀 (Liga MX 아페르투라 2023, {_MX})")   # 리그스컵 2023 조별(아페르투라 2023 진행 중)
mand("Querétaro FC", "2025-02-26", f"리가MX 2024-25 12위/18팀 (Liga MX 클라우수라 2025, {_MX})")
mand("Mazatlán FC", "2025-09-27", f"리가MX 2025-26 16위/18팀 (Liga MX 아페르투라 2025, {_MX})")
# 포르투갈(같은 팀×시즌 다른 선수 자료 없음): en.wiki 시즌 최종 순위
man("SC Olhanense", "2013-14", "포르투갈 1부 2013-14 16위/16팀")
man("Académica Coimbra", "2014-15", "포르투갈 1부 2014-15 15위/18팀")
man("Leixões SC", "2018-19", "포르투갈 2부 2018-19 7위/18팀")        # 타사 드 포르투갈 8강 상대, LigaPro 2018-19 7위
# MLS·USL(US 오픈컵 상대는 그 해 USL 챔피언십 컨퍼런스 정규리그 최종 순위)
man("Portland Timbers", "2024", "MLS 2024 15위/29팀")
man("Detroit City FC", "2024", "USL 동부 2024 3위/12팀 (USL Championship)")
man("El Paso Locomotive FC", "2026", "USL 서부 2026 3위/12팀 (USL Championship)")
man("Louisville City FC", "2026", "USL 동부 2026 4위/13팀 (USL Championship)")
