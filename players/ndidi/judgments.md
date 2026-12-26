# 윌프레드 은디디 (Wilfred Ndidi) 판정 기록 (B-446~B-450 차례)

- 데이터셋 선수 id 274839 · ESPN 187638 · 프리셋 `ndidi` · 접두어 `WND`(wnd.js)
- 클럽 키 gnkwnd(헹크)·leiwnd(레스터)·beswnd(베식타시)
- 결과: 436경기 28골(PK 0) 24도움 34,590분. 헹크 83·7·0 / 레스터 303·18·23 / 베식타시 50·3·1

## 1. 범위·분·날짜
- raw/all_games.csv 436경기 전부(데이터셋 336 + 추가 100). 추가·제외 0, 90분 추정 0. 위키백과 시즌 합계와 같음(2026-27은 10-22까지만 대조).
- 헹크 추가 25경기는 도움 자료가 불완전할 수 있음 → 설명에 밝힘.
- 2016-07-21 부두치노스트 원정 실제 0-2(승부차기 4-2 승).
- 날짜: 2015-10-30·11-08·12-19는 당일 기사·데이터셋(nl위키 하루 차이). 동료 자료(베일리·트로사르 등)와 차이 0.

## 2. 골 28 · 자책골 1
- 추가시간은 all_events.csv 값(2018-01-27 90+2, 2023-08-09 45+2, 2023-09-15 45+3, 2026-10-22 45+2). 2019-09-29는 90분. 2017-02-08 94분은 연장. 2024-09-28 90+4는 자책골.

## 3. 도움 후보 28 → 24 (근거 전문은 man_ndidi.py A_CHECK)
뺀 것
- 2015-12-19 신트트라위던 70, 2018-01-31 에버턴 71: PK 유도.
- 2025-09-29 코자엘리스포르 10: beIN(https://beinsports.com.tr/haber/besiktas-kocaelispor) 'kaleci Jovanovic ceza sahası dışında eliyle tutmaya çalışsa da başarılı olamadı', Fanatik 'topu arkaya aşırtması'. 상대 골키퍼에 맞고 방향이 바뀐 패스 → 뺌. ESPN 도움 없음.
- 2026-08-06 흐라데츠 80: beIN·Sporx 'Savunmada Cihak'ın ters dokunuşu sonrasında'. 수비 굴절 → 뺌. UEFA만 도움.
넣은 것 중 쟁점
- 2017-03-18 웨스트햄 38: 웨스트햄 구단 기사(https://www.whufc.com/news/articles/2017/march/18-march/early-goals-cost-hammers-again, 검색 요약으로 확인·직접 열기는 서버 오류) 캐럴이 헤더를 놓치고 은디디에게 맞은 공을 바디가 차 넣음. 같은 팀 선수에게 맞은 공 → 넣음.
- 2017-11-04 스토크 60: FourFourTwo 'Ndidi punted forward in a challenge with Mame Biram Diouf and Mahrez collected the loose ball', 레스터 구단 'latched onto Wilfred Ndidi's clearance' → 넣음.
- 2017-11-28 토트넘 45+1: premierleague.com/news/522694 계열 기사 'Ndidi found Riyad Mahrez who picked out the top corner from 20 yards'(검색 요약) → 넣음.
- 2017-12-09 뉴캐슬 20: nufc.com 'Onyinye Nididi moved it on quickly to Riyad Mahrez in space'. 뉴캐슬 구단 기사는 그레이의 패스. 데이터셋·ESPN도 은디디 → 넣음.
- 2020-01-01 뉴캐슬 87: 레스터 구단(lcfc.com/news/1557501, 검색 요약) 은디디 패스, 20야드 → 넣음.
- 2022-02-24 란데르스 2: 레스터 구단(https://www.lcfc.com/media-article/City-Enter-UECL-Last-16-With-Randers-Success) 'latching onto a pass from Wilfred Ndidi' + UEFA·ESPN → 넣음.
- 2023-08-29 트랜미어 59: PA 기사(https://meathchronicle.ie/?p=97191) 'force the ball home from close range following an Ndidi cross' + ESPN → 넣음.
- 2023-12-23 로더럼 60: 레스터 구단·Sky의 빗맞은 공을 다카가 이어받음 → 규칙상 넣음.
- 2024-08-31 빌라 73: NBC 'knocked down a cross', Sky 'set up Buonanotte' → 넣음.
2023-24 합계: allnigeriasoccer.com(nid=51223) '5 goals, 6 assists in 33 appearances', 우리 집계 7. 기사가 경기를 밝히지 않아 확정은 못 하나, ESPN 골 해설에 도움이 없는 로더럼전이 빠진 것으로 보임.

## 4. 상대 Elo·합산
- 새 라벨 6개(승점 표 계산): 피터버러 2017-18 1366, 버턴 2023-24 1316, 플리머스 1512·밀월 1536·로더럼 1408(2023-24), 트랜미어 2024-25 1191. 승점 표 map에 팀 이름 추가 필요.
- 진행 중 시즌 크리스털 팰리스(20위)·콘야스포르(14위)는 기존 자료의 2026-12-15 라벨을 씀(오늘 순위 18위·12위로 바꾸면 같은 팀×시즌 값이 갈림).
- 합산은 2022-02-17·02-24 란데르스 두 행.

## 5. 시즌·우승
- gnkwnd만 7월 10일 기준. 우승 DC 2021, SC 21/22, 기타 챔피언십 23/24.

## 6. 사용자 확인 항목(기본값은 넣음, 전체 SOC 43.92)
- 2017-03-18 웨스트햄 38(코너킥이 은디디에게 맞고 바디에게): 빼면 43.28.
- 2017-11-04 스토크 60(디우프와 다투며 앞으로 차 낸 공): 빼면 42.61.
