# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌(이 선수 시즌 구분), 라벨[, 손 값]). 출처는 judgments.md 5절, 순위는 raw/opp_ranks.csv.
# 순위: 그 시즌 최종 순위(en.wiki 시즌 문서 = elo/league_points_*.json 표). 벨기에 1부 2002-03은 기존 라벨처럼 /18팀(롬멜 퇴출 뒤 17팀 표 순위).
B1 = "(Belgian First Division)"
man("KFC Schoten SK", "2000-01", "벨기에 3부 2000-01 4위/16팀 (Derde Klasse A, 리그 수준 추정)")   # RSSSF belg01 3부 A조 4위
for o, r in [("RAA La Louvière", 15), ("Beerschot AC", 6), ("KV Mechelen", 18), ("Sint-Truidense VV", 13),
             ("Excelsior Mouscron", 7), ("KSC Lokeren", 4), ("Standard Liège", 3)]:
    man(o, "2000-01", f"벨기에 1부 2000-01 {r}위/18팀 {B1}")
for o, r in [("KVC Westerlo", 14), ("KFC Lommel SK", 13), ("Sint-Truidense VV", 8)]:
    man(o, "2001-02", f"벨기에 1부 2001-02 {r}위/18팀 {B1}")
for o, r in [("KVC Westerlo", 10), ("Standard Liège", 7), ("KAA Gent", 8), ("Excelsior Mouscron", 13), ("Royal Charleroi SC", 16),
             ("Lierse SK", 5), ("Beerschot AC", 14), ("KSK Beveren", 11), ("Sint-Truidense VV", 4), ("KSC Lokeren", 3)]:
    man(o, "2002-03", f"벨기에 1부 2002-03 {r}위/18팀 {B1}")
man("KAA Gent", "2003-04", f"벨기에 1부 2003-04 9위/18팀 {B1}")
man("Halmstads BK", "2001-02", "스웨덴 1부 2001 7위/14팀 (Allsvenskan)")
man("FC Midtjylland", "2002-03", "덴마크 1부 2002-03 7위/12팀 (Danish Superliga)")
man("FC Rapid 1923", "2003-04", "루마니아 1부 2003-04 3위/16팀 (Divizia A)")
man("Millwall FC", "2004-05", "챔피언십 2004-05 10위/24팀")
man("Preston North End", "2004-05", "챔피언십 2004-05 5위/24팀")
man("Watford FC", "2005-06", "챔피언십 2005-06 3위/24팀")
for o, r in [("Al-Nassr FC", 5), ("Al-Watani Club", 12), ("Al-Ettifaq FC", 6), ("Al-Shabab FC", 4)]:
    man(o, "2008-09", f"사우디 프로리그 2008-09 {r}위/12팀")
man("Al-Ahli Dubai Club", "2008-09", "UAE 프로리그 2008-09 1위/12팀 (UAE Pro League)")
KP = "(K리그, 챔피언십 플레이오프 반영 최종 순위)"
KS = "(K League Classic/K League 1, 스플릿 뒤 최종 순위)"
man("Busan IPark", "2010", f"K리그1 2010 8위/15팀 {KP}")
man("Jeonnam Dragons", "2011", f"K리그1 2011 7위/16팀 {KP}")
man("Jeonbuk Hyundai Motors", "2011", f"K리그1 2011 1위/16팀 {KP}")
man("Daejeon Citizen", "2012", f"K리그1 2012 13위/16팀 {KS}")
man("Jeonbuk Hyundai Motors", "2012", f"K리그1 2012 2위/16팀 {KS}")
# 상주 2012: 후반기 잔여 경기 기권(몰수패 처리)·강등. 경기 결과 변경이라 감점 시즌 예외가 아님 → 공식 최종 16위
man("Sangju Sangmu", "2012", "K리그1 2012 16위/16팀 (K League Classic/K League 1, 스플릿 뒤 최종 순위; 스플릿 뒤 잔여 경기 기권·몰수패)")
# 김해시청: 2012 내셔널리그(K리그 챌린지 출범 전이라 기존 라벨처럼 2부) 정규리그 11위/14팀
man("Gimhae FC 2008", "2012", "한국 2부 2012 11위/14팀 (Korea National League, 실업 리그 최종 순위; 리그 수준 추정)")
# 전주시민축구단: 2013 챌린저스리그(K리그 클래식·챌린지·내셔널리그 아래 4부) 두 조 통합 순위 8위/18팀(A조 5/9)
man("Jeonju Citizen", "2013", "한국 4부 2013 8위/18팀 (K3 Challengers League, 두 조 통합 순위; 리그 수준 추정)")
