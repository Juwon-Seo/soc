# 솔샤르: 기존 팀×시즌 값이 없는 상대(골·도움 경기)의 직접 라벨. build_solskjaer.py가 exec로 읽음.
# 순위 출처: raw/ranks.txt(TM 순위표 NO1 1995·1996, WER1 1995, en.wiki Football League 1998-99·2000-01, TM GB3 2006-07)와
# 영어 위키백과 1995·1996 Tippeligaen, 1995 1. divisjon, 1996 1. divisjon, 1995 3. divisjon, 1995 Belarusian Premier League 순위표(judgments.md 6절)
T = "Tippeligaen"
for o, r in [("SK Brann", 10), ("Viking FK", 5), ("Hamarkameratene", 13), ("IL Hødd", 12), ("IK Start", 8), ("Strindheim TF", 14),
             ("Kongsvinger IL", 11), ("Vålerenga Fotball Elite", 7), ("Stabæk Fotball", 9)]:
    man(o, "1995", f"노르웨이 1부 1995 {r}위/14팀 ({T})")
for o, r in [("Moss FK", 12), ("Kongsvinger IL", 7), ("FK Bodø/Glimt", 10), ("Tromsø IL", 5), ("Stabæk Fotball", 6),
             ("Vålerenga Fotball Elite", 13), ("Viking FK", 3), ("IK Start", 14)]:
    man(o, "1996", f"노르웨이 1부 1996 {r}위/14팀 ({T})")
# 노르웨이컵 하부 리그 상대
man("Brattvåg IL", "1995", "노르웨이 4부 1995 1위/13팀 (3. divisjon 12조, 리그 수준 추정)")
man("Sunndal Fotball", "1995", "노르웨이 4부 1995 3위/12팀 (3. divisjon 13조, 리그 수준 추정)")
man("Aalesunds FK", "1995", "노르웨이 2부 1995 6위/12팀 (1. divisjon 1조, 리그 수준 추정)")
man("Byåsen TF", "1996", "노르웨이 2부 1996 6위/12팀 (1. divisjon 2조, 리그 수준 추정)")   # TM 순위표(9위 동률)는 시즌 중간 표 — en.wiki 최종 6위
# 컵위너스컵 1995-96 예선: 디나모-93 민스크(벨라루스 1995 시즌, 달력 연도)
man("Dinamo 93 Minsk", "1995", "벨라루스 1부 1995 3위/16팀 (Belarusian Premier League)")
# 맨유 시절 잉글랜드 하부 리그 상대(컵)
man("Bury FC", "1998-99", "챔피언십 1998-99 22위/24팀 (Football League First Division)")
man("Fulham FC", "1998-99", "잉글랜드 3부 1998-99 1위/24팀 (Football League Second Division, 리그 수준 추정)")
man("Watford FC", "2000-01", "챔피언십 2000-01 9위/24팀 (Football League First Division)")
man("Crewe Alexandra", "2006-07", "잉글랜드 3부 2006-07 13위/24팀 (Football League One, 리그 수준 추정)")
