# 루이스 파비아누 — 통합표·같은 경기 자료에 없는 상대의 직접 라벨(build_luisfabiano.py가 exec). 순위 출처는 judgments.md 5절.
# 브라질 세리에 A: elo/league_points_other.json의 위키백과 최종 순위표(1998·1999·2001~2004·2013·2015)와 raw/tables 대조.
A = "브라질 세리에 A"
man("Sport Club do Recife", "1998-01-01", f"{A} 1998 7위/24팀", "1998-12-31")
man("Esporte Clube Vitória", "1998-01-01", f"{A} 1998 13위/24팀", "1998-12-31")
man("São Paulo Futebol Clube", "1999-01-01", f"{A} 1999 4위/22팀", "1999-12-31")
man("Sport Club do Recife", "2001-01-01", f"{A} 2001 28위/28팀", "2001-12-31")
man("Coritiba Foot Ball Club", "2001-01-01", f"{A} 2001 17위/28팀", "2001-12-31")
man("CR Flamengo", "2001-01-01", f"{A} 2001 24위/28팀", "2001-12-31")
man("Paraná Clube", "2001-01-01", f"{A} 2001 14위/28팀", "2001-12-31")
man("Grêmio Foot-Ball Porto Alegrense", "2001-01-01", f"{A} 2001 5위/28팀", "2001-12-31")
man("Goiás EC", "2002-01-01", f"{A} 2002 12위/26팀", "2002-12-31")
man("Goiás EC", "2003-01-01", f"{A} 2003 9위/24팀", "2003-12-31")
man("Clube de Regatas Vasco da Gama", "2003-01-01", f"{A} 2003 17위/24팀", "2003-12-31")
man("Guarani Futebol Clube (SP)", "2003-01-01", f"{A} 2003 13위/24팀", "2003-12-31")
man("Grêmio Foot-Ball Porto Alegrense", "2004-01-01", f"{A} 2004 24위/24팀", "2004-12-31")
man("Clube Atlético Mineiro", "2013-01-01", f"{A} 2013 8위/20팀", "2013-12-31")
man("Associação Chapecoense de Futebol", "2015-01-01", f"{A} 2015 14위/20팀", "2015-12-31")
# 브라질 세리에 B
man("São Raimundo EC", "2003-01-01", "브라질 세리에 B 2003 18위/24팀", "2003-12-31")
man("Sociedade Esportiva do Gama (DF)", "2003-01-01", "브라질 세리에 B 2003 23위/24팀", "2003-12-31")
man("Portuguesa", "2004-01-01", "브라질 세리에 B 2004 12위/24팀 (감점 전 순위; 1단계 표)", "2004-12-31")
man("Red Bull Bragantino", "2012-01-01", "브라질 세리에 B 2012 14위/20팀", "2012-12-31")
# 세리에 C 참가 팀(최종 통합 순위표 없음)
man("AA Portuguesa (SP)", "2003-01-01", "브라질 3부 2003 순위 없음 (Campeonato Brasileiro Série C 2003 참가, 최종 순위표 없음; 리그 수준 추정)", "2003-12-31")
man("EC Santo André", "2003-01-01", "브라질 3부 2003 순위 없음 (Campeonato Brasileiro Série C 2003 참가·승격, 최종 순위표 없음; 리그 수준 추정)", "2003-12-31")
for o_ in ("AA Portuguesa (SP)", "América Futebol Clube (SP)", "Atlético de Sorocaba (SP)", "Rio Branco EC (SP)"):
    man(o_, "2004-01-01", "브라질 3부 2004 순위 없음 (Campeonato Brasileiro Série C 2004 참가, 최종 순위표 없음; 리그 수준 추정)", "2004-12-31")
