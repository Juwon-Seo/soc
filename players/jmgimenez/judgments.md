# 호세 마리아 히메네스 (José María Giménez) 판정 기록 (B-446~B-450 차례)

- 데이터셋 선수 id 250845 · ESPN 188398 · 프리셋 `jmgimenez` · 접두어 `JMG`(jmg.js) · 표기 '호세 히메네스'(기존 '라울 히메네스' `jimenez`와 별개)
- 클럽 키 danjmg(다누비오)·atmjmg(아틀레티코)·depjmg(데포르티보 라코루냐 임대)
- 결과: 414경기 14골(PK 0) 13도움 32,510분. 다누비오 16·0·0 / 아틀레티코 384·14·13 / 데포르티보 14·0·0. 기록 27행, 두 경기 합산 6행

## 1. 범위
- raw/all_games.csv 414경기 전부. en.wiki 통산(414경기 14골)과 시즌·클럽마다 같음. 추가·제외 0. 90분 추정 0.
- 데이터셋 출전 행이 없는 60경기(다누비오 16, 2014-15 28, 2026-27 16)는 ESPN 명단·교체 시각.

## 2. 날짜·분
- 2022-12-29 엘체 홈: 데이터셋 12-30 → 12-29(ESPN, 아틀레티코 동료 자료). 다른 선수 파일과 날짜 차이 0.
- 분은 데이터셋 그대로. ESPN·UEFA와 2분 이상 차이 0. 연장 8경기, 2022-01-13 퇴장 90+4는 90분.

## 3. 골 14 · 자책골 1
- 모두 ESPN(챔스 5골은 UEFA도). 추가시간: 2018-09-18 모나코 45+1, 2025-11-26 인테르 90+3. 2024-09-19 라이프치히는 90. 동료 자료(koke·griezmann)와 같음.
- 자책골 2024-10-27 베티스 4분: 골 아님.

## 4. 도움 13 (모두 넣음)
근거는 man_jmgimenez.py의 A_CHECK. 쟁점이었던 것:
- 2014-10-19 에스파뇰 71 마리오 수아레스: ESPN Deportes 기사 "un toque en el segundo palo de Giménez y el empujón definitivo … a menos de un metro de la línea", 구단 "pushes to the net a header by Giménez on a corner", 몬테비데오 포르탈도 히메네스가 먼저 머리로. 골키퍼·수비 리바운드 묘사 없음, ESPN(Opta)도 도움 → 넣음(같은 팀 선수의 슈팅을 이어받은 것으로 보더라도 규칙상 도움).
- 2015-04-18 데포르티보 5 그리즈만: LaLiga 공식 사이트(https://www.laliga.com/es-PE/noticias/griezmann-apuntala-el-tercer-puesto)·futboltotal 도움 표기, 구단 "bicycle kick … after a header from Giménez" → 넣음.
- 2016-03-06 발렌시아 72 토레스: 몬테비데오 포르탈(https://www.montevideo.com.uy/Deportes/Atletico-de-Madrid-gano-3-1-en-Valencia-Godin-fue-baja-por-gastroenteritis-uc301485) '코너킥을 히메네스가 머리로, 토레스가 먼 쪽 포스트에서 자유', 구단 "corner kick by Koke which was headed by Giménez in the 6-yard box" → 넣음. LaLiga 페이지의 73·84분 표기는 무시(ESPN·데이터셋·tor.js 72).
- 2022-02-06 바르셀로나 58 수아레스: 구단 기사만 'testarazo de Cunha'. EFE(El Heraldo) "un córner que Giménez prolongó también de cabeza hacia el segundo palo", 몬테비데오 포르탈 "luego de un córner de Rodrigo de Paul que cabeceó en primera instancia José María Giménez", Expreso '히메네스 헤더 패스', ESPN·데이터셋 → 넣음.
- 다누비오 16경기: ESPN 기록에 도움 항목이 없음. 추가 검색에서도 자료 없음 → 0이 아니라 '확인 불가'로 설명에 밝힘.

## 5. 상대 Elo·대회·합산
- 27행 모두 같은 경기 다른 선수 자료 또는 같은 팀×시즌 기존 라벨·값. 새 라벨 0, 승점 표 map 추가 0, 감점 시즌 추가 0.
- raw/two_leg_ties.csv에 2017-18 코파 32강 엘체(10-25 원정 1-1, 11-29 홈 3-0)가 빠져 있어 build에서 채움(pty·crr·tor 자료와 같은 합산 값).
- 같은 골의 동료 행 21개와 시각·골 전 스코어·합산 차이 0.
- 손 지정 대회 코드는 2026-12-16 미란데스(코파 32강, dc) 하나.

## 6. 시즌
- 모두 8월 1일 기준(예외 없음). 다누비오는 2012-13.

## 7. 우승·수상
- LG 13/14(1경기)·20/21, UEL 17/18, USC 18/19. 수페르코파 2014는 두 경기 모두 벤치(미출전)라 뺌. 준우승·대표팀 수상 뺌.
- 유로파리그 2017-18 UEFA 시즌 스쿼드 18명에 히메네스 없음(UEFA 기사 확인).

## 8. 사용자 확인 항목
- 없음(참고: 2022-02-06 도움을 빼면 SOC 41.79 → 41.68, 3·5-peak 그대로).
