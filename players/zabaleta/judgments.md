# 파블로 사발레타 판정 기록

- 프리셋 `zabaleta`, 접두어 `PZB`(pzb.js), TM 20007, RB(보조 LB·DM — TM 주 Right-Back, 보조 Left-Back·Defensive Midfield), 아르헨티나(AR), 은퇴(2020.10.16 발표, BBC Sport; 마지막 공식 경기 2020.2.19 맨시티 원정 교체 30분).
- 결과: 599경기 24골(PK 0) 31도움, 출전 47,407분. 기록 행 55(골 24·도움 31), 두 경기 합산 2행 2경기(2008.9.18 오모니아 1차전, 2009.2.26 코펜하겐 2차전).
- 클럽별(경기·골·도움·분): 산로렌소 79·8·0·6,148 / 에스파뇰 107·3·4·8,514 / 맨시티 333·12·25·26,292 / 웨스트햄 80·1·2·6,453.
- 클럽 키: slozb(산로렌소) · espzb(에스파뇰) · mcizb(맨시티) · whuzb(웨스트햄). 시즌 구분 예외 없음(8월 1일 기준, 라베치 산로렌소 자료 slolz와 같은 처리).

## 범위
- TM performance-game 1군 공식 경기 599경기 전부. 추가 0·제외 0.
- 두 번째 경기 단위 출처: 맨시티·웨스트햄 413경기 soccerbase(경기 목록+경기 페이지), 유럽 대회 70경기 UEFA API(선발/교체 차이 0), 에스파뇰 93경기 ESPN 명단, 산로렌소 리그 66경기 RSSSF 경기 목록(스코어·홈원정·골 차이 0), 리베르타도레스 2005 5경기 ESPN. 코파 델 레이 5경기는 두 번째 명단 출처 없음(TM·es.wiki 시즌 합계 일치).
- es.wiki 통산 표는 시즌·대회별 TM과 같음. en.wiki(Soccerway 인용)는 에스파뇰 국내 컵 2005-06 1(TM 5)·2006-07 0(TM 1 + 수페르코파 2) — es.wiki 쪽이 TM과 같아 TM대로.
- 범위 밖: 아르헨티나 대표·U20·U17·올림픽, 친선.

## 날짜 (현지 날짜, DATE_FIX 6경기)
| TM | 고친 날짜 | 경기 | 근거 |
|---|---|---|---|
| 2004-04-24 | **2004-04-23** | 클라우수라 킬메스 원정 1-1 | ESPN 04-24T00:10Z(=04-23 21:10 현지), RSSSF arg04 [Apr 23], Página/12 2004-04-24(토)판 기사 "San Lorenzo apenas empató 1-1 con Quilmes"(8-34513-2004-04-24) |
| 2005-03-10 | **2005-03-09** | 리베르타도레스 코브렐로아(홈) | ESPN·RSSSF copa05·lav.js |
| 2005-04-04 | **2005-04-05** | 리베르타도레스 과달라하라(홈) | ESPN 04-05 21:00 현지·RSSSF·lav.js (TM 하루 이름) |
| 2006-03-05 | **2006-03-04** | 카디스 2-0 에스파뇰(토) | ESPN·en.wiki 경기 상자, Trivela 26라운드 기록(2006-03-06 게재, "4/março, Ramón de Carranza", 사발레타 선발 76분 교체) |
| 2006-03-12 | **2006-03-11** | 에스파뇰 2-0 셀타(토) | ESPN·en.wiki 경기 상자, Trivela 27라운드 기록(2006-03-13 게재, "11/março", 사발레타 선발) |
| 2006-05-07 | **2006-05-06** | 바르셀로나 2-0 에스파뇰(토, 캄노우 우승 축하 경기) | ESPN 05-06 20:00·en.wiki 경기 상자, Libertad Digital 문자 중계 URL 2006-05-06 |

- **다른 선수 자료 차이(정본 수정 후보, 고치지 않음)**: 바르셀로나 선수 7명(dec·eto·giu·hlr·puy·rdg·xav.js)의 2006-05-07 에스파뇰전 → 현지 날짜 **2006-05-06**.
- RSSSF 날짜 줄만 하루 앞인 2003 세 경기(05-24 콜론·06-15 우라칸·08-18 라누스)는 TM·ESPN 날짜 유지.
- build의 DATE_DIFF(같은 이름 다른 팀): dza.js 2012-09-24·pap.js 2009-04-03·stj.js 2004-05-01 'Arsenal FC'는 다른 경기(아스널 FC/아르세날 데 사란디) — 문제 아님.

