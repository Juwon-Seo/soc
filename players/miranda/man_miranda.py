# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대). build_miranda.py가 exec로 읽음.
# 브라질 상대는 그 해 전국 리그 최종 순위(주 리그·코파 두 브라질 경기도 같음 — 저장소 관례).
# 콜롬비아 2008 아페르투라(en.wiki 2008 Categoría Primera A 1단계 표 18경기): 나시오날 14위. 2008.2.27은 아페르투라 1단계 진행 중
man("Atlético Nacional", "2008", "콜롬비아 1부 2008 아페르투라 14위/18팀 (Torneo Apertura 2008 1단계, 경기 날짜에 진행 중이던 단계 순위)")
# 페루 2022 아페르투라(en.wiki 표, 19팀 가운데 최하위 3승 3무 12패). 2022.4.7은 아페르투라 진행 중
man("Ayacucho FC", "2022", "페루 1부 2022 19위/19팀 (Liga 1 Torneo Apertura 2022, 경기 날짜에 진행 중이던 단계 순위)")
# 세리에 C 2021 최종 순위(pt.wiki 순위표): 미라소우 16위 19점
man("Mirassol Futebol Clube (SP)", "2021", "브라질 3부 2021 16위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")
# 세리에 D 2010 최종 순위(pt.wiki, CBF 발표): 보타포구-SP 33위
man("Botafogo FC", "2010", "브라질 4부 2010 33위/40팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")
# 중국 슈퍼리그 2020 최종 순위(en.wiki Final ranking)
man("Guangzhou City", "2020", "중국 슈퍼리그 2020 11위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)")
man("Dalian Professional", "2020", "중국 슈퍼리그 2020 12위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)")
man("Esporte Clube Juventude", "2007", "브라질 세리에 A 2007 18위/20팀")
man("América FC (RN)", "2007", "브라질 세리에 A 2007 20위/20팀")
man("Red Bull Bragantino", "2022", "브라질 세리에 A 2022 14위/20팀")
# 다른 선수 자료의 같은 팀·같은 시즌 라벨을 그대로 씀(네카사: 디에고 고딘 2007.5.3, 보카 주니어스: 팔카오 등 2007 하반기)
mand("Club Necaxa", "2007-04-04", "리가MX 2006-07 15위/18팀 (Liga MX 아페르투라 2006, 경기 날짜에 진행 중이던 단계의 조별 표를 합친 전체 순위)")
mand("CA Boca Juniors", "2007-09-19", "아르헨티나 1부 2007 4위/20팀 (Primera División – Torneo Apertura 2007, 경기 날짜에 진행 중이던 단계 순위)")
# 파라나 주 리그 상대: 2004년 ADAP·히우브랑쿠는 그 해 세리에 A~C에 없음(en.wiki 2004 세리에 C 참가 팀 목록), 이라티는 세리에 C 2005 1단계 15조 4위(pt.wiki)
for _o in ("ADAP", "Rio Branco SC (PR)"):
    man(_o, "2004", "브라질 5부 2004 순위 없음 (Campeonato Paranaense 2004 (state league); 리그 수준 추정)")
man("Iraty SC (PR)", "2005", "브라질 3부 2005 4위/4팀 (Campeonato Brasileiro Série C 2005 1단계 조 순위, 리그 수준 추정)")
