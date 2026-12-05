# 순위표 밖 상대의 직접 라벨(build_bacca.py 안에서 exec). 근거는 judgments.md 'Elo' 절.
# 코파 리베르타도레스 2010 예선(2010.1.28): 우루과이 2009-10 시즌 연간 합산 10위/16팀(en.wiki 연간 표, 다른 선수 자료의 우루과이 분할 시즌 연간 순위 관례)
man("Racing Club de Montevideo", "2010", "우루과이 1부 2009-10 10위/16팀 (Uruguayan Primera División, 연간 합산 순위)")
# 페루 2011 데센트랄리사도(2월 12일 개막, 단일 리그): en.wiki·RSSSF 최종 5위
man("CD León de Huánuco", "2011", "페루 1부 2011 5위/16팀 (Torneo Descentralizado (Peruvian Primera División))")
# 볼리비아 아데쿠아시온 2011(1~5월): RSSSF 3위/12팀
man("Club Deportivo Oriente Petrolero", "2011", "볼리비아 1부 2011 3위/12팀 (Liga de Fútbol Profesional Boliviano Torneo Adecuación 2011, 경기 날짜에 진행 중이던 단계 순위)")
# 다른 선수 자료와 같은 라벨(리가MX 클라우수라 2011 18위)
man("Jaguares de Chiapas", "2011", "리가MX 2010-11 18위/18팀 (Liga MX Clausura 2011, 경기 날짜에 진행 중이던 단계 순위)")
# 코파 콜롬비아 2011 8강(2011.9.7): 프리메라 B 2011 피날리사시온(6월 개막) 최종 12위/18팀(es.wiki)
man("Valledupar FC", "2011", "콜롬비아 2부 2011 12위/18팀 (Categoría Primera B Torneo Finalización 2011, 경기 날짜에 진행 중이던 단계 순위, 리그 수준 추정)")
# 벨기에 2012-13: 플레이오프 뒤 최종 순위(다른 선수 자료 브뤼허 3·겡크 5·로케런 6·코르트레이크 9·샤를루아 11·리에르서 14와 같은 기준), en.wiki
BE = "벨기에 1부 2012-13 {}위/16팀 (Belgian Pro League, 플레이오프·스플릿 뒤 최종 순위)"
for o, r in [("Beerschot AC", 16), ("RAEC Mons", 7), ("Standard Liège", 4), ("Cercle Brugge", 15), ("KAA Gent", 12),
             ("Oud-Heverlee Leuven", 10), ("SK Beveren", 13), ("Zulte Waregem", 2)]:
    man(o, "2012-13", BE.format(r))
man("Debreceni VSC", "2012-13", "헝가리 1부 2012-13 6위/16팀 (Nemzeti Bajnokság I)")
# 벨기에 3부 B조 2012-13 12위/19팀(nl.wiki Derde klasse 2012-13)
man("KV Woluwe Zaventem", "2012-13", "벨기에 3부 2012-13 12위/19팀 (Derde Klasse B, 리그 수준 추정)")
man("SK Slavia Prague", "2017-18", "체코 1부 2017-18 2위/16팀 (Czech First League)")
man("FC Astana", "2017-18", "카자흐스탄 1부 2017 1위/12팀 (Kazakhstan Premier League)")
# 세군다 B 2017-18 1조 12위/20팀(en.wiki, BDFútbol)
man("SD Ponferradina", "2017-18", "스페인 3부 2017-18 12위/20팀 (Segunda División B Grupo I, 리그 수준 추정)")
# 세군다 B 2020-21 1조 A소조 1단계 3위/10팀(경기 2021.1.5 진행 중)
man("Zamora CF", "2020-21", "스페인 3부 2020-21 3위/10팀 (Segunda División B Grupo I (Subgrupo A), 경기 날짜에 진행 중이던 단계 순위, 리그 수준 추정)")
# CD 라구나 데 테네리페: 지역 리그(테르세라 RFEF 12조 순위표에 없음)
man("CD Laguna", "2021-22", "스페인 6부 2021-22 순위 없음 (Interinsular Preferente de Tenerife, 순위표를 찾지 못함; 리그 수준 추정)")
# 프리메라 B 2023 피날리사시온(7월 20일 개막) 3위/16팀(es.wiki)
man("Cúcuta Deportivo", "2023", "콜롬비아 2부 2023 3위/16팀 (Categoría Primera B Torneo Finalización 2023, 경기 날짜에 진행 중이던 단계 순위, 리그 수준 추정)")
man("Universitario de Deportes", "2024", "페루 1부 2024 1위/18팀 (Liga 1 Torneo Apertura 2024, 경기 날짜에 진행 중이던 단계 순위)")
man("LDU Quito", "2024", "에콰도르 1부 2024 2위/16팀 (Ecuadorian Serie A, 연간 합산 순위)")
# 보타포구(2024.4.3): 브라질 2024 시즌 개막(4월 13일) 전이라 2023 최종 순위(다른 선수 자료 라벨)
FORCE["4314438"] = "브라질 세리에 A 2023 5위/20팀"

# 승점·득실 표(elo/league_points_other.json)에 있는 시즌인데 map에 이 팀 이름이 없는 것: 메모리에서만 넣음(보고서에 '승점 표 map 추가 필요'로 적음)
for h_, o_, pos_ in [
    ("콜롬비아 1부 2024 피날리사시온", "Alianza FC", (0, 15)), ("콜롬비아 1부 2024 피날리사시온", "CD América de Cali", (0, 1)),
    ("콜롬비아 1부 2024 피날리사시온", "Deportes Tolima", (0, 3)), ("콜롬비아 1부 2024 피날리사시온", "Deportivo Pereira", (0, 11)),
    ("콜롬비아 1부 2024 피날리사시온", "Fortaleza CEIF", (0, 10)), ("콜롬비아 1부 2024 피날리사시온", "Once Caldas", (0, 6)),
    ("콜롬비아 1부 2025 아페르투라", "Envigado FC", (0, 17)), ("콜롬비아 1부 2025 아페르투라", "Fortaleza CEIF", (0, 15)),
    ("콜롬비아 1부 2025 아페르투라", "Independiente Medellín", (0, 7)), ("콜롬비아 1부 2025 아페르투라", "Llaneros FC", (0, 14)),
    ("콜롬비아 1부 2025 아페르투라", "Rionegro Águilas", (0, 13)), ("콜롬비아 1부 2026 아페르투라", "Llaneros FC", (0, 13)),
    ("에콰도르 1부 2024", "LDU Quito", (0, 1)), ("페루 1부 2024", "Universitario de Deportes", (0, 0)),
    ("페루 1부 2011", "CD León de Huánuco", (0, 4)), ("헝가리 1부 2012-13", "Debreceni VSC", (0, 5)),
    ("체코 1부 2017-18", "SK Slavia Prague", (0, 1)), ("스페인 3부 2017-18", "SD Ponferradina", (1, 11)),
    ("우루과이 1부 2009-10", "Racing Club de Montevideo", (0, 9))]:
    MAP_ADD[(h_, o_)] = pos_