## 출전 분 (TM 그대로, MIN_FIX 없음)
- tm_minutes_check: playedMinutes 대 교체·퇴장 계산 차이 0.
- **2009-02-14 포츠머스 원정**: TM 풀타임 90 대 soccerbase 78분 교체 아웃·ESPN 79분 아웃·foot-direct 문자 중계 79분 체드 에번스와 교체 → 규칙대로 TM 90(사용자 확인; 79로 하면 11분 줄어듦, 골·도움 없음 → SOC 변화 없음, SOC/90만 아주 조금).
- 2011-05-22 볼턴 원정: ESPN 명단 starter=False는 ESPN 자료 문제. soccerbase "start, off 88", TM 선발 87분 → TM대로.
- 산로렌소 교체 분(Página/12 síntesis 대 TM): 2003-10-11 인데펜디엔테 82분 투입(TM 78), 2004-02-28 라누스 87분(TM 86), 2005-05-28 뉴웰스 74분(TM 77) → TM대로(골·도움 없는 경기).
- 연장 11경기 ESPN 기간 확인(extra_time_check.csv). **2004-09-29 수다메리카나 보카 2차전(살타 중립, TM 원정 표시)**: RSSSF "1-0 1-2 2-2x 1-4p"(연장 표시 없음, 당시 수다메리카나는 합산 동률 시 바로 승부차기), Página/12 2004-09-30 기사 승부차기 사발레타 실축 → 90분. 골·도움 없음.

## 골 (TM 24 = 24, PK 0)
- 24골 모두 두 번째 출처 분 일치(goals_check 등급 A: soccerbase·ESPN·UEFA·RSSSF 득점자·Página/12 문장·저장소 동료 자료).
- 고친 시각 1개(EV_MIN_FIX): 2005-05-08 클라우수라 리버 원정 82→**81**(RSSSF·Página/12 síntesis·ESPN 81).
- 그대로 둔 차이: 2004-05-22 반필드 39(TM·P12, ESPN 38), 2004-08-28 인데펜디엔테 둘째 골 58(TM·RSSSF·ESPN, P12 59), 2007-12-09 사라고사 14(ESPN 15), 2009-01-17 위건 52(TM·ESPN, soccerbase·위키 53), 2012-12-09 맨유 86(TM·SB·ESPN, 위키 85).
- 2004-10-24 리버 원정: 2분 산로렌소 골키퍼 라미레스 자책골(RSSSF·P12) 뒤 사발레타 8분 동점골, 골 전 0-1(TM 경기 기록 순서와 같음).
- 본인 자책골 2(2014-08-25 리버풀 83, 2018-04-29 맨시티 27)는 골 아님.

## 도움 (TM 30 → 31: 뺀 2, 더한 3)
뺀 2:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2010-11-21 풀럼 원정 | 56 | 테베스 | 슈팅 리바운드(TM 'Shot on goal' — 사발레타 슈팅을 슈워처가 막은 공). 다른 기록 출처(ESPN·soccerbase) 도움 없음. tvz.js 같은 골에 도움자 없음과 맞음 |
| 2017-01-06 FA컵 웨스트햄 원정 | 33 | 야야 투레(PK) | PK 유도('Penalty: Fouled player'). yyt.js PK 골과 맞음 |

