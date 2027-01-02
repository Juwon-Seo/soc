# 안토니오 뤼디거 판정 기록 (B-416)

TM 86202 · 프리셋 `rudiger` · 접두어 `ARU`(aru.js) · 클럽 키 stgru·romru·cheru·rmaru · 현역(마지막 출전 2026-12-20 라리가 데포르티보 라코루냐 원정 90분).
빌드: `python3 players/rudiger/build_rudiger.py [--out <data 폴더>]`(SOC_ROOT=<복사본>로 복사본 elo 사용), 손 라벨 `man_rudiger.py`(없음), 도움 개별 판정 `acheck_rudiger.py`, 설명 `note_rudiger.py`.
포지션: TM API player/86202 positionId 3 Centre-Back, firstSide/secondSide 0 → 주 CB, 보조 없음(tools/tm_positions.json에 86202 없음).

## 1. 범위·결과
- TM performance-game 1군 공식 550경기 전부 = **550경기 27골(PK 0) 9도움 46,204분**. en.wiki 통산(572경기 30골)에서 슈투트가르트 II 22경기 3골을 뺀 값과 시즌·대회마다 같음(클럽 월드컵 2025 7월 경기를 2024-25로 셈).
- 클럽별: 슈투트가르트 80·2·1(6,439분), AS 로마 72·2·3(6,237), 첼시 203·12·3(17,850), 레알 마드리드 195·11·2(15,678).
- 기록 행 36(골 27 + 도움 9), 두 경기 합산 5행/5경기.

## 2. 제외한 경기 — 슈투트가르트 II(3. 리가) 22경기 3골 1도움
- 2011-12 17경기(U19 소속 출전), 2012-13 4경기, 2014-15 1경기(부상 복귀). 저장소 선례(클로제 카이저슬라우테른 2군, 호프만 도르트문트 2군 3. 리가 등 프로 리그라도 2군은 뺌)대로 제외, 설명에 밝힘.
- 2군 쟁점은 제외라 판정하지 않음(기록만): 2012-04-11 베르더 II 56분 도움(TM 단독, 득점자 TM Schwenk = DFB Janzer 이름 차이), 2012-04-14 산트하우젠 74분(TM Geyer 자책골 / DFB 득점자 뤼디거 = 뤼디거 자책골로 보임), 2011-10-29 베르더 II 78분(TM·DFB Hahn 자책골, vfb.de 요약 줄 "Anschlusstreffer von Antonio Rüdiger").
- 넣으면 572경기 30골 10도움.

## 3. 골
- TM 27골 모두 두 번째 출처 2곳 이상 분 일치(goals_check A). 골 시각 TM 기준(차이: 2021-09-19 토트넘 90+2/soccerbase 90, 2022-09-11 마요르카 90+3/90, 2022-10-11 샤흐타르 90+5/90 — soccerbase는 추가시간 생략; 2020-02-01 레스터 46·71분은 두 골 모두 출처 일치).
- 본인 자책골 3(2020-02-22 토트넘 89, 2021-02-07 셰필드 Utd 54(ESPN 55), 2024-01-10 수페르코파 아틀레티코 78): 골 아님. 2024-01-10 경기의 20분 골(1-1 동점, 0-1에서)은 정상 골.
- 2018-01-24 리그컵 준결승 2차전 아스널 원정 12분 1-1: TM 몬레알 골 / ESPN·soccerbase·en.wiki 뤼디거 자책골. 이 선수 골·도움 행 없음, 아스널 골이라 첼시 쪽 스코어 흐름 같음. 저장소 같은 경기 행(haz.js·ped.js 7분 아자르 골 [0-0], xhk.js 60분 자카 골 [1-1])과 모순 없음. 고칠 것 없음.

