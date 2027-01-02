# 은완코 카누 판정 기록

- 프리셋 `kanu`, 접두어 `KNU`(knu.js), TM 3133, CF(보조 SS·AM — TM 선수 자료 firstSide/secondSide), 나이지리아(NG), 은퇴(2012-07).
- 결과: 517경기 109골(PK 5) 64도움, 출전 27,878분. 기록 행 173(골 109·도움 64), 두 경기 합산 11행 9경기. 행 목록은 build_kanu.py 출력(kanu.json).
- 클럽별(경기·골·도움·분): 아약스 75·27·14·4,804 / 인테르 20·1·0·743 / 아스널 197·44·33·10,307 / 웨스트 브롬 58·9·3·3,879 / 포츠머스 167·28·14·8,145.
- SOC 174.29(491명 중 282위), 3-peak 23.06(287위), 5-peak 19.60(298위) — 근거 보완 전 복사본 check 값(보완 뒤 도움 1개 빠지고 1개 들어와 값이 조금 바뀜, 다시 check 필요).
- final_scores 한 줄: `kanu:knu:3133`

## 범위
- TM performance-game 1군 공식 경기 516경기 + TM에 없는 1경기(2008-02-23 선덜랜드).
- 뺀 것: 아약스 2군(Jong Ajax) KNVB 베이커 3경기 1골(2군 규칙), 나이지리아 리그(Federation Works 1991-92 nl.wiki 30/9, Iwuanyanwu 1992-93 en.wiki 25/15·nl.wiki 30/6 — 시즌 합계만, 경기 단위 근거 없음), 대표팀·친선.
- 인테르 1996-97: 심장 대동맥판막 수술(1996.11 클리블랜드), TM 53경기 전부 injured — 출전 0(설명에 적음).

### TM에 없는 경기 후보 2개
| 날짜 | 경기 | 판정 | 근거 |
|---|---|---|---|
| 1999-02-13 | 아스널–셰필드 유나이티드 FA컵 5R 2-1(무효) | **뺌** | FA가 결과 무효·재경기(1999-02-23, TM에 있고 넣음). 저장소 선례: dbk.js(베르흐캄프)·ovm.js(오베르마르스)·pvi.js(비에이라) 모두 설명에 '무효 경기라 넣지 않음'으로 적고 M에 행 없음(직접 확인). soccerbase·en.wiki 경력 표는 셈(FA컵 5경기 vs TM 4). |
| 2008-02-23 | 포츠머스–선덜랜드 PL 1-0 | **넣음(26분)** | TM 'in squad'. soccerbase 경기 페이지 교체 64분, ESPN 경기 명단 subbedIn 64분(바로시 대신), BBC 경기 보고 명단 'Baros (Kanu 64)'(news.bbc.co.uk 7248364, 미러 검색 결과로 확인 — BBC 직접 접속 불가), en.wiki 경력 표 리그 25경기(TM 24). 분은 90−64=26(TM 계산 방식). 골·도움 없음. 상대 값은 같은 경기 jdf.js(디포) 행 라벨(`프리미어리그 2007-08 15위`)과 같은 팀×시즌이라 E 행 없음. |