더한 3(TM 밖, 출처 2곳 이상 + 경기 기사, ADD_A):
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2006-10-19 UEFA컵 조별 스파르타 프라하 원정 | 85 | 리에라 | TM 도움 빈칸. UEFA API ASSIST 사발레타(86분), UEFA.com 경기 기사 "Riera latched on to a Pablo Zabaleta cross and fired the ball low into the net", voetbalkrant "op aangeven van Zabaleta". **soccer-spain.com만 "Picked up Pandiani pass"** — 사용자 확인 |
| 2007-09-02 베티스 원정 | 33 | 루이스 가르시아 | TM 도움 빈칸. ESPN 선수 통계 goalAssists 1, soccer-spain.com 경기 기록 "(32) Turned low cross from Zabaleta wide of Ricardo"(둘째 골 41/42분은 "Controlled Clemente cross") |
| 2009-02-26 UEFA컵 32강 2차전 코펜하겐(홈) | 73 | 벨라미 | TM은 스티븐 아일랜드 도움. UEFA API ASSIST 사발레타·ESPN 선수 통계 goalAssists 1, Irish Times 경기 기사 "Zabaleta played the ball through and Bellamy took advantage as Jorgensen lost ground". 저장소에 아일랜드 자료 없음, 호비뉴(rbh.js)는 80분 둘째 골 도움 |

넣은 쟁점(2014.8 전 TM 단독 → 기사로 장면 확인, A_CHECK):
- 2009-10-28 리그컵 스컨소프 38 산타크루스(Cross): Sky Sports "City Cruz past Scunthorpe" — 사발레타가 오른쪽을 질주해 크로스, 산타크루스 헤더. rsc.js 같은 골.
- 2011-01-18 FA컵 3R 재경기 레스터 15 테베스(Throw-in): 경기 기사들 — 사발레타 스로인을 받은 테베스가 바로 골문으로 가 득점. 스로인 연결 도움(제외 유형 아님).
- 2011-10-18 챔스 비야레알 90+4 아궤로(Cross): UEFA·ESPN 도움자 없음. Fox Sports(AP) "Zabaleta … was set free by substitute James Milner to cross for Aguero's winner". agu.js 90+4와 같은 골(UEFA 90+3).
- 2014-03-02 리그컵 결승 선덜랜드 55 야야 투레(Pass): 맨시티 공식 기사·caughtoffside — 사발레타가 30야드 지점 투레에게 내줌. yyt.js 같은 골.
- 유형 빈칸 2개: 2008-12-06 풀럼 6 벤자니, 2009-01-28 뉴캐슬 77 벨라미 — ESPN 해설 "Assisted by Pablo Zabaleta with a cross" → 크로스 도움, 넣음.
- 나머지 2014.8 전: UEFA API(로코모티프·오모니아·라싱·잘츠부르크) 또는 ESPN 해설·keyEvent 도움자로 확인.
- 2014.8 뒤 8개: 모두 TM + ESPN keyEvent 도움자 사발레타(+ ESPN 해설).

넣지 않은 후보:
- 2010-03-29 위건 84 테베스: ESPN 해설·선수 통계만 사발레타. TM 'Solo run', Sky Sports 경기 기사 "He skipped away from a tiring Scharner and Bramble to chip into the corner" → 단독 돌파, 뺌.
- 2003-08-29 라파엘라 1분 로만 디아스: Página/12 한 곳("los zagueros rafaelinos no supieron rechazar la pelota con seguridad") — 상대 수비가 제대로 걷어내지 못한 공(굴절·리바운드 성격) + 출처 1곳 → 뺌.
- 2014-01-01 스완지 58분 ESPN keyEvent는 막힌 슈팅(골 아님).

