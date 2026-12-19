# 바카리 사냐 (Bacary Sagna) 판정 기록

- Transfermarkt 26764(API /player/26764: 1983-02-14 상스 출생, 오른쪽 풀백, 보조 센터백 → POS_SUB `["CB"]`; tools/tm_positions.json에는 없음), ESPN 38880.
- 접두어 **SAG**(src/data·players/*에 sag.js 없음, index.html에 SAG_ 없음), 프리셋 **`sagna`**(없음 확인), 화면 이름 **'바카리 사냐'**, RB, 국기 FR, **은퇴**(마지막 공식 경기 2019-10-06 MLS 뉴욕 레드불스 홈, 선발 90분; 2020-01 몬트리올과 결별 뒤 프로 경기 없음, 은퇴 발표 날짜 못 찾음).
- 결과: **544경기 8골(PK 0) 34도움 46,256분**. 골·도움 기록 42행, 두 경기 합산 3행(3경기).
  | 클럽 | 기간(경기) | 경기·골·도움 | 분 |
  |---|---|---|---|
  | 오세르 | 2004~2007 | 121·0·4 | 10,688 |
  | 아스널 | 2007~2014 | 284·5·23 | 24,212 |
  | 맨체스터 시티 | 2014~2017 | 86·0·4 | 6,961 |
  | 베네벤토 | 2018 | 13·1·0 | 955 |
  | 몬트리올 임팩트 | 2018~2019 | 40·2·3 | 3,440 |
- 빌드: `python3 players/sagna/build_sagna.py` (스크래치: `SOC_ROOT=<복사본> … --out <복사본>/src/data`). 미켈 build를 고친 것. 직접 라벨 `man_sagna.py`(1행), 설명 `note_sagna.py`.
  - **주의**: sag.js는 8절 league_points map 2줄을 넣은 복사본 elo로 만든 값과 같다(같은 경기·기존 팀×시즌 값을 쓰므로 map 유무와 상관없이 sag.js 값은 같음). 다만 map 없이 정본에서 `league_rank_apply.py --apply`를 돌리면 2018-09-01 뉴욕 레드불스(1631 → 1655)·2007-12-12 FCSB(1681 → 1661) 두 행이 순위 곡선 값으로 바뀐다 → map 2줄을 먼저 넣을 것.
- 클럽 키(모두 새 키): auxsag → arssag → mcisag → bensag → mtlsag. 경계 2007-07-01 / 2014-07-01 / 2017-08-01 / 2018-07-01. TM 클럽 id와 모든 경기 일치(빌드 확인).
- 시즌: **mtlsag 달력 연도**, **auxsag 7월 10일 기준**(2006-07-15·07-22 인터토토컵 = 2006-07, TM 시즌 표기 06/07과 같음; 오세르의 7월 10일 전 경기 없음). 나머지 기본 8월 1일. TM 시즌과 모든 경기 일치.

## 1. 범위
- TM performance-game 시니어 클럽 공식 경기 544 그대로(추가 0, 제외 0). 영어 위키 통산 기록과 클럽·시즌·대회별 완전 일치(tm_vs_wiki 차이 0).
- 범위 밖: 오세르 B(CFA, 2002~2004, 위키 상자 37경기 3골), 아스널 U21 2경기(2012-10-08·10-22).
- 선수 단위 두 번째 출처 없는 31경기(오세르 국내 컵 등 11, 아스널 2009-10-31~2010-03-27 리그 20 — ESPN 요약에 명단 없음, 그 기간 ESPN 해설은 다른 경기로 오염): 반박 자료 없어 TM(출전 선례).
- 캐나디안 챔피언십 2019-07-10 3차 예선 1차전(요크9 원정)은 TM 미출전·캐나다 축구협회 명단 없음 → 없음.

## 2. 날짜·출전 분
- 날짜: TM 현지 날짜. CET 자정 자리표시 5경기 중 쿠프 드 프랑스 4경기는 프랑스 경기라 CET 날짜 그대로(영어 위키 상자 일치), **2019-06-29 애틀랜타 원정**은 TM 6-30 → 6-29(ESPN·en.wiki 2019 몬트리올 시즌 상자).
- 2015-01-04 FA컵 셰필드 웬즈데이: en.wiki 시즌 상자 1-3, TM·ESPN 1-4 → 1-4(일요일 경기). 2006-08-08 OFK 베오그라드 원정: 위키 상자 8-10, TM·UEFA API 8-8 → 8-8.
- 같은 경기 다른 선수 파일과 날짜 다른 경기 없음(DATE_DIFF 0).
- 고친 분 4경기:
  - 2019-09-25 캐나디안 챔피언십 결승 2차전 토론토 원정(0-1, 합계 1-1, 승부차기 3-1): 2019 대회는 연장 없음(torontofc.ca "New for 2019, there will be no extra time", en.wiki 결승 상자 aet 없음, canadasoccer "Full Time") → **90**(TM 120).
  - 2007-12-12 챔스 조별 FCSB: TM 70분 교체 vs UEFA API 71 → **71**.
  - 2009-09-16 챔스 조별 스탕다르 원정: TM 80분 투입 vs UEFA API·ESPN 78 → **12분**(TM 10).
  - 2010-03-31 챔스 8강 1차전 바르셀로나: TM 67분 교체 vs UEFA API 66 → **66**.
- 그대로: 2016-02-28 리그컵 결승 리버풀(연장·승부차기) TM 91분 — 정규시간 끝 연장 전 교체(en.wiki suboff 90, ESPN out 90'). 연장 경기 91분 교체를 TM 값으로 둔 선례(trp.js 2020 리버풀 원정, gnv.js·ogs.js 1999 FA컵 준결승 재경기 등). 다른 차이(2004-09-22 생테티엔 0~1분, 2005 쿠프 드 프랑스 결승 위키 60 vs TM 61, 2010-12-08 파르티잔 퇴장 위키 86 vs TM·UEFA 85, 2011-01-05 맨시티 퇴장 위키 90 vs TM 89)는 UEFA 기록이 TM과 같거나 UEFA 기록이 없어 TM.
- 연장 120분: 2004-11-10 렌(쿠프 드 라 리그 32강, en.wiki aet), 2005-01-19 캉(8강, aet), 2007-01-06 니오르(쿠프 드 프랑스, aet), 2009-03-11 로마(ESPN 기간 3·4), 2012-12-11 브래드퍼드, 2014-04-12 위건, 2014-05-17 FA컵 결승 헐.
- 출전 분 합계 46,256(TM 46,284 − 28).

## 3. 골 (8, PK 0)
- 8골 모두 두 번째 출처 A(ESPN 8, en.wiki 상자·본문 6, 다른 선수 파일 fab·ozi 2). TM 골 수·PK 수와 경기별 일치. 자책골 0.
- 2008-03-23 첼시 원정: TM 58 vs ESPN·위키 59, 골 전 0-0 같음 → TM 58(fab.js 도움 행도 58).
- 2012-02-26 토트넘 40분 헤더: van.js 43분 판페르시 골(골 전 1-2)과 순서 맞음.

## 4. 도움 (TM 37 → 34)
- 뺀 3:
  - **2012-02-26 토트넘 51분 로시츠키**(TM 유형 Pass): Sky Sports "Rosicky ... played a one-two with Sagna before poking in the latter's deflected cross", Bleacher Report "somewhat fortuitous deflected cross" → **굴절 규칙으로 뺌**(구단 리포트 arsenal.com·tottenhamhotspur.com은 굴절 언급 없이 "low cross to the near post"). ros.js 같은 골 행은 도움자 칸 없음. (사용자 확인 1)
  - 2017-01-06 FA컵 웨스트햄 원정 41분: 노르트베이트 자책골(ESPN "Own Goal by Håvard Nordtveit") — 상대 자책골 유도. sil.js·ste.js는 43분 실바 골(다른 골).
  - 2019-05-29 RSL 68분 타이데르 PK(TM 'Penalty: Fouled player', ESPN 도움 0) — PK 유도.
- 넣은 쟁점(사용자 확인 2~5):
  - 2013-10-22 챔스 조별 도르트문트 41분 지루: TM Cross + UEFA API ASSIST, ESPN 0. uefa.com "Subotić and Weidenfeller got into an uncharacteristic tangle trying to clear Bacary Sagna's cross ... Giroud gratefully pounced to fire in the loose ball" — 상대 터치 뒤 흐른 공이지만 공식 기록 2곳이 도움 → 넣음. gir.js 같은 골과 일치.
  - 2009-10-25 웨스트햄 원정 16분 판페르시: TM Cross, ESPN 0(2009-10 ESPN 오염 기간 직전, 통계 0). BBC "Green came for a Bacary Sagna cross but ended up colliding with team-mate James Tomkins, allowing Van Persie an easy finish", whufc.com "Sagna crossed from the right" — 공 굴절 언급 없음 → 넣음. van.js 같은 골과 일치.
  - 2011-08-24 챔스 PO 우디네세 원정 69분 월콧: TM Pass + UEFA API ASSIST. uefa.com "Walcott played a nice one-two on the halfway line with Bacary Sagna" 뒤 단독 돌파 → 넣음. wal.js 같은 골과 일치.
  - 2007-08-15 챔스 예선 스파르타 원정 90+2분 흘레브: TM Pass, UEFA API 도움 없음, 기사(Reuters·Irish Times·uefa.com 요약) "Sagna ... playing the ball across to Hleb" → 넣음.
  - 2009-10-31 토트넘 60분 판페르시(TM Pass): ESPN 명단 없음(오염 기간), 크로스 주인 기사 엇갈림 — 반박 자료 없어 TM. 42분 판페르시 골(사냐 낮은 크로스, 기사 다수)도 넣음. van.js 42·60분 골, fab.js 43분 골(다른 골)과 순서 일치.
- 2014.8 전 TM(선례대로 넣음, 반박 없음): 오세르 2006-07 4개(세당·투르즈·발랑시엔은 ESPN 선수 통계 도움 1, 마카비 하이파는 UEFA API ASSIST), 아스널 2007-09-19 세비야~2014-03-08 에버턴 19개(ESPN 통계·keyEvent·해설 또는 UEFA 대조, 2014-03-08 에버턴 83분 지루 — ozi.js 85분 지루 골은 외질 도움 다른 골).
- 2014.8 이후 7개(TM + 두 번째 출처): 2015-08-29 왓퍼드 스털링·2015-12-21 아스널 야야 투레·2016-01-02 왓퍼드 아구에로·2016-09-24 스완지 아구에로·2019-06-26 포틀랜드 오콩쿼·2019-08-28 밴쿠버 우루티(ESPN keyEvent 도움자), 2019-08-07 캐벌리 피아티(canadasoccer.com/match/1684 해설 "Bayiha to Sagna who crosses to Piatti").
- **넣지 않음 — ESPN 단독 도움 2**: 2006-10-14 렌(ESPN 선수 통계 도움 1, TM은 같은 90+3분 마티스 골 도움을 이사 바로 기록 — 충돌), 2006-12-09 트루아(ESPN 통계 1, 후보 53분 옐렌 골 TM 도움 없음). 단일 출처 → 규칙대로 제외(사용자 확인 6).
  - 다시 확인(다른 기사 출처, 2026-12-17) — 두 건 모두 두 번째 출처 없음 → 그대로 뺌:
    - 2006-10-14 렌(원정 1-3, 90+3분 마티스): 렌 팬 사이트 Stade Rennais Online 경기 기사 "Auxerre parvenait toutefois à réduire le score... sur corner dans les derniers instants"(https://www.stade-rennais-online.com/Didot-et-Rennes-sont-de-retour.html) — 코너킥에서 나온 골, 차거나 연결한 선수 이름 없음. 같은 사이트 경기표(https://www.stade-rennais-online.com/0482-Le-reveil-rennais.html: Mathis 90+3, 사냐는 76분 경고만), ROUGE Mémoire(https://rougememoire.com/game/rennes-auxerre-3-1-2006-10-14: 골만, 도움 없음), Maxifoot 9라운드 결과 기사(https://m.maxifoot.fr/football/article-3446.htm "Mathis parviendra à sauver l'honneur", 과정 없음), Maxifoot 사냐 인터뷰(https://m.maxifoot.fr/football/article-3467.htm, 골 과정 없음). 사냐 도움을 적은 곳 없음, TM은 이사 바(코너 상황과 어긋나지 않음) → 뺌.
    - 2006-12-09 트루아(원정 3-3, 53분 옐렌): Maxifoot 17라운드 결과 기사 "Auxerre se relance ensuite par Jelen, auteur d'un exploit individuel (2-1, 53')"(https://m.maxifoot.fr/football/article-3656.htm), Maxifoot 'Auxerre et l'effet Jelen' "c'est lui qui a sonné la révolte une première fois sur une action personnelle"(https://m.maxifoot.fr/football/article-3667.htm) — 두 기사 모두 단독 돌파 골로 적음(도움 반대 근거). 84분 옐렌 골 도움은 아칼레, 90분 아칼레 골 도움은 옐렌(같은 기사). → 뺌.
    - L'Équipe·LFP(ligue1.com match 7503·7583은 404)·프랑스어 위키 시즌 문서에는 도움 정보 없음.
- 다른 선수 파일 대조: 사냐 도움 → 타인 골(agu 2, ead 2, fab 1, gir 3, nas 1, ste 1, van 7, wal 1, yyt 1) 분·스코어·Elo 모두 같음. 타인 도움 → 사냐 골(fab 2008-03-23 파브레가스, ozi 2013-09-22 외질) 같음. '스코어 다름' 3건은 ±2분 안의 다른 골(2009-10-31 파브레가스 43분, 2007-11-24 로시츠키 85분, 2016-01-02 야야 투레 82분).

## 5. 상대 Elo
- 42행: 같은 경기 다른 선수 자료 30, 같은 팀×시즌 기존 값 11(리그1 2006-07 세당·툴루즈·발랑시엔, 이스라엘 1부 2006-07 마카비 하이파, 프리미어리그 2008-09 첼시·2009-10 울버햄프턴, 세리에A 2017-18 우디네세, MLS 2018 뉴욕 레드불스·2019 포틀랜드·시카고·밴쿠버), 직접 라벨 1.
- 직접 라벨: `캐나다 1부 2019 1위/7팀 (Canadian Premier League, 봄·가을 단계와 통합 순위 모두 1위)`(en.wiki 2019 Canadian Premier League season, CanPL.ca; 경기일 8-7은 가을 단계). 캐나다 1부 2019 승점 표 없음(map 불필요) → 1341(리그 모형).
- FCSB 2007-12-12: van.js 같은 경기 행(이름 'Steaua Bucharest') 값 1681 그대로. 루마니아 1부 2007-08 승점 표 map에 'FCSB' 없어 정본 rank_apply가 1661로 바꿈 → map 줄 필요(8절).
- 뉴욕 레드불스 MLS 2018: 기존 값 1631(이름 'New York Red Bulls' map) — TM 이름 'Red Bull New York'이 MLS 2018 map에 없음 → map 줄 필요(8절). MLS 2015~2017·2020·2022·2024·2025는 두 이름 모두 map에 있음(선례).
- 감점 시즌 해당 없음(우디네세 2011-12는 아탈란타 감점 시즌이지만 우디네세 3위는 감점 전후 같음 — 기존 라벨 그대로).

## 6. 대회 코드
- 438경기는 같은 경기 다른 선수 자료 코드(동료 행 우선; 상대 팀 선수 행 오탐 2: 2008-08-27 트벤테 riq.js df, 2009-03-08 번리 fal.js lg). 나머지 106: 리그(리그1·프리미어리그·세리에A·MLS) + CUP_CODE 31:
  - UEFA컵 2004-05 1라운드 올보르 elq, 조별 4경기 elg, 16강 릴 elk; 2005-06 1라운드 레프스키 elq; 2006 인터토토 파룰 elq(선례); 2006-07 2차 예선 OFK elq, 조별 4경기 elg.
  - 챔스 2007-08 조별 FCSB clg, 2009-10 PO 셀틱 clq.
  - 쿠프 드 라 리그 2004-05 16강 낭트 dc·8강 캉 dk, 2005-06 르망 dc. 쿠프 드 프랑스 2004-05 64강 칼레·32강 반 dc, 결승 스당 df, 2006-07 64강 니오르 dc.
  - 캐나디안 챔피언십 2019: 3차 예선(8팀) 요크9 dk, 준결승 캐벌리 dsf, 결승 토론토 df(adv·ins·mul 선례: dk/dsf/df).
- 두 경기 합산 3행: 스파르타 1차전 [1,0,0,0,1,1](fab.js 같음), 우디네세 2차전 [2,0,1,0,1,1](wal·van·grv 같음), 캐벌리 1차전 [1,1,0,0,1,0](캐나디안 챔피언십 원정 다득점 있음·연장 없음, adv.js 2017 선례).

## 7. 사용자 확인 항목
1. 2012-02-26 토트넘 로시츠키 골 굴절 크로스 — 뺌(굴절 규칙). 넣으면 35도움.
2. 2013-10-22 도르트문트 지루 골(수비 엉킨 공, ESPN 0·UEFA 1) — 넣음. 빼면 33도움.
3. 2009-10-25 웨스트햄 판페르시 골(GK·수비 충돌 뒤) — 넣음.
4. 2011-08-24 우디네세 월콧 골(하프라인 2대1) — 넣음.
5. 2009-10-31 토트넘 60분 판페르시 골(TM 단독, 기사 엇갈림) — 넣음.
6. ESPN 단독 도움 2(2006-10-14 렌, 2006-12-09 트루아) — 뺌. 넣으면 +2. 다른 기사 재확인(4절): 렌은 코너킥 골·사냐 언급 없음, 트루아는 기사 2개가 옐렌 단독 돌파로 적음 → 그대로 뺌.
7. 2016-02-28 리그컵 결승 91분 — TM 그대로(90으로 하면 −1분).

## 8. 정본에 반영할 것
- elo/league_points_other.json `MLS 2018` map에 `"Red Bull New York": [0, 0]`(New York Red Bulls 행).
- elo/league_points_other.json `루마니아 1부 2007-08` map에 `"FCSB": [0, 1]`(Steaua Bucharest 행).
- final_scores: `sagna:SAG:26764`. TM 스코어 주의: 승부차기 경기 TM 스코어는 승부차기 포함 합(2004-11-10 렌 6-4, 2005-01-19 캉 6-7, 2007-01-06 니오르, 2009-03-11 로마 7-7, 2019-09-25 토론토 3-2 등) — 골·도움 행이 있는 경기가 아니라 결승골·동점골 표시에는 영향 없음.
- 클럽 색(clubcolors.js): integration.json colors. 오세르·아스널·맨시티는 기존 키와 같은 색, 베네벤토(노랑·빨강)·몬트리올 임팩트(파랑·검정·흰색)는 새로 정함(위키 유니폼 확인 권장).
- seasonOf: calendar mtlsag, jul10 auxsag(add_players.py가 넣음).
- 우승(hon): 쿠프 드 프랑스 04/05 오세르, FA컵 13/14 아스널, 리그컵 15/16 맨시티, 기타 캐나디안 챔피언십 2019 몬트리올(뮐러 선례 'o'). 수상: 오세르 올해의 선수 06/07(FOY), PFA 올해의 팀 07/08·10/11, UNFP 리그1 올해의 팀 06/07(XI). 몬트리올 최우수 수비 선수(2019)는 넣지 않음.
- 다른 선수 파일과 날짜·분이 다른 경기 없음.
