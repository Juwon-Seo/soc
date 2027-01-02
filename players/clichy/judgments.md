# 가엘 클리시 (Gaël Clichy) 판정 기록

- Transfermarkt 7449(API /player/7449: 1985-07-26 출생, 왼쪽 풀백, 보조 포지션 없음 → POS_SUB 없음; tools/tm_positions.json에 없음), ESPN 35099, soccerbase 35709.
- 접두어 **GCY**(src/data·players/*에 gcy.js 없음, index.html에 GCY_·gcy 없음; `gcl`은 기존 클럽 키 gcls와 겹쳐 피함), 프리셋 **`clichy`**(없음 확인), 화면 이름 **'가엘 클리시'**, LB, 국기 FR, **은퇴**(마지막 공식 경기 2023-05-25 스위스 1부 세르베트 홈 3-3 바젤, 선발 90분).
- 결과: **664경기 9골(PK 0) 37도움 55,704분**. 골·도움 기록 47행, 두 경기 합산 5행(5경기).
  | 클럽 | 기간 | 경기·골·도움 | 분 |
  |---|---|---|---|
  | AS 칸 | 2002-03 | 1·0·0 | 90(추정) |
  | 아스널 | 2003~2011 | 264·2·10 | 21,298 |
  | 맨체스터 시티 | 2011~2017 | 203·3·13 | 16,917 |
  | 이스탄불 바샥셰히르 | 2017~2020 | 113·3·12 | 10,069 |
  | 세르베트 | 2020~2023 | 83·1·3 | 7,330 |
- 빌드: `python3 players/clichy/build_clichy.py` (스크래치: `SOC_ROOT=<복사본> … --out <복사본>/src/data`). 사냐 build를 고친 것(수집 raw 형식 같음, other_players_same_games.csv 열만 다름). 직접 라벨 `man_clichy.py`(4행), 설명 `note_clichy.py`.
  - **gcy.js는 8절 league_points map 4줄을 넣은 복사본 elo로 만든 값**이다. map 없이 빌드하면 스위스 1부 직접 라벨 4행이 순위 곡선 값(1581·1402·1331·1460)이 되고, map을 넣은 뒤 rank_apply가 1507·1428·1336·1467로 바꾼다 → 정본에 map 4줄을 먼저 넣을 것.
- 클럽 키(모두 새 키): cangcy → arsgcy → mcigcy → ibbgcy → sergcy. 경계 2003-07-01 / 2011-07-04 / 2017-07-01 / 2020-12-01. TM 클럽 id(895·11·281·6890·61)와 모든 경기 일치(빌드 확인).
- 시즌: **sergcy 7월 10일 기준**(2021-07-22 컨퍼런스리그 예선·2021-07-25 리그 개막·2022-07-17 = 새 시즌, TM 21/22·22/23과 같음; 바젤 basl 선례). 나머지 기본 8월 1일.
  - **ibbgcy 기본 8월 1일**: 2020-06~07 코로나 재개 리그 7경기는 2019-20(TM 19/20). 대신 **2017-07-26 챔스 3차 예선 브뤼허 1차전(90분, 골·도움 없음)이 2016-17로 잡힘**(TM 17/18). 같은 경기를 가진 아데바요르 basead도 기본 8월 1일(seasonOf 예외 없음)이라 같게 둠. 7월 10일로 하면 2020-07-13·19·26 경기가 2020-21로 잘못 감. 영향: 시즌별 표에 바샥셰히르 2016-17(1경기 90분, SOC 0) 한 줄 — peak·CAR 값 변화 없음.
  - arsgcy·mcigcy는 사냐 arssag·mcisag와 같이 기본(7월 경기 없음).

## 1. 범위
- TM performance-game 시니어 클럽 공식 경기 663 + 칸 1 = 664. 영어 위키 통산 기록과 클럽·시즌·대회별 경기·골 일치(칸 2002-03 제외).
- **칸 2002-03(프랑스 3부 National)**: TM 출전 0(경기 40개 모두 'not in squad', 명단 자료 없음), 영어 위키 15경기 2골 / 프랑스어 위키 15경기 0골 2도움. 경기 단위 근거는 2002-09-28 FC 루앙 원정 2-2(federationculsrouges.fr 경기표: 칸 선발 11명에 Clichy, 교체 표시 없음) 1경기뿐 → **그 경기만 90분 추정으로 넣음**(카푸·비디치 선례: 경기 단위 근거 있는 경기만). 2003-03-14 루앙 홈 경기표에는 클리시 없음. 나머지 14경기·위키 골/도움(출처 엇갈림)은 넣지 않음. 골·도움 행 없음(이 경기 칸 골은 모네·수아레스). National은 세미프로 경계 리그지만 선수 통산 기록(영어 위키)에 포함되는 시즌이라 v1.163 규칙대로 셈(사용자 확인 1).
- ESPN 명단 없는 경기: 2009-10-31~2010-03-27 리그 13(ESPN 자료 오염, 사냐 raw와 같은 현상) → soccerbase 경기 목록, 2014-03-09 FA컵 위건 → soccerbase, 2014-11-02 맨유 → ESPN 해설·soccerbase, 2006-05-01 선덜랜드 → soccerbase(날짜 5-1).
- **TM만 선수 단위 기록 4경기**: 튀르키예컵 2018-01-17 기레순스포르(선발 90)·2019-12-19 1461 트라브존(42분 투입 48분)·2020-01-21 크르클라렐리스포르(선발 90), 2021-05-05 스위스컵 준결승 장크트갈렌(선발 90) — 반박 자료 없어 TM(출전 선례). 빼면 660경기 −318분.
- 넣지 않음: 2018-08-20 카슴파샤 원정(soccerbase 목록에만 있음; TM 'injured', ESPN 520633 바샥셰히르 명단에 없음).

## 2. 날짜·출전 분
- 날짜: TM date_local(CET 자정 자리표시 없음). 고친 3경기(다른 선수 파일과 같게 실제 날짜): 2006-04-29 → **2006-05-01** 선덜랜드 원정(TM은 연기 전 일정, ESPN 186083 Postponed; hen·fab·van·kto·pir·ead·dbk·ach.js 5-1), 2007-01-01 → **2007-01-02** 찰턴 원정(ESPN·en.wiki; kto·hen·fab·ros·van·gsv.js), 2007-01-20 → **2007-01-21** 맨유(ESPN·en.wiki; 아스널·맨유 선수 파일 모두 1-21).
- 같은 경기 다른 선수 파일과 날짜 다른 경기 없음(빌드 DATE_DIFF의 dza.js 2012-09-24 'Arsenal FC'는 사파타의 아르헨티나 아르세날 경기 — 오탐).
- 고친 분 5경기:
  - 2013-02-09 사우샘프턴 원정: TM 66분 교체(콜라로프 투입) → **90**. ESPN keyEvent 66분 콜라로프는 레스콧과 교체, ESPN 명단 클리시 선발·교체 없음, soccerbase 경기 상세 클리시 교체 표시 없음.
  - UEFA 공식 기록(사냐 선례: UEFA 있으면 UEFA): 2004-02-24 셀타 원정 **89**(TM 90 풀타임, UEFA 89분 교체 아웃), 2011-09-14 나폴리 **15**(TM 76분 투입 → UEFA 75), 2013-10-23 CSKA 원정 **1**(TM 88 → UEFA 89), 2016-10-19 바르셀로나 원정 **33**(TM 58 → UEFA 57).
- 그대로: 2016-01-30 FA컵 애스턴 빌라 81분 교체(ESPN 해설 81분 같음). 연장: 2003-10-28 로더럼(승부차기)·2005-03-01 셰필드 Utd(승부차기)·2007-02-14 볼턴·2009-03-11 로마(승부차기)·2016-02-28 리그컵 결승 리버풀(승부차기, 클리시 120)·2017-04-23 FA컵 준결승 아스널·2018-08-16 번리·2020-02-27 스포르팅·2023-04-05 스위스컵 준결승 루가노(maxifoot: 선발, 연장 2-2 뒤 승부차기) 120분; 2007-01-31 토트넘 63분 투입 57분, 2010-09-21 토트넘 102분 투입 18분.
- 출전 분 합계 55,704(TM 55,590 + 24 − 1 − 1 + 1 + 1 + 칸 90).

## 3. 골 (9, PK 0)
- 9골 모두 ESPN keyEvent 득점자 + 영어 위키 상자(2019-01-20 트라브존스포르 제외)·다른 선수 파일(fab.js 2008-11-01 도움, agu.js 2014-11-30 도움, rbh.js 2019-01-20 도움 — 분·스코어·Elo 같음). TM 골 수·PK 수와 경기별 일치.
- 본인 자책골 1(2008-11-15 애스턴 빌라 70분) — 골 아님.
- 2017-09-09 페네르바흐체 원정 78분 실점: TM·ESPN 슈크르텔 헤더(vab.js 발부에나 도움 행), FotMob만 클리시 자책골(가제테 바탄 '클리시 무릎 맞고') → 클리시 기록 없음(자책골은 어차피 SOC에 영향 없음).

## 4. 도움 (TM 43 → 37)
- 뺀 5:
  - 2007-03-03 레딩 51분 질베르투 실바 PK(TM 'Penalty: Fouled player') — PK 유도. gsv.js 같은 골 행 도움자 없음.
  - 2021-09-12 장크트갈렌 7분: 상대 디아키테 자책골(TM 'Shot on goal', ESPN Own Goal) — 상대 자책골 유도.
  - **2019-12-01 안탈리아스포르 63분 알렉시치**(TM Pass, 골 유형 Deflected shot): 2014.8 이후 TM 단독. A Spor 기사 "Sol kanattan gelen topu uygun durumda alan Aleksic sert vurdu savunmadan seken top ağlara gitti"(패스한 선수 이름 없음, 슈팅 굴절), maxifoot 경기표·ESPN 도움 없음. sporteden 통계(검색 요약)만 클리시 → 뺌(사용자 확인 3).
  - **2021-02-07 루체른 18분 키에이**: Foot Mercato 경기 기록은 이 골 도움 없음(다른 골엔 도움 표기), SRF "setzt sich Grejohn Kyei im Strafraum durch und trifft aus der Drehung"(클리시 언급 없음). 베트프레드 통계 페이지(403)는 검색 요약에서만 클리시 → 뺌(사용자 확인 4).
  - **2021-10-24 시옹 90+3분 키에이**: Foot Mercato·Planet Sport·Sporting Life 경기 기록 도움 없음 → 뺌(사용자 확인 4).
- 2014.8 이전 TM(선례대로 넣음) 14개. 쟁점:
  - **2012-08-19 사우샘프턴 80분 나스리**(TM Cross, ESPN 0, 두 번째 출처 없음): Al Jazeera "Danny Fox could only weakly head away a far-post cross from Clichy ... presenting Nasri with the relatively simple task of converting from 12 yards", Sky·Irish Times "Nasri collecting a loose ball". 상대 수비 걷어내기 뒤 흐른 공 — 사냐 2013-10-22 도르트문트 지루 골(상대 수비·골키퍼가 걷어내다 엉킨 공, 넣음)과 같게 **넣음**. 다만 도르트문트는 UEFA 공식 기록이 도움으로 셌고 여기는 TM뿐 — 사용자 확인 2. nas.js 같은 골 행 값 같음.
  - 2004-12-04 버밍엄 80분 앙리(TM 유형 빈칸, ESPN 0): Irish Examiner "Clichy was involved in the build-up to Henry's first goal" 뒤 앙리 개인 돌파 — 반박 아님, 넣음. hen.js 같은 골 같음.
  - 2007-08-15 스파르타 72분 파브레가스(UEFA 도움 없음): Irish Times "Clichy ... seized upon a loose crossfield pass ... rolled square for Fabregas" — 사냐 같은 경기 흘레브 도움(기사로 넣음) 선례대로 넣음. fab.js 같은 골·합산 배열 같음.
  - 2014-01-08 리그컵 준결승 웨스트햄 60분 제코(TM 유형 빈칸): ESPN 선수 통계 도움 1, dze.js 같은 골 같음.
  - 나머지 10개는 ESPN 선수 통계 도움 수·keyEvent·해설·UEFA·FotMob 저장본과 대조(assists_second_sources.csv).
- 2014.8 이후 넣은 24개(TM + 두 번째 출처):
  - ESPN keyEvent·해설·UEFA·FotMob: 2014-11-02 맨유 아구에로(ESPN 해설, agu.js 같음), 2014-12-10 로마 나스리(ESPN keyEvent·해설 + FotMob; UEFA 도움 없음, nas.js 같음), 2015-01-01 선덜랜드 2개(ESPN 해설; lam.js 같음), 2016-02-14 토트넘 이헤아나초, 2017-08-02 브뤼허 아데바요르(UEFA ASSIST; ead.js 같음), 2019-12-12 묀헨글라트바흐 카흐베지, 2020-02-27 스포르팅 비슈차.
  - FotMob 경기 기록(다른 선수 저장본): 2017-10-01 괴즈테페 아데바요르(ead.js 같음), 2020-07-26 카슴파샤 바·비슈차 2개(클리시 46분 투입 뒤 78·80분).
  - 2017-11-18 갈라타사라이 89분 케림 프라이: FotMob + foot-direct "K. Frei (P.D G. Clichy)". 득점자는 TM·t24·Sky Sports 케림 프라이, ESPN만 하칸 외즈메르트.
  - 2017-10-28 아크히사르스포르 90+2분 모소로: 2014.8 이후 TM 단독, 패스한 선수를 적은 두 번째 출처를 찾지 못함 → 뺌(사용자 확인 5).
  - 튀르키예 기사: 2019-05-24 알란야스포르 6분 비슈차(Fanatik "6'ncı dakikada sol kanattan Clichy'nin ortasında Visca'nın kafa vuruşu önce üst direğe, sonrasında da kaleci Ufuk'a da çarparak ağlarla buluştu"; beIN은 우푸크 자책골로 적음 — TM·ESPN·Fanatik 비슈차 골이라 도움 유지), 2019-12-08 데니즐리스포르 54분 비슈차(Habertürk "Clichy'in ceza alanı içerisine gönderdiği topla buluşan Visca"), 2020-01-18 예니 말라티아스포르 41분 테크데미르(Karar "sol kanattan Clichy'nin ortasında ceza alanı içinde topla buluşan Mahmut Tekdemir"), 2020-07-19 카이세리스포르 19분 테크데미르(A Spor "Clichy'nin ceza sahasına yerden pasında Mahmut Tekdemir'in yerden plasesi", TRT Haber "Demba Ba'dan pası alan Clichy, sol kanattan topu geriye doğru çıkardı").
  - 스위스: 2021-03-06 바젤 62분 키에이(Foot Mercato 경기 기록 도움 G. Clichy), 2021-08-29 그라스호퍼 20분 코냐(Fox Sports "20' T. Cognat scored a goal, assisted by G. Clichy"), 2023-05-25 바젤 81분 스테바노비치(Blick "À la suite d'une magnifique ouverture dans l'axe de Gaël Clichy, le Bosniaque a pu contrôler la balle de la poitrine").
- 넣지 않음 — TM 밖 후보: 2017-10-14 알란야스포르 56분 아데바요르(TM 도움자 없음, ESPN 없음; FotMob 저장본만 클리시, sporteden·livesoccertv는 검색 요약뿐이고 열어 보니 확인 불가) → 단일 출처 규칙대로 제외(사용자 확인 6).
- 다른 선수 파일 대조: 클리시 도움 → 타인 골 22개(agu 2, dze, ead 5, fab, hen, lam, nas 2, ros, tvz 2, van, wal, yyt 2 등) 분·스코어·Elo·합산 모두 같음. 타인 도움 → 클리시 골(agu·fab·rbh) 같음.

## 5. 상대 Elo
- 47행: 같은 경기 다른 선수 자료 30, 같은 팀×시즌 기존 값 13, 직접 라벨 4(스위스 1부, `man_clichy.py`). 기존 라벨과 다른 값 0.
- 직접 라벨(영어 위키 시즌 순위표 = league_points_other.json 표): `스위스 1부 2020-21 2위/10팀 (Swiss Super League)` 바젤, `스위스 1부 2021-22 8위/10팀` 그라스호퍼, `스위스 1부 2022-23 10위/10팀` 시옹, `스위스 1부 2022-23 5위/10팀` 바젤(모두 괄호 Swiss Super League). 기존 스위스 1부 2020~2023 라벨 형식과 같음.
- **카이세리스포르 2019-20**: 기존 라벨 `쉬페르리그 2019-20 18위/18팀 (추정, 튀르키예 리그 수준 회귀)` 1323(기존 팀×시즌 값) 그대로. 승점 표(elo/league_points_other.json)상 17위 — 차이만 보고(쇠를로트·벨한다 자료와 같음).
- 감점 시즌 해당 없음.

## 6. 대회 코드
- 566경기는 같은 경기 다른 선수 자료 코드(여러 값 충돌 0). 나머지 98: 리그(프리미어리그·쉬페르리그·스위스 1부) + CUP_CODE 9: 2017-18 유로파 조별 3(브라가 2·호펜하임) elg, 2019-20 유로파 32강 1차전 스포르팅·16강 2차전 코펜하겐(2020-08-05) elk, 스위스컵 준결승 2(2021 장크트갈렌, 2023 루가노) dsf, 2021-22 컨퍼런스리그 2차 예선 몰데 2 ecq. 칸 1경기 lg.
- 두 경기 합산 5행: 스파르타 1차전 [1,0,0,0,1,1], 바르셀로나 16강 1차전 [1,1,0,0,1,1], 리그컵 준결승 웨스트햄 1차전 [1,1,0,0,1,1](2017-18까지 원정 다득점·연장), 브뤼허 2차전 [2,1,3,3,1,1], 스포르팅 2차전 [2,1,1,3,1,1] — 다른 선수 파일 같은 골 행과 모두 같음.

## 7. 우승·수상 (영어 위키 Honours + 선례)
- 팀: 프리미어리그 03/04 아스널·11/12·13/14 맨시티, 쉬페르리그 19/20 바샥셰히르, 리그컵 2014·2016 맨시티(2014 결승 명단만 — 그 시즌 출전), 커뮤니티 실드 04/05 아스널(2004)·12/13 맨시티(2012).
- **FA컵 2005 아스널**: 영어 위키 Honours에는 없음. 그 시즌 FA컵 5경기 출전, 결승 명단 제외 → '우승은 그 시즌 해당 클럽 출전 기준'(v1.400 질베르투·베르통언 선례) 대로 넣음(사용자 확인 7). hon.js 아스널 2005 동료 표기 "2005 아스널".
- 개인: PFA 올해의 팀 07/08(XI).
- 넣지 않음: 준우승(챔스 05/06 — 결승 미출전, 리그컵 10/11, FA컵 12/13), 툴롱 대회 2004(유소년).

## 8. 사용자 확인 항목
1. 칸 2002-03 루앙 원정 1경기(90분 추정) 넣음 — 빼면 663경기 −90분(골·도움 없음, SOC 변화 없음, 칸 클럽 줄 없어짐).
2. 2012-08-19 사우샘프턴 나스리 골(상대 걷어내기 뒤, TM 단독) 넣음 — 빼면 37도움.
3. 2019-12-01 안탈리아스포르 알렉시치 골(굴절 슈팅, 두 번째 출처 없음) 뺌.
4. 2021-02-07 루체른·2021-10-24 시옹 키에이 골(검색 요약에서만 다른 출처) 뺌 — 3·4를 모두 넣으면 41도움.
5. 2017-10-28 아크히사르스포르 모소로 골 도움(TM 단독, 두 번째 출처 없음) 뺌 — 넣으면 +1.
6. 2017-10-14 알란야스포르 아데바요르 골(FotMob 단독) 넣지 않음.
7. FA컵 2004-05 우승(결승 미출전, 영어 위키 Honours에 없음) 넣음.
8. TM만 근거인 튀르키예컵 3·스위스컵 1경기 넣음.
9. 바샥셰히르 2017-07-26 브뤼허 1차전 시즌 2016-17(아데바요르 basead와 같음, TM 17/18).

## 9. 정본에 반영할 것
- elo/league_points_other.json map 4줄: `스위스 1부 2020-21` `"FC Basel 1893": [0, 1]`, `스위스 1부 2021-22` `"Grasshopper Club Zurich": [0, 7]`, `스위스 1부 2022-23` `"FC Basel 1893": [0, 4]`, `"FC Sion": [0, 9]`.
- final_scores: `clichy:GCY:7449`. 칸 2002-09-28은 TM 경기 기록에 클리시가 없으니 최종 스코어 수집에서 빠짐(골·도움 행 없어 영향 없음). 승부차기 경기 TM 스코어는 승부차기 포함 합(골·도움 행 있는 경기 아님).
- 클럽 색: integration.json colors(칸 canpv·아스널 arssag·맨시티 mcisag·바샥셰히르 ibfar·세르베트 sersa와 같은 색).
- seasonOf: jul10 sergcy(add_players.py가 넣음).
- 다른 선수 파일과 날짜·분이 다른 경기 없음.
