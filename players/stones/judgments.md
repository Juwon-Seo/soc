# 존 스톤스 (John Stones) 판정 기록 (B-446~B-450 차례)

- 데이터셋 선수 id 186590 · 프리셋 `stones` · 접두어 `JST`(jst.js) · 센터백(서브 RB·DM: 데이터셋 경기별 포지션 라이트백 30경기, 수비형 미드필더 26경기)
- 클럽 키 bnsjst(반즐리)·evejst(에버턴)·mcijst(맨시티)·intjst(인테르)
- 426경기 21골(PK 0) 9도움 31,880분. 반즐리 28·1·0 / 에버턴 95·1·0 / 맨시티 295·19·9 / 인테르 8·0·0. 두 경기 합산 3행

## 1. 범위·날짜·분
- raw/all_games.csv 426경기 전부. en.wiki·soccerbase 시즌 합계와 같음. 추가·제외 0, 90분 추정 0.
- 데이터셋에 없는 58경기(반즐리 26, 에버턴 리그컵 8, 맨시티 리그컵 16, 인테르 8)는 ESPN 명단·교체 시각 + soccerbase.
- 2020-01-29 맨유(리그컵 준결승 2차전)는 90+1분 투입 → 1분(soccerbase 89분 투입, 1분).
- 연장 포함 120분: 2013-08-28·2015-01-13·2015-08-26·2015-10-27. 2017-10-24 30분, 2024-04-17 8분. 2018-12-18·2021-10-27 리그컵과 커뮤니티 실드 2019·2023은 연장 없이 승부차기 → 90분.
- 다른 선수 자료와 같은 경기 395경기에서 대회 구분 차이 0(FA컵 6라운드 = 8강). 날짜 차이 0(수집 때 확인).

## 2. 골 21 · 자책골 2
- 데이터셋 19 + 2012-08-11 로치데일 45분(골 전 0-1) + 2021-01-06 맨유 50분(골 전 0-0, 단판 준결승). 모두 ESPN 문자 중계 확인.
- 추가시간: 2023-04-26 45+1, 2024-09-22 90+8, 2024-10-20 90+5.
- 로치데일 45분은 추가시간이었는지 모름(ESPN·soccerbase·en.wiki 모두 45) → 45분.
- 자책골 2021-11-03 브뤼허 17분, 2022-08-27 팰리스 4분: 골 아님.

## 3. 도움 9 (모두 넣음, 근거는 man_stones.py의 A_CHECK)
- 2020-01-04 포트 베일 58 하우드벨리스: 스톤스의 슛을 같은 팀 선수가 방향만 바꿈(ESPN 기사, 구단 기사, BBC). 기존 결정(같은 팀 선수가 슈팅 방향만 바꿔 넣은 골은 도움, 상대·골대·골키퍼 굴절만 제외 — 라모스 2016-01-09·알바 2016-04-05 선례)대로 포함.
- 2025-01-29 브뤼허 53 코바치치: UEFA 도움 없음, 구단 "superb solo goal". 추가 조사:
  - City Xtra(https://cityxtra.co.uk/24025/match-report-and-player-ratings-manchester-city-3-1-club-brugge-uefa-champions-league/) 스톤스 평 "even getting assists for Kovacic and Savinho"
  - Esteemed Kompany(https://esteemedkompany.com/2025/01/30/the-performance-of-one-manchester-city-defender-against-club-brugge-was-exactly-what-city-needed/) "He picked up two assists, although his one for Mateo Kovacic's goal doesn't tell the tale of the goal"
  - 짧은 패스 뒤 긴 단독 돌파라 UEFA가 세지 않은 것으로 보임. 마지막 패스는 스톤스이고 리바운드·굴절이 아니므로 포함.
- 2024-02-27 루턴 72 코바치치: The 4th Official 평점(https://the4thofficial.net/2024/02/manchester-city-players-rated-in-dominant-win-vs-luton-town/) "Stones passed the ball well from inside his half and managed to secure an assist as well" 추가 → 포함. City Xtra·BBC·90min은 도움 선수를 적지 않음.
- 반즐리: ESPN 옛 문자 중계의 도움 표시에 스톤스 없음(일부 골은 도움 선수 표시 없음).

## 4. 상대 Elo
- 30행 가운데 29행은 같은 경기·같은 팀×시즌 다른 선수 값. 새 상대는 로치데일 하나(잉글랜드 4부 2012-13 12위/24팀, 승점 표 map 추가, 1191).
- 스파르타 프라하 2024-25(1592)는 홀란 자료에 이미 있는 값(map에도 있음).

## 5. 시즌
- 모두 8월 1일 기준, 예외 없음(2020년 7월 리그 4경기는 2019-20).

## 6. 우승·수상
- 뺀 우승: UEFA 슈퍼컵 2023(벤치), 커뮤니티 실드 2024(ESPN 명단에 없음, en·es.wiki에도 없음). 그 밖은 모두 그 대회 출전 있음(결승 미출전: FA컵 2026, 리그컵 2018·2019·2021·2026).
- 수상 칸이 없어 뺀 것: FIFPro 월드 11 2023, ESM 올해의 팀 2020-21, 에버턴 올해의 젊은 선수 2014-15.

## 7. 사용자 확인 항목(기준 SOC 43.53, 3/5-peak 9.59/7.58)
1. 2025-01-29 브뤼허 53 코바치치 도움 — 넣음. 빼면 8도움, SOC 42.13, 9.12/7.30.
- 참고(결론이 난 것): 포트 베일 도움을 빼면 43.43(3/5-peak 그대로), 루턴 도움을 빼면 43.53(소수 셋째 자리만 바뀜).
