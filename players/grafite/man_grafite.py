# 그라피치 — 통합표·같은 경기 자료에 없는 상대의 직접 라벨(build_grafite.py가 exec). 순위 출처는 judgments.md 5절.
# 브라질 세리에 A·B·C: elo/league_points_other.json의 위키백과 최종 순위표(공식 최종 순위 순)와 raw/tables 대조.
A = "브라질 세리에 A"; B = "브라질 세리에 B"
man("Esporte Clube Bahia", "2001-01-01", f"{A} 2001 8위/28팀", "2001-12-31")
man("Santos FC", "2004-01-01", f"{A} 2004 1위/24팀 (감점 전 순위)", "2004-12-31")
man("Marília AC (SP)", "2005-01-01", f"{B} 2005 2위/22팀", "2005-12-31")
man("Guarani Futebol Clube (SP)", "2005-01-01", f"{B} 2005 3위/22팀", "2005-12-31")
man("Ituano Futebol Clube (SP)", "2005-01-01", f"{B} 2005 10위/22팀", "2005-12-31")
man("Atlético de Sorocaba (SP)", "2005-01-01", "브라질 3부 2005 1위/4팀 (Campeonato Brasileiro Série C 2005 1단계 조 순위, 리그 수준 추정)", "2005-12-31")
man("Botafogo de Futebol e Regatas", "2015-01-01", f"{B} 2015 1위/20팀", "2015-12-31")
man("Paysandu SC", "2015-01-01", f"{B} 2015 7위/20팀", "2015-12-31")
man("Clube de Regatas Brasil (AL)", "2015-01-01", f"{B} 2015 11위/20팀", "2015-12-31")
man("Clube Náutico Capibaribe", "2016-01-01", f"{B} 2016 5위/20팀", "2016-12-31")
man("Esporte Clube Bahia", "2016-01-01", f"{B} 2016 4위/20팀", "2016-12-31")
man("AD Confiança", "2016-01-01", "브라질 3부 2016 13위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2016-12-31")
man("Salgueiro AC", "2016-01-01", "브라질 3부 2016 14위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2016-12-31")
man("SD Juazeirense (BA)", "2016-01-01", "브라질 4부 2016 12위/68팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2016-12-31")
man("Campinense Clube (PB)", "2016-01-01", "브라질 4부 2016 15위/68팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)", "2016-12-31")
man("Clube de Regatas Brasil (AL)", "2017-01-01", f"{B} 2017 15위/20팀", "2017-12-31")
man("Oeste FC", "2017-01-01", f"{B} 2017 6위/20팀", "2017-12-31")
man("Boa EC", "2017-01-01", f"{B} 2017 10위/20팀", "2017-12-31")
# 남미 대회 상대
man("CA Rosario Central", "2004-05-01", "아르헨티나 1부 클라우수라 2004 20위/20팀", "2004-05-31")
man("CD Cobreloa", "2004-03-01", "칠레 1부 2004 1위/18팀 (Chilean Primera División, 경기 날짜에 진행 중이던 아페르투라 2004 정규 단계 순위)", "2004-03-31")
man("Club The Strongest", "2005-01-01", "볼리비아 1부 2005 2위/12팀 (Liga de Fútbol Profesional Boliviano)", "2005-12-31")
man("Club Universidad de Chile", "2005-01-01", "칠레 1부 2005 아페르투라 합산 2위/20팀", "2005-06-30")
man("Quilmes AC", "2005-01-01", "아르헨티나 1부 클라우수라 2005 18위/20팀", "2005-06-30")
man("Independiente Medellín", "2016-01-01", "콜롬비아 1부 2016 아페르투라·피날리사시온 합산 3위/20팀 (리그 수준 추정)", "2016-12-31")
man("Millonarios FC", "2017-01-01", "콜롬비아 1부 2016 6위/20팀 (Torneo Finalización 2016 1단계, 2017 리그 개막 전 경기라 직전에 끝난 단계 순위)", "2017-02-28")
# 유럽
man("1.FC Heidenheim 1846", "2008-08-01", "독일 4부 2008-09 1위/18팀 (Regionalliga Süd, 리그 수준 추정)", "2009-06-30")
man("FC Hansa Rostock", "2008-08-01", "2. 분데스리가 2008-09 14위/18팀 (감점 전 순위; 공식 13위, 코블렌츠 승점 3 감점을 되돌림)", "2009-06-30")
man("Les Keriolets Pluvigner", "2006-08-01", "프랑스 7부 2006-07 순위 없음 (Division Supérieure Régionale (Bretagne), 프랑스어 위키백과 쿠프 드 프랑스 2006-07 대진표 표기; 리그 수준 추정)", "2007-06-30")
# UAE 프로리그(위키백과 최종 순위표 = elo/league_points_other.json 표)
U = "UAE 프로리그"
for o_, rk in (("Al-Nasr SC (UAE)", 2), ("Al-Shabab Al-Arabi Club", 3), ("Al-Wahda FC", 6), ("Al-Wasl SC", 8), ("FC Baniyas", 9), ("Dubai CSC", 10), ("Sharjah FC", 12)):
    man(o_, "2011-08-01", f"{U} 2011-12 {rk}위/12팀 (UAE Pro League)", "2012-07-31")
