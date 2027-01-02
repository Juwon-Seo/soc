# 직접 정한 상대 라벨(build_forsberg.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt·tables/, RSSSF·ESPN 순위표).
def yr(y): return (f"{y}-01-01", f"{y}-12-31")
# 슈페레탄(스웨덴 2부) — raw/ranks.txt(en.wiki 시즌 문서), RSSSF zwed20xx 최종 순위표와 대조
for y, rows in ((2009, (("Falkenbergs FF", 6), ("Mjällby AIF", 1), ("Landskrona BoIS", 8))),
                (2010, (("Jönköpings Södra IF", 13), ("Örgryte IS", 9), ("Assyriska FF", 4), ("Hammarby IF", 8), ("AFC Eskilstuna", 16), ("Falkenbergs FF", 7), ("Östers IF", 14))),
                (2011, (("Landskrona BoIS", 10), ("Hammarby IF", 11), ("Degerfors IF", 5), ("Östers IF", 4), ("Falkenbergs FF", 7), ("Qviding FIF", 16), ("IFK Värnamo", 13), ("IK Brage", 14), ("Ängelholms FF", 3)))):
    for o, rk in rows:
        man(o, *yr(y)[:1], f"스웨덴 2부 {y} {rk}위/16팀 (Superettan)", yr(y)[1])
# 알스벤스칸(스웨덴 1부) — raw/ranks.txt(en.wiki 시즌 문서) + RSSSF zwed2011~2014 최종 순위표
for y, rows in ((2011, (("GAIS", 5),)),   # 2011 스벤스카 쿠펜 3라운드(5월): RSSSF zwed2011 5위 51점, ESPN 순위표 5위
                (2012, (("Mjällby AIF", 12), ("IFK Göteborg", 7), ("Örebro SK", 15), ("Syrianska FC", 13), ("Åtvidabergs FF", 8), ("GIF Sundsvall", 14))),
                (2013, (("IF Brommapojkarna", 13), ("BK Häcken", 10), ("Gefle IF", 12), ("Åtvidabergs FF", 8), ("AIK", 2), ("IFK Göteborg", 3))),
                (2014, (("Falkenbergs FF", 13), ("Djurgårdens IF", 7), ("IFK Norrköping", 12), ("Åtvidabergs FF", 8), ("Kalmar FF", 11), ("IFK Göteborg", 2), ("BK Häcken", 5), ("Mjällby AIF", 15)))):
    for o, rk in rows:
        man(o, *yr(y)[:1], f"스웨덴 1부 {y} {rk}위/16팀 (Allsvenskan)", yr(y)[1])
# 2013·2014년 3월 스벤스카 쿠펜(리그 개막 전): 끝난 시즌 순위(RSSSF zwed2012·zwed2013, 2012 Division 1 en.wiki 순위표)
man("Östers IF", "2013-03-02", "스웨덴 2부 2012 1위/16팀 (Superettan)")
man("IK Frej Täby", "2013-03-10", "스웨덴 3부 2012 5위/14팀 (Division 1 Norra, 리그 수준 추정)")   # 48점, 베스테로스와 같은 승점·득실 차 뒤
man("Degerfors IF", "2014-03-01", "스웨덴 2부 2013 4위/16팀 (Superettan)")
man("Ängelholms FF", "2014-03-08", "스웨덴 2부 2013 6위/16팀 (Superettan)")
man("Hammarby IF", "2014-03-15", "스웨덴 2부 2013 5위/16팀 (Superettan)")
man("IF Brommapojkarna", "2014-03-22", "스웨덴 1부 2013 13위/16팀 (Allsvenskan)")
# 유럽 예선 상대
man("Drogheda United FC", "2013-07-04", "아일랜드 1부 2013 8위/12팀 (League of Ireland Premier Division)", "2013-07-11")   # 달력 연도 시즌 진행 중, 최종 8위(ESPN 순위표)
man("Hibernian FC", "2013-07-18", "스코틀랜드 1부 2012-13 7위/12팀 (Scottish Premier League, 플레이오프·스플릿 뒤 최종 순위)", "2013-07-25")   # 7월 예선: 끝난 2012-13(ESPN 순위표 7위)
man("JFK Ventspils", "2014-07-16", "라트비아 1부 2014 1위/10팀 (Virslīga)", "2014-07-23")   # 달력 연도 시즌 진행 중, 2014 우승(raw/ranks.txt)
man("AC Sparta Praha", "2014-07-29", "체코 1부 2014-15 2위/16팀 (Czech First League)", "2014-08-06")   # 2014-15 시즌 7월 25일 개막 뒤 경기, 최종 2위
man("Red Bull Salzburg", "2014-08-19", "오스트리아 분데스리가 2014-15 1위/10팀", "2014-08-27")   # ESPN 순위표 1위 73점
# 2. 분데스리가(raw/ranks.txt, en.wiki 시즌 순위표)
for s_, rows, a, b in (("2014-15", (("1.FC Union Berlin", 7), ("VfL Bochum", 11), ("Fortuna Düsseldorf", 10)), "2014-08-01", "2015-06-30"),
                       ("2015-16", (("SpVgg Greuther Fürth", 9), ("TSV 1860 Munich", 15), ("Fortuna Düsseldorf", 14), ("1.FC Union Berlin", 6), ("1.FC Heidenheim 1846", 11), ("1.FC Kaiserslautern", 10), ("Karlsruher SC", 7)), "2015-07-01", "2016-06-30")):
    for o, rk in rows:
        man(o, a, f"2. 분데스리가 {s_} {rk}위/18팀", b)
man("FC Viktoria Köln", "2018-08-19", "독일 4부 2018-19 1위/18팀 (Regionalliga West, 리그 수준 추정)")
man("SV Wehen Wiesbaden", "2023-09-27", "2. 분데스리가 2023-24 16위/18팀")   # ESPN 순위표 16위 32점(승강 플레이오프 패배)
man("Pittsburgh Riverhounds SC", "2026-04-15", "USL 동부 2026 5위/13팀 (USL Championship)")   # ESPN 2026 동부 콘퍼런스 최종 5위 45점
man("Colorado Springs Switchbacks FC", "2025-05-06", "USL 서부 2025 8위/12팀 (USL Championship)")   # ESPN 2025 서부 8위 37점, 위키백과 시즌 문서 8위
