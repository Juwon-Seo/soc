# 직접 정한 상대 라벨 (build_cafu.py가 exec로 읽음)
# 브라질 리그 순위: 승점 표(elo/league_points_other.json) 순서와 영어 위키백과 시즌 최종 순위. 주 리그(파울리스타) 경기도 그 해 전국 리그 순위(기존 선수 라벨과 같음).
P5 = "브라질 5부 {y} 순위 없음 (Campeonato Paulista Série A1 {y} (state league); 리그 수준 추정)"
A = "브라질 세리에 A {y} {r}위/{n}팀"
# 1990
man("São José EC", "1990-01-01", A.format(y=1990, r=19, n=20), "1990-12-31")
man("AA Internacional (Limeira)", "1990-01-01", A.format(y=1990, r=20, n=20), "1990-12-31")
man("Portuguesa", "1990-01-01", A.format(y=1990, r=18, n=20), "1990-12-31")
man("Sport Club Corinthians Paulista", "1990-01-01", A.format(y=1990, r=1, n=20), "1990-12-31")
man("Santos FC", "1990-01-01", A.format(y=1990, r=7, n=20), "1990-12-31")
# 1991
man("Club Athletico Paranaense", "1991-01-01", A.format(y=1991, r=17, n=20), "1991-12-31")
man("Grêmio Foot-Ball Porto Alegrense", "1991-01-01", A.format(y=1991, r=19, n=20), "1991-12-31")
man("Cruzeiro Esporte Clube", "1991-01-01", A.format(y=1991, r=16, n=20), "1991-12-31")
man("Sociedade Esportiva Palmeiras", "1991-01-01", A.format(y=1991, r=6, n=20), "1991-12-31")
man("Guarani Futebol Clube (SP)", "1991-01-01", "브라질 세리에 B 1991 2위/64팀 (Campeonato Brasileiro Série B 1991 준우승·승격)", "1991-12-31")
man("EC Santo André", "1991-01-01", P5.format(y=1991), "1991-12-31")
man("Marília AC", "1991-01-01", P5.format(y=1991), "1991-12-31")
# 1992
man("Club Athletico Paranaense", "1992-01-01", A.format(y=1992, r=15, n=20), "1992-12-31")
man("Goiás EC", "1992-01-01", A.format(y=1992, r=17, n=20), "1992-12-31")
man("Santos FC", "1992-01-01", A.format(y=1992, r=7, n=20), "1992-12-31")
man("Sociedade Esportiva Palmeiras", "1992-01-01", A.format(y=1992, r=11, n=20), "1992-12-31")
man("Criciúma EC", "1992-01-01", "브라질 세리에 B 1992 3위/32팀 (Campeonato Brasileiro Série B 1992 준결승 탈락·승격, 순위표 없어 준결승 합계로 3위)", "1992-12-31")
man("Barcelona SC Guayaquil", "1992-01-01", "에콰도르 1부 1992 2위/12팀 (Ecuadorian Serie A, Liguilla Final 2위)", "1992-12-31")
# 1993 (전국 리그 32팀 영어 위키백과 최종 순위; 32팀 밖 상파울루 주 팀은 5부)
for o in ("AA Ponte Preta", "CA Juventus", "EC Noroeste", "EC XV de Novembro (Piracicaba)", "Marília AC", "Grêmio Novorizontino"):
    man(o, "1993-01-01", P5.format(y=1993), "1993-12-31")
man("Portuguesa", "1993-01-01", A.format(y=1993, r=9, n=32), "1993-12-31")
man("Sport Club Corinthians Paulista", "1993-01-01", A.format(y=1993, r=3, n=32), "1993-12-31")
man("Clube do Remo (PA)", "1993-01-01", A.format(y=1993, r=7, n=32), "1993-12-31")
man("CA Newell's Old Boys", "1993-01-01", "아르헨티나 1부 1992-93 17위/20팀 (Primera División (Clausura 1993), 경기 날짜에 진행 중이던 단계 순위)", "1993-06-30")
man("CD Universidad Católica", "1993-01-01", "칠레 1부 1993 3위/16팀 (Chilean Primera División)", "1993-12-31")
# 1994
man("AFE Ferroviária", "1994-01-01", "브라질 3부 1994 2위/42팀 (Campeonato Brasileiro Série C 1994 준우승; 리그 수준 추정)", "1994-12-31")
man("Paysandu SC", "1994-01-01", A.format(y=1994, r=16, n=24), "1994-12-31")
man("Sociedade Esportiva Palmeiras", "1994-01-01", A.format(y=1994, r=1, n=24), "1994-12-31")
# 1996 (전국 리그 1단계 탈락 팀은 1단계 순위 = 기존 선수 라벨과 같은 방식)
man("CS Sergipe", "1996-01-01", "브라질 세리에 B 1996 24위/25팀", "1996-12-31")
man("Botafogo FC (SP)", "1996-01-01", "브라질 3부 1996 2위/58팀 (Campeonato Brasileiro Série C 1996 준우승; 리그 수준 추정)", "1996-12-31")
man("Santos FC", "1996-01-01", A.format(y=1996, r=20, n=24), "1996-12-31")
man("Esporte Clube Juventude", "1996-01-01", A.format(y=1996, r=19, n=24), "1996-12-31")
# 1997
man("São Paulo Futebol Clube", "1997-01-01", A.format(y=1997, r=12, n=26), "1997-12-31")
man("Hellas Verona", "1997-08-01", "세리에B 1997-98 6위/20팀", "1998-06-30")
