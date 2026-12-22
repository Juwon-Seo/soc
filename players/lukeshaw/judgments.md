# 루크 쇼 판정 기록 (B-417)

- 선수: 루크 쇼(Luke Shaw), Transfermarkt 183288, ESPN 167127, soccerbase 62471. 프리셋 `lukeshaw`, 접두어 `LSH`(lsh.js), 클럽 키 `souls`(사우샘프턴)·`munls`(맨유).
- 포지션: LB(주), 보조 CB·LM(TM API player/183288: Left-Back / Centre-Back·Left Midfield). 국기 ENG. 현역.
- 만들기: `SOC_ROOT=<복사본> python3 players/lukeshaw/build_lukeshaw.py --out <복사본>/src/data` (사발레타 build를 고친 것; acheck·man·note는 exec로 읽음).

## 1. 범위
- TM performance-game 1군 클럽 공식 경기 403경기 전부(사우샘프턴 67, 맨유 336). en.wiki 통산 기록(시즌·대회별 96행)·soccerbase 시즌 목록과 차이 0 → TM에 빠진 경기 없음.
- 모든 경기에 명단 수준 두 번째 출처(soccerbase 경기 페이지 403/403, ESPN 402/403, UEFA 52/52).
- 2014-11-02 맨시티 원정: ESPN 명단에 쇼 없음, TM·soccerbase 경기 페이지 선발 90분 → 넣음.
- 2012-09-29·2012-10-07: TM 'played for a different team'(그 무렵 사우샘프턴 U21 출전) → 1군 출전 아님, 제외(tm_games.csv에 원래 없음).
- 첫 경기 2012-01-28 FA컵 밀월 원정 교체 13분, 마지막 2026-12-20 아스널 원정 선발 90분.

## 2. 날짜·출전 분
- 날짜: TM date_local 그대로. 실제 날짜 차이 0(date_source_diffs.csv). 같은 경기 다른 선수 자료와의 날짜 차이: 자동 대조에서 trz.js 2013-11-24 'Arsenal FC'가 걸렸으나 아르헨티나 아르세날 데 사란디(다른 팀) 오탐.
- 출전 분: TM 그대로(교체·퇴장 계산 차이 0). 2021-05-26 유로파 결승 비야레알: TM 120 풀타임, UEFA·ESPN 교체 없음(승부차기 키커), soccerbase만 '(90)' → 120.
- 연장 7경기 모두 ESPN 3·4피리어드 있음(연장 실제 진행). 연장 없이 바로 승부차기한 경기에는 쇼 출전 없음.
- 퇴장 1: 2015-02-08 웨스트햄 원정 90+3 경고 2회(ESPN 일치).

## 3. 골 (6골, PK 0)
- 6골 모두 soccerbase·ESPN·en.wiki 경기 표 시각 일치(goals_check.csv 등급 A), 시각 고침 없음.
- 2020-03-05 FA컵 더비 원정 33분: Irish Times·TNT는 린가드 몸에 굴절 가능성 언급, RTÉ는 '땅에 튀어 골키퍼 위로'. 동료 굴절은 쟁점 아님, 모든 기록이 쇼 골 → 쇼 골.
- 본인 자책골 3(2019-04-10 바르셀로나 12분, 2020-10-17 뉴캐슬 2분, 2025-05-04 브렌트퍼드 27분): 골 아님.
- 같은 골이 다른 선수 자료에 있음(도움 행): mat.js 2018-08-10 83분, ras.js 2021-03-07 50분, mbe.js 2026-12-02 88분 — 분·스코어·Elo·라벨 모두 같음.

