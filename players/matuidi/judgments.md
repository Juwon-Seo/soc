# 블레즈 마튀디 판정 기록

- 프리셋 `matuidi`, 접두어 `BMT`(bmt.js), 클럽 키 `trobmt`(트루아)·`stebmt`(생테티엔)·`psgbmt`(PSG)·`juvbmt`(유벤투스)·`miabmt`(인터 마이애미), TM 33923(ESPN 85010), CM(보조 LM·DM), 프랑스, 은퇴(2022-12-23 발표, 마지막 공식 경기 2021-11-07).
- 결과: 699경기 50골(PK 0) 40도움, 출전 53,270분. 기록 행 90(골 50·도움 40), 두 경기 합산 6행 5경기. 행 목록은 build_matuidi.py 출력(matuidi.json).
- 클럽별(경기·골·도움·분): 트루아 2004~2007 69·4·0·5,630 / 생테티엔 2007~2011 154·3·5·13,133 / PSG 2011~2017 295·33·28·21,465 / 유벤투스 2017~2020 133·8·6·9,387 / 인터 마이애미 2020~2021 48·2·1·3,655.
- final_scores 한 줄: `matuidi:bmt:33923`

## 1. 범위
- TM performance-game 1군 공식 경기 699경기 전부(리그1 400·리그2 2·세리에A 98·MLS 47·MLS 플레이오프 1·쿠프 드 프랑스 32·쿠프 드 라 리그 23·코파 이탈리아 10·트로페 3·수페르코파 2·챔스 68·UEFA컵/유로파 13). en.wiki 통산 699경기 50골과 시즌·대회별 차이 0(raw/tm_vs_wiki.csv). TM에 없는 경기 추가 0, 뺀 경기 0.
- 범위 밖: 프랑스 대표·U21·U19, 친선, 인터 마이애미 2022 시즌(TM 39경기 전부 명단 밖).
- 대회 코드: 604경기는 같은 경기 다른 선수 자료 코드, 95경기는 리그·슈퍼컵 규칙 + 경기별 지정 6(build CUP_CODE: 2005-01-08 쿠프 드 프랑스 64강 알비 dc, 2010-03-24 쿠프 드 프랑스 8강 랑스 dk — 같은 경기 파예 자료 dk, 2006-09-20 쿠프 드 라 리그 르망 dc — 같은 경기 그라피치 자료 dc, 2010-09-22 니스·2010-10-26 보르도 쿠프 드 라 리그 32강·16강 dc, 2020-11-20 MLS 플레이오프 플레이인 내슈빌 mlp).
- 두 경기 합산 규칙: UEFA(2020-21까지 원정 다득점·연장), 코파 이탈리아 준결승(원정 다득점, 연장 없음 — 이번 자료의 골·도움 행에는 해당 없음).

## 2. 골 (50, PK 0)
- TM 50골 모두 두 번째 출처(ESPN·UEFA·en.wiki 상자·동료 자료, raw/goals_check.csv 등급 A). 본인 자책골 0.
- 고친 시각 2(build EV_MIN_FIX):
  - 2013-10-27 생테티엔 원정 2-2 동점골 TM 90 → **90+4**. maxifoot 경기 기사(m.maxifoot.fr/football/article-20076.htm) '90e+4', FourFourTwo 94분, en.wiki 상자 90+4, ESPN·statmuse 90+3. 추가시간 골은 모든 기사 일치(Sports Mole 'last-minute equaliser'). **luc.js 같은 골 도움 행(루카스 모우라 도움)은 90분(dm 없음) — 정본 차이 보고**(S 값이 달라짐).
  - 2017-04-18 메스 원정 결승골 TM 90 → **90+3**. ESPN 90+3 헤더, en.wiki 상자 90+3, pas.js 같은 골 도움 행 93분('90+3') — 맞춤.
- 그대로 둔 차이: 2007-04-28 스당 둘째 골 TM 82(ESPN 83), 2012-12-16 리옹 45+1(ESPN 45+1, en.wiki 45+2, ibr.js 46 = 같음), 2015-08-21 몽펠리에 61(ESPN 60), 2016-04-16 캉 45(ESPN 45+1), 2016-05-21 마르세유 2(en.wiki 3, dim.js 2), 2018-04-11 레알 61(UEFA 61, ESPN 60).

