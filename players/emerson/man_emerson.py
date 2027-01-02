# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대). build_emerson.py가 exec로 읽음.
# 브라질 상대는 그 해 전국 리그 최종 순위(주 선수권·남미 대회 경기도 같음 — 저장소 다른 브라질 선수 관례).
man("Sport Club do Recife", "1994", "브라질 세리에 A 1994 13위/24팀")            # elo/league_points_other '브라질 세리에 A 1994' 13번째 행(en.wiki 최종 순위표)
man("Cruzeiro Esporte Clube", "1997", "브라질 세리에 A 1997 20위/26팀")          # 같은 표 20번째 행
# 페루 1997: 아페르투라·클라우수라 두 단계(시즌 1997.2.23~11.8, en.wiki 1997 Torneo Descentralizado) — 1997.3.21은 아페르투라 진행 중, 알리안사 리마 아페르투라 1위/14팀(9승 3무 1패 30점)
man("Club Alianza Lima", "1997", "페루 1부 1997 아페르투라 1위/14팀 (Torneo Apertura, 경기 날짜에 진행 중이던 단계 순위)")
# 캄페오나투 가우슈 상대(Gremiopedia 기록지 골 경기). 전국 리그 참가는 pt.wiki 1994·1996·1997 세리에 B·C 문서, en.wiki 1996·1997 세리에 B 문서로 확인.
man("Esporte Clube Juventude", "1994", "브라질 세리에 B 1994 1위/24팀 (Campeonato Brasileiro Série B 1994 우승·승격)")   # pt.wiki 1994 세리에 B: 24팀, 유벤투지 우승(결승 고이아스, 최고 성적)
man("SER Caxias do Sul (RS)", "1996", "브라질 3부 1996 23위/58팀 (Campeonato Brasileiro Série C 1996; 리그 수준 추정)")   # pt.wiki 1996 세리에 C 종합 순위 23위(58팀)
# 브라질 지 펠로타스 1997: 세리에 C 1997(64팀) 1단계 16조 3위 탈락 — 종합 순위표 없음(pt.wiki) → 3부 순위 없음
man("GE Brasil (Pelotas)", "1997", "브라질 3부 1997 순위 없음 (Campeonato Brasileiro Série C 1997 1단계 탈락; 리그 수준 추정)")
for _o, _y in [("Grêmio Esportivo Glória", "1994"), ("SC São Paulo (Rio Grande)", "1994"), ("Grêmio Esportivo Glória", "1996"),
               ("EC Pelotas", "1997"), ("Grêmio Santanense", "1997"), ("Veranópolis EC", "1997"), ("FC Santa Cruz", "1997")]:
    # 그 해 세리에 A~C 어디에도 없음(pt.wiki 1994 세리에 B·C — 히우그란지두술 팀은 B의 유벤투지뿐, 1996 세리에 C — 카시아스·펠로타스·브라질 지 펠로타스·상루이스,
    #  1997 세리에 C — 카시아스·브라질 지 펠로타스·상조제, en.wiki 1996·1997 세리에 B — 히우그란지두술 팀 없음) → 주 리그만 하는 팀
    man(_o, _y, f"브라질 5부 {_y} 순위 없음 (Campeonato Gaúcho {_y} (state league); 리그 수준 추정)")
