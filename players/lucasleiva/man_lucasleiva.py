# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대). build_lucasleiva.py가 exec로 읽음.
# 브라질 상대는 그 해 전국 리그 최종 순위(주 선수권·코파 두 브라질 경기도 같음 — 저장소 관례).
man("Paraná Clube", "2006", "브라질 세리에 A 2006 5위/20팀")
man("Clube de Regatas Vasco da Gama", "2006", "브라질 세리에 A 2006 6위/20팀")
man("Associação Atlética Ponte Preta", "2006", "브라질 세리에 A 2006 17위/20팀")
man("AD São Caetano (SP)", "2006", "브라질 세리에 A 2006 19위/20팀")
man("Esporte Clube Juventude", "2006", "브라질 세리에 A 2006 14위/20팀")
# 세리에 B 2022 최종 순위(pt.wiki 순위표 확정 순서, 승무패로 다시 계산해도 같음): 스포르트 7위 57점, CSA 17위 42점, 나우치쿠 20위 30점
man("Sport Club do Recife", "2022", "브라질 세리에 B 2022 7위/20팀")
man("Centro Sportivo Alagoano (AL)", "2022", "브라질 세리에 B 2022 17위/20팀")
man("Clube Náutico Capibaribe", "2022", "브라질 세리에 B 2022 20위/20팀")
# 파라과이 2007: 아페르투라(2월 시작, en.wiki 2007 in Paraguayan football 22경기 13승 4무 5패 43점) 2위/12팀 — 2007.2.15는 아페르투라 진행 중
man("Club Cerro Porteño", "2007", "파라과이 1부 2007 아페르투라 2위/12팀 (Torneo Apertura 2007, 경기 날짜에 진행 중이던 단계 순위)")
# 그 해 세리에 A~C 어디에도 없음(pt.wiki 2006·2007 세리에 C 참가 팀 목록, 세리에 A·B 순위표) → 주 리그만 하는 팀
man("Piauí EC (PI)", "2006", "브라질 5부 2006 순위 없음 (Campeonato Piauiense 2006 (state league); 리그 수준 추정)")
man("Esportivo", "2006", "브라질 5부 2006 순위 없음 (Campeonato Gaúcho 2006 (state league); 리그 수준 추정)")
for _o in ("EC São Luiz", "Grêmio Esportivo São José (RS)"):
    man(_o, "2007", "브라질 5부 2007 순위 없음 (Campeonato Gaúcho 2007 (state league); 리그 수준 추정)")
man("Crewe Alexandra", "2008-09", "잉글랜드 3부 2008-09 22위/24팀 (Football League One, 리그 수준 추정)")   # elo/league_points_other '잉글랜드 3부 2008-09' 표 22번째 행