## 날짜 (DATE_FIX 5)
| TM | 고침 | 근거 |
|---|---|---|
| 1994-04-04 NAC 홈 | 1994-04-06 | Delpher 1994-04-07자 9건 '어제 저녁' 보도, en.wiki 상자, rij·edv·ovm.js 04-06 |
| 1995-11-29 그레미우(도쿄) | 1995-11-28 | UEFA API·afc-ajax.info·en.wiki, edv·klu·ovm.js 11-28(TM UTC 17:00을 도쿄 시간으로 다시 바꾼 오류) |
| 1996-03-05 도르트문트 원정(챔스 8강 1차전) | 1996-03-06 | UEFA API·afc-ajax.info·en.wiki·Delpher(3.6자 경기 전 기사, 3.7자 라인업), edv·klu.js 03-06 |
| 2000-12-07 바이에른 홈(챔스 2차 조별) | 2000-12-05 | UEFA·soccerbase·en.wiki, hen·lju·pir·pvi·ach·wil.js·상대 elb·scl.js 12-05 |
| 2006-04-29 웨스트햄 홈(WBA) | 2006-05-01 | ESPN event 186081 'Postponed', soccerbase 05-01, en.wiki 2005-06 WBA 결과표(BBC 4933788) 5월 1일. 다른 선수 자료에 이 경기 없음 |
- 유지: en.wiki 1994-95 아약스 상자가 하루 이른 11경기(11-27 MVV, 02-05 NAC, 03-12 GAE, 03-19 NEC, 03-22 스파르타, 04-09 빌럼 II, 04-16 흐로닝언, 05-14 폴렌담, 05-18 페예노르트, 05-28 트벤터) — Delpher 다음 날 '어제' 보도·afc-ajax.info·동료 자료(edv·klu·ovm·see.js 04-16 흐로닝언 등)가 TM 날짜. 04-16은 부활절 휴간으로 신문으로는 못 좁혔지만 동료 자료 4개와 afc-ajax.info가 16일.
- en.wiki 상자 오류(무시): 2008-11-27 밀란(상자가 블랙번 경기로 적음), 2011-05-07 스컨소프(상자 05-08), 2011-08-09 바넷(상자 08-08) — soccerbase·ESPN·TM 같은 날짜.
- 넓은 대조(±3일, 같은 상대): 위 다섯 말고 동료 자료와 날짜가 다른 경기 없음(남은 후보는 전부 그 선수 팀의 다른 경기).
- TM CET 자정 자리표시 100경기: date_local(경기장 시간대로 바꾼 날짜) 그대로 — 동료 자료·신문과 차이 없음.

## 출전 분
- TM 그대로(MIN_FIX 0). 연장 9경기 확인(raw/extra_time_check.csv): 1995-08-16 슈퍼컵 골든골 91, 1995-11-28 그레미우 67분 투입 53(UEFA 68·Delpher 69·afc 52분 출전 — ovm.js 67분 교체 아웃과 같아 TM), 1996-05-22 챔스 결승 120, 1998-03-17 샬케 56, 1999-04-11·14 FA컵 준결승 22·15, 2000-05-17 UEFA컵 결승 45, 2003-10-28 로더럼 120, 2005-10-25 풀럼 90(연장 전 교체).
- ESPN과 차이: 2001-09-11 마요르카 투입 TM 73/ESPN 71, 2003-12-10 로코모티프 TM 77/ESPN 74, 선발 여부 차이 3경기(2001-10-27·10-30·11-05) — TM.

## 골 (109, PK 5)
- 108골 두 번째 출처 2곳 이상(등급 A), 2골 등급 B(시각 차이만).
- 고친 것: 1995-03-15 하이두크 34 → 39분(en.wiki·Delpher·afc-ajax 39, UEFA 38). 골 전 0-0 그대로.
- 남긴 시각 차이: 1994-11-30 NEC 28(위키·afc 30), 2001-08-25 레스터 90(위키 90+4), 2002-01-05 왓퍼드 63(en.wiki 83 — pvi.js 도움 63과 같음), 2002-09-21 볼턴 90(위키·ESPN 90+3), 2007-01-06 위건 90+2·2008-03-12·2010-03-09 버밍엄 90+2(soccerbase 90), 2007-10-31 블랙번 90(ESPN 90+3).
- PK 5: 1995-05-18 페예노르트 76, 1995-09-17 GAE 76, 1999-08-01 채리티 실드 맨유 67, 1999-08-25 브래드퍼드 17, 2001-11-05 리그컵 맨유 66.

