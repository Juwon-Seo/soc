# 디오구 조타 판정 기록

- 프리셋 `jota`, 접두어 `DJT`(djt.js), TM 340950, ESPN 208133, soccerbase 78051, LW(보조 CF·SS, TM), 포르투갈, retired(2025.7.3 사망, 마지막 공식 경기 2025.5.25 리버풀 1-1 크리스털 팰리스, 62분 투입).
- 클럽 키: `pacdj` 파수스 드 페헤이라(~2016-07-01) · `pordj` FC 포르투 임대(~2017-07-01) · `woldj` 울버햄프턴(~2020-09-01, 7월 10일 기준 시즌) · `livdj` 리버풀. 아틀레티코 마드리드(2016 여름 이적)는 공식 출전 0이라 클럽 구간 없음.
- 결과: 398경기 136골(PK 1) 49도움, 출전 25,486분. 기록 행 185(골 136·도움 49), 두 경기 합산 15행 9경기.
- 클럽별(경기·골·도움·분): 파수스 47·18·5·3,783 / 포르투 38·9·5·2,058 / 울버햄프턴 131·44·18·9,369 / 리버풀 182·65·21·10,276.

## 범위
- TM performance-game 1군 공식 경기 398경기 전부. 추가 0·제외 0. soccerbase 클럽 389경기와 경기 단위 일치, TM에만 있는 9경기는 포르투갈 국내 컵(soccerbase·ESPN 미수록) — en.wiki 대회 문서 경기 상자·포르투갈 기사(raw/portugal_cups_second_sources.csv)로 출전 확인.
- 시즌·대회별 경기·골·도움: pt.wiki 통계표와 전부 같음. en.wiki 경력표는 타사 드 포르투갈을 시즌마다 1경기로 적어 3경기·3골 적음(경기 단위 근거로 TM·pt.wiki 쪽).
- 범위 밖: 포르투갈 대표·U21·U19, 아틀레티코 2016-08-21 알라베스전(부상 명단).

## 날짜·출전 분
- 날짜: TM 현지 날짜 그대로. 2014-11-23 리아샨스(TM 시각 미정, 중부유럽 자정 자리표시)는 maisfutebol 생중계 "Dom, 23 nov 2014"·en.wiki 경기 상자로 확인. 다른 선수 자료와 날짜 차이 0(build의 tvz.js 2019-11-03 'Arsenal FC'는 아르헨티나 아르세날 — 다른 경기).
- 출전 분: TM 그대로, 1경기만 고침 — 2017-08-15 헐 시티 원정 85분(울버햄프턴 구단 경기 보고 'Jota (Bennett 85)', ESPN·soccerbase 85, TM out 78 → 78분). 2016-10-15 가파냐(TM 65 / SAPO 64 / Sportinforma 66)·2017-01-03 모레이렌스(TM in 57 / RTP 85, 골·도움 없음)는 TM대로.
- 연장: 2016-11-18 타사 차베스 0-0 aet(en.wiki·maisfutebol "3-2 gp") 선발 120분, 2019-04-07 FA컵 준결승 왓퍼드 89분 교체, 2022-02-27 리그컵 결승(in 80 → 40분)·2022-05-14 FA컵 결승(in 33 → 87분), 2025-03-11 PSG(out 73). 바로 승부차기 3경기(2018-09-25 레스터·2020-10-01 아스널·2021-12-22 레스터 리그컵)는 90분 기준(ESPN 기간 1·2·5).
- 2019-10-24 슬로반·2023-09-30 토트넘: soccerbase 명단은 '미출전 교체'지만 TM·UEFA·ESPN 출전 → 출전.

## 골 (136, PK 1)
- 모두 TM + 두 번째 출처(goals_check 등급 A 133 + 분 차이 3). PK는 2018-04-03 헐 시티 1개. 본인 자책골 0.
- 시각 고침(다른 출처 셋이 같은 값):
  - 2015-05-17 아카데미카 74 → 75(ESPN·soccerbase·maxifoot 75). 골 앞 스코어 2-2 그대로.
  - 2015-12-12 우니앙 마데이라 71 → 67(ESPN·soccerbase·vsports 골 영상 '67m, 6-0'). 골 앞 5-0 같음.
  - 2017-02-17 톤델라 90 → 90+2(ESPN·Sporting Life 90+2, Sports Mole 92; en.wiki 90+1).
