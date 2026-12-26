# 크리스티안 로메로 판정 기록

- 프리셋 `cromero`, 접두어 `CRM`(crm.js), TM 355915, CB(보조 없음 — TM 주 Centre-Back, 보조 포지션 없음), 아르헨티나(AR), 현역(2026.12.20 셀타 원정까지).
- 결과: 288경기 21골(PK 0) 12도움, 출전 24,261분. 기록 행 33(골 21·도움 12), 두 경기 합산 1행 1경기(2025.5.8 유로파 준결승 2차전 보되/글림트 원정).
- 클럽별(경기·골·도움·분): 벨그라노 19·0·0·1,565 / 제노아 60·3·2·5,219 / 아탈란타 42·3·4·3,533 / 토트넘 156·13·5·13,158 / 아틀레티코 마드리드 11·2·1·786.
- 클럽 키: belcro(벨그라노) · gencro(제노아) · atacro(아탈란타) · totcro(토트넘) · atmcro(아틀레티코). 시즌 구분 예외 없음(8월 1일 기준, 2020.8.2 제노아 베로나전은 계산기 기본 규칙대로 2019-20).
- 유벤투스: 2019.7 영구 이적 뒤 제노아(2019-20)·아탈란타(2020-21) 임대, 유벤투스 공식 출전 없음(TM 기록 행 없음) → 설명에만.

## 범위
- TM performance-game 1군 공식 경기 288경기 전부. 추가 0·제외 0.
- 두 번째 경기 단위 출처: 288경기 모두 1개 이상(ESPN 명단 287, 코파 아르헨티나 2018.5.20 플라텐세전은 copaargentina.org 공식 선발 명단). 유럽 클럽 269경기 soccerbase 경기 목록 일치, 유럽 대회 36경기 UEFA API 선발·교체 일치.
- en.wiki 통산 표와 시즌·대회별 경기·골 차이 0.
- 범위 밖: 벨그라노 II·U20, 제노아 프리마베라, 아르헨티나 대표·U20·U23, 친선.

## 날짜
- 출처 간 날짜 차이 0(킥오프 시각만 다른 7경기). 남미 저녁 경기 4개는 수집 단계에서 현지 날짜로 바꿈(TM UTC 날짜 하루 늦음).
- 2026-12-16 코파 델 레이 아로사 원정: TM 2026-12-16 21:00 현지(UTC 20:00, 12월 스페인 UTC+1), ESPN·elgoldigital 기사 16일. 구단 사이트 경기 주소만 "15-12-2026-21-00"(처음 잡힌 일정으로 봄) → 16일.
- 같은 경기 다른 선수 자료와 날짜 차이 0(DATE_DIFF 없음).

## 출전 분 (TM 그대로, MIN_FIX 없음)
- tm_minutes_check: playedMinutes 대 교체·퇴장 계산 차이 0.
- 2021-03-12 스페치아전: TM 54분 투입(36분 출전) 대 ESPN·soccerbase 56분 투입 → TM대로(골·도움 없음, 2분 차이).
- 2021-09-22 EFL컵 울브스: soccerbase 경기 페이지만 "(90)" 교체 아웃, TM·ESPN 교체 없음 → 90분.
- 연장 120분 2경기: 2020-01-09 코파 이탈리아 토리노(ESPN 기간 3·4), 2022-03-01 FA컵 미들즈브러(AET). 연장 없이 승부차기 3경기 90분: 2016-09-28 수다메리카나 코리치바(ESPN 기간 1·2·5), 2021-09-22 EFL컵 울브스(1·2·5), 2025-08-13 UEFA 슈퍼컵 PSG(UEFA API phase 전반·후반·승부차기).

## 골 (TM 21 = 21, PK 0)
- 21골 모두 두 번째 출처 분 일치(goals_check 등급 A).
- 출처 차이(TM대로): 2023-09-02 번리 45+2(soccerbase 45), 2025-12-02 뉴캐슬 78·90+5(soccerbase 표기 뒤섞임, ESPN·위키·kds.js 78 일치).
- 본인 자책골 2(2017-04-09 반필드 40, 2023-09-24 아스널 26)는 골 아님.