## 도움 (TM 71 → 63 + TM에 없는 1 = 64)
뺀 8:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 1995-09-27 페렌츠바로시 | 57 | 리트마넨 | TM 'Shot on goal', 다른 출처 없음 |
| 1999-02-17 맨유 | 47 | 아넬카 | TM 'Shot on goal'(anl.js 같은 골 도움 표기 없음) |
| 2004-10-30 첼시 | 56 | 게라 | TM 'Shot on goal', ESPN 0 |
| 1996-02-28 사라고사(UEFA 슈퍼컵) | 69 | 블린트 PK | PK 유도 |
| 2001-11-05 맨유(리그컵) | 31 | 윌토르 PK | PK 유도 |
| 2004-01-18 애스턴 빌라 | 53 | 앙리 PK | PK 유도 |
| 2003-11-08 토트넘 | 69 | 피레스 | TM Pass지만 arsenal.com(Invincibles week 회고: 팔러 롱볼 → 앙리 → 슈팅이 먼 포스트 피레스), thfcdb 경기 보고(켈러가 앙리 슈팅 막고 흐른 공), Spurs Odyssey(켈러가 쳐낸 공), **Irish Times 경기 기사**("Keller managed to deny Henry a goal but Pires scored from the rebound", https://www.irishtimes.com/sport/tottenham-push-fitful-arsenal-to-limit-1.390753) — 카누 관여 없음. ESPN 0. 보완 조사에서 BBC·Guardian 기사는 검색되지 않음, UEFA 기사(late-goals-delight-arsenal)는 '피레스 동점골'만 적음 |
| 2000-03-16 베르더 브레멘(UEFA컵 8강 1차전) | 75 | 융베리 | **보완 조사에서 새로 뺌.** TM 도움(유형 빈칸, 두 번째 출처 없던 것)이지만 Irish Times 경기 기사 "Ljungberg capitalised on a miskick by the substitute Kanu" / "Kanu's mishit shot enabled Ljungberg to score"(https://www.irishtimes.com/sport/late-ljungberg-strike-gives-arsenal-two-goal-cushion-1.256740, 시각 77) — 슈팅에서 나온 골 |

넣은 쟁점(기사 확인):
- 2011-02-05 더비 90분 누전트: TM 'Shot on goal' → **넣음(유지)**. Vital Football(포츠머스 팬 사이트 경기 평, https://vitalfootball.co.uk/the-drought-is-becoming-a-famine/) "another lump forward saw him [Kanu] cushion it of sorts back to Nugent, the scouser took won touch and smashed home", 팬 블로그 bbtandt2(https://bbtandt2.blogspot.com/2011/02/05022011-portsmouth-1-1-derby-county.html) "The ball fell to him on the edge of the penalty area via a long ball and a Kanu lay-off", ESPN 경기 기록 카누 도움 1.
  - 보완 조사: BBC·Portsmouth News·Derby Telegraph 경기 기사는 검색되지 않음(BBC는 직접 접속 불가). Sky Sports 경기 보고(216900, 검색 결과 본문) "the ball fell into the path of Nugent just outside the penalty area" — 패스자 언급 없음(반박도 확인도 아님). football.co.uk·다른 요약 기사도 'late leveller'만. 더비 팬 사이트 ramzone(fansnetwork, news/11269) 경기 평이 "Barker rose above Kanu just outside the penalty area but his downward headed clearance went … to David Nugent"로 적었다는 내용이 검색 엔진 요약에만 나오고 원문은 503으로 열리지 않음 — 확인 못 한 반대 묘사. 클러프 감독은 동점골 전 치프카의 공 뺏김을 탓함(더비 팬 사이트 인용, BBC 라디오 더비). 장면을 적은 두 곳이 모두 포츠머스 팬 매체이고 반대 묘사 가능성이 있어 **사용자 확인 유지**(빼면 63도움).
- 2002-08-24 웨스트햄 88 윌토르: ESPN 0, Irish Examiner·웨스트햄 구단 보고 '카누와 원투 패스' → 넣음.
- 2002-08-27 WBA 3 콜·21 로런: ESPN 1(2개 중), Dawn('카누가 왼쪽의 콜에게'), BBC('로런이 카누에게 주고 낮은 크로스를 받아') → 둘 다 넣음.
- 2003-11-08 토트넘 78 융베리: arsenal.com '78분 카누가 융베리를 찾아 줌'(슈팅이 카 발에 굴절 — 득점자 슈팅 굴절이라 도움 유지), Irish Times "With 11 minutes remaining Bergkamp and Kanu worked the ball to Freddie Ljungberg"(마지막 패스자는 적지 않음) → 넣음.
- 2001-08-25 레스터 77 앙리: ESPN 0(2001 ESPN은 도움 거의 없음), Irish Times '앙리의 굴절된 슈팅'(패스자 언급 없음) → 반박 아님, TM 선례로 넣음.
- **TM에 없는 도움 넣음(보완 조사에서 찾음)**: 1995-08-16 요한 크라위프 스할 페예노르트 원정 2-1(연장 골든골) 로날트 데 부르 선제골. TM 경기 기록은 득점자 'Frank de Boer'·25분·도움자 없음. 네덜란드 신문(raw/delpher_articles.csv, 1995-08-17자): Algemeen Dagblad 'Ajax wint Super Cup' "brak Ronald de Boer twintig minuten voor het einde de ban. De Ajax-aanvaller kon vrij inschieten na een leep hakballetje van Kanu", Trouw 'Zege Ajax doet Feyenoord zeer' "twee minuten eerder had Kanu de bal op maat gelegd voor Ronald de Boer", TV 중계 해설 기사 'Nog eens in de herhaling' "Kanu hakje, de Boer ... goal! ... met nog twintig minuten te spelen", AD 'Ajax met eer aan de haal' "Dat was in zeventigste minuut … Overmars en Kanu beroerden de bal, De Boer liep door en trof"(같은 날 다른 신문은 '다비츠와 카누의 준비 작업'). 네 기사 모두 카누의 (힐)패스 → 득점 → 도움 1, 시각은 신문 기준 70분(골 전 0-0, 라르손 동점골은 2분 뒤). 상대 값은 klu.js 같은 경기 값(1770, 에레디비시 1995-96 3위), 단판 결승.
- **두 번째 출처가 없던 TM 도움 보완(원문 확인)**: 
  - 1995-04-19 바이에른 44 R. 데 부르: Volkskrant "Overmars zette voor, Kanu kopte door, De Boer stond vrij", Trouw "uit een door Kanu doorgekopte corner van Overmars", Amigoe "kopte Kanu door en scoorde Ronald de Boer" → 확인.
  - 1995-04-19 바이에른 46 리트마넨: Volkskrant "liet op de pass van Kanu een hard en hoog schot volgen" → 확인.
  - 1995-09-27 페렌츠바로시 57 리트마넨(이미 뺌): AD "Litmanen tikte de bal … in, nadat Frank de Boer op keeper Hajdu was gestuit en Kanu in de rebound de lat had geraakt" → 리바운드, 제외 유지.
  - 1996-03-20 도르트문트 75 무삼파: AD "Musampa uit een passje binnendoor van Kanu" → 확인.
  - 1996-04-17 파나티나이코스 77 리트마넨: AD "ving hij een voorzet van Kanu met de borst op en knalde" → 확인.
  - 1999-10-19 바르셀로나 44 베르흐캄프: Irish Times "Kanu outwitted Sergi on the right before switching the ball across and back to Bergkamp"(https://www.irishtimes.com/sport/barcelona-revel-in-arsenal-s-squareness-1.240985) → 확인.
  - 1999-12-09 낭트 31 앙리: Irish Times(1999-12-10) "Nwankwo Kanu's exquisite flick over the Nantes defence released Thierry Henry"(https://www.irishtimes.com/sport/arsenal-do-enough-1.259682) → 확인.
  - 2000-03-23 베르더 브레멘 8·70 팔러: Irish Times "knocked the ball down the right flank to Nwankwo Kanu, collected the return and curled a shot", "beating the oncoming Rost, from Kanu's ball"(https://www.irishtimes.com/sport/parlour-s-goals-do-the-trick-1.259277) → 둘 다 확인(같은 경기 59분 앙리 골은 팔러 도움, 카누는 그 전 패스 — TM도 카누 도움 아님).
  - 2000-09-20 샤흐타르 90 키언: Irish Times "scored from close range from a Kanu cross"(https://www.irishtimes.com/sport/keown-s-late-double-saves-arsenal-s-blushes-1.1123645), FourFourTwo '카누의 개인기 뒤 키언' → 확인.
  - 2002-09-25 PSV 81 앙리: BBC 경기 보고 "latching on to substitute Kanu's through ball"(검색 결과 본문), Irish Times "the first after a one-two with Nwanwko Kanu"(https://www.irishtimes.com/sport/arsenal-no-longer-travelling-light-1.1096678) → 확인.
  - 2009-10-31 위건 64 딘다네: Irish Examiner "tapped home a cross from Kanu at the far post"(https://www.irishexaminer.com/sport/soccer/arid-30432477.html) → 확인.
- 그 밖 2014.8 전 TM 단독 도움(두 번째 출처 없음 약 25개: 1995-10-18 그라스호퍼, 1995-10-25 폴렌담 2, 1996-03-10 트벤터 2, 1999-03-20 코번트리, 1999-04-24 미들즈브러, 1999-09-22 AIK, 1999-11-02 AIK 2, 1999-12-13 블랙풀, 1999-12-28 리즈, 2000-03-05 빌라, 2000-05-02 웨스트햄, 2000-05-14 뉴캐슬, 2000-08-26 찰턴 2, 2000-12-05 바이에른, 2000-12-09 뉴캐슬, 2001-03-31 토트넘, 2001-04-11 맨시티, 2001-11-05 맨유 15, 2002-01-05 왓퍼드 8, 2003-10-28 로더럼, 2003-12-02 울버햄프턴 등)은 반박 기사가 없어 선례대로 넣음(Delpher 원자료에 장면 묘사 없음, 웹 기사는 이번에 다 찾지 못함).
- 넣지 않은 다른 출처 단독: 2008-12-17 헤이렌베인 42분 크라우치(UEFA만 카누 도움, TM 도움자 없음 — UEFA·Irish Times 보고 '카누 슈팅을 골키퍼가 막고 크라우치 리바운드'), 2006-11-18 왓퍼드(ESPN 도움 1 = 카누가 얻은 PK, 루아루아 89분), 2007-08-18 볼턴(ESPN 도움 2, TM 1 — 나머지 1개 장면 미확인, 88분 테일러 PK로 보임).

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 394경기, 나머지 리그(NL1·IT1·GB1·GB2), 요한 크라위프 스할·채리티 실드 df, 경기별 CUP_CODE(날짜 고친 3경기 cwc·clk·clg, 코파 이탈리아 1997-98 16강 피아첸차 dc, FA컵·리그컵 하위 라운드 dc, FA컵 2007-08 준결승 WBA dsf, UEFA컵 2008-09 조별 헤이렌베인 elg).
- 합산 11행 9경기(2000-03-16 베르더 브레멘 1차전 융베리 골 도움을 뺀 뒤). TM 차전 정보 없는 낭트(UEFA컵 1999-00 3R) 수동: 2차전 원정 3-3, 1차전 홈 3-0 — hen.js 합산 정보 [2,0,3,0,1,1]과 같음. 합산 규칙: 챔스·UEFA컵·UEFA 슈퍼컵(1996 두 경기)·코파 이탈리아·리그컵 준결승 모두 원정 다득점·연장.

## 상대 Elo
- 같은 경기 다른 선수 96, 기존 팀×시즌 73, 직접 라벨 4(man_kanu.py). TABLE_DIFF 0.
- 직접 라벨: 하이두크 스플리트 `크로아티아 1부 1994-95 1위/16팀 (Prva HNL)` → 1730, 파나티나이코스 `그리스 1부 1995-96 1위/18팀 (Alpha Ethniki)` → 1844 (두 시즌 승점 표 키 없음, 순위 곡선), 더비 `챔피언십 2010-11 19위/24팀`, 반슬리 `챔피언십 2010-11 17위/24팀`.
- **승점 표 map 필요(정본 elo/league_points_other.json `챔피언십 2010-11`)**: `"Derby County": [0, 18]`, `"Barnsley FC": [0, 16]`(표 이름 Derby County·Barnsley). 복사본에서 넣고 계산: 더비 1483·반슬리 1505(넣지 않으면 순위 곡선 1488·1502).
- 감점 시즌: 해당 없음(카누 상대 라벨에 감점 시즌 없음, 새 후보 없음).

## 시즌 구분
- 모든 클럽 8월 1일 기준(7월 경기 0). 인터콘티넨털컵 TM 시즌 표기 '1995'는 1995-96으로 둠(SEASON_OK).
- 클럽 경계: 아약스 ~1996-07-01, 인테르 ~1999-02-01(마지막 1998-11-01 바리), 아스널 ~2004-07-01, WBA ~2006-07-01, 포츠머스.

## 우승·수상(en.wiki Honours; TM 업적 API 404)
- UCL 94/95 아약스, USC 95/96 아약스, CWC 95/96 아약스 인터콘티넨털컵(다비츠·클라위버르트 표기), UEL 97/98 인테르, LG 93/94·94/95·95/96 아약스·01/02·03/04 아스널·1993 이우아뉴 나시오날(보완: 92/93 → 1993), DC 2002·2003 아스널·2008 포츠머스, SC 99/00 아스널(채리티 실드 1999)·95/96 아약스(요한 크라위프 스할 1995, 위키 목록에는 없지만 TM 경기 기록상 출전·우승).
- AFR 1996 인테르·1999 아스널(CAF 아프리카 올해의 선수). 보완 확인: cafonline.com 'The rich history of the CAF Men's Player of the Year award' "Nwankwo Kanu, who won in 1996 and 1999"(https://www.cafonline.com/news/the-rich-history-of-the-caf-mens-player-of-the-year-award/), RSSSF afrpoy99(1999 1위 46점 Arsenal), 1997은 이크페바.
- **EPOY(외부 기관 선정 올해의 선수) 새로 넣음**: "1999 아프리카 올해의 축구 선수 · BBC", "1997 아프리카 올해의 축구 선수 · BBC". 근거: BBC Sport 'History of the BBC African Footballer of the Year award'(https://www.bbc.co.uk/sport/football/24450345 직접 받음) "1997 Nwankwo Kanu - Nigeria and Inter Milan (Italy)", "1999 Nwankwo Kanu - Nigeria and Arsenal (England) … won the BBC award for a second time in 1999, two years after his initial title"; 선정 방식 BBC 라디오 청취자 투표. en.wiki 선수 문서 Honours·BBC African Sports Personality of the Year 표 같음. 형식은 다른 선수의 EPOY('2013 AFC 올해의 해외파 선수 · AFC' 등)를 따름 — 'AFR' 키는 CAF 상 전용이라 쓰지 않음.
- 우승 보완 확인: 요한 크라위프 스할 1995(1995-08-16 페예노르트 원정 2-1, 연장 클라위버르트 PK 골든골) — Delpher 1995-08-17자 Volkskrant·Trouw·AD 라인업 'Kanu (91. Wooter)' 선발, AD 제목 'Ajax wint Super Cup', afc-ajax.info 'Basis 91' → 카누 소속·출전 중 우승 확인. 나이지리아 리그: RSSSF nig93(https://rsssf.org/tablesn/nig93.html) 1993 1부 최종 순위표 1위 Nationale(30경기 57점, 컵은 BCC Lions); 그때 나이지리아 리그는 한 해 단위 시즌이라 표기를 '1993'으로 고침. 카누 이적은 1993년 10월(여러 전기 기사, en.wiki '1993년 아약스 이적') — 1993 시즌 대부분 소속(경기별 출전은 확인 못 함). en.wiki Honours 'Nigerian Premier League: 1992–93'.
- 넣지 않음: 아약스 올해의 유망주 1994-95, FA컵 결승 경기 최우수 선수 2008, 준우승(챔스 95/96, FA컵 00/01·09/10, UEFA컵 99/00), 대표팀(U-17 1993, 올림픽 1996, 아프로-아시안컵 1995), IFFHS 드림팀.

## 다른 선수 파일과의 차이(고치지 않음)
- 날짜 차이 0(고친 다섯 경기는 동료 자료 날짜에 맞춤). 같은 경기 Elo·lv·대회·합산 차이 0.
- pir.js 2003-11-08 69분 피레스 골: 도움 표기 없음 — 카누 도움 제외와 일관. hen.js 2004-01-18 앙리 PK·wil.js 2001-11-05 윌토르 PK·anl.js 1999-02-17 아넬카 골: 카누 도움 없음과 일관.
- hen.js 1999-09-22 AIK·2002-01-05 왓퍼드: 앙리 자료의 다른 도움 행(수케르 골·융베리 골)은 다른 골이라 충돌 아님(앙리 골 시각·스코어는 카누 도움 행과 같음).
- luk.js 2010 'Kanu' 도움 행은 다른 선수(무관).

## 사용자 확인 필요
1. 2011-02-05 더비 누전트 골 도움(팬 매체 2곳 + ESPN 수, TM은 슈팅 분류, BBC·지역 신문 기사 못 찾음, 확인 못 한 더비 쪽 반대 묘사 있음). 빼면 63도움.
2. 2003-11-08 토트넘 피레스 골 도움 제외(기사 4곳, Irish Times 추가). 넣으면 65도움.
3. 2008-02-23 선덜랜드 26분 추가(TM 없음, soccerbase·ESPN·BBC 명단 64분 투입). 빼면 516경기·27,852분.
4. 우승 목록의 요한 크라위프 스할 1995(출전·우승 신문 확인)와 나이지리아 리그 1993(RSSSF 1위, 10월 이적 전 소속 — 경기 자료는 뺀 시기).
5. (보완 조사로 새로 생김) 1995-08-16 요한 크라위프 스할 데 부르 골 도움 추가(TM 도움자 없음, 신문 4기사). 빼면 63도움.
6. (보완 조사로 새로 생김) 2000-03-16 베르더 브레멘 융베리 골 도움 제외(Irish Times '카누의 빗맞은 슈팅'). 넣으면 65도움.
7. BBC 아프리카 올해의 축구 선수 1997·1999를 EPOY로 넣음.

## 근거 보완 조사 기록 (B-396~400 뒤속)
- 조사: WebSearch/WebFetch(Irish Times·Irish Examiner·UEFA·BBC·Sky·CAF·RSSSF·팬 매체), 로컬 raw/delpher_articles.csv 재검토. 금지 사이트는 근거로 쓰지 않음.
- 결과: 도움 −1(2000-03-16 융베리) +1(1995-08-16 데 부르) → 64 그대로(아약스 13→14, 아스널 34→33), 경기·골·분 그대로(517·109·27,878). 합산 12행 10경기 → 11행 9경기. 수상 EPOY 2개 추가, 나이지리아 리그 표기 92/93 → 1993.
- 다른 선수 파일과의 차이(고치지 않음): hlr.js(라르손) 1995-08-16 동점골 27분 — 네덜란드 신문은 후반 중반(데 부르 70분 2분 뒤, 약 72분). TM 시각(25·27) 오류로 보임. klu.js 같은 경기 클라위버르트 102분 PK 골든골은 신문과 같음. 같은 경기 동료 자료(edv·klu·koe·ovm.js)는 출전 분 120, 카누는 91분 교체(신문 'Kanu (91. Wooter)')라 충돌 아님.
