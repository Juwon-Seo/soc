# 직접 정한 상대 라벨(build_lozano.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt·tables/ 위키백과 시즌 문서, elo/league_points_other.json 표와 같은 순서).
# 리가MX 라벨 형식은 같은 시즌 기존 리가MX 선수 자료를 그대로 따름:
#   2013-14 = 에네르 발렌시아(파추카 동료) 형식 '리가MX 2013-14 N위/18팀 (Liga MX 클라우수라 2014, …)' (경기 날짜에 진행 중이던 클라우수라 2014 정규리그 최종 순위)
#   2014-15 = 호나우지뉴(케레타로) 형식 '리가MX 아페르투라 2014 N위/18팀' / '리가MX 클라우수라 2015 N위/18팀'
#   2015-16·2016-17 = 지냑(티그레스) 형식 '리가MX 2015-16 누적 N위/18팀' (연간 합산표)
# 같은 팀의 같은 라벨 머리가 통합표에 있으면 build가 그 라벨 글자를 그대로 씀.
SH = {"Cruz Azul": "CD Cruz Azul", "Toluca": "Deportivo Toluca", "UNAM": "UNAM Pumas", "Santos Laguna": "Santos Laguna", "América": "CF America",
      "Pachuca": "CF Pachuca", "Tijuana": "Club Tijuana", "León": "Club León FC", "Monterrey": "CF Monterrey", "Atlas": "Atlas Guadalajara",
      "Querétaro": "Querétaro FC", "UANL": "Tigres UANL", "Guadalajara": "Deportivo Guadalajara", "Puebla": "Puebla FC", "Atlante": "CF Atlante",
      "Veracruz": "Tiburones Rojos de Veracruz", "U. de G.": "CD Leones Negros de la UdeG", "Sinaloa": "Dorados de Sinaloa", "Necaxa": "Club Necaxa"}
def mx(lst, d1, d2, fmt, chi, mor):
    for i, t in enumerate(lst.split(";"), 1):
        nm = {"Chiapas": chi, "Morelia": mor}.get(t) or SH[t]
        man(nm, d1, fmt.format(i), d2)
        if t == "América": man("CF América", d1, fmt.format(i), d2)
mx("Cruz Azul;Toluca;UNAM;Santos Laguna;América;Pachuca;Tijuana;León;Chiapas;Monterrey;Morelia;Atlas;Querétaro;UANL;Guadalajara;Puebla;Atlante;Veracruz",
   "2014-01-01", "2014-06-30", "리가MX 2013-14 {}위/18팀 (Liga MX 클라우수라 2014, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", "Jaguares FC", "Club Atlético Morelia")
mx("América;UANL;Atlas;Toluca;Chiapas;Monterrey;Pachuca;UNAM;Santos Laguna;León;Tijuana;Querétaro;Cruz Azul;U. de G.;Puebla;Guadalajara;Veracruz;Morelia",
   "2014-07-01", "2014-12-31", "리가MX 아페르투라 2014 {}위/18팀", "Chiapas FC", "Monarcas Morelia")
mx("UANL;América;Veracruz;Atlas;Guadalajara;Querétaro;Pachuca;Santos Laguna;Cruz Azul;Toluca;Tijuana;Monterrey;UNAM;Puebla;Chiapas;U. de G.;León;Morelia",
   "2015-01-01", "2015-06-30", "리가MX 클라우수라 2015 {}위/18팀", "Chiapas FC", "Monarcas Morelia")
mx("Monterrey;León;América;UNAM;Toluca;UANL;Pachuca;Morelia;Guadalajara;Puebla;Santos Laguna;Cruz Azul;Querétaro;Chiapas;Veracruz;Tijuana;Atlas;Sinaloa",
   "2015-07-01", "2016-06-30", "리가MX 2015-16 누적 {}위/18팀", "Chiapas FC", "Monarcas Morelia")
mx("Tijuana;UANL;Pachuca;Guadalajara;Monterrey;America;Toluca;Necaxa;León;Atlas;UNAM;Morelia;Santos Laguna;Cruz Azul;Querétaro;Puebla;Veracruz;Chiapas".replace("America", "América"),
   "2016-07-01", "2017-06-30", "리가MX 2016-17 누적 {}위/18팀", "Chiapas FC", "Monarcas Morelia")
# 코파 MX 2014 클라우수라 하부 리그 상대(경기 날짜에 진행 중이던 아센소 MX 클라우수라 2014 최종 순위, raw/tables/wiki AscensoMX_2013-14)
man("Estudiantes de Altamira", "2014-01-01", "멕시코 2부 2013-14 15위/15팀 (Ascenso MX, 경기 날짜에 진행 중이던 클라우수라 2014 단계 순위, 리그 수준 추정)", "2014-06-30")
# 북중미 챔스 상대(raw/ranks.txt: 위키백과 시즌 문서). 나라별 기존 라벨 형식을 따름.
man("Real CD España", "2014-08-01", "온두라스 1부 2014-15 4위/10팀 (Liga Nacional de Fútbol de Honduras, 연간 합산 순위)", "2014-12-31")
man("CSD Municipal", "2014-08-01", "과테말라 1부 2014-15 3위/12팀 (Liga Nacional 아페르투라 2014, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", "2014-12-31")
man("Police United", "2016-08-01", "벨리즈 1부 2016-17 3위/9팀 (Premier League of Belize 오프닝 시즌 2016, 경기 날짜에 진행 중이던 단계의 정규리그 순위, 리그 수준 추정)", "2016-12-31")
man("Deportivo Saprissa", "2017-01-01", "코스타리카 1부 2016-17 1위/12팀 (Liga FPD 베라노 2017, 경기 날짜에 진행 중이던 단계의 정규리그 순위)", "2017-06-30")
# 코파 이탈리아 2020-21 16강 엠폴리(세리에B 2020-21 우승, raw/ranks.txt 위키백과 인포박스)
man("FC Empoli", "2021-01-01", "세리에B 2020-21 1위/20팀", "2021-06-30")
# 에레디비시 2024-25(raw/tables/wiki Eredivisie_2024-25 최종 순위)
man("FC Utrecht", "2024-08-01", "에레디비시 2024-25 4위", "2025-06-30")
