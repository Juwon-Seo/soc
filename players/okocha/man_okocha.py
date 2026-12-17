# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌(이 선수 시즌 구분), 라벨[, 손 값]). 출처는 judgments.md 5절.
# 순위: 그 시즌 최종 순위(en.wiki 시즌 문서 = elo/league_points_*.json 표, RSSSF). 리그 개막 전 경기는 직전 시즌 순위(애버딘 선례).
man("Widzew Lodz", "1992-93", "엑스트라클라사 1992-93 5위/18팀 (I liga)")   # en.wiki 1992–93 Ekstraklasa 5위(마지막 날 두 경기 취소는 순위 무관)
man("VfL Osnabrück", "1992-93", "2. 분데스리가 1992-93 20위/24팀")           # en.wiki 1992–93 2. Bundesliga 20위(강등)
man("SG Dynamo Dresden", "1992-93", "분데스리가 1992-93 15위")
man("Dynamo Moscow", "1993-94", "러시아 1부 1993 3위/18팀 (Russian Top League)")   # 경기 1993.9.14 = 1993 시즌 중, 최종 3위
man("Dnipro Dnipropetrovsk", "1993-94", "우크라이나 1부 1993-94 4위/18팀 (Vyshcha Liha)")
man("FC Bayern Munich", "1993-94", "분데스리가 1993-94 1위")
man("Rapid Bucharest", "1994-95", "루마니아 1부 1994-95 4위/18팀 (Divizia A)")   # RSSSF roem95 최종 4위
man("Iraklis Thessaloniki", "1995-96", "그리스 1부 1994-95 6위/18팀 (Alpha Ethniki, 1995-96 개막 전 경기라 직전 시즌 순위)")
man("Maccabi Tel Aviv", "1996-97", "이스라엘 1부 1995-96 1위/16팀 (Liga Leumit, 1996-97 개막 전 경기라 직전 시즌 순위)")
# 쉬페르리그 1996-97 최종 순위(en.wiki 1996–97 1.Lig = league_points_other 표, RSSSF tur97)
for _o, _r in [("Samsunspor", 9), ("Altay SK", 14), ("Galatasaray", 1), ("Zeytinburnuspor", 18), ("Antalyaspor", 10), ("MKE Ankaragücü", 12),
               ("Sariyer", 16), ("Gaziantepspor", 8), ("Bursaspor", 5), ("Vanspor", 13), ("Trabzonspor", 4), ("Canakkale Dardanel SK", 15)]:
    man(_o, "1996-97", f"쉬페르리그 1996-97 {_r}위/18팀 (Süper Lig)")
# 쉬페르리그 1997-98 최종 순위(en.wiki 1997–98 1.Lig, RSSSF tur98). Kayseri Erciyesspor(TM 1966-2018 클럽) = 당시 카이세리스포르, Turan Spor = 당시 셰케르스포르
for _o, _r in [("Trabzonspor", 3), ("Kayseri Erciyesspor", 16), ("Bursaspor", 8), ("Vanspor", 18), ("Antalyaspor", 12), ("Turan Spor", 17),
               ("Altay SK", 7), ("Kocaelispor", 10), ("Canakkale Dardanel SK", 11)]:
    man(_o, "1997-98", f"쉬페르리그 1997-98 {_r}위/18팀 (Süper Lig)")
# 마르마리스스포르: 1996-97 소속 리그 순위표를 찾지 못함(1997-98은 RSSSF tur98 2부 조별에 있음) → 3부 기준점(순위 없음)
man("Marmaris GSK", "1996-97", "튀르키예 3부 1996-97 순위 없음 (Marmarisspor, 1996-97 소속 리그 확인 못 함 — 1997-98은 2부)")
man("FCSB", "1997-98", "루마니아 1부 1997-98 1위/18팀 (Divizia A)")   # 스테아우아 부쿠레슈티 우승
man("Maccabi Haifa", "1998-99", "이스라엘 1부 1998-99 3위/16팀 (Liga Leumit)")
man("FC Jazz Pori", "2001-02", "핀란드 1부 2001 10위/12팀 (Veikkausliiga)")   # 달력 연도 시즌 진행 중(2001.7.8), 최종 10위
man("SC Tavriya Simferopol", "2001-02", "우크라이나 1부 2001-02 7위/14팀 (Vyshcha Liha)")   # 2001-02 시즌 중(7월 개막), 2000-01도 7위
