# 코케 판정 기록

- 프리셋 `koke`, 접두어 `KOK`(kok.js), 클럽 키 `atmkk`, TM 74229(ESPN 140791), CM(보조 DM), 스페인, 현역(아틀레티코 마드리드).
- 결과: 759경기 50골(PK 0) 115도움, 출전 57,021분. 기록 행 165(골 50·도움 115), 두 경기 합산 17행 16경기. 행 목록은 build_koke.py 출력(koke.json).
- 클럽별(경기·골·도움·분): 아틀레티코 마드리드 2009~2026 759·50·115·57,021.

## 범위
- TM performance-game 1군 공식 경기 759경기 전부(라리가 533·코파 62·UEFA 151·수페르코파 8·UEFA 슈퍼컵 2·클럽 월드컵 3). TM에 없는 경기 추가 0, 뺀 경기 0.
- 범위 밖: 아틀레티코 B(아틀레티코 마드릴레뇨, TM 66경기), 스페인 대표·연령별 대표, 친선.
- 모든 경기에 두 번째 경기 단위 출처(ESPN 명단 756, ESPN 명단이 빈 3경기는 UEFA API·구단 기사 검색 요약). en.wiki 시즌·대회별 경기·골 전부 일치.

## 날짜·출전 분
- 날짜: TM 현지 날짜(CET 자정 자리표시 0). 고침 1: 2022-12-29 엘체 홈(목 21:30) — TM 2022-12-30T20:30Z로 하루 늦음. en.wiki 2022-23 시즌 경기 상자·ESPN·foxsports 박스스코어·RTÉ 기사 모두 12-29 → 12-29(build DATE_FIX).
  - 보완 조사(2차): Fox Sports 박스스코어(foxsports.com/soccer/la-liga-atletico-madrid-vs-elche-dec-29-2022-game-boxscore-104319), Football España 기사(football-espana.net/2022/12/29/joao-felix-stars-as-atletico-madrid-edge-past-stubborn-elche), AP 기사(Thursday) 모두 2022-12-29(목) — 12-29 확정.
  - 다른 선수 파일 차이(고치지 않음, 실제 파일 값 확인): crr.js `["2022-12-30","Elche CF","lg",57]`, grz.js `["2022-12-30","Elche CF","lg",79]` + E 행 2개(56분 João Félix 도움, 74분 Álvaro Morata 도움) 날짜 2022-12-30. amo.js·jfx.js는 2022-12-29(코케와 같음).
