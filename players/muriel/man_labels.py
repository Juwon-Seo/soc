# 순위표 밖 상대의 직접 라벨(build_muriel.py 안에서 exec). 근거는 judgments.md '상대 Elo' 절.
# 세르비아 2015-16: Transfermarkt 표(챔피언십 그룹 4위 = 전체 4위), 다른 선수 자료(파르티잔 2위 등)와 같은 기준. 경기(2015.8.6) 때 시즌 진행 중(7월 개막)
man("FK Vojvodina Novi Sad", "2015-16", "세르비아 1부 2015-16 4위/16팀 (Serbian SuperLiga, 플레이오프·스플릿 뒤 최종 순위)")
# 레가 프로 2016-17 지로네 B 10위/20팀(Transfermarkt 표; 다른 선수 자료 포자 지로네 C 1위와 같은 형식)
man("FC Bassano", "2016-17", "이탈리아 3부 2016-17 10위/20팀 (Lega Pro Girone B, 리그 수준 추정)")
# 엑스트라클라사 2023-24 최종 7위/18팀(Transfermarkt 표, 다른 선수 자료와 같은 형식)
man("Raków Częstochowa", "2023-24", "엑스트라클라사 2023-24 7위/18팀 (리그 수준 추정)")
# 레드불 뉴욕 2025: 다른 선수 자료 'New York Red Bulls' 2025 라벨 그대로
man("Red Bull New York", "2025", "MLS 2025 18위/30팀")
# 스포르팅 크리스탈 2026.5.20(리베르타도레스 조별): 페루 2026 아페르투라 12위/18팀(Transfermarkt 표, 다른 선수 자료 같은 단계 라벨 형식)
man("Club Sporting Cristal", "2026", "페루 1부 2026 12위/18팀 (Liga 1 Torneo Apertura 2026, 경기 날짜에 진행 중이던 단계 순위)")
# 바랑키야 FC(코파 콜롬비아 2026.7.22·7.29): 프리메라 B 2026 피날리사시온(7월 1일 개막) 진행 중, 최종 순위표를 찾지 못함 → 그 단계 기준값
man("Barranquilla FC", "2026", "콜롬비아 2부 2026 순위 없음 (Categoría Primera B Torneo Finalización 2026, 순위표를 찾지 못함; 리그 수준 추정)")
# 캐벌리 FC 2024.2.27(북중미 챔스 1라운드): 캐나다 2024 시즌(4월 개막) 전 → 직전 2023 정규리그 1위/8팀(CPL 실드, 위키백과·canpl.ca)
FORCE["4262332"] = "캐나다 1부 2023 1위/8팀 (Canadian Premier League, 2024 시즌 개막 전이라 직전 시즌 순위)"

# 승점·득실 표(elo/league_points_other.json)에 있는 시즌인데 map에 이 팀 이름이 없는 것: 메모리에서만 넣음(보고서 '승점 표 map 추가 필요')
# 리가MX 2025-26 'Club Necaxa'는 넣지 않음: 같은 이름을 쓰는 다른 선수 자료(jba·srm)가 순위 곡선 값 1515로 있어 map을 넣으면 그 선수들 값도 1491로 바뀜 → 보고만 함
for h_, o_, pos_ in [
    ("MLS 2025", "Red Bull New York", (0, 17)),
    ("세르비아 1부 2015-16", "FK Vojvodina Novi Sad", (0, 3)), ("엑스트라클라사 2023-24", "Raków Częstochowa", (0, 6)),
    ("콜롬비아 1부 2026 아페르투라", "Asociación Deportivo Pasto", (0, 2)), ("콜롬비아 1부 2026 아페르투라", "Atlético Nacional", (0, 0)),
    ("콜롬비아 1부 2026 아페르투라", "Boyacá Chicó FC", (0, 17)), ("콜롬비아 1부 2026 아페르투라", "CD América de Cali", (0, 3)),
    ("콜롬비아 1부 2026 아페르투라", "Cúcuta Deportivo", (0, 18)), ("콜롬비아 1부 2026 아페르투라", "Deportivo Cali", (0, 8)),
    ("콜롬비아 1부 2026 아페르투라", "Deportivo Pereira", (0, 19)), ("콜롬비아 1부 2026 아페르투라", "Independiente Santa Fe", (0, 6)),
    ("콜롬비아 1부 2026 아페르투라", "Internacional de Bogotá", (0, 7)), ("콜롬비아 1부 2026 아페르투라", "Jaguares de Córdoba", (0, 15))]:
    MAP_ADD[(h_, o_)] = pos_
