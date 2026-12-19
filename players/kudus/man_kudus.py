# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌, 라벨[, 손 값]). 출처는 judgments.md 상대 Elo 절.
# 순위: 그 시즌 최종 순위(영어 위키백과 시즌 순위표 = elo/league_points_other.json 표; 덴마크는 챔피언십·강등 라운드 뒤 최종 순위).
DK = " (Superliga, 챔피언십 라운드 뒤 최종 순위)"
for o, r in [("Randers FC", 11), ("FC Midtjylland", 2), ("Esbjerg fB", 3), ("Odense Boldklub", 5), ("FC Copenhagen", 1)]:
    man(o, "2018-19", f"덴마크 1부 2018-19 {r}위/14팀" + DK)
for o, r in [("Randers FC", 12), ("Silkeborg IF", 10), ("Hobro IK", 13), ("Sönderjyske Fodbold", 8), ("Lyngby Boldklub", 9),
             ("Aalborg BK", 5), ("AC Horsens", 11), ("Esbjerg fB", 14)]:
    man(o, "2019-20", f"덴마크 1부 2019-20 {r}위/14팀" + DK)
man("De Graafschap Doetinchem", "2022-23", "에이르스터 디비시(네덜란드 2부) 2022-23 10위/20팀 (Eerste Divisie)")   # en.wiki 2022–23 Eerste Divisie 10위(15승 7무 16패), 승점 표 없음 → 순위 곡선
man("Ludogorets Razgrad", "2023-24", "불가리아 1부 2023-24 1위/16팀 (First League, 플레이오프·스플릿 뒤 최종 순위)")   # en.wiki 2023–24 First Professional Football League 1위
man("FK TSC Backa Topola", "2023-24", "세르비아 1부 2023-24 3위/16팀 (Serbian SuperLiga, 플레이오프·스플릿 뒤 최종 순위)")   # en.wiki 2023–24 Serbian SuperLiga 3위
