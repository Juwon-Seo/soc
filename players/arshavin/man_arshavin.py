# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없거나 자동 대조가 안 되는 상대): man(TM 상대 이름(괄호 연도 뺀 것), 시즌 키, 라벨[, 손 값]).
# 시즌 키는 이 선수 시즌 구분(제니트 2010년까지 달력 연도, 카이라트 달력 연도) 또는 상대 리그 시즌(가을~봄 리그 상대). 출처는 judgments.md 6절.
# 순위: 그 시즌 최종 순위(en.wiki 시즌 문서 = elo/league_points_other.json 표, RSSSF). 달력 연도 시즌 진행 중 경기도 최종 순위.
_RPL = "Russian Premier League"
_KPL = "Kazakhstan Premier League"
# 러시아 1부 2001~2003 'FC Moscow'(TM 이름) = 당시 토르페도-ZIL(2001·2002) → 토르페도-메탈루르크(2003), 뒤의 FC 모스크바
man("FC Moscow", "2001", "러시아 1부 2001 14위/16팀 (Russian Top Division, 당시 Torpedo-ZIL Moscow)")
man("FC Moscow", "2002", f"러시아 1부 2002 14위/16팀 ({_RPL}, 당시 Torpedo-ZIL Moscow)")
man("FC Moscow", "2003", f"러시아 1부 2003 14위/16팀 ({_RPL}, 당시 Torpedo-Metallurg Moscow)")
# 'Spartak Vladikavkaz'(TM 이름) = 당시 알라니야 블라디캅카스
man("Spartak Vladikavkaz", "2004", f"러시아 1부 2004 14위/16팀 ({_RPL}, 당시 Alania Vladikavkaz)")
man("Spartak Vladikavkaz", "2005", f"러시아 1부 2005 15위/16팀 ({_RPL}, 당시 Alania Vladikavkaz)")
# 러시아컵 하부 리그 상대
man("Lokomotiv Kaluga", "2001", "러시아 3부 2001 순위 없음 (Russian Second Division, Lokomotiv Kaluga — 지역 리그 최종 순위 확인 못 함)")
man("Kuban Krasnodar", "2001", "러시아 2부 2001 3위/18팀 (Russian First Division)")
man("KamAZ Naberezhnye Chelny", "2003", "러시아 3부 2003 순위 없음 (Russian Second Division, KamAZ — 지역 리그 최종 순위 확인 못 함)")
man("Kuban Krasnodar", "2005", "러시아 2부 2005 5위/22팀 (Russian First Division)")
# UEFA컵 상대(가을~봄 리그는 그 시즌 최종 순위)
man("FC Encamp", "2002-03", "안도라 1부 2002-03 2위/8팀 (Primera Divisió)")
man("Grasshopper Club Zurich", "2002-03", "스위스 1부 2002-03 1위/12팀 (Nationalliga A, 플레이오프·스플릿 뒤 최종 순위)")
man("FC Pasching", "2004-05", "오스트리아 분데스리가 2004-05 4위/10팀 (Austrian Football Bundesliga, SV Pasching — TM 이름 LASK Amateure OÖ)")
man("FC Pasching", "2005-06", "오스트리아 분데스리가 2005-06 3위/10팀 (Austrian Football Bundesliga, SV Pasching — TM 이름 LASK Amateure OÖ)")
# 로센보리 2006.2(노르웨이 리그 개막 전) = 직전 2005 시즌 최종 순위(다른 선수 자료의 같은 방식: 몰데 2016.2 → 2015)
man("Rosenborg BK", "2006", "노르웨이 1부 2005 7위/14팀 (Tippeligaen)")
man("Standard Liège", "2007-08", "벨기에 1부 2007-08 1위/18팀")
man("Olympique Marseille", "2005-06", "리그1 2005-06 5위")
# 카자흐스탄 1부(카이라트 상대, 달력 연도 시즌, en.wiki 시즌 문서 최종표 = raw/kaz_league_tables.csv)
# 2016: 22경기 뒤 챔피언십(1~6위)·강등(7~12위) 라운드 10경기, 최종 순위. 악자이크·타라즈 35점 동률은 공식 순위(악자이크 10위, 타라즈 11위)
for _o, _r in [("FC Astana", 1), ("Irtysh Pavlodar", 3), ("Ordabasy Shymkent", 4), ("Okzhetpes Kokshetau", 5), ("FC Aktobe", 6), ("Tobol Kostanay", 7),
               ("FC Atyrau", 8), ("Shakhter Karaganda", 9), ("Akzhayik Uralsk", 10), ("FC Taraz", 11), ("Zhetysu Taldykorgan", 12)]:
    man(_o, "2016", f"카자흐스탄 1부 2016 {_r}위/12팀 ({_KPL}, 플레이오프·스플릿 뒤 최종 순위)")
# 2017: 타라즈 승점 6 감점(공식 11위, 감점 전 32점 10위)·아티라우 승점 3 감점(8위 그대로) → 감점 전 순위: 타라즈 10위, 악자이크 11위
for _o, _r in [("FC Astana", 1), ("Ordabasy Shymkent", 3), ("Irtysh Pavlodar", 4), ("Tobol Kostanay", 5), ("Kaysar Kyzylorda", 6), ("Shakhter Karaganda", 7),
               ("FC Atyrau", 8), ("FC Aktobe", 9), ("Okzhetpes Kokshetau", 12)]:
    man(_o, "2017", f"카자흐스탄 1부 2017 {_r}위/12팀 ({_KPL})")
man("FC Taraz", "2017", f"카자흐스탄 1부 2017 10위/12팀 (감점 전 순위; {_KPL}, 공식 11위 — 승점 6 감점)")
man("Akzhayik Uralsk", "2017", f"카자흐스탄 1부 2017 11위/12팀 (감점 전 순위; {_KPL}, 공식 10위)")
# 2018: 악퇴베 승점 6 감점(공식 7위, 감점 전 48점 4위) → 감점 전 순위: 악퇴베 4, 오르다바시 5, 카이사르 6, 제티수 7
for _o, _r in [("FC Astana", 1), ("Tobol Kostanay", 3), ("Shakhter Karaganda", 8), ("FC Atyrau", 9), ("Irtysh Pavlodar", 10), ("Qyzyljar Petropavlovsk", 11),
               ("Akzhayik Uralsk", 12)]:
    man(_o, "2018", f"카자흐스탄 1부 2018 {_r}위/12팀 ({_KPL})")
man("FC Aktobe", "2018", f"카자흐스탄 1부 2018 4위/12팀 (감점 전 순위; {_KPL}, 공식 7위 — 승점 6 감점)")
man("Ordabasy Shymkent", "2018", f"카자흐스탄 1부 2018 5위/12팀 (감점 전 순위; {_KPL}, 공식 4위)")
man("Kaysar Kyzylorda", "2018", f"카자흐스탄 1부 2018 6위/12팀 (감점 전 순위; {_KPL}, 공식 5위)")
man("Zhetysu Taldykorgan", "2018", f"카자흐스탄 1부 2018 7위/12팀 (감점 전 순위; {_KPL}, 공식 6위)")
# 유로파 예선 상대
man("FK Atlantas Klaipeda", "2017", "리투아니아 1부 2017 4위/8팀 (A Lyga)")
# 2008.10.26 톰 톰스크 원정(TM 밖 도움 추가 경기): 러시아 1부 2008 13위/16팀(en.wiki 2008 Russian Premier League 최종표)
man("Tom Tomsk", "2008", f"러시아 1부 2008 13위/16팀 ({_RPL})")