## 상대 Elo·라벨
- 55행 중 같은 경기 다른 선수 자료 36, 기존 팀×시즌 값 11, 직접 라벨 8(man_zabaleta.py).
- 아르헨티나: 경기 날짜에 진행 중이던 단계 최종 순위(RSSSF tablesa arg04·arg05 — en.wiki 클라우수라 2004 표는 나열 순서 오류, 아페르투라 2003은 차카리타 3점 감점 미표시). 누에바 시카고 아페르투라 2003 20위, 반필드 클라우수라 2004 4위, 보카 클라우수라 2004 2위, 인데펜디엔테 아페르투라 2004 15위, 리버 클라우수라 2005 10위(표 skip 시즌 → 순위 곡선). 인스티투토·리버(2004-10-24)는 lav.js 같은 경기 값.
- **아페르투라 2003 감점 시즌 후보**: 차카리타 5-9-5 20-19 = 24점, 3점 감점으로 21점·16위(RSSSF "[*]"). 감점 전이면 24점 동률(콜론 GD −1, 탈례레스 −3) 가운데 득실 +1로 9위 → 콜론 10·탈례레스 11·에스투디안테스 12·라싱 13·라누스 14·인데펜디엔테 15·벨레스 16. 우리 행(누에바 시카고 20위)은 영향 없음. league_points_other 메모의 "Estudiantes 라벨 12위, 표 11위"가 이 차이로 보임 → penalty_seasons.json에 넣을지 정본 판단.
- 로코모티프 모스크바(2005-10-19 UEFA컵 조별): 러시아 달력 연도 → 2005 시즌 최종 3위/16팀(league_points_other '러시아 1부 2005'; 저장소 다른 선수 라벨도 '러시아 1부 2005 N위/16팀 (Russian Premier League)').
- 스컨소프(2009-10-28): 같은 경기 rsc·swp·tvz.js '챔피언십 2009-10 21위/24팀 (감점 전 순위)'(크리스털 팰리스 10점 감점, penalty_seasons 등재).
- 질링엄(2020-01-05 FA컵 3R): 잉글랜드 3부 2019-20 경기당 승점 최종 10위/23팀(베리 제명). penalty_seasons '잉글랜드 3부 2019-20' 제외 근거(볼턴 감점 되돌려도 22위까지만)로 질링엄 순위 불변.
- 승점 표 map에 필요한 줄(MAPNEED, 정본 반영 필요 — 넣으면 이 행들 Elo가 승점 모형 값으로 바뀜):
  - '아르헨티나 1부 클라우수라 2004': CA Banfield, CA Boca Juniors
  - '아르헨티나 1부 아페르투라 2004': CA Independiente
  - '러시아 1부 2005': Lokomotiv Moscow
  - '잉글랜드 3부 2019-20': Gillingham FC

## 대회 코드
- 451경기는 같은 경기 다른 선수 자료 코드, 148경기는 리그 판정 또는 CUP_CODE(TM 라운드·RSSSF 단계). 수다메리카나 2002 1라운드·2003 1·2단계·2004 1·2단계, 모두 8강 전(RSSSF sudamcup02·03·04). UEFA컵 1라운드 = 유로파 예선, 조별 = 유로파 조별, 32강·8강 = 유로파 토너먼트, 2006-07 준결승·결승. 코파 델 레이 2005-06 16강(헤타페)·8강(카디스)·결승, 2006-07·2007-08 32강·16강. 수페르코파 2006·커뮤니티 실드 2012 = 국내컵 결승 비중.

## 우승·수상(hon)
- 영어 위키백과 Honours: LG 11/12·13/14, DC 2006 에스파뇰·2011 맨시티, LC 2014·2016, SC 12/13(커뮤니티 실드 2012), 기타 코파 수다메리카나 2002 산로렌소(1라운드 1경기 출전).
- 수상: XI 12/13 프리미어리그 PFA, FOY 12/13 맨시티(서포터 선정, 구단 올해의 선수). 이달의 구단 선수·FIFPro 월드 XI 5번째 팀(후보 명단)·준우승·청소년·대표팀은 넣지 않음.
- TM 업적 페이지는 받지 않음 — 코파 수다메리카나 표기(2002/02/03)는 TM 업적 페이지로 확인 필요.

## 사용자 확인 필요
(복사본 check 값: SOC 55.87, SOC-CAR 19.04, 3-peak 7.45, 5-peak 6.47 — 501명 중 SOC 470위)
1. 2006-10-19 스파르타 프라하 85분 리에라 골 도움(UEFA 기록·UEFA.com·voetbalkrant 사발레타 / soccer-spain.com 판디아니). 넣음 기본, 빼면 SOC 55.68(CAR 변화 없음).
2. 2009-02-14 포츠머스 출전 분 TM 90 대 다른 출처 78~79. TM 기본.
3. 2009-02-26 코펜하겐 73분: TM 도움자(아일랜드)와 다른 출처 3곳(사발레타)이 다름. 넣음 기본, 빼면 SOC 55.22·CAR 18.92.
4. (참고) 2007-09-02 베티스 33분(ESPN 통계+soccer-spain) 빼면 SOC 54.71·CAR 18.95, 2011-10-18 비야레알 90+4분(TM+Fox Sports(AP)) 빼면 SOC 52.68·CAR 18.70.
