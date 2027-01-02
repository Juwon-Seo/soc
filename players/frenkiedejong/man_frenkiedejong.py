# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌, 라벨[, 손 값]). 출처는 judgments.md 상대 Elo 절.
# 순위: 그 시즌 최종 순위(영어 위키백과 시즌 순위표 = elo/league_points_*.json 표).
man("PSV Eindhoven", "2017-18", "에레디비시 2017-18 1위")   # 같은 시즌 PSV 행이 다른 선수 자료에 없음. en.wiki 2017–18 Eredivisie 1위(승점 표 map에 'PSV Eindhoven' 없음 → 순위 곡선 값, 정본 map 추가 필요)
man("ASV De Dijk Amsterdam", "2017-18", "네덜란드 3부 2017-18 17위/18팀 (Tweede Divisie, 리그 수준 추정)")   # en.wiki 2017–18 Tweede Divisie 17위(10승 0무 24패, 강등)