## 3. 도움 (TM 47 → 40)
뺀 8(2차 보완 조사 뒤 출처 부족 2 추가):
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2010-12-22 릴 원정 | 75 | 사코(PK) | TM 'Penalty: Fouled player', ESPN 'Matuidi draws a foul in the penalty area' — PK 유도 |
| 2012-08-11 로리앙 | 89 | 이브라히모비치(PK) | 같음(ESPN 88분 PK 유도) |
| 2013-12-14 렌 원정 | 52 | 이브라히모비치(PK) | 같음 |
| 2014-03-16 생테티엔 | 14 | 이브라히모비치 | **막힌/굴절된 슈팅**: AP(washingtontimes.com 2014-03-16) 'Matuidi had a goal attempt blocked by Jeremy Clement, but Ibrahimovic pounced on the loose ball', Sports Mole(psg-move-eight-points-clear_144671) 'Matuidi's initial effort deflected into the path of Ibrahimovic', UEFA.com('Ibrahimović at the double as Paris down St-Étienne') 'a deflected low drive', **FourFourTwo 경기 기사**(fourfourtwo.com/news/ligue-1-psg-2-saint-etienne-0, 2차 보완) 'Blaise Matuidi, who appeared to be offside, saw a shot blocked after being played in by Ibrahimovic' → 이브라히모비치 'swept home'. maxifoot(article-21251) 만 'Bayal remet malencontreusement le ballon dans la course de Matuidi (en position de hors jeu) qui centre depuis le côté gauche de la surface pour la reprise croisée d'Ibra' — 크로스. AFP(thenationalnews.com) 'Ibrahimovic … rolling the ball in although Saint-Etienne … claiming Matuidi had been offside'(장면 불명). Sky Sports 기사는 장면 묘사 없음. 묘사 4곳이 막힌/굴절된 슈팅이라 계속 뺌. TM 유형은 Pass |
| 2005-10-02 스트라스부르 | 71 | 자지리 | **출처 부족으로 뺌**(2차 보완): TM만. ESPN 도움자 없음, 득점 분도 TM 71 / ESPN 79 / 다른 기록 72~73. maxifoot(같은 시즌 트루아 기사는 다른 경기)·L'Est-Éclair·프랑스어·영어 경기 기사 재검색에도 장면 묘사 없음 |
| 2007-03-10 발랑시엔 | 90+2 | 질리오티 | **출처 부족으로 뺌**(2차 보완): TM만. 1-3 패배 경기, maxifoot·지역지·영어 기사 재검색에도 득점 장면 기사 못 찾음 |
| 2018-02-28 코파 아탈란타 | 75 | 퍄니치(PK) | TM 'Penalty: Fouled player' |
| 2018-10-02 챔스 영보이스 | 34 | 디발라 | TM 'Shot on goal'. ESPN 문자 중계 33' 마튀디 슈팅 선방 직후 디발라 골(도움 없음), FourFourTwo 경기 기사 'tapping home the rebound after Young Boys goalkeeper David Von Ballmoos failed to steer Blaise Matuidi's stinging drive … away from danger' — 리바운드. UEFA API만 ASSIST |

넣은 것 중 쟁점·보완:
- 2014.8 전 TM 단독이던 4개(2차 보완 조사, 사용자 요청 '두 번째 출처가 끝내 없으면 규칙대로 뺀다'):
  - 2007-09-15 캉 21분 일란: **넣음** — maxifoot 경기 기사(m.maxifoot.fr/football/article-4369.htm, 2007-09-15) 'Ilan … signe un doublé, profitant cette fois du travail de Matuidi et de son centre devant le but (2-0, 22e)'. 마튀디 크로스.
  - 2008-10-02 UEFA컵 하포엘 76분 고미스: **넣음** — UEFA.com 경기 기사 'St-Etienne and PSG lead French charge'(2008-10-02, uefa.com/uefaeuropaleague/news/01d2-0e7008194ffc-537048713072-1000--st-etienne-and-psg-lead-french-charge) 'Gomis put the result beyond doubt, though, with his second in the 76th minute after latching on to a Blaise Metuidi pass'(이름 오기). UEFA 2008 경기 기록은 도움 미기록, jpost 75분.
  - 2005-10-02 스트라스부르 71분 자지리·2007-03-10 발랑시엔 90+2 질리오티: **뺌(출처 부족)** — 위 표.
