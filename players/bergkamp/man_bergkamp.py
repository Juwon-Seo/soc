# 베르흐캄프: 순위표 밖(기존 팀×시즌 값 없음) 상대의 직접 라벨. 순위 출처는 raw/ranks.txt(TM 순위표 + en.wiki 시즌 표, ranks_miss_coverage.txt)
# 에레디비시: TM NL1 표와 en.wiki 최종 순위표(플레이오프 전 정규 리그 순위) 일치 확인. VVV 1987-88·1988-89·1991-92, 도르드레흐트 1987-88은 TM 표에 없어 en.wiki만.
E_ = "에레디비시"
for o, s, r in [
    ("HFC Haarlem", "1986-87", 12), ("Excelsior Rotterdam", "1986-87", 18), ("Fortuna Sittard", "1986-87", 9),
    ("FC Twente Enschede", "1987-88", 3), ("FC Utrecht", "1987-88", 10), ("Fortuna Sittard", "1987-88", 8), ("Feyenoord Rotterdam", "1987-88", 6),
    ("PEC Zwolle", "1987-88", 13), ("VVV-Venlo", "1987-88", 5), ("Roda JC Kerkrade", "1987-88", 15), ("Sparta Rotterdam", "1987-88", 12),
    ("FC Dordrecht", "1987-88", 18), ("Willem II Tilburg", "1987-88", 4),
    ("VVV-Venlo", "1988-89", 17), ("FC Groningen", "1988-89", 6), ("FC Utrecht", "1988-89", 13), ("MVV Maastricht", "1988-89", 14),
    ("Feyenoord Rotterdam", "1988-89", 4), ("PEC Zwolle", "1988-89", 16), ("FC Volendam", "1988-89", 9), ("HFC Haarlem", "1988-89", 10),
    ("FC Den Bosch", "1988-89", 7), ("Willem II Tilburg", "1988-89", 15), ("SC Veendam", "1988-89", 18), ("PSV Eindhoven", "1988-89", 1),
    ("FC Volendam", "1989-90", 6), ("HFC Haarlem", "1989-90", 18), ("FC Den Bosch", "1989-90", 17), ("PSV Eindhoven", "1989-90", 2),
    ("Feyenoord Rotterdam", "1989-90", 11),
    ("FC Twente Enschede", "1990-91", 6), ("FC Groningen", "1990-91", 3), ("FC Volendam", "1990-91", 9), ("MVV Maastricht", "1990-91", 15),
    ("NEC Nijmegen", "1990-91", 18), ("PSV Eindhoven", "1990-91", 1), ("ADO Den Haag", "1990-91", 14), ("Feyenoord Rotterdam", "1990-91", 8),
    ("Vitesse Arnhem", "1990-91", 5), ("Willem II Tilburg", "1990-91", 11), ("FC Utrecht", "1990-91", 4), ("SC Heerenveen", "1990-91", 17),
    ("RKC Waalwijk", "1990-91", 7), ("Fortuna Sittard", "1990-91", 12),
    ("FC Volendam", "1991-92", 13), ("MVV Maastricht", "1991-92", 7), ("RKC Waalwijk", "1991-92", 10), ("Fortuna Sittard", "1991-92", 14),
    ("PSV Eindhoven", "1991-92", 1), ("FC Utrecht", "1991-92", 11), ("Willem II Tilburg", "1991-92", 12), ("VVV-Venlo", "1991-92", 18),
    ("Roda JC Kerkrade", "1991-92", 9),
    ("FC Dordrecht", "1992-93", 18), ("PSV Eindhoven", "1992-93", 2), ("Fortuna Sittard", "1992-93", 16), ("FC Groningen", "1992-93", 12),
    ("FC Utrecht", "1992-93", 8),
]:
    man(o, s, f"{E_} {s} {r}위")
# 에이르스터 디비시(KNVB컵 상대): en.wiki 1990–91 Eerste Divisie 19위/20팀 (TM NL2 표 같음)
man("Excelsior Rotterdam", "1990-91", "에이르스터 디비시(네덜란드 2부) 1990-91 19위/20팀 (Eerste Divisie)")
# 유럽 대회·이탈리아·잉글랜드 상대
man("Olympique Marseille", "1987-88", "리그1 1987-88 6위")                       # TM FR1 표·en.wiki 1987–88 French Division 1
man("Sporting CP", "1988-89", "포르투갈 1부 1988-89 4위")                       # TM PO1·en.wiki 1988–89 Primeira Divisão
man("Örebro SK", "1991", "스웨덴 1부 1991 3위/10팀 (Allsvenskan, 우승 결정 리그 뒤 최종 순위)")   # en.wiki 1991 Allsvenskan: 정규 2위 → Mästerskapsserien 3위
man("Rot-Weiß Erfurt", "1991-92", "2. 분데스리가 1991-92 12위/12팀 (2. Bundesliga Süd, 강등 그룹 뒤 최종 순위)")   # en.wiki 1991–92 2. Bundesliga Süd 최하위·강등
man("CA Osasuna", "1991-92", "라리가 1991-92 15위")                              # TM ES1·en.wiki
man("KAA Gent", "1991-92", "벨기에 1부 1991-92 6위/18팀 (Belgian First Division)")   # TM BE1·en.wiki
man("FC Rapid 1923", "1993-94", "루마니아 1부 1993-94 4위/18팀 (Divizia A)")      # en.wiki 1993–94 Divizia A (TM 순위표 일치 항목은 라피트 빈 — 다른 팀)
man("Apollon Limassol", "1993-94", "키프로스 1부 1993-94 1위/14팀 (Cypriot First Division)")   # en.wiki 우승
man("Cagliari Calcio", "1993-94", "세리에A 1993-94 12위")                         # TM IT1·en.wiki
man("Hartlepool United", "1995-96", "잉글랜드 4부 1995-96 20위/24팀 (Football League Third Division, 리그 수준 추정)")
man("Barnsley FC", "1995-96", "챔피언십 1995-96 10위/24팀 (Football League First Division)")
man("Stoke City", "1996-97", "챔피언십 1996-97 12위/24팀 (Football League First Division)")
man("Port Vale FC", "1997-98", "챔피언십 1997-98 19위/24팀 (Football League First Division)")
man("Dynamo Kyiv", "1998-99", "우크라이나 1부 1998-99 1위/16팀")
man("Oxford United", "2002-03", "잉글랜드 4부 2002-03 8위/24팀 (Football League Third Division, 리그 수준 추정)")
man("Farnborough Town", "2002-03", "잉글랜드 5부 2002-03 13위/22팀 (Football Conference, 리그 수준 추정)")
man("Piacenza Calcio 1919", "1993-94", "세리에A 1993-94 15위")                       # TM IT1·en.wiki (기존 표는 1995-96부터)
