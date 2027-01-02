# 메이슨 마운트 (Mason Mount) 판정 기록 (B-451~B-455 차례)

- 데이터셋 선수 id 346483 · 프리셋 `mount` · 접두어 `MMT`(mmt.js) · 공격형 미드필더(서브 CM·LW: 선발 포지션 AM 122·CM 53·왼쪽 미드필더/윙 22)
- 클럽 키 vitmmt·dermmt·chemmt·munmmt
- 367경기 67골(PK 2) 50도움 24,279분. 비테서 39·14·10 / 더비 44·11·5 / 첼시 195·33·33 / 맨유 89·9·2. 두 경기 합산 15행
- SOC 122.55(372위/546명), 3/5/10-peak 24.33/19.77/12.26, CAR 56.36(306위)

## 1. 범위·날짜·분
- raw/all_games.csv 367경기 전부(데이터셋 293 + soccerbase·Sporting Life 74). 90분 추정 0. en.wiki 시즌 합계와 같음.
- 2017-09-20 스위프트(KNVB컵) 120분 0-0 연장은 데이터셋 120분 + en.wiki(승부차기 탈락). 골·도움 없음.
- 다른 선수 자료와 같은 경기 291: 대회 구분 차이 0.

## 2. 골 67(PK 2)
- PK: 2021-02-20 54, 2021-10-23 85(재시도 성공, 리바운드 아님).
- 분 고침(문자 중계와 soccerbase가 같은 분): 2018-04-29 68→67, 2021-12-01 29→30.
- 2021-12-01: 하베르츠 자료(KHV)의 같은 골 도움은 29분. 고치지 않고 보고.

## 3. 도움: 후보 55 → 50
뺌 5
- 2019-09-28 브라이턴 50, 2022-10-11 밀란 21: PK 유도(문자 중계 "Mason Mount draws a foul in the penalty area"). 데이터셋 경기표에만 도움.
- 2018-01-20 헤이렌베인 13: 회그 자책골 유도.
- 2020-09-26 웨스트브롬 90+3: 구단 보고 "Mount had another low shot. The keeper saved but Abraham was on hand", 데이터셋 Shot on goal, 문자 중계 도움 없음.
- 2022-11-02 자그레브 30 자카리아: 구단 보고 "trying to pick out Havertz in the middle. A touch took it away from the German but only as far as Zakaria". 하베르츠가 아닌 다른 선수의 터치이고, 문자 중계·UEFA가 아무에게도 도움을 주지 않음(동료 터치였다면 그 동료의 도움이 됐을 것) → 상대에게 맞고 방향이 바뀐 크로스로 판단. 터치한 사람 이름을 적은 기사는 못 찾음.
  - 반대 서술: The Irish Times(https://www.irishtimes.com/sport/soccer/2022/11/02/denis-zakaria-scores-on-debut-as-chelsea-edge-win-against-zagreb) "Mason Mount cutting the ball back", beIN(https://www.beinsports.com/en-mena/football/uefa-champions-league/articles/chelsea-2-dinamo-zagreb-1-report) "from Mason Mount's cross", SuperSport "after good work by Mason Mount to create the chance". 모두 터치 여부는 말하지 않음.

쟁점이었지만 넣음
- 2017-11-23 라치오 13 린선: 직접 프리킥이 아니라 간접 프리킥. VI(https://www.vi.nl/nieuws/linssen-content-met-eigen-streep-zei-tegen-hen-wegwezen) "door een fraaie indirecte vrije trap"(린선: 간접이라고 해서 내가 차겠다고 했다), Voetbalprimeur(https://www.voetbalprimeur.nl/nieuws/777931/vitesse-definitief-uitgeschakeld-in-europa-na-prima-gelijkspel-tegen-b-ploeg-lazio.html) "Mason Mount legde een vrije trap breed en Bryan Linssen krulde heerlijk raak". UEFA 기록·voetbalkrant도 마운트 도움.
- 2022-09-14 잘츠부르크 48 스털링: UEFA·데이터셋·구단 보고("Mount the supplier … Aubameyang did not meet the ball")·Sky(https://www.skysports.com/football/news/11095/12695522/chelsea-1-1-salzburg-graham-potters-first-game-in-charge-ends-with-nervy-draw-against-austrian-bundesliga-leaders "collecting Mason Mount's low cross from the right"). 문자 중계만 오바메양. 오바메양 자료(AUB)에 이 도움 없음, 스털링 자료(STE)는 골만 있고 도움자 설명 없음 → 충돌 없음.
- 2019-03-30 로더럼 62 홈스: 더비 구단 보고 + Sports Mole(https://www.sportsmole.co.uk/football/derby-county/result/derby-put-six-past-rotherham_354802.html) "Holmes volleyed in Mount's header".
- 2019-12-29 아스널 83 조르지뉴: 문자 중계·데이터셋·구단 보고. 골키퍼가 헛침(접촉 없음).
- 2025-08-27 그림즈비 89 매과이어: 문자 중계·데이터셋 + Goal(https://www.goal.com/en/lists/man-utd-player-ratings-vs-grimsby-andre-onana-bryan-mbeumo-harry-maguire/blt47664e4016f43af3) "it was his corner which led to Maguire levelling".
- 데이터셋에 없는 경기의 도움(더비 5, ADO 1, 반즐리, 토트넘)은 모두 두 곳 이상.
- 2018-02-11 카시아 골은 43분(문자 중계·soccerbase·voetbalkrant, 데이터셋만 44).
- 넣지 않은 관여 장면: raw/assist_candidates_not_credited.csv(굴절된 코너, 막힌 슈팅, PK 유도).

## 4. 상대 Elo
- 새 상대: 올덤(잉글랜드 4부 2018-19 14위, 1245), 리즈(챔피언십 2018-19 3위, 1644). 나머지는 기존 값.
- 프레스턴 2018-19(공식 14위 → 감점 전 15위), 밀란 2022-23(4 → 5위)은 elo/penalty_seasons.json에 이미 있음.
- 브라이턴·라이프치히 2026-27은 기존 라벨(2026.12.15 순위). 원자료의 12.20~21 기준 순위도 3위·5위로 같음.

## 5. 합산
- 에레디비시 유로파 플레이오프는 외데고르 자료(2019)와 같이 리그 비중 + 원정 다득점·연장. 챔피언십 승격 플레이오프는 원정 다득점 없음. 리그컵 준결승 2021-22는 연장 없음(뤼디거 자료와 같음).

## 6. 우승·수상
- 우승 4개 모두 결승 출전. 준우승 제외.
- 비테서 올해의 선수·에레디비시 올해의 팀 2017-18: en.wiki 두 문서(선수, 2017–18 Eredivisie의 11명 명단), nl.wiki. 첼시 올해의 선수 2회는 구단 기사 각주.
- 칸이 없거나 유소년이라 뺀 것: 이달의 재능, 프리미어리그 아카데미 졸업생, 헬데를란트 올해의 선수, 첼시 아카데미 올해의 선수, U18·U19 우승.

## 7. 사용자 확인 항목(기준 SOC 122.55, 3/5-peak 24.33/19.77)
1. 2022-11-02 자그레브 자카리아 골 — 뺌. 넣으면 51도움, SOC 123.63(370위), 3/5-peak 그대로.
