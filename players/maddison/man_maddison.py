# 직접 정한 상대 라벨(build_maddison.py가 읽음). 순위 출처는 judgments.md 4절(raw/tables 영어 위키백과 순위표).
L1_15 = "잉글랜드 3부 2014-15 {}위/24팀 (Football League One, 리그 수준 추정)"     # en.wiki 2014–15 Football League One 최종 순위표
man("Oldham Athletic", "2014-08-01", L1_15.format(15), "2015-07-31")
man("Crawley Town", "2014-08-01", L1_15.format(22), "2015-07-31")
man("Worcester City", "2014-08-01", "잉글랜드 6부 2014-15 9위/22팀 (Conference North, 리그 수준 추정)", "2015-07-31")   # en.wiki 2014–15 Football Conference, Conference North 표
L1_16 = "잉글랜드 3부 2015-16 {}위/24팀 (Football League One, 리그 수준 추정)"     # en.wiki 2015–16 Football League One
man("Millwall FC", "2015-08-01", L1_16.format(4), "2016-07-31")
man("Crewe Alexandra", "2015-08-01", L1_16.format(24), "2016-07-31")
man("Chesterfield FC", "2015-08-01", L1_16.format(18), "2016-07-31")
SP_17 = "스코틀랜드 1부 2016-17 {}위/12팀 (Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)"   # en.wiki Template:2016–17 Scottish Premiership table
for o, rk in (("Rangers FC", 3), ("Partick Thistle FC", 6), ("Kilmarnock FC", 8), ("Dundee FC", 10)):
    man(o, "2016-08-01", SP_17.format(rk), "2017-07-31")
man("Swindon Town", "2017-08-01", "잉글랜드 4부 2017-18 9위/24팀 (EFL League Two, 리그 수준 추정)", "2018-07-31")   # en.wiki 2017–18 EFL League Two
CH_18 = "챔피언십 2017-18 {}위/24팀"     # en.wiki 2017–18 EFL Championship
for o, rk in (("Aston Villa", 4), ("Ipswich Town", 12), ("Reading FC", 20)):
    man(o, "2017-08-01", CH_18.format(rk), "2018-07-31")
man("Burton Albion", "2019-08-01", "잉글랜드 3부 2019-20 12위/23팀 (EFL League One, 리그 수준 추정)", "2020-07-31")   # 2019–20 리그 원 최종(경기당 승점 순, 베리 제외 23팀)
man("Zorya Lugansk", "2020-08-01", "우크라이나 1부 2020-21 3위/14팀 (Ukrainian Premier League)", "2021-07-31")   # en.wiki 2020–21 Ukrainian Premier League
man("Ferencvárosi TC", "2024-08-01", "헝가리 1부 2024-25 1위/12팀 (Nemzeti Bajnokság I)", "2025-07-31")   # en.wiki 2024–25 Nemzeti Bajnokság I