- 2012-03-04 아작시오 27분 파스토레(TM·ESPN 도움자 마튀디): maxifoot 경기 기사(article-14917) 'L'Argentin héritait du ballon aux 30 mètres, avant d'effectuer un joli une-deux avec Matuidi … de fusiller Ochoa dans la surface (27e, 1-0)', 'Matuidi est à l'origine de l'ouverture du score par Pastore'. 같은 기사 29분 메네즈 골은 'action à trois avec Nenê et Pastore'.
- 2014-01-08 쿠프 드 프랑스 브레스트 원정 15분 티아고 모타: TM + **maxifoot 경기 기사**(article-20686) 'L'international tricolore sert en retrait Thiago Motta qui se jette et marque du bout du pied', 평점란 'Passeur décisif en prime pour Thiago Motta au quart d'heure de jeu' → 두 번째 출처 확보.
- 2014.8 뒤 ESPN keyEvent 없는 3개: 2015-04-08 81분(maxifoot·CulturePSG 'Lancé en profondeur par Matuidi suite à un contre …', 수집 단계 검색 요약), 2016-05-21 82분(Europe 1, 수집 단계 검색 요약), 2019-08-31 19분(**유벤투스 구단 이탈리아어 경기 기사** juventus.com/it/news/news/2019/juve-napoli-un-incredibile-4-3.php 'Matuidi sale sulla sinistra e appoggia a Higuain' — 이번에 원문 확인. 영어 구단 기사·Sports Mole·goal.com·90min·tuttosport는 도움자 언급 없음, Sports Mole은 '프리킥 뒤 걷어내지 못한 공'으로 묘사).
- 2014.8 뒤 나머지 23개는 TM + ESPN keyEvent 도움자(그중 UEFA 경기 기록도 같은 것 포함).

TM 밖에서 넣은 1(build ADD_A):
- 2014-02-23 툴루즈 원정 56분 라베시(TM 도움 칸 빈칸): ESPN keyEvent·해설 55' 'Assisted by Blaise Matuidi' + **FourFourTwo 경기 기사**(fourfourtwo.com/news/ligue-1-toulouse-2-psg-4) 'his pass was flicked into the path of Lavezzi by Matuidi' — 두 출처. lav.js 같은 골 행과 같음.

넣지 않은 ESPN 단독 후보(raw/extra_assist_candidates.csv): 2008-09-21 PSG전 14분(TM 마쓰이), 2010-11-20 오세르전 54분(TM 사코), 2017-02-26 마르세유 원정 50분(TM 쿠르자와) — 출처 충돌, 2007-12-08 메스전(ESPN 개인 통계만, 득점자부터 TM·ESPN 다름).

## 4. 날짜·출전 분
- 날짜: TM 현지 날짜. 같은 경기 다른 선수 자료와 날짜 차이 0.
- 2005-01-08 쿠프 드 프랑스 알비(TM CET 자정 자리표시): maxifoot 64강 결과 기사(article-1571, '2005-01-09 03h49 게재')와 voetbalkrant 2005-01-09 결과 기사('Troyes (Ligue 2) - Albi (CFA): 1-3', 득점 Dallet 55 / Cros 19·Siméoni 56·Hanine 68 PK)로 1월 8일(토) 이전 경기 확인 → 1월 8일 유지. 같은 날 다른 선수 자료 쿠프 드 프랑스 64강 경기들도 2005-01-08.
- 출전 분: TM 그대로. 연장 8경기(raw/extra_time_check.csv): 2007-09-25 오세르 리그컵 120(ESPN 연장 기간), 2010-02-03 빌프랑슈·2013-04-17 에비앙 120(기사: 연장 뒤 승부차기), 2012-11-27 리그컵 생테티엔·2020-06-17 코파 결승 90(연장 없이 승부차기, ESPN FT-Pens), 그 밖 3경기는 교체로 연장 전 퇴장·투입.

