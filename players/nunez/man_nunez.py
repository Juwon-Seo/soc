# 직접 정한 상대 라벨(build_nunez.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt, raw/tables/ 영어 위키백과 순위표).
man("CA Fénix", "2018-01-01", "우루과이 1부 2018 연간 12위/16팀 (Uruguayan Primera División, 연간 합산 순위)", "2018-12-31")        # en.wiki 2018 Aggregate table 12위
man("CA Boston River", "2019-01-01", "우루과이 1부 2019 연간 9위/16팀 (Uruguayan Primera División, 연간 합산 순위)", "2019-12-31")   # en.wiki 2019 Aggregate table 9위
S19 = "세군다 2019-20 {}위/22팀"   # en.wiki Template:2019–20 Segunda División table
for o, rk in (("SD Huesca", 1), ("Albacete Balompié", 17), ("CD Tenerife", 12)):
    man(o, "2019-08-01", S19.format(rk), "2020-08-31")
man("Rangers FC", "2020-08-01", "스코틀랜드 1부 2020-21 1위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)", "2021-07-31")   # en.wiki 2020–21 Scottish Premiership 우승
man("GD Estoril Praia", "2020-08-01", "포르투갈 2부 2020-21 1위/18팀 (Liga Portugal 2)", "2021-07-31")          # en.wiki 2020–21 Liga Portugal 2 우승
man("SC Covilhã", "2021-08-01", "포르투갈 2부 2021-22 16위/18팀 (Liga Portugal 2)", "2022-07-31")               # en.wiki 2021–22 Liga Portugal 2
man("Al-Wahda FC", "2025-08-01", "UAE 프로리그 2025-26 5위/14팀 (UAE Pro League)", "2026-07-31")                # en.wiki 2025–26 UAE Pro League 최종 5위
