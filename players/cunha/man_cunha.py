# 직접 정한 상대 라벨(build_cunha.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt, raw/tables/ 위키백과 최종 순위표).
# 스위스 1부 2017-18 최종 순위(en.wiki 2017–18 Swiss Super League; 바젤 2위는 기존 값과 같음)
for _o, _r in [("BSC Young Boys", 1), ("FC Luzern", 3), ("FC Zürich", 4), ("FC St. Gallen 1879", 5), ("FC Thun", 7), ("FC Lugano", 8),
               ("Grasshopper Club Zurich", 9), ("FC Lausanne-Sport", 10)]:
    man(_o, "2017-08-01", f"스위스 1부 2017-18 {_r}위/10팀 (Swiss Super League)", "2018-07-31")
# 유로파 예선 상대: 스웨덴 2018(달력 연도, 경기 때 진행 중 시즌의 최종 순위), 루마니아 2018-19(7월 개막, 플레이오프 뒤 최종 순위)
man("BK Häcken", "2018-01-01", "스웨덴 1부 2018 5위/16팀 (Allsvenskan)", "2018-12-31")
man("Universitatea Craiova", "2018-08-01", "루마니아 1부 2018-19 4위/14팀 (Liga I, 플레이오프·스플릿 뒤 최종 순위)", "2019-07-31")