for o_, rk in (("Al-Ain FC", 1), ("FC Baniyas", 4), ("Al-Shabab Al-Arabi Club", 5), ("Al-Wahda FC", 7), ("Al-Dhafra FC", 8), ("Al-Wasl SC", 9), ("Ajman Club", 10),
               ("Al-Shaab", 12), ("Kalba FC", 14)):
    man(o_, "2012-08-01", f"{U} 2012-13 {rk}위/14팀 (UAE Pro League)", "2013-07-31")
for o_, rk in (("Al-Shaab", 14), ("Al-Jazira Club", 3), ("Al-Nasr SC (UAE)", 5), ("Al-Ain FC", 6), ("Sharjah FC", 7), ("FC Baniyas", 9), ("Al-Wasl SC", 12)):
    man(o_, "2013-08-01", f"{U} 2013-14 {rk}위/14팀 (UAE Pro League)", "2014-07-31")
for o_, rk in (("Al-Jazira Club", 2), ("Al-Wasl SC", 6), ("Al-Dhafra FC", 11)):
    man(o_, "2014-08-01", f"{U} 2014-15 {rk}위/14팀 (UAE Pro League)", "2015-07-31")
# AFC 챔스·카타르
man("Al-Hilal SFC", "2014-01-01", "사우디 프로리그 2013-14 2위/14팀 (Saudi Pro League)", "2014-07-31")
man("Al-Sadd SC", "2014-01-01", "카타르 1부 2013-14 3위/14팀 (Qatar Stars League)", "2014-07-31")
man("Sepahan FC", "2014-01-01", "이란 1부 2013-14 4위/16팀 (Persian Gulf Pro League)", "2014-07-31")
man("Lokomotiv Tashkent", "2015-01-01", "우즈베키스탄 1부 2015 2위/16팀 (Uzbek League, 리그 수준 추정)", "2015-12-31")
man("El-Jaish SC", "2014-08-01", "카타르 1부 2014-15 3위/14팀 (Qatar Stars League)", "2015-07-31")
man("Al-Shamal SC", "2014-08-01", "카타르 1부 2014-15 14위/14팀 (Qatar Stars League)", "2015-07-31")
# 전국 리그(A~C) 밖, 주 리그만 한 팀(루이스 파비아누 선례)
man("CA Juventus (SP)", "2004-01-01", "브라질 5부 2004 순위 없음 (Campeonato Paulista Série A1 2004 (state league), 그해 세리에 B·C 참가 팀 목록에 없음; 리그 수준 추정)", "2004-12-31")