- 그대로 둔 차이: 2015-10-18 타사 나발 20·44(en.wiki 상자 22·45, 다른 기록 사이트도 20/22·44/45로 갈림, 골 앞 1-0·4-0 같음). TM 이벤트에 나발 47분 PK 골이 빠져 있으나(최종 7-1) 조타 골 뒤라 스코어 영향 없음. soccerbase가 추가시간을 90·45로만 적는 7골은 TM대로.

## 도움 (TM 66 → 49)
모두 2014.8 이후 → TM + 다른 출처 하나 이상. 자동 넣음 42(ESPN keyEvent 도움자·ESPN 문자 중계 'Assisted by Diogo Jota'·UEFA ASSIST 중 하나 이상). 개별 판정은 acheck_jota.py.

넣음(기사로 확인):
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2014-10-19 레겐구스(타사) | 27 | 모레이라 | Record "Bruno Moreira … voltou a marcar depois de muito bem solicitado por Jota" (https://www.record.pt/futebol/futebol-nacional/taca-de-portugal/detalhe/p-ferreira-at-reguengos-4-0-a-tarde-foi-de-jota-910513) |
| 2015-04-26 아로카 | 31·81 | 모레이라 | Record "Duas assistências perfeitas para Bruno Moreira"(첫 골 안드레 레알 패스 → 조타 → 모레이라, 둘째 골 "Diogo Jota arrancar mais uma assistência perfeita") (https://www.record.pt/futebol/futebol-nacional/liga-nos/detalhe/arouca-p-ferreira-1-3-pacos-de-equilibrio-vislumbram-europa-944814) |
| 2015-12-12 우니앙 마데이라 | 21 | 모레이라 | maisfutebol 크로니카(CNN Portugal 게재본) "Diogo Jota … uma assistência soberba para golo de Moreira" — 모레이라 다른 골은 47분 PK (https://cnnportugal.iol.pt/liga/pacos-ferreira/p-ferreira-u-madeira-6-0-cronica) |
| 2016-01-06 톤델라 | 26 | 모레이라 | maisfutebol 크로니카(CNN Portugal) "na sequência de mais um cruzamento bem medido de Diogo Jota" (https://cnnportugal.iol.pt/liga/pacos-ferreira/tondela-p-ferreira-0-2-cronica) |
| 2017-03-04 나시오날 | 71 | 소아르스 | ESPN keyEvent + Observador 문자 중계 '조타가 크로스' |
| 2019-08-01 크루세이더스(EL 예선) | 45 | 히메네스 | **경계 사례.** UEFA API는 15분만 도움. 울버햄프턴 구단 경기 보고 "after good work on the edge of the box between him and Jota, he unleashed a hammer drive", the42 "linked up with Diogo Jota on the edge of the Crusaders area with some neat footwork before thrashing in". Irish News는 둘째 골에 조타 언급 없음 → 넣음(빼면 48도움) |

뺀 17:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2015-03-13 보아비스타 | 45 | 마누엘 조제 PK | PK 유도 |
| 2015-10-18 나발 | 38 | 모레이라 PK | PK 유도 |
| 2016-02-15 히우 아브 | 31 | 모레이라 PK | PK 유도 |
| 2017-05-14 파수스(포르투) | 89 | 안드레 실바 PK | PK 유도 |
| 2021-10-19 아틀레티코 | 78 | 살라 PK | PK 유도 |
| 2022-01-23 팰리스 | 89 | 파비뉴 PK | PK 유도 |
| 2022-04-02 왓퍼드 | 89 | 파비뉴 PK | PK 유도 |
| 2024-01-01 뉴캐슬 | 86 | 살라 PK | PK 유도 |
| 2024-09-28 울버햄프턴 | 61 | 살라 PK | PK 유도 |
| 2015-10-03 나시오날 | 61 | 모레이라 | 리바운드: vsports 영상 설명 "Diogo Jota … remata cruzado rasteiro ao poste, bola ressalta para Bruno Moreira", maisfutebol 모레이라 인터뷰 "a bola bate no poste e estava lá" |
| 2015-10-24 마리티무 | 11 | 오세이 | 리바운드: maisfutebol 크로니카(CNN Portugal) 먼 쪽 골대 조타 헤더를 살랭이 쳐 냄 → 오세이 (https://cnnportugal.iol.pt/liga/pacos-ferreira/maritimo-p-ferreira-0-2-cronica) |
| 2017-03-04 나시오날 | 89 | 안드레 실바 | 리바운드: Observador 문자 중계 "quem chegou primeiro à recarga foi mesmo Silva"(아드리아누가 조타 슈팅을 쳐 냄) (https://observador.pt/liveblogs/fc-porto-nacional-ataque-a-lideranca-com-soares-e-andre/) |
| 2017-10-21 프레스턴 | 63 | 보나티니 | 리바운드: 울버햄프턴 구단 경기 보고 "Maxwell made a fine save from Jota but the loose ball bounced to Bonatini" |
| 2015-09-23 우니앙 마데이라(타사 다 리가) | 82 | 파비우 마르팅스 | TM 단독. ESPN·soccerbase 미수록, Record는 결과만, maisfutebol 경기 페이지는 Cloudflare 403. 경기 기사 못 찾음 |
| 2015-12-12 우니앙 마데이라 | 34 | 안드레 레알(안드레지뉴) | TM 단독(골 유형 '굴절된 슈팅' — 득점자는 모든 출처가 안드레 레알이라 자책골 아님). maisfutebol 크로니카는 조타 도움을 모레이라 골 '하나'로만 적고 안드레 레알 골 연결자 없음. 다른 기록은 이 골을 25~27분으로 적음(TM 34) |
| 2016-01-02 벨레넨세스 | 75 | 안드레 레알 | TM 단독(유형 빈칸). maisfutebol 크로니카(https://cnnportugal.iol.pt/liga/pacos-ferreira/p-ferreira-belenenses-2-2-cronica) "com o golo de André Leal, a 15 minutos do fim"만, 연결자 없음 |
| 2016-01-31 아로카 | 88 | 호니엘 | TM 단독. maisfutebol 크로니카(https://cnnportugal.iol.pt/liga/pacos-ferreira/arouca-p-ferreira-2-2-cronica) "Após um trabalho na área em que ultrapassou vários adversários" — 조타 언급 없음 |

- TM 2018-04-03 헐 시티 18분 본인 PK의 본인 도움 표기(PK 유도) → 도움 아님.
- 넣지 않은 다른 출처 단독: 2022-02-06 FA컵 카디프 68분 미나미노 골 — ESPN keyEvent만 조타 도움. TM은 루이스 디아스 도움, RTÉ 경기 기사도 디아스가 페리 응에게서 공을 빼앗아 뒤로 내준 것으로 적음 → 넣지 않음.

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 308경기, 나머지 90경기 중 리그(PO1·GB1·GB2) 81, 경기별 지정 9(CUP_CODE: 타사 3·4라운드 레겐구스·리아샨스·나발·히우 아브·차베스, 타사 다 리가 2라운드 우니앙, 리그컵 1라운드 요빌 → dc; 챔스 2016-17 조별 코펜하겐 원정 → clg; 유로파 2019-20 조별 베식타시 → elg).
- 합산 15행 9경기: 유로파 예선 2019-20 크루세이더스·퓨니크·토리노는 TM 차전 정보가 없어 MANUAL_TIE(raw/tm_two_leg_ties_extra.csv의 다른 차전·스코어; 히메네스 자료 같은 경기 합산 값과 같음), 나머지(에스파뇰·라이프치히·벤피카·리그컵 준결승 아스널 2022)는 TM 차전 정보로 자동. 2020-21까지 UEFA 원정 다득점, 리그컵 준결승 2018-19부터 원정 다득점·연장 없음.

## 상대 Elo
- 같은 경기 다른 선수 116, 기존 팀×시즌 58, 직접 라벨 11행(man_jota.py). TABLE_DIFF 0. 복사본 league_rank_apply 바뀌는 행 0, 다른 평균 도구 네 개 이동량 0, Elo 통합표 충돌 0.
- 직접 라벨:
  - 포르투갈 3부(전국 리그 여러 조 → 1단계 뒤 승격·강등 그룹, 3부 전체 순위 없음): 저장소 선례(`포르투갈 3부 2014-15 10위/10팀 (Campeonato Nacional de Seniores Série C, 경기 날짜에 진행 중이던 단계 순위, …)`, `… Série G 1단계 …`)대로 경기 날짜에 진행 중이던 1단계 조 최종 순위. 레겐구스 `포르투갈 3부 2014-15 10위/10팀 (Campeonato Nacional de Seniores Série H 1단계, …)`(1단계 H조 10위, 강등 그룹 H조 5/8), 리아샨스 `… 9위/10팀 (… Série F 1단계 …)`(강등 그룹 F조 8/8), 나발 `포르투갈 3부 2015-16 6위/10팀 (Campeonato de Portugal Série E 1단계, …)`(강등 그룹 F조 5/8). 출처 en.wiki 2014–15 Campeonato Nacional de Seniores·2015–16 Campeonato de Portugal.
  - 우니앙 마데이라 2015-16 `포르투갈 1부 2015-16 17위/18팀`(아부바카르·에레라 자료 'União Madeira' 라벨과 같음, TM 표기 'CF União da Madeira (-2021)'라 자동으로 못 찾음).
  - 톤델라 2016-17 `포르투갈 1부 2016-17 16위`(표 16위, 이 리그·시즌 다른 라벨 형식 'N위').
  - QPR 2017-18 `챔피언십 2017-18 16위/24팀`.
  - 크루세이더스 2019-07-25(1차전) `북아일랜드 1부 2018-19 4위/12팀 (NIFL Premiership, 2019-20 시즌 개막 전이라 직전 시즌 최종 순위)` — 같은 2차전(2019-08-01) 히메네스 자료 라벨과 같게(두 차전 모두 2019-20 리그 개막 전 예선이라 직전 시즌 순위).
- 본머스 2023-24: 같은 경기 살라·디아스·각포·누녜스 자료 `프리미어리그 2023-24 13위 (감점 전 순위)` 그대로(elo/penalty_seasons.json 본머스 공식 12·감점 전 13). 에버턴 2023-24 상대 경기 없음.
- 확인만: 톤델라 2015-16 기존 라벨(슬리마니 자료) `포르투갈 1부 2015-16 15위/18팀` — league_points_other 표 순서는 16위(세투발 30점 15위, 톤델라 30점 16위). 기존 팀×시즌 값을 그대로 씀(고치지 않음).

## 시즌 구분
- 기본 8월 1일. 울버햄프턴은 7월 10일 기준(jul10, 히메네스 wolrj 선례) — 2019-07-25 크루세이더스 1차전이 2019-20(TM 19/20), 2020년 7·8월 리그 재개·유로파 8강까지 2019-20. 리버풀 7월 공식 경기 없음(2022 커뮤니티 실드는 명단 밖).

## 우승·수상
- 우승(en.wiki Honours): LG 24/25 리버풀, DC 2022 리버풀, LC 2024·2022 리버풀, 기타 '챔피언십(2부) 우승 17/18 울버햄프턴'.
- 2024 리그컵 결승(2024-02-25 첼시) 부상 결장: en.wiki 우승 명단에 있고, 저장소 선례 살라(같은 결승 부상 결장) hon.js LC "2024 리버풀"과 같게 넣음.
- 2022 커뮤니티 실드(명단 밖): en.wiki Honours에 없음 → 넣지 않음.
- 넣지 않음: 준우승(리그컵 2024-25, 챔스 2021-22), 대표팀(네이션스리그 2019·2025), 이달의 선수(2024년 1월)·이달의 골·SJPF 이달의 젊은 선수(월간 상, HON_A 항목 없음), 챔스 브레이크스루 XI, 리버풀 20번 영구 결번·울브스 명예의 전당.

## 사용자 확인 필요
1. 2019-08-01 크루세이더스 45분 히메네스 골 도움(구단 보고·the42 '조타와 주고받은 뒤 슈팅', UEFA는 도움 없음) — 넣음. 빼면 48도움.
2. 2015-09-23·2015-12-12 34분·2016-01-02·2016-01-31 TM 단독 도움 4개 — 기사로 확인 못 해 뺌. 모두 넣으면 53도움.
3. 2017-08-15 헐 시티 출전 분 85(TM 78)로 고침.
