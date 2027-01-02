# 직접 정한 상대 라벨(build_sorloth.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt·tables/, elo/league_points_other.json 위키백과 순위표, 위키백과 시즌 문서).
man("Crusaders FC", "2013-07-11", "북아일랜드 1부 2012-13 2위/12팀 (IFA Premiership)")      # 7월 예선: 끝난 2012-13 시즌(2013-14는 8월 개막). en.wiki 2012–13 IFA Premiership 순위표 2위
D15 = ("2015-01-01", "2015-12-31")
for o, rk in (("Stabæk Fotball", 3), ("Viking FK", 5), ("Vålerenga Fotball Elite", 7), ("Sarpsborg 08 FF", 11), ("FK Haugesund", 12), ("Tromsø IL", 13), ("IK Start", 14)):
    man(o, D15[0], f"노르웨이 1부 2015 {rk}위/16팀", D15[1])                                  # en.wiki 2015 Tippeligaen 최종 순위(elo/league_points_other.json 표와 같음)
man("Tromsdalen UIL", "2015-06-04", "노르웨이 3부 2015 2위/14팀 (2. divisjon 1조, 리그 수준 추정)")   # 노르웨이컵 3라운드, raw/tables/wiki_NOR3_2015
man("VV Capelle", "2016-09-20", "네덜란드 4부 2016-17 12위/18팀 (Derde Divisie 토요일 리그, 리그 수준 추정)")   # KNVB컵 1라운드, raw/tables/wiki_NED_Derde_2016-17
man("Ferencvárosi TC", "2017-07-20", "헝가리 1부 2017-18 2위/12팀 (Nemzeti Bajnokság I)")   # 2017-18 시즌(7월 15일 개막) 진행 중, 최종 2위(raw/tables/wiki_HUN1_2017-18)
man("Arka Gdynia", "2017-08-03", "엑스트라클라사 2017-18 9위/16팀 (스플릿 뒤 최종 순위)")      # raw/tables/wiki_POL1_2017-18
D18 = ("2017-07-01", "2018-06-30")
for o, rk in (("Aalborg BK", 5), ("AC Horsens", 6), ("Hobro IK", 7), ("FC Helsingør", 10), ("Odense Boldklub", 11), ("Randers FC", 13), ("Lyngby Boldklub", 14)):
    man(o, D18[0], f"덴마크 1부 2017-18 {rk}위/14팀 (Danish Superliga, 플레이오프·스플릿 뒤 최종 순위)", D18[1])   # elo/league_points_other.json 덴마크 1부 2017-18 최종 순위 표(FC 코펜하겐 4위 기존 라벨과 같은 표)
man("AC Sparta Praha", "2019-08-01", "체코 1부 2019-20 3위/16팀 (Czech First League, 2단계 우승 그룹 뒤 최종 순위)", "2019-08-31")
man("Caykur Rizespor", "2019-08-01", "쉬페르리그 2019-20 15위/18팀", "2020-08-31")
man("Altay SK", "2019-12-04", "튀르키예 2부 2019-20 7위/18팀 (TFF 1. Lig)")                 # 감점 시즌이지만 알타이 순위는 감점 전·후 같음
man("Erzurumspor FK", "2020-02-04", "튀르키예 2부 2019-20 2위/18팀 (TFF 1. Lig)")           # BB 에르주룸스포르, 감점 전·후 같음
man("CD Cazalegas", "2022-11-13", "스페인 6부 2022-23 1위/18팀 (Primera Autonómica Preferente de Castilla-La Mancha 2조 우승, 리그 수준 추정)")   # en.wiki Divisiones Regionales de Fútbol in Castilla-La Mancha 우승 팀 목록(2022–23 2조 CD Cazalegas)