## 도움 (TM 16 → 12: 뺀 4, 더한 0)
뺀 4:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2020-06-27 브레시아 원정 | 38 | 이아고 팔케(PK) | PK 유도(TM 'Penalty: Fouled player'), ESPN 도움 없음 |
| 2021-04-25 볼로냐(홈) | 44 | 무리엘(PK) | PK 유도(같음). lmu.js 같은 PK 골 |
| 2025-04-13 울브스 원정 | 85 | 히샬리송 | TM 유형 Header, 두 번째 기록 출처 없음(ESPN 도움자 없음). 토트넘 공식 경기 보고서 "Romero's header was tipped onto the bar by Jose Sa and Richarlison was there to poke home from a yard out to make it 3-2"(프리미어리그 공식 기사도 같은 장면). 보완(12.21): 울버햄프턴 공식 경기 보고서(https://www.wolves.co.uk/news/mens-first-team/20250413-report-wolves-4-2-tottenham/) "Romero's header crashed off the crossbar and Richarlison reacted quickest to head the ball over the line" → 슈팅 리바운드(세 출처). rch.js 같은 골 |
| 2025-12-09 챔스 슬라비아 프라하(홈) | 26 | 지마(자책골) | TM Header 도움·UEFA API ASSIST, ESPN·Sky Sports는 지마 자책골. 토트넘 공식 경기 보고서 "Pedro Porro's corner was flicked on by Romero and Zima tried to clear but headed into his own net instead" → 상대 자책골 유도. 보완(12.21): Sky Sports 기사(https://www.skysports.com/football/news/11095/13480912/tottenham-hotspur-3-0-slavia-prague-spurs-close-on-champions-league-top-eight-after-cruising-to-victory) "Cristian Romero's header from a corner cannoned off Zima" → 유지 |

넣은 12(모두 2014.8 이후, TM + ESPN keyEvent 도움자 로메로 + ESPN 해설; 유럽 대회 4개는 UEFA API ASSIST도; 나머지 8개는 12.21 보완 조사로 경기 기사 장면도 확인 — 아래):
- 2019-05-11 아탈란타 89 판데프, 2019-08-25 로마 16 피나몬티(헤더 패스), 2020-10-17 나폴리 69 람머스, 2020-10-21 미트윌란 26 사파타(UEFA), 2021-01-23 밀란 77 사파타, 2021-01-27 코파 이탈리아 8강 라치오 57 미란추크, 2023-04-30 리버풀 77 손흥민(스루패스), 2025-05-08 보되/글림트 63 솔란케(UEFA, TM 유형 빈칸), 2025-09-13 웨스트햄 57 베리발, 2025-11-04 코펜하겐 67 팔리냐(UEFA), 2026-01-28 프랑크푸르트 47 콜로 무아니(UEFA), 2026-12-20 셀타 45+2 요렌테(TM 유형 빈칸).
- 경기 기사(12.21 보완): 2019-05-11 판데프 — Sky Sport Italia(https://sport.sky.it/calcio/serie-a/2019/05/11/atalanta-genoa-risultato-gol) "Colpo di genio di Romero, che col tacco serve in area Pandev" / 2019-08-25 피나몬티 — Libero(https://www.liberoquotidiano.it/news/sport/20058383/roma-sprecona/) "Lancio di Criscito in area per Romero che fa da torre in mezzo" / 2020-10-17 람머스 — Sky Sport Italia(https://sport.sky.it/calcio/serie-a/2020/10/17/napoli-atalanta-risultato-gol) 로메로가 공을 따내 람머스에게 침투 패스 / 2021-01-23 사파타 — Sky Sport Italia(https://sport.sky.it/calcio/serie-a/2021/01/23/milan-atalanta-risultato-gol) "Romero serve un gran pallone a Zapata che dal lato sinistro entra in area" / 2021-01-27 미란추크 — Sky Sport Italia(https://sport.sky.it/calcio/coppa-italia/2021/01/27/atalanta-lazio-risultato-gol) 로메로 돌파 뒤 옆으로 내준 공 / 2023-04-30 손흥민 — Irish Times(https://www.irishtimes.com/sport/soccer/2023/04/30/diogo-jota-scores-dramatic-winner-for-liverpool-to-thwart-tottenham-comeback/) "Romero released Son with a beautifully weighted pass over the home defence", 리버풀 공식 경기 보고서도 같음 / 2025-09-13 베리발 — 토트넘 공식 경기 보고서(https://www.tottenhamhotspur.com/news/2025/september/west-ham-v-spurs-match-report-september-2025/) 로메로의 'magnificent ball'을 헤더 / 2026-12-20 요렌테 — El Gol Digital(https://www.elgoldigital.com/futbol/atletico-de-madrid/celta-atletico-resultado-cronica-llorente-hancko-jornada-17) "Cristian Romero dejó el balón en la frontal y Llorente lo ajustó con la derecha"(경기 표 '(pase de Cristian Romero)').
- 같은 골 다른 선수 자료 일치: dza.js 2건, son.js, dso.js(모두 '같음').

넣지 않은 후보(TM 밖):
- 2019-04-28 SPAL 원정 56분 라파둘라: TM "Without assist". ESPN keyEvents·해설만 "Assisted by Cristian Romero"(Footmercato 문자 중계 표기도 로메로라는 검색 요약이 있으나 페이지 열리지 않음, 같은 데이터 공급원일 가능성). 경기 기사(Eurosport·Serie A News 등)는 라파둘라 동점골만 적고 로메로의 패스 장면 묘사 없음(검색 요약은 문전 혼전 뒤 슈팅) → 뺌. 사용자 확인 항목.
  - 보완 조사(12.21): TUTTOmercatoWEB 경기 기사(https://archivio.tuttomercatoweb.com/serie-a/lapadula-segna-il-primo-gol-stagionale-spal-genoa-1-1-a-inizio-ripresa-1241051) "il pallone arriva sui piedi dell'attaccante genoano dopo una lunga serie di batti e ribatti … con un po' di fortuna trova la giusta sforbiciata" — 문전 혼전(공이 여러 번 튐) 끝의 골, 로메로 패스 묘사 없음. Serie A News 평점 기사(로메로 6, 설명 없음)·Eurosport 문자 중계도 도움 장면 없음. Footmercato·Sky Sports 경기 페이지의 로메로 도움 표기는 ESPN과 같은 데이터 공급원 표기로 보여 독립 출처로 세지 않음. Gazzetta·Corriere dello Sport·genoacfc.it·ANSA 경기 보고는 찾지 못함(fantacalcio 403, Virgilio 410, Goal 404) → 뺌 유지.
- 2022-02-09 사우샘프턴(홈)·2025-04-06 사우샘프턴(홈 — 이전 기록의 '원정'은 잘못, raw ESPN 'Southampton at Tottenham Hotspur'): ESPN 선수 통계 goalAssists 1뿐, 같은 ESPN keyEvents·해설의 도움자는 다른 선수(2022: 손흥민 골 루카스 모우라, 2025: 존슨 두 골 스펜스·매디슨) → 뺌.
  - 보완 조사(12.21): 토트넘 공식 경기 보고서 2022(https://www.tottenhamhotspur.com/news/2022/february/spurs-v-southampton-premier-league-match-report/) 18분 "Hojbjerg's low cross was turned into his net by Bednarek, under pressure from Son", 70분 루카스 모우라 크로스 → 손흥민. 로메로는 손흥민 프리킥에서 넣은 골이 오프사이드 취소. 프리미어리그 공식 기사 2025(https://www.premierleague.com/news/4272306) 13분 "Djed Spence's low cross", 42분 "James Maddison nodded the ball back into the area", 로메로는 헤더 2번이 램스데일에게 막힘. → 뺀 판정 유지.

## 상대 Elo·라벨
- 33행 중 같은 경기 다른 선수 자료 18, 기존 팀×시즌 값 14, 직접 라벨 1(man_cromero.py).
- 보되/글림트(2025-05-08): 같은 경기 dkl·dso.js "노르웨이 1부 2025 2위/16팀 (추정, …)" 그대로.
- 진행 중 2026-27: 알라베스(10-10) 같은 경기 agr·jdv.js "라리가 2026-27 9위/20팀 (2026년 12월 15일 현재 순위)", 셀타(12-20) 기존 팀×시즌 "라리가 2026-27 16위/20팀 (2026년 12월 15일 현재 순위)"(ESPN 12-21 표는 17위 — 저장소 기준일 라벨 따름).
- **아로사(2026-12-16 코파 델 레이)**: 직접 라벨 "스페인 4부 2026-27 15위/18팀 (Segunda Federación Grupo 1, 2026년 12월 15일 현재 순위, 리그 수준 추정)" → 1251. futboltotal.futbol 그룹 1 표(16라운드 뒤, 아로사 13위 16경기 17점 득실 −5)에서 16라운드(12.19~20: 마리노 0-1 아로사, 아스토르가 0-2 짐나스티카, 야네라 1-1 에이바르 II 등) 결과를 되돌리면 15라운드 뒤 아로사 14점 득실 −6, 짐나스티카 토렐라베가 14점 득실 −11 → 15위(상대 전적 동률 규칙은 미확인, 득실로 정함). 단일 출처 표.
  - 보완(12.21): 두 번째 출처 futbolme.com 그룹 1 순위표·16라운드 결과(https://futbolme.com/resultados-directo/torneo/segunda-federacion-grupo-1/3057/, 아로사 페이지 https://futbolme.com/resultados-directo/equipo/arosa-sc/538/clasificacion/)가 futboltotal 표와 같음(16라운드 뒤 18팀 승점·경기 수·득실 일치, 코루소-바스코니아·라요 칸타브리아-베르간티뇨스 16라운드 연기). 16라운드 결과(12.19: 알라베스 B 1-0 아모레비에타, 야네라 1-1 에이바르 B, 베투스타 2-1 오우렌세, 아스토르가 0-2 짐나스티카, 게르니카 2-2 콤포스텔라, 세스타오 2-0 포르투갈레테 / 12.20: 마리노 0-1 아로사)를 되돌린 15라운드 뒤 표: 13 야네라 16(−11)·14 라요 칸타브리아 16(−8)·15 아로사 14(20-26, −6)·16 짐나스티카 14(11-22, −11)·17 마리노 11·18 아스토르가 9 → 15위 확인.
  - 동률 규칙: 15라운드(12.13) 아로사 0-1 짐나스티카(futbolme 아로사 결과 목록). 맞대결 한 경기뿐이라 시즌 중 순위는 득실 차로 가림 — futbolme 12.21 표도 17점 동률 아로사(−5)를 맞대결 진 상대 짐나스티카(−9) 위(13위)에 둠. 라벨·값 그대로.
- 승점 표 map 필요 없음(MAPNEED 0), TABLE_DIFF 0.
- 상대 순위 PSG(슈퍼컵)·밀란·라치오 등 5대 리그 행은 같은 경기 또는 기존 값.

## 대회 코드
- 250경기는 같은 경기 다른 선수 자료 코드, 38경기는 리그 판정 또는 CUP_CODE: 코파 수다메리카나 2016 2단계 코리치바 2경기(csa), 코파 아르헨티나 2018-19 64강(국내컵), 코파 이탈리아 2019-20 3·4라운드(국내컵), 컨퍼런스 2021-22 PO 1차전 파수스 드 페헤이라 원정(컨퍼런스 예선). UEFA 슈퍼컵 = 국내컵 결승 비중(다른 선수 자료와 같음).

## 우승·수상(hon)
- 영어 위키백과 Honours: UEL 24/25 토트넘(결승 풀타임). 수상: EPOY "20/21 세리에A · 사무국 최우수 수비수"(Lega Serie A 시상, 저장소 선례 형식), POY "24/25 유로파리그 · 사무국"(UEFA 선정 시즌 최우수 선수), XI "24/25 유로파리그 · 사무국"(시즌의 팀).
- 넣지 않음: UEFA 슈퍼컵 2025 준우승, 유로파 결승 최우수 선수(es.wiki만), IFFHS CONMEBOL 팀·가디언 100인, 대표팀(월드컵 2022, 코파 아메리카 2021·2024, 피날리시마 2022).
- TM 업적 페이지(JSON API)는 받지 않음.

## 다른 선수 파일(확인만, 고치지 않음)
- dkl.js 2022-03-16 브라이턴 원정 37분 쿨루세브스키 도움(로메로 골): TM 유형 'Shot on goal'. 경기 기사(Spurs Odyssey 등)는 쿨루세브스키의 낮은 슈팅을 로메로가 방향을 바꿔 넣은 골로 묘사. dkl.js 설명에 "슈팅이지만 동료 로메로가 방향만 바꿔 넣은 골이라 넣음"으로 판정 근거가 이미 적혀 있음(ESPN 도움자 쿨루세브스키). 규칙 문구상 '슈팅 리바운드'(골키퍼·수비에 막힌 공)와는 다른 경우라 그 선수 판정 유지가 맞아 보이나, 엄격히 'Shot on goal' 제외 규칙을 적용하면 빠져야 함 → 정본 판단.
- 로메로 골에 걸린 다른 선수 도움 행 jmd.js 3건·kds.js 1건은 같은 골·같은 값.

## 사용자 확인 필요
(복사본 check 값: SOC 43.80, 3-peak 10.00, 5-peak 7.95 — 506명 중 SOC 484위)
1. 2019-04-28 SPAL 56분 라파둘라 골 도움(ESPN만, TM 없음). 뺌 기본.
2. 2025-04-13 울브스 85분 히샬리송 골(TM 도움, 슈팅 리바운드로 뺌). 넣으면 도움 13.
3. 2025-12-09 슬라비아 26분 지마 자책골(TM·UEFA 도움, 자책골 유도로 뺌).
4. (해결) 아로사 순위 15위 — futboltotal·futbolme 두 곳 표·결과로 재구성 같음.
