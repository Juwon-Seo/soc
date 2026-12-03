# 직접 정한 상대 라벨(build_richarlison.py가 읽음). 순위 출처는 judgments.md 4절.
B15 = "브라질 세리에 B 2015 {}위/20팀"   # en.wiki 2015 Série B 최종 순위표(승점 표 '브라질 세리에 B 2015'와 같은 순서)
for o, rk in (("Esporte Clube Vitória", 3), ("Esporte Clube Bahia", 9), ("Luverdense EC (MT)", 10), ("Oeste FC", 16),
              ("ABC Futebol Clube (RN)", 18), ("Boa EC", 19)):
    man(o, "2015-01-01", B15.format(rk), "2015-12-31")
man("Clube Atlético Mineiro", "2017-01-01", "브라질 세리에 A 2017 9위/20팀", "2017-12-31")      # en.wiki 2017 Série A 최종 순위표
man("Coritiba Foot Ball Club", "2017-01-01", "브라질 세리에 A 2017 17위/20팀", "2017-12-31")
man("Criciúma EC", "2017-01-01", "브라질 세리에 B 2017 13위/20팀", "2017-12-31")             # en.wiki 2017 Série B 최종 순위표
man("Volta Redonda Futebol Clube (RJ)", "2017-01-01",
    "브라질 3부 2017 6위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2017-12-31")   # 세리에 C 2017 최종 순위(pt.wiki 표, 8강 탈락)
man("Liverpool FC Montevideo", "2017-01-01", "우루과이 1부 2017 12위/16팀 (Uruguayan Primera División, 연간 합산 순위)", "2017-12-31")   # en.wiki 2017 연간 합산표 12위
man("CD Universidad Católica", "2017-06-01",
    "칠레 1부 2016-17 4위/16팀 (Chilean Primera División (Clausura 2017), 경기 날짜에 진행 중이던 단계 순위)", "2017-07-28")   # 통합표 2016-17/Clausura 같은 라벨(2017 Transición은 7.29 시작)
man("Lincoln City", "2019-08-01", "잉글랜드 3부 2019-20 16위/23팀 (EFL League One, 리그 수준 추정)", "2020-07-31")
man("Fleetwood Town", "2020-08-01", "잉글랜드 3부 2020-21 15위/24팀 (EFL League One, 리그 수준 추정)", "2021-07-31")