- 출전 분: TM 그대로(선례). TM과 다른 값을 독립 출처 둘 이상이 가리키면 고침(build MIN_FIX), 고침 4(헤타페 −9는 1차 판정, 2차 추가 3경기 −4·+2·+2로 2차 변화 0, 합계 57,021분):
  | 경기 | TM | 고친 값 | 근거 |
  |---|---|---|---|
  | 2013-04-07 헤타페 원정(0-0) | 71분 교체 아웃 | 62 | ESPN out 62'; Público 'Koke (Oliver, min. 62)' (publico.es/deportes/empate-bostezos-coliseum.html, 2013-04-07); colombia.com 'Koke (Oliver, min. 62)' (colombia.com/futbol/falcao/noticias/sdi285/59576); 구단 기사 'Koke (Óliver, 61')'; Sports Mole 문자 중계 63분 'Koke is replaced by Oliver Torres' |
  | 2009-09-19 바르셀로나 원정 | 67분 투입(23분) | 71분 투입(19분) | ESPN 71'; Infoatleti(infoatleti.es/partido/20090919) 71'; fichajes.com 'saltó al campo en el minuto 71' (일부 기록 사이트 70') |
  | 2012-04-29 베티스 원정 | 60분 투입(30분) | 58분 투입(32분) | ESPN 58' (On Koke / Off Diego); Infoatleti(infoatleti.es/partido/20120429) 58'; Eurosport 59' |
  | 2012-11-25 세비야 홈 | 76분 교체 아웃 | 78 | ESPN 78'; Forza Atleti 'Koke (Raúl García, 78')'; Infoatleti 라울 가르시아 78분 투입; Sin complejos 77' |
  - TM 그대로: 2010-05-08 히혼 TM 65분 투입 — Infoatleti(infoatleti.es/partido/20100508) 65분, ESPN만 82분. 2012-02-05 발렌시아(ESPN 교체 이벤트에 없음, 명단은 있음).
  - 헤타페전 디에고 코스타 교체: Público·colombia.com 'Diego Costa (Raúl García, min. 77)', dco.js M 행 76분 — 보고만.
- 연장 12경기는 연장 포함 분(ESPN 연장 기간 있음·교체 분 TM과 같음, raw/extra_time_check.csv). 연장 없이 바로 승부차기한 경기 없음.

## 골 (50, PK 0)
- 모두 두 번째 출처(goals_check 등급 A 50). 시각은 TM: 2017-01-03 코파 라스팔마스 23(ESPN 23, en.wiki 45), 2018-10-03 브뤼헤 TM 90+3 → **90+4로 고침**(build EV_MIN_FIX; UEFA 공식 경기 API raw/uefa_events.csv 90+4 GOAL Koke, en.wiki 경기 상자 90+4, grz.js 같은 골 도움 행 90+4(94분)과 일치. ESPN·TM·Sky만 90+3/93), 2017-08-26 라스팔마스 62·75(ESPN·en.wiki 둘 다 있음, crr.js 75분 카라스코 도움 행과 같음).
- 2024-08-19 비야레알 37분 본인 자책골 → 골 아님.

## 도움 (TM 122 → 115)
뺀 7:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2012-11-25 세비야 | 21 | 팔카오(PK) | TM 'Penalty: Fouled player' — PK 유도 |
| 2012-04-29 베티스 | 90+4 | 팔카오(헤더) | 출처 부족(2차 조사로 넣음 → 뺌). TM 코너 도움만. ESPN 도움자 없음('header … following a corner'), Infoatleti(infoatleti.es/partido/20120429) 도움자 없음. 경기 기사 구단('el-atletico-merecio-mucho-mas-2'·'empate-loco-en-el-villamarin-br', 403이라 검색 요약)·colombia.com·Eurosport·diariodeleon·Sports Mole('Falcao nodded in with almost the last action')·siempreatletico('tras un saque de esquina al filo del descuento')·Nueva Era Deportiva('un córner acabó en la cabeza de Falcao') 모두 키커 이름 없음 — 두 번째 출처 없어 뺌 |
| 2013-03-17 오사수나 | 47 | 디에고 코스타 | 출처 충돌(2차 조사 뒤에도 뺌 유지). 미란다 터치 명시: ESPN 문자 중계 50' "Assisted by Miranda following a set piece"; 구단 경기 기사 'Victoria a toda Costa'(atleticodemadrid.com/noticias/victoria-a-toda-costa, 403이라 검색 요약) "En el 47, una falta ejecutada por Koke, prolonga Miranda de cabeza al segundo palo para que el brasileño fusile en boca de gol", 구단 문자 중계(검색 요약) "Falta lateral que ejecuta Koke, toca Miranda y empuja a la red Diego Costa en el segundo palo". 미란다 언급 없음(부정도 없음): Público "Una falta lanzada por Koke desde la banda izquierda lo remató Diego Costa con el pie en el segundo palo", Reuters(aljazeera.com/sports/2013/3/17/atletico-back-to-winning-ways) "guided Koke's free kick into the net from close range", Fox Sports "tap in Koke's well-placed free kick", Sports Mole 문자 중계 49' "whipped into the penalty area by Koke, with Costa on hand to turn home", Forza Atleti "La falta, prodigiosamente lanzada por Koke, fue rematada a las mallas oportunamente por Diego Costa". Marca·AS·Mundo Deportivo·El País 기사는 검색으로 못 찾음. 마지막 터치(머리 연결)가 미란다라는 구체적 묘사 2곳(ESPN·구단)이 있어 뺌 |
| 2015-04-07 레알 소시에다드 | 3 | 미켈 곤살레스(자책골) | 상대 자책골 유도 코너(ESPN Own Goal) |
| 2015-04-07 레알 소시에다드 | 10 | 그리즈만 | TM 'Shot on goal'. Sports Mole 경기 기사: 코케의 슈팅을 룰리가 막은 공을 그리즈만이 가까이서 넣음(리바운드), ESPN 도움자 없음 |
| 2016-03-01 레알 소시에다드 | 8 | 디에고 레예스(자책골) | 상대 자책골 유도 크로스(ESPN Own Goal) |
| 2018-12-22 에스파뇰 | 56 | 그리즈만(PK) | TM 'Penalty: Fouled player' — PK 유도 |

넣은 쟁점:
- 2014.8 전 넣은 35개(TM 38개 중 PK 유도·오사수나·베티스 뺌). 1차 판정에서 두 번째 출처가 없던 4개는 2차 조사로 모두 기사 근거 확보(build A_CHECK):
  - 2012-03-08 베식타시 24분 살비오: UEFA 경기 보고서 'Atlético advantage reduced by old boy Simão'(uefa.com/uefaeuropaleague/news/01fb-0e7d146cc16a-bd79cdc6790d-1000--…) "pulled Koke's flighted pass from the air, beat Veli Kavlak and finished under goalkeeper Cenk Gönen" (27분 골도 "following Koke's defence-splitting pass"). 구단 기사가 첫 골을 살비오 개인 돌파로 적었다는 검색 요약이 있으나 원문 403으로 확인 못 함.
  - 2013-05-17 코파 결승 99분 미란다: Reuters(aljazeera.com/amp/sports/2013/5/17/atletico-stun-real-to-win-copa-del-rey) "Koke's second attempt at a cross from the right was flicked in at the near post by Miranda", Fox Sports(foxsports.com/stories/soccer/atletico-beats-real-madrid-2-1-to-win-copa-del-rey) "Miranda headed in Jorge 'Koke' Resurrecion's cross".
  - 2014-01-23 아틀레틱 41분 고딘: Sports Mole 경기 기사('Godin header wins it for Atletico') "Koke swung in a cross for Diego Godin to attack", El Universo(eluniverso.com/deportes/2014/01/23/nota/2074846/…) "rematar de cabeza un preciso centro de Koke". god.js 같은 골.
  - 2014-01-29 아틀레틱 86분 코스타: Libertad Digital 문자 중계(libertaddigital.com/deportes/directo/2014-01-29-athletic-atletico-de-madrid-2117724/) 86' "La pone Koke en largo hacia Diego Costa", 구단 기사 'A semifinales por la puerta grande'(검색 요약: 코케 패스로 코스타 일대일). Público는 'Diego Costa, solo en un contraataque'(패스 언급 없음). dco.js 같은 골.
- 2014.8 이후 80개(TM 84개 중 4개 뺌)는 모두 TM + ESPN keyEvent 도움자 코케(일부 UEFA API도 같음). TM에만 있는 2014.8 이후 도움은 위 표의 규칙 제외 유형 4개뿐이라 기사 추가 조사는 'Shot on goal' 1개(위)만 필요했음.
- 넣지 않은 다른 출처 단독: ESPN만 2012-09-23 바야돌리드 31분 고딘 골 도움 코케 — TM 22분 고딘 골(코케 도움)과 같은 골(분 차이).
- TM이 코케 이름을 적은 상대 골 2개(2020-06-27 알라베스 90+3 호셀루 PK, 2024-10-23 릴 74 조나탕 다비드 PK — 'Handball (opponent)', 코케 핸드볼로 준 PK): 상대 골, 도움 아님.
- aco.js 2016-11-27 오사수나 37분 코레아→가메이로 도움 행이 코케 36분 고딘 골 도움과 2분 안이라 '같은 골에 다른 도움자'로 잡혔지만 다른 골(TM 36분 고딘·37분 가메이로).

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 754경기 코드(같은 날 다른 경기 행은 상대 이름으로 거름: 바르셀로나/에스파뇰, 알라베스/라코루냐 등. asp.js 2011-12-13 에스파뇰 거짓 일치 행 제외). 나머지 5경기: 라리가 2경기 lg, 코파 2011-12 알바세테 1차전 dc, 챔스 2013-14 조별 제니트 clg, 코파 2026-27 아로사 dc.
- 합산: TM 경기 기록 차전 표시 + 표시 없는 코파 두 경기는 TM 경기 목록의 같은 대회·같은 상대 다른 차전(raw/tm_two_leg_ties_extra.csv)에서 만듦(조별리그 같은 상대는 제외). 예: 2014-12-18 오스피탈레트 홈 2차전(1차전 3-0, mzk.js와 같음), 2015-12-01 레우스 원정 1차전.
- 합산 규칙: UEFA 2020-21까지 원정 다득점; 코파 델 레이 2018-19까지 원정 다득점(god·grz·aco 자료와 같음), 그 뒤 준결승 두 경기는 원정 다득점 없음(grz 2021-03-03 등과 같음); 수페르코파 두 경기 시절 원정 다득점·연장(grz 2014-08-22와 같음).
- 같은 경기 다른 선수 자료와 대회·Elo·lv·합산 차이 0.

## 상대 Elo
- 같은 경기 다른 선수 151, 기존 팀×시즌 15, 직접 라벨 0(man_koke.py 비어 있음). 통합표 차이(TABLE_DIFF) 0.
- 레우스 2015-12-01: 기존 팀×시즌 `스페인 3부 2015-16 1위/20팀 (Segunda División B Grupo III, 리그 수준 추정)`(pty.js 2015-12-17과 같음). 승점 표 `스페인 3부 2015-16`에는 Group 1·4 표만 있어 map 추가 불가 — map 줄 필요 없음.
- 새 감점 시즌 후보 없음.

## 시즌 구분
- 기본 8월 1일. 2020년 6~8월(2020-08-13 챔스 8강 라이프치히 포함) = 2019-20 — 계산기 공통 규칙(seasonOf의 2020-08 줄)대로, 예외 추가 필요 없음. 클럽 월드컵 2025(6월) = 2024-25(TM 시즌 표기 '2025').

## 우승·수상(en.wiki Honours)
- 우승: LG 13/14·20/21, DC 12/13(코파), SC 14/15(수페르코파 2014), UEL 11/12·17/18, USC 12/13·18/19(UEFA 슈퍼컵 2012·2018).
- 개인 XI: 13/14 라리가 · 사무국, 15/16 챔피언스리그 · 사무국, 17/18 유로파리그 · 사무국.
- 넣지 않음: 준우승(챔스 13/14·15/16, 코파 25/26), 라리가 이달의 선수 2013.10·2016.4(키 없음), U-21 유로 2013 대회 베스트 팀·유소년·대표팀.

## 2차 보완 조사(근거 부족 기록) 수정 내역
- 도움 116 → 115: 2012-04-29 베티스 90+4 팔카오 골 도움 뺌(출처 부족).
- 골 시각: 2018-10-03 브뤼헤 코케 골 93분(90+3) → 94분(90+4).
- 출전 분: 바르셀로나 2009-09-19 23→19, 베티스 2012-04-29 30→32, 세비야 2012-11-25 76→78(헤타페 62 유지). 합계 57,021분 그대로.
- 오사수나 2013-03-17 도움은 뺌 유지(근거 보강). 2014.8 전 단일 출처 도움 4개는 기사 근거 확보로 넣음 유지.
- 엘체 날짜 2022-12-29 확인(grz.js·crr.js 12-30은 보고만).

## 사용자 확인 필요
1. 2013-03-17 오사수나 47분 코스타 골 도움(뺌). 넣으면 116도움.
2. 2012-04-29 베티스 90+4 팔카오 골 도움(TM 단독, 출처 부족으로 뺌). 2014.8 전 TM 선례로 되살리면 116도움(둘 다 넣으면 117).
