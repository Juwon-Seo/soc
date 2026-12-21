# 도움·골 개별 판정(build_wijnaldum.py가 exec로 읽음). 근거 기사는 judgments.md 도움 절.
# FotMob: 다른 선수 수집 때 저장한 FotMob 경기 기록(players/{depay 등}/raw/fotmob_events.csv)과 FotMob 선수 경기 목록(경기별 도움 수).
FM2.update({
    "2014-12-17|22": "FotMob 경기 기록 루크 더용 골 'assist by Georginio Wijnaldum'(데파이 자료 수집 때 저장)",
    "2015-02-07|51": "FotMob 경기 기록 데파이 골 'assist by Georginio Wijnaldum'",
    "2015-04-04|75": "FotMob 경기 기록 데파이 골 'assist by Georginio Wijnaldum'",
    "2025-04-21|5": "FotMob 경기 기록 비티뉴 골 'assist by Georginio Wijnaldum'(아우아르·디아비 자료 수집 때 저장, FotMob 경기 페이지도 같음)",
    "2026-01-08|39": "FotMob 선수 경기 목록 알나주마전 도움 2",
    "2026-01-08|59": "FotMob 선수 경기 목록 알나주마전 도움 2",
    "2026-02-06|75": "FotMob 선수 경기 목록 다막전 도움 1",
    "2026-03-07|51": "FotMob 경기 기록 알간남 골 'assist by Georginio Wijnaldum'(FotMob 선수 경기 목록 도움 1)",
    "2026-04-09|33": "FotMob 선수 경기 목록 알리야드전 도움 1",
    "2026-12-04|15": "FotMob 선수 경기 목록 알칼리즈 원정 도움 1",
})
# 2014.8 이후 TM에만 있던 도움 — 경기 기사 또는 경기 기록 사이트(Sporting Life 경기 기록, Opta 자료)로 확인해 넣음
SL = "Sporting Life 경기 기록 도움 바이날둠"
A_CHECK.update({
    "2014-10-29|73": (True, "TM(유형 빈칸) + Omroep Brabant 경기 기사 'Wijnaldum legde de bal terug'(바이날둠이 내준 공을 로카디아가 차 넣음)"),
    "2023-09-24|59": (True, "TM(유형 빈칸) + Voetbal International 2023.9.24 기사 'Op aangeven van Wijnaldum verzorgde Mohammed Al Kuwaykibi ... het slotakkoord'"),
    "2023-12-22|85": (True, "TM(유형 빈칸) + A Bola 2023.12.22 경기 기사 'Wijnaldum a assistir Al Kuwaykibi para o 3-1 final' + calciomercato 경기 기록 + " + SL),
    "2023-12-28|70": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
    "2024-04-27|92": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
    "2024-05-03|81": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
    "2024-05-10|5": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
    "2024-10-26|53": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
    "2025-01-31|43": (True, "TM(유형 빈칸) + " + SL + "(기사 못 찾음)"),
    "2025-02-08|73": (True, "TM(유형 빈칸) + " + SL + "(기사 못 찾음)"),
    "2025-11-22|57": (True, "TM(패스) + " + SL + "(기사 못 찾음)"),
})
# TM 밖 도움 후보(넣지 않음, judgments.md):
#  2017.8.23 챔스 예선 호펜하임전 18분 살라 골 — UEFA 기록만 바이날둠 도움. ESPN 경기 기사·리버풀 공식 경기 블로그: 바이날둠의 슈팅이 골대를 맞고 나온 공을 살라가 넣음(슈팅 리바운드) → 뺌
#  2024.10.23 걸프 클럽 챔피언스리그 리파전 44분 토코에캄비 골 — globalsportsarchive만 바이날둠 도움(오카즈 기사 도움자 언급 없음) → 출처 1곳이라 뺌
ADD_A.update({
})
# TM에 없는 걸프 클럽 챔피언스리그 2024-25 경기의 골·도움(globalsportsarchive 타임라인 + 위키·기사)
EXTRA_E += [
    ("g", "Riffa SC", "2024-10-23", "arab", 92, "90+2", 2, 1, 0, 0, 0,
     "globalsportsarchive 타임라인 90+2분 바이날둠 골(3-1, 뎀벨레 도움)·영어 위키백과 시즌 문서 경기 상자 90+2분·오카즈 기사(추가시간 세 번째 골)"),
    ("a", "Al-Arabi SC", "2024-12-04", "arab", 39, 0, 1, 0, 0, 0, "Moussa Dembélé",
     "globalsportsarchive 타임라인 39분 뎀벨레 골 'assist by Georginio Wijnaldum' + Qatar Tribune 2024.12.5 경기 기사(바이날둠의 왼쪽 크로스) + 카타르 스타스리그 공식 경기 보고 'Wijnaldum set up Dembele to score his team's second goal'"),
]
