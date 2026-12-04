# 직접 정한 상대 라벨(build_correa.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt·tables/, elo/league_points_other.json 위키백과 순위표).
# 아르헨티나 1부: 경기 날짜에 진행 중이던 단계(피날 2013 = 2013.2~6, 이니시알 2013 = 2013.8~12, 피날 2014 = 2014.2~5)의 최종 순위.
# 같은 팀의 같은 라벨 머리가 통합표에 있으면 build가 그 라벨 글자를 그대로 씀.
F13 = ("2013-02-01", "2013-07-31"); I13 = ("2013-08-01", "2013-12-31"); F14 = ("2014-01-15", "2014-06-30")
for o, rk in (("CD Godoy Cruz Antonio Tomba", 7), ("Quilmes AC", 5), ("CA Boca Juniors", 19), ("AA Argentinos Juniors", 18), ("CA Independiente", 12),
              ("AMSD Atlético de Rafaela", 11), ("CA Lanús", 3), ("CA Newell's Old Boys", 1), ("Racing Club", 6), ("Arsenal FC", 8),
              ("CA River Plate", 2), ("CA San Martín de San Juan", 9), ("Club Atlético Belgrano", 10), ("Club Atlético Tigre", 13),
              ("CA Vélez Sarsfield", 14), ("Club Estudiantes de La Plata", 15), ("CA All Boys", 16), ("CA Colón", 17), ("CA Unión (Santa Fe)", 20)):
    man(o, F13[0], f"아르헨티나 1부 2012-13 피날 {rk}위/20팀 (Torneo Final 2013 최종 순위)", F13[1])
for o, rk in (("CA San Lorenzo de Almagro", 1), ("CA Lanús", 2), ("CA Vélez Sarsfield", 3), ("CA Newell's Old Boys", 4), ("Arsenal FC", 5),
              ("Club Atlético Belgrano", 6), ("CA Boca Juniors", 7), ("AMSD Atlético de Rafaela", 8), ("Club Estudiantes de La Plata", 9),
              ("CA Rosario Central", 10), ("Club de Gimnasia y Esgrima La Plata", 11), ("Club Atlético Tigre", 12), ("AA Argentinos Juniors", 13),
              ("CD Godoy Cruz Antonio Tomba", 14), ("Club Olimpo", 15), ("CA All Boys", 16), ("CA River Plate", 17), ("Quilmes AC", 18),
              ("Racing Club", 19), ("CA Colón", 20)):
    man(o, I13[0], f"아르헨티나 1부 이니시알 2013 {rk}위/20팀", I13[1])
for o, rk in (("CA River Plate", 1), ("CA Boca Juniors", 2), ("Club Estudiantes de La Plata", 3), ("CD Godoy Cruz Antonio Tomba", 4),
              ("Club de Gimnasia y Esgrima La Plata", 5), ("CA Vélez Sarsfield", 6), ("CA Colón", 7), ("CA Rosario Central", 8), ("CA Lanús", 9),
              ("Club Olimpo", 10), ("CA Newell's Old Boys", 12), ("Club Atlético Tigre", 13), ("Quilmes AC", 14), ("Club Atlético Belgrano", 15),
              ("AMSD Atlético de Rafaela", 16), ("Arsenal FC", 17), ("Racing Club", 18), ("AA Argentinos Juniors", 19), ("CA All Boys", 20)):
    man(o, F14[0], f"아르헨티나 1부 피날 2014 {rk}위/20팀 (Torneo Final 2014)", F14[1])