## 4. 도움 (33 = TM 32 − 1 + TM 밖 2)
- 2014.8 전 TM 1개(2014-01-28 아스널 21분 폰트: ESPN keyEvents·해설 쇼 도움) — 선례대로 넣음.
- 2014.8 뒤 TM 도움 28개: ESPN keyEvents 도움자 쇼(유럽 대회 7개는 UEFA ASSIST도) → 넣음. TM 유형 빈칸 2(2019-11-28 아스타나 10분 린가드: ESPN·UEFA, 2025-10-25 브라이턴 34분 카세미루: ESPN) 포함.
- 2020-03-05 FA컵 더비 41분 이갈로(TM Pass, ESPN 도움자 없음): Irish Times "Shaw dazzled with some dancing feet that took him into space before feeding Ighalo", RTÉ(2020-03-05) "Shaw then provided the assist for Ighalo to muscle through and poke home United's second in the 41st minute" → 넣음(경기 기사 2곳 + TM).
- **뺌** 2022-11-06 빌라 원정 45분 제이컵 램지 자책골(TM 쇼 도움, 유형 'Shot on goal'): 상대 자책골 유도 → 제외 유형. ESPN 도움 0.
- **더함(TM 밖)**:
  - 2013-01-16 첼시 원정 75분 펀천 동점골(골 전 1-2): TM 도움 가스톤 라미레스(Pass). ESPN keyEvents 참가자 Puncheon / Luke Shaw. Irish Times "Chelsea caught late by sucker Puncheon": "Shaw crossed, another attacking Saints substitute, Ramirez, could not make contact but Puncheon did so with interest." Sports Mole 문자 중계 74분: 쇼가 왼쪽을 돌파해 박스 안으로, "It's behind Ramirez but falls to Puncheon". → 라미레스는 공에 닿지 않았고 쇼 크로스가 바로 펀천에게 간 장면 → 쇼 도움(사발레타 2009 코펜하겐 선례: TM 다른 도움자 vs 기록·기사 2곳 이상).
  - 2023-02-04 팰리스 홈 62분 래시퍼드(골 전 1-0, TM 도움 빈칸): ESPN 선수 통계 goalAssists 1, cpfc.co.uk 문자 중계 "Shaw … drills into the six-yard box for Rashford to tuck home", Evening Standard(Matt Verri, Yahoo 재게재) "Luke Shaw played the cross into the middle … Rashford found himself unmarked six yards out", manutd.com(검색 발췌) "fizzed a low pin-point cross to Rashford" → 출처 2곳 이상, 넣음. ras.js 같은 골(62분, 2-0)과 Elo·라벨 같음.
- 상대 골 관여: 2023-05-04 브라이턴 원정 90+9 맥 앨리스터 PK(TM 'Handball (opponent)', 쇼 핸드볼) — 상대 골이라 무관.

## 5. 상대 Elo·라벨
- 39행 중 34행은 같은 경기 다른 선수 자료 값(ras·brf·mat·pog·csm·mbe 등), 5행은 기존 팀×시즌 값(첼시 2012-13 3위, 아스널 2013-14 4위, 아스타나 카자흐스탄 1부 2019 1위/12팀, 더비 챔피언십 2019-20 10위/24팀, + 같은 표). 직접 라벨(man) 없음. league_points map 추가 필요 없음.
- 진행 중 2026-27 프리미어리그: 에버턴(2026-09-06) '13위/20팀 (2026년 12월 15일 현재 순위)', 뉴캐슬(2026-12-02) '10위/20팀 (…12월 15일 현재 순위)' — mbe.js와 같은 라벨·값. 수집 쪽 12월 21일 위키 결과 기준 현재 순위는 에버턴 14위·뉴캐슬 8위(보고만).
- 대회 코드: 373경기는 다른 선수 자료 코드, 30경기는 리그 25 + 손 지정 3(리그컵 2012-13 2라운드 스티버니지·4라운드 리즈, FA컵 2013-14 4라운드 요빌 = dc) + 커뮤니티 실드 2016(국내컵 결승 비중).
- 두 경기 합산: 2023-03-09 유로파 16강 1차전 베티스 홈(58분 도움) 1행.

## 6. 시즌·클럽 구분
- 8월 1일 기준, 2020년 8월 유로파 경기는 2019-20(공통 규칙). 사우샘프턴 ~2014-07-01, 맨유 이후. 손 예외 없음.

## 7. 우승·수상
- TM 업적 페이지(transfermarkt.com HTML erfolge, 2026-12-22 확인): Europa League winner 16/17, English FA Cup winner 2024, English League Cup winner 2023·2017, English Super Cup winner 16/17 → hon t 그대로.
- en.wiki는 FA컵 2023-24(결승 명단 밖, 편집 주석으로 일부러 뺌)·리그컵 2016-17을 우승 목록에 넣지 않음 → 사용자 확인 항목.
- 개인(en.wiki): PFA 올해의 팀 2013-14·2020-21, 매트 버스비 경 올해의 선수 2018-19, 선수단 선정 올해의 선수 2018-19·2020-21.

## 8. 사용자 확인 항목
- 첼시 2013-01-16 펀천 골 도움(TM은 라미레스) — 넣음. 빼면 도움 32.
- 팰리스 2023-02-04 래시퍼드 골 도움(TM 없음) — 넣음. 빼면 도움 32(둘 다 빼면 31).
- 더비 2020-03-05 이갈로 골 도움(ESPN 없음, 기사 2곳) — 넣음.
- hon: FA컵 2024·리그컵 2017(TM 우승 표기, 결승 명단 밖) — TM 규칙대로 넣음.
