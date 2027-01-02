# 직접 정한 상대 라벨(build_luukdejong.py가 읽음). 순위 출처: en.wiki 각 시즌 순위표(raw/tables/, raw/ranks.txt), judgments.md 4절.
# 네덜란드 아마추어(KNVB컵 상대): 2009-10 호프트클라서 = 3부, 2010-11~2015-16 톱클라서 = 3부·호프트클라서 = 4부(기존 선수 라벨과 같은 단계)
man("SC Joure", "2009-08-01", "네덜란드 3부 2009-10 14위/14팀 (Hoofdklasse (Sunday) Hoofdklasse C, 리그 수준 추정)", "2010-07-31")
man("VV Capelle", "2009-08-01", "네덜란드 3부 2009-10 2위/14팀 (Hoofdklasse (Saturday) Hoofdklasse A, 리그 수준 추정)", "2010-07-31")
man("VV Capelle", "2010-08-01", "네덜란드 3부 2010-11 6위/16팀 (Topklasse (Saturday) Zaterdag, 리그 수준 추정)", "2011-07-31")
man("VV Zwaluwen Vlaardingen", "2011-08-01", "네덜란드 4부 2011-12 9위/14팀 (Hoofdklasse (Saturday) Hoofdklasse B, 리그 수준 추정)", "2012-07-31")
man("SC Genemuiden", "2011-08-01", "네덜란드 3부 2011-12 7위/16팀 (Topklasse (Saturday) Zaterdag, 리그 수준 추정)", "2012-07-31")
man("SC Genemuiden", "2015-08-01", "네덜란드 4부 2015-16 10위/14팀 (Hoofdklasse (Saturday) Hoofdklasse C, 리그 수준 추정)", "2016-07-31")
# 에이르스터 디비시(KNVB컵 상대)
man("Helmond Sport", "2009-08-01", "에이르스터 디비시(네덜란드 2부) 2009-10 8위/20팀 (Eerste Divisie)", "2010-07-31")
man("Almere City FC", "2014-08-01", "에이르스터 디비시(네덜란드 2부) 2014-15 10위/20팀 (Eerste Divisie)", "2015-07-31")
man("Roda JC Kerkrade", "2014-08-01", "에이르스터 디비시(네덜란드 2부) 2014-15 3위/20팀 (Eerste Divisie)", "2015-07-31")
man("FC Volendam", "2017-08-01", "에이르스터 디비시(네덜란드 2부) 2017-18 14위/20팀 (Eerste Divisie)", "2018-07-31")
man("ADO Den Haag", "2022-08-01", "에이르스터 디비시(네덜란드 2부) 2022-23 12위/20팀 (Eerste Divisie)", "2023-07-31")
# 스페인 4부(코파 델 레이 상대): 2020-21 테르세라 10조 B소조 1단계(경기 날짜에 진행 중이던 단계)
man("Ciudad Lucena", "2020-08-01", "스페인 4부 2020-21 2위/11팀 (Tercera División Grupo X 소조 B, 경기 날짜에 진행 중이던 단계 순위, 리그 수준 추정)", "2021-07-31")
# 유럽 대회 상대
man("Rubin Kazan", "2011-01-01", "러시아 1부 2010 3위/16팀 (Russian Premier League)", "2011-03-11")
man("Zenit St. Petersburg", "2011-01-01", "러시아 1부 2010 1위/16팀 (Russian Premier League)", "2011-03-11")
man("FCSB", "2011-08-01", "루마니아 1부 2011-12 3위/18팀 (Liga I)", "2012-07-31")
man("SKN St. Pölten", "2014-07-01", "오스트리아 2부 2014-15 5위/10팀 (Erste Liga, 리그 수준 추정)", "2014-07-31")
# 에레디비시
man("SC Heerenveen", "2016-08-01", "에레디비시 2016-17 9위", "2017-07-31")
for o_, r_ in [("NEC Nijmegen", 6), ("Sparta Rotterdam", 8), ("Go Ahead Eagles", 9), ("SC Heerenveen", 11), ("PEC Zwolle", 12), ("Almere City FC", 13),
               ("Heracles Almelo", 14), ("RKC Waalwijk", 15), ("Excelsior Rotterdam", 16)]:
    man(o_, "2023-08-01", f"에레디비시 2023-24 {r_}위", "2024-07-31")
# 피테서 승점 18점 감점(공식 18위, 6점) — 감점 전 24점으로 폴렌담(19점)보다 위 → 피테서 17위·폴렌담 18위
man("Vitesse Arnhem", "2023-08-01", "에레디비시 2023-24 17위 (감점 전 순위)", "2024-07-31")
man("FC Volendam", "2023-08-01", "에레디비시 2023-24 18위 (감점 전 순위)", "2024-07-31")
for o_, r_ in [("NEC Nijmegen", 8), ("Heracles Almelo", 14), ("NAC Breda", 15), ("Almere City FC", 18)]:
    man(o_, "2024-08-01", f"에레디비시 2024-25 {r_}위", "2025-07-31")