# 코파 아르헨티나 2012-13 하부 리그 상대(2013.8.13, 끝난 2012-13 시즌): raw/tables/wiki_ARG_ArgentinoA_2012-13
man("Club Gimnasia y Esgrima (Conc. del Uruguay)", "2013-08-13", "아르헨티나 3부 2012-13 5위/12팀 (Torneo Argentino A 남부 조 1단계 순위, 2단계 11위/11팀, 리그 수준 추정)")
# 리베르타도레스 2014: 에콰도르는 연간 합산 순위(기존 라벨 형식), 2014 시즌 진행 중 → 최종 연간 합산 2위(raw/tables/wiki_ECU1_2014 Aggregate table)
man("Independiente del Valle", "2014-02-01", "에콰도르 1부 2014 2위/12팀 (Ecuadorian Serie A, 연간 합산 순위)", "2014-05-31")
# 리가MX 2025-26: 경기 날짜에 진행 중이던 단계의 정규리그 최종 순위(elo/league_points_other.json 위키백과 표, 리길야는 그 단계 정규리그 순위)
A25 = ("2025-07-01", "2025-12-31"); C26 = ("2026-01-01", "2026-06-30")
for i, o in enumerate(("Deportivo Toluca", "Tigres UANL", "CD Cruz Azul", "CF América", "CF Monterrey", "Deportivo Guadalajara", "Club Tijuana",
                       "FC Juárez", "CF Pachuca", "UNAM Pumas", "Santos Laguna", "Querétaro FC", "Club Necaxa", "Atlas Guadalajara",
                       "Atlético de San Luis", "Mazatlán FC", "Club León FC", "Puebla FC"), 1):
    man(o, A25[0], f"리가MX 2025-26 {i}위/18팀 (Liga MX 아페르투라 2025, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", A25[1])
for i, o in enumerate(("UNAM Pumas", "Deportivo Guadalajara", "CD Cruz Azul", "CF Pachuca", "Deportivo Toluca", "Atlas Guadalajara", "Tigres UANL",
                       "CF América", "Club Tijuana", "Club León FC", "Querétaro FC", "FC Juárez", "CF Monterrey", "Atlético de San Luis",
                       "Club Necaxa", "Mazatlán FC", "Puebla FC", "Santos Laguna"), 1):
    man(o, C26[0], f"리가MX 2025-26 {i}위/18팀 (Liga MX 클라우수라 2026, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", C26[1])
# 스페인 하부 리그 코파 델 레이 상대: raw/tables/wiki_ESP3_2017-18, wiki_ESP4_2020-21
man("Lleida CF", "2018-01-09", "스페인 3부 2017-18 7위/20팀 (Segunda División B 3조, 리그 수준 추정)", "2018-01-20")
man("CD Cardassar", "2020-12-16", "스페인 4부 2020-21 8위/11팀 (Tercera División 11조 1단계 A조, 리그 수준 추정)")
# 아르헨티나 클라우수라 2026(리버 플레이트): 두 조 통합 순위, 조별 단계 종료 뒤(raw/tables/wiki_ARG1_2026 Clausura Zone A·B 표를 승점·득실·득점 순으로 합침; 기존 라벨과 같은 방식)
C26A = ("2026-07-01", "2026-12-31")
for o, rk in (("AA Argentinos Juniors", 4), ("CA Vélez Sarsfield", 6), ("Club Atlético Belgrano", 12), ("CA Banfield", 24), ("Racing Club", 25), ("CA Aldosivi", 28),
              ("CA Lanús", 9), ("Instituto ACC", 2)):
    man(o, C26A[0], f"아르헨티나 1부 클라우수라 2026 {rk}위/30팀 (두 조 통합 순위, 조별 단계 종료 뒤)", C26A[1])
man("CA Huracán", C26A[0], "아르헨티나 1부 클라우수라 2026 17위/30팀", C26A[1])   # 기존 라벨 재사용(통합 순위로는 16위, 다른 선수 자료와 같은 값 유지)
# 북중미 챔스 2026 1라운드(2월): 2026 캐나다 리그 개막 전 → 끝난 2025 시즌 정규리그 1위(raw/tables/wiki_CPL_2025)
man("Forge FC", "2026-02-01", "캐나다 1부 2025 1위/8팀 (Canadian Premier League, 정규리그 순위)", "2026-02-28")
# 코파 델 레이 2018-19 하부 리그 상대: raw/tables/wiki_ESP4_2018-19_G5
man("UE Sant Andreu", "2018-10-01", "스페인 4부 2018-19 5위/21팀 (Tercera División 5조, 리그 수준 추정)", "2018-12-31")