## 5. 상대 Elo
- 골·도움 90행: 같은 경기 다른 선수 자료 79, 기존 팀×시즌 값 10, 순위표 자동 라벨 1. 직접 라벨 0(man_matuidi.py 비어 있음).
- 새 팀×시즌 1: 토론토 FC MLS 2020 → `MLS 2020 2위/26팀`(elo/league_points_other.json 'MLS 2020' 표 2번째 행, 2020 MLS는 경기당 승점 순 리그 전체 순위). **map 추가 필요: `"MLS 2020": {"Toronto FC": [0, 1]}`**(points_map_add.json). 추가하면 값 1637.
- MLS 라벨은 기존 선수(ibr·vel·mes·hig 등)처럼 리그 전체 순위 `MLS <연도> N위/M팀`. 2021 뉴잉글랜드는 기존 표 값(nani 자료 라벨 'MLS 2021 1위/27팀 (추정, 기존 MLS 순위값 모형)').
- opp_ranks의 감점 메모(가젤렉 아작시오 2011-12 프랑스 3부, 팔레르모 2018-19 세리에B)는 이름 겹침 — 마튀디 상대 시즌과 무관, 새 감점 시즌 없음.

## 6. 시즌 구분
- 트루아·PSG 7월 10일 기준(리그1 2005-06 개막 2005-07-30 니스전, 2017-07-29 트로페 데 샹피옹 → TM 시즌과 같게), 생테티엔·유벤투스 8월 1일(2020-08-01 로마전 = 2019-20 공통 규칙), 인터 마이애미 달력 연도. TM 시즌 표기와 차이 0.

## 7. 우승·수상(integration.json hon)
- t: LG 7(PSG 12/13~15/16, 유벤투스 17/18~19/20), DC 4(PSG 14/15~16/17, 코파 17/18), LC 4(PSG 13/14~16/17), SC 6(트로페 13/14~17/18, 수페르코파 18/19). 트로페 2014·2016은 TM 출전 없음 — '그 시즌 소속 클럽 우승(결승 미출전 포함)' 선례(v1.402, 알틴톱·베컴·더글라스 코스타)대로 넣음. 출처 en.wiki Honours(raw/honours.csv).
- a: XI 12/13·15/16 리그1 UNFP, FOY 2015 프랑스(France Football, en.wiki가 RSSSF 인용). 넣지 않음: 2018 월드컵(대표), Globe Soccer 공로상(정해진 목록 밖), 레지옹 도뇌르.

## 8. 같은 경기 다른 선수 자료와의 차이(정본 수정 안 함, 보고)
- luc.js 2013-10-27 생테티엔 원정 마튀디 골 도움 행 90분 → 실제 추가시간 골(90+4, ESPN 90+3).
- 2012-03-04 아작시오: **차이 없음(2차 확인에서 정정)**. pas.js는 27분 파스토레 골(g 행)과 29분 메네즈 골의 파스토레 도움(a 행, 마지막 칸 'Jérémy Ménez' = 득점자)을 따로 적음 — 도움자를 메네즈로 적은 것이 아님. men.js 29분 메네즈 골(골 전 1-0)과 pas.js a 행(골 전 1-0)이 같음. 27분 파스토레 골 도움자는 TM·ESPN·maxifoot 모두 마튀디, 29분 메네즈 골은 maxifoot '네네·파스토레와 3자 패스' → pas.js 고칠 것 없음.
- dyb.js 2018-10-02 34분, ibr.js 2014-03-16 14분 골: 마튀디 도움은 뺐음(굴절·리바운드) — 각 파일의 도움자 표기는 확인만.
- gir.js 2006-11-25 'Olympique Marseille' dc는 다른 경기(이름 겹침).

## 9. 사용자 확인 필요
- 2014-03-16 생테티엔전 14분 도움: 뺀 쪽(AP·Sports Mole·UEFA.com·FourFourTwo 막힌/굴절된 슈팅, maxifoot만 크로스). 넣으면 도움 41.
- 2005-10-02·2007-03-10 TM 단독 도움 2개: 2차 보완에도 두 번째 출처 없어 뺌(2007-09-15·2008-10-02는 기사로 확인해 넣음). 선례대로 넣으면 도움 42.
- 2013-10-27 골 분 90+4(다수) vs ESPN 90+3 — 어느 쪽이든 추가시간 동점골, luc.js도 같이 고칠지.