man("Mogi Mirim EC", "2014-01-01", "브라질 3부 2014 순위 없음 (Campeonato Brasileiro Série C 2014 참가·승격, 최종 순위표 없음; 리그 수준 추정)", "2014-12-31")
# 전국 리그(A~D) 밖, 주 리그만 하는 팀
man("AA Portuguesa (SP)", "2001-01-01", "브라질 5부 2001 순위 없음 (Campeonato Paulista 2001 (state league), 그해 세리에 C 참가 팀 목록에 없음; 리그 수준 추정)", "2001-12-31")
man("Osasco Sporting", "2012-01-01", "브라질 5부 2012 순위 없음 (Campeonato Paulista Série A1 2012 (state league); 리그 수준 추정)", "2012-12-31")
man("Independente AC", "2012-01-01", "브라질 5부 2012 순위 없음 (Campeonato Paraense 2012 (state league), 세리에 D 2012 참가 팀 목록에 없음; 리그 수준 추정)", "2012-12-31")
man("AD Bahia de Feira (BA)", "2012-01-01", "브라질 5부 2012 순위 없음 (Campeonato Baiano 2012 (state league), 세리에 D 2012 참가 팀 목록에 없음; 리그 수준 추정)", "2012-12-31")
man("Mirassol Futebol Clube (SP)", "2013-01-01", "브라질 5부 2013 순위 없음 (Campeonato Paulista Série A1 2013 (state league); 리그 수준 추정)", "2013-12-31")
for o_ in ("Rio Claro Futebol Clube (SP)", "EC XV de Piracicaba", "Grêmio Osasco Audax (SP)"):
    man(o_, "2014-01-01", "브라질 5부 2014 순위 없음 (Campeonato Paulista Série A1 2014 (state league); 리그 수준 추정)", "2014-12-31")
# 남미 대회 상대
man("CA Peñarol", "2001-07-01", "우루과이 1부 2001 1위/18팀 (Uruguayan Primera División, 경기 날짜 직전에 끝난 클라시피카토리오 단계 순위)", "2001-07-31")
man("Club The Strongest", "2003-10-01", "볼리비아 1부 2003 1위/12팀 (Liga de Fútbol Profesional Boliviano)", "2003-10-31")
man("CD Cobreloa", "2004-02-01", "칠레 1부 2004 1위/18팀 (Chilean Primera División, 경기 날짜에 진행 중이던 아페르투라 2004 정규 단계 순위)", "2004-02-29")
man("Club Alianza Lima", "2004-04-01", "페루 1부 2004 2위/14팀 (Torneo Descentralizado (Peruvian Primera División), 연간 합산 순위)", "2004-04-30")
man("Deportivo Táchira", "2004-05-01", "베네수엘라 1부 2003-04 2위/10팀 (Venezuelan Primera División, 클라우수라 2004 순위)", "2004-05-31")
man("Club Libertad Asunción", "2011-10-01", "파라과이 1부 2011 3위/12팀 (Paraguayan Primera División, 연간 합산 순위)", "2011-10-31")
man("Bolívar La Paz", "2013-01-01", "볼리비아 1부 2012-13 1위/12팀 (Liga de Fútbol Profesional Boliviano, 경기 직후 이어진 클라우수라 단계 순위)", "2013-01-31")
# 중국(2016): 갑급 리그(2부) 최종 순위표(영어 위키백과 2016 China League One), FA컵 상대 충칭 리판은 슈퍼리그
C = "(China League One, 리그 수준 추정)"
for o_, rk in (("Qingdao FC", 3), ("Shaoxing Keqiao Yuejia", 13), ("Qingdao Hainiu", 15), ("Shanghai Shenxin", 10), ("Wuhan Yangtze", 6),
               ("Dalian Professional", 5), ("Guizhou FC", 2), ("Meizhou Hakka", 12), ("Hunan Billows", 16), ("Shenzhen FC", 9),
               ("Xinjiang Tianshan Leopard", 11)):
    man(o_, "2016-01-01", f"중국 2부 2016 {rk}위/16팀 {C}", "2016-12-31")
man("Chongqing Liangjiang Athletic", "2016-01-01", "중국 슈퍼리그 2016 8위/16팀", "2016-12-31")