## 4. 도움 (TM 16 → 9)
뺀 것 7:
- PK 유도 4: 2021-10-20 말뫼 57분(ESPN 해설 55분 "Rüdiger draws a foul in the penalty area"), 2021-12-11 리즈 58분·90+4분, 2024-12-01 헤타페 30분 — TM 'Penalty: Fouled player'.
- 상대 자책골 유도 1: 2024-03-10 셀타 79분 과이타 자책골.
- 굴절 1: 2017-04-04 코파 이탈리아 준결승 2차전 라치오 43분 엘샤라위 — Eurosport.it "crossa Rudiger, svirgola De Vrij ed El Shaarawy col destro infila l'1-1", ESPN 도움자 없음.
- **의도하지 않은 몸 맞음 1(사용자 확인)**: 2021-11-23 챔스 조별 유벤투스 25분 찰로바 — TM 도움 유형 빈칸, ESPN 해설 "Assisted by Antonio Rüdiger following a corner", UEFA 기록 도움자 없음. Irish Examiner 경기 기사(https://www.irishexaminer.com/sport/soccer/arid-40751427.html) "From the resulting corner, the ball bounced back across goal from Rudiger's shoulder", 다른 보도도 핸드볼 VAR 확인(우연한 접촉). 굴절로 보고 뺌. 넣으면 10도움.
  - 보완 조사(근거 보완 차례): Irish Times https://www.irishtimes.com/sport/soccer/champions-league/four-goal-chelsea-run-rampant-over-juventus-at-stamford-bridge-1.4736848 "The ball flicked off Adrien Rabiot and cannoned into the forearm of Antonio Rüdiger … breaking kindly for Chalobah" / "he had no time to react", NBC Sports https://www.nbcsports.com/soccer/news/chelsea-vs-juventus-final-score-blues-cruise-but-chilwell-injured "a corner kick that deflected off a hardly-aware Antonio Rudiger". 의도한 헤더 패스로 적은 기사 없음(Sky·ESPN 기사·chelseafc.com은 404·로그인 리디렉트로 못 읽음) → 굴절 판정 유지(독립 기사 3곳).
넣은 것 9(모두 2014.8 뒤, TM + 두 번째 출처):
- UEFA 기록도 있는 3: 2016-11-24 플젠 61분 제코, 2021-04-27 레알 원정 14분 풀리식, 2024-05-08 바이에른 90+1분 호셀루(+ESPN).
- ESPN 한 곳 + 경기 기사 6:
  - 2014-11-28 프라이부르크 원정 31분 하르니크: vfb.de 경기 보고 https://vfb.de/en/vfb/latest/newsarchive/2014/325699-derby-run-extended "From a corner, Martin Harnick was quickest to react to a nod-on from Rüdiger". + Sport1 https://www.sport1.de/fussball/bundesliga/2014/11/artikel_990098 "Antonio Rüdiger verlängerte im Freiburger Strafraum per Kopf und Harnik war in Torjäger-Manier zur Stelle".
  - 2017-01-22 칼리아리 55분 제코: AFP(China Daily) https://covid-19.chinadaily.com.cn/newsrepublic/2017-01/24/content_28048133.htm 뤼디거 크로스 발리, AS 로마 공식 인터뷰 기사. + FourFourTwo https://www.fourfourtwo.com/news/dzeko-target-roma-stay-juves-tail "outmuscled Nicola Murru to volley in Antonio Rudiger's cross from close range".
  - 2017-04-01 엠폴리 12분 제코: AS 로마 경기 보고 https://www.asroma.com/en/news/42624/roma-2-0-empoli-match-report-reaction-and-key-statistics "Paredes swung in a corner, Rudiger flicked it on at the near post". + FourFourTwo https://fourfourtwo.com/news/roma-2-empoli-0-record-breaker-dzeko-inspires-spalettis-men "Leandro Paredes' corner was flicked on by Antonio Rudiger in the 12th minute".
  - 2017-09-09 레스터 원정 50분 캉테: FourFourTwo https://www.fourfourtwo.com/news/leicester-city-1-chelsea-2-morata-kante-keep-winning-run "Antonio Rudiger teed up Kante". + Bola.com https://www.bola.com/inggris/read/3088737/ngolo-kante-bobol-mantan-chelsea-raih-kemenangan "Kante memaksimalkan umpan Antonio Rudiger"(뤼디거의 패스). (SI·Sports Mole·premierleague.com·mychelseafc는 중거리 슛만 적고 뤼디거 언급 없음 — 반박 아님)
  - 2017-09-20 리그컵 노팅엄 포리스트 13분 케네디: Yahoo(텔레그래프) https://www.yahoo.com/news/chelsea-5-nottingham-forest-1-204150975.html "Rudiger strode out from the back … curled over a wonderful cross … finished first time at the back post from Kenedy". + Evening Standard(Jack Rosser, Yahoo 게재) https://uk.sports.yahoo.com/news/chelsea-5-nottingham-forest-1-183900474.html "finished smartly from Antonio Rudiger's diagonal".
  - 2023-11-29 나폴리 84분 니코 파스: Yardbarker https://www.yardbarker.com/soccer/articles/teenager_nico_paz_scores_first_real_madrid_goal_in_champions_league_win_over_napoli/s1_17023_39602964 뤼디거의 짧은 패스를 받아 돌파 뒤 중거리 슛. + Football Italia https://football-italia.net/?p=770793 득점 기록 "(Assist: Antonio Rüdiger)"(본문은 중거리 슛이 메레트 앞에서 튀어 들어감, 굴절·리바운드 묘사 없음). beIN·AP(TSN)·El Debate는 도움자 언급 없음(El Debate '중원에서 공을 잡아 제치고 슛' — 반박 아님). 남는 약점: 패스 장면을 서술한 기사는 Yardbarker 하나, Football Italia는 기록 줄.
- ESPN·UEFA에만 있는 추가 도움 후보 없음(raw/extra_assist_candidates.csv 0).

## 5. 출전 분·날짜
- TM 그대로(교체 계산 차이 0). 차이(고치지 않음):
  - 2014-12-06 샬케전(슈투트가르트 홈 0-4): TM 88분 아웃(교체 기록에 들어온 선수 없음) / ESPN 명단·DFB·soccerbase 풀타임. 보완 조사: 슈투트가르트 구단 경기 보고 https://vfb.de/en/vfb/latest/newsarchive/2014/325648-clear-defeat 종료 직전 부상으로 나가 10명으로 끝냄(교체 명단에 대신 들어온 선수 없음), ESPN 문자 중계 87분 '뤼디거 부상으로 경기 지연', 88분 재개. 이후 오른쪽 무릎 반월판 부상(ligainsider 수술 기사). → **TM 88분 유지**(풀타임 표기 세 곳은 부상 퇴장을 놓친 것). sportschau 경기 통계는 90분으로 적음(기록 표기, 기사 아님).
  - 2013-08-08 보테프: TM 64분 투입(26분) / ESPN 62·UEFA 63.
  - 2022-10-11 샤흐타르: TM 90+7 아웃 = playedMinutes 90 / UEFA·ESPN·soccerbase 교체 없음 → 분 같음.
  - 2019-02-21 말뫼 soccerbase만 79분 아웃, 2025-01-16 셀타 soccerbase만 90분 아웃(TM·ESPN 120).
  - 2025-04-26 코파 결승 111분 교체 뒤 벤치 레드카드 → 111분.
- 연장 없이 승부차기: 2017-08-06 커뮤니티 실드(79분 투입 11분), 2019-01-24 리그컵 준결승 토트넘(90분) — TM 분 그대로.
- 날짜: TM 현지 날짜. date_source_diffs 4건 모두 실제 차이 아님(2017-02-01 체세나 TM·ESPN 02-01, soccerbase 01-31; 2025-06-26 잘츠부르크 soccerbase 영국 날짜 27일). 다른 선수 파일 같은 경기 날짜 차이 0(DATE_DIFF 없음).

## 6. 대회 코드·합산
- 다른 선수 자료 대회 코드 537경기, 경기별 지정 5: 2012-10-04 유로파 조별 몰데 elg, 2013-08-08 보테프·2013-08-22 리예카 elq, 2017-02-01 코파 이탈리아 8강 체세나 dk(dze.js·els.js 같은 경기 dk, 이름 'AC Cesena' 표기 달라 자동 대응 안 됨), 2026-12-17 코파 델 레이 32강 레알 아빌라 dc.
- 합산: 2021-04-27 챔스 준결승 1차전 레알 원정 [1,0,0,0,1,1], 2022-01-12 리그컵 준결승 2차전 토트넘 원정 [2,0,2,0,0,0], 2022-04-12 챔스 8강 2차전 레알 원정 [2,0,1,3,0,1], 2024-05-08 바이에른 [2,1,2,2,0,1], 2025-04-01 코파 델 레이 준결승 2차전 레알 소시에다드 [2,1,1,0,0,1](bel.js 같은 경기 같은 값).

## 7. 시즌·클럽
- 모든 클럽 8월 1일 기준, 2020년 8월은 2019-20. 클럽 월드컵 2025(6-22~7-09)는 2024-25 — 저장소 레알 선수(vin·mod·bel·mba 등)와 같은 기본 규칙, seasonOf 예외 불필요.
- 클럽 경계: 2015-07-01(로마), 2017-07-01(첼시), 2022-07-01(레알).

## 8. 상대 Elo 라벨
- 같은 경기 다른 선수 자료 30, 기존 팀×시즌 값 6(2014-02-15 호펜하임, 2017-11-29 스완지, 2020-02-01 레스터, 2022-01-12 토트넘, 2024-05-08 바이에른, 2024-01-10 아틀레티코는 같은 경기), 직접 라벨 0. TABLE_DIFF·MAPNEED 0.
- wln·kro·mod·mba·bsi·pja·ngk·wer·dze·pul 같은 경기 행: Elo·라벨·분·스코어 모두 같음.
- 진행 중 2026-27: 2026-09-20 아틀레티코 '라리가 2026-27 3위 (2026년 12월 15일 현재 순위)'(bsi.js), 2026-10-14 로마 '세리에A 2026-27 4위'(mba.js), 2026-12-02 레알 소시에다드 '라리가 2026-27 6위'(vin.js) — 저장소 12-15 라벨 그대로. 수집 쪽 opp_ranks.csv(12-20/21 en.wiki 결과표 기준)와의 차이는 보고만.

## 9. 우승·수상(hon)
- TM 업적 API 엔드포인트 없음 → en.wiki Honours + de.wiki Titel 기준. 보완 차례에 tmapi-alpha player/86202/achievements·titles·successes 다시 시도 → 모두 404 'No route found'(HTML 요청 안 함).
- 다른 출처 확인: 우승 경기 출전은 TM 경기 기록(FA컵 결승 2018-05-19 90, 챔스 결승 2021-05-29 90, 슈퍼컵 2021-08-11 120, 클럽 월드컵 2022-02-12 120, 슈퍼컵 2022-08-10 5, 클럽 월드컵 2023-02-11 90, 코파 결승 2023-05-06 21, 수페르코파 결승 2024-01-14 90, 챔스 결승 2024-06-01 90, 슈퍼컵 2024-08-14 90, 인터콘티넨털컵 결승 2024-12-18 90). 유로파리그 2018-19만 결승 부상 결장(조별 4경기) — 저장소 규칙(TM 업적 기준, TM은 대회 출전 선수에게 우승을 줌)대로 유지.
- 개인: 챔스 시즌의 팀 2020-21(UEFA 기술 관찰관 23인 스쿼드, 첼시 7명), 2021-22(UEFA.com 공식 시즌의 팀, 레알 마드리드 공식 기사), 2023-24(UEFA.com, realmadrid.com 'Carvajal, Rüdiger, Bellingham y Vini Jr., en el once ideal'), PFA 2021-22. 라리가 시즌의 팀 2023-24 = laliga.com 'LALIGA and EA SPORTS Team of the Season awards' 15명 명단, 2024-25 = 같은 상(2025-05-23 발표, getfootballnewsspain 보도, laliga.com 원문은 못 찾음) — 저장소 다른 선수(발베르데·벨링엄·비니시우스·음바페 등) '24/25 라리가 · 사무국'과 같은 상이라 유지. 저장소 레알 선수 표기(‘24/25 레알 인터콘티넨털컵’ 등)와 맞춤.
- 넣지 않음: 준우승, 컨페더레이션스컵 2017(대표), 프리츠 발터 메달 U19, FIFPRO·FIFA·IFFHS 세계 베스트 11(저장소에 해당 칸 없음), ESM 올해의 팀, 발롱도르 후보, FA컵 결승 경기 최우수 선수.

## 10. 사용자 확인 후보
- 2021-11-23 유벤투스 찰로바 골 도움(몸 맞음 굴절, 기사 3곳) — 뺌. 넣으면 10도움.
- (해결) 2014-12-06 샬케 출전 분 — 구단 경기 보고·ESPN 문자 중계로 88분 부상 퇴장 확인, TM 유지.
- 슈투트가르트 II 22경기 제외(선례).
