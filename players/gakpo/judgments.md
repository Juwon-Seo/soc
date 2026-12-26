# 코디 학포 (gakpo, CGK) 판정 기록

Transfermarkt 선수 id **434675** (final_scores: `gakpo:CGK:434675`). 자료 기준일 2026-12-03, 현역(리버풀). 마지막 경기 2026-11-08 크리스털 팰리스 원정(프리미어리그, 76분). 그 뒤 리버풀 4경기(11.22·25·29, 12.2)는 TM '부상'.
재현: `python3 players/gakpo/build_gakpo.py` (raw/ → gakpo.json + cgk.js). 도움 판정 `assist_gakpo.py`, 상대 라벨 `man_gakpo.py`, 설명 `note_gakpo.py`.
주의: 지금 cgk.js·gakpo.json은 스크래치 복사본(아래 4절 map 10줄 적용)으로 만든 값. 정본에서 map 줄 없이 다시 돌리면 그 10개 팀-시즌이 순위 곡선 값이 됨 → map 추가 뒤 재빌드.

## 1. 범위·합계
- 스크래치 pStats: **SOC 168.37**, 최고 3시즌 33.21(2022-23 37.86·2021-22 34.63·2024-25 27.15), 최고 5시즌 27.42(+2025-26 20.55·2023-24 16.91), 10시즌 평균 16.84(시즌 9개+0), **SOC-CAR 77.47**. 클럽 SOC: PSV 84.74, 리버풀 83.64.
- 1군 공식 경기 351경기(TM performance-game 그대로: PSV 159, 리버풀 192). 108골(PK 5) 73도움, 22,415분. 기록 181행(합산 12행/9경기).
- 클럽별(경기·골·도움·분·SOC): PSV 2018~2022 159·55·47·10,349·84.74 / 리버풀 2023~ 192·53·26·12,066·83.64.
- 뺀 것: **용 PSV(PSV U21, 에이르스터 디비시) 25경기 17골 4도움**(TM; 2016-17 2·0·0, 2017-18 12·7·0, 2018-19 11·10·4) — 프로 2부 리그지만 2군 팀이라 다른 선수 2군처럼 제외. PSV U17·U19·UEFA 유스리그 38경기, 네덜란드 대표(U-21 포함) 제외.
- TM = en.wiki = nl.wiki(경기·골, nl은 도움까지) 모든 클럽-시즌 같음(용 PSV 2017-18만 차이, 제외 대상).

## 2. 날짜·출전 분·시즌
- 날짜: TM UTC → 암스테르담/런던 현지. ESPN 351경기 모두 같은 날짜. 수정 없음.
- 출전 분: TM 그대로(349/351 교체 기록과 일치; 나머지 2경기는 연장 없이 승부차기라 점검 스크립트의 120분 가정 문제). 90분 추정 0.
- D2: 2023-01-17 FA컵 3R 재경기 울버햄프턴 원정 — TM JSON 스코어 1-2/1-1 불일치, ESPN·실제 0-1(리버풀 승, 엘리엇). 그의 골·도움 없음 → 영향 없음.
- 시즌: psvcgk·livcgk 모두 `jul10`(PSV 2019.7.23·27·30, 2021.7.21·28, 2022.7.30이 다음 시즌 = TM 시즌 표기; psvgo·psvnis·psvrn과 같음; 리버풀은 누녜스 livdn과 같게 jul10, 7월 경기 없음). 빌드가 모든 경기의 TM 시즌과 대조(불일치 0). **수동 seasonOf 패치 불필요.**
- 클럽 경계: psvcgk ~2023-01-01, livcgk(첫 경기 2023-01-07).

## 3. 골·도움
### 골 (108, PK 5)
- TM 108 = ESPN 108(같은 득점자·PK 여부, ESPN-only 골·자책골 없음). PK: 2021-12-19 RKC 52', 2022-08-31 폴렌담 25', 2022-09-11 RKC 90+6', 2025-01-29 PSV 28', 2026-10-28 첼시(리그컵) 43'.
- 분 차이(TM 유지): 2024-11-02 브라이턴 69/70, 2024-11-27 레알 77/76, 2025-01-25 입스위치 66/65, 2026-01-21 마르세유 90+3/90+2.
- 연장 시간 골·도움 없음(et 0행). 승부차기 경기 G/A: 2026-10-28 첼시 43' 골(승부차기 골 제외 스코어).

### 도움 (TM 79 → 73)
- **TM+ESPN 일치 65개**(ESPN 득점 이벤트 도움자 + Opta 문자 중계 모두 Gakpo). 문자 중계로 리바운드·굴절 표현 점검: 없음(코너·속공 등 정상).
- **2018-19·2019-20 에레디비시(ESPN 도움자 없음) TM 단독 → 다른 독립 출처 2곳 규칙 엄격 적용**:

| 날짜 | 경기 | 분 | 득점자 | 판정 | 근거 |
|---|---|---|---|---|---|
| 2019-02-03 | 포르투나 시타르트 | 54 | 루크 더용 | 넣음 | VI.nl 기사 + GhanaWeb 기사(교체 투입 후 더용 헤더 도움, 56' 득점) |
| 2019-02-24 | 페예노르트 | 72 | 로사노 | **넣음(근거 약함)** | 스카이스포츠 경기 기록(도움 72') + Ontour Football 경기 기록('H. Lozano (C. Gakpo) 72'') — 서로 다른 경기 기록 2곳. NOS('handige intikker')·Omroep Brabant는 도움자 언급 없음. **사용자 확인 권장** |
| 2019-03-09 | NAC 브레다 | 5 | 루크 더용 | 넣음 | NOS('een voorzet van Cody Gakpo binnentikken') + 스카이스포츠 라운드업 기사('tucking away Cody Gakpo's assist') |
| 2019-04-04 | PEC 즈볼러 | 90+4 | 말런 | **뺌** | Omroep Brabant 학포 크로스 vs FCUpdate 이하타렌 크로스 — 출처 충돌 |
| 2019-04-21 | ADO 덴하흐 | 83 | 루크 더용 | 넣음 | NOS(학포 크로스 → 더용 헤더) + Fox Sports 박스스코어 |
| 2019-08-18 | 헤라클레스 원정 | 58 | 이하타렌 | 넣음 | 에레디비시 공식 사이트 기사('na voorbereidend werk van Gakpo') + Footmercato 경기 기록(PD C. Gakpo) |
| 2019-09-14 | 비테서 | 83 | 말런(PK) | 뺌 | PK 유도 |
| 2019-09-22 | 아약스 | 77 | 말런 | 넣음 | 에레디비시 공식 사이트('na een assist van Cody Gakpo') + Hart van Nederland('een pass van Gakpo') + 아약스 구단 영문 기사. DutchNews만 보스칼리 패스(소수 의견) |
| 2019-10-06 | VVV 펜로 | 70 | 말런 | **뺌** | Footmercato 경기 기록 한 곳뿐(worldfootball는 금지 출처라 셈하지 않음). VVV 구단 역사 페이지는 도움자 없음, FCUpdate 403. 수집 단계의 스카이 페이지(teams/432000)는 다른 경기(VVV-PSV 0-2)였음 |
| 2019-11-10 | 빌럼 II 원정 | 85 | 페레이로 | **넣음(근거 약함)** | Antara 기사('menuntaskan umpan silang Cody Gakpo') + Voetbalkrant 경기 페이지. NOS·Omroep Brabant 언급 없음 |
| 2020-02-08 | 빌럼 II | 70 | 라이언 토머스 | 넣음 | NOS(학포 크로스) + Oceania Football Center 기사 |

- PK 유도 4개 모두 뺌: 2019-09-14 말런, 2023-04-30 토트넘 15' 살라, 2023-11-30 LASK 51' 살라, 2025-02-01 본머스 30' 살라(ESPN도 도움자 없음).
- ESPN만 학포: 2021-01-16 스파르타 원정 24' 마우루 주니오르(TM 마두에케 크로스) — ESPN 파생 텍스트 외 출처 없음 → 넣지 않음.
- 합계 79 − PK 유도 4 − 충돌 1 − 확인 못 함 1 = 73 (= TM∩ESPN 65 + 웹 확인 8).
- 링크: VI https://www.vi.nl/nieuws/bijzondere-middag-voor-gakpo-en-de-jong-bij-ruime-zege-psv · GhanaWeb (raw/web_checks.csv) · Sky https://www.skysports.com/football/psv-eindhoven-vs-feyenoord/teams/390397 · Ontour https://ontourfootball.com/fixtures/psv-eindhoven-vs-feyenoord-2019-02-24 · NOS https://nos.nl/artikel/2275241 · NOS https://nos.nl/artikel/2281476 · Fox https://www.foxsports.com/soccer/eredivisie-psv-eindhoven-vs-ado-den-haag-apr-21-2019-game-boxscore-44586 · Eredivisie https://eredivisie.nl/nieuws/effectief-psv-maakt-geen-fout-in-almelo/ · Footmercato https://www.footmercato.net/live/7251561697837793459-heracles-vs-psv · Eredivisie https://eredivisie.nl/nieuws/malen-redt-punt-voor-psv-in-topper-tegen-ajax/ · Hart van Nederland https://www.hartvannederland.nl/sport/artikelen/psv-en-ajax-gelijkspel · Ajax https://english.ajax.nl/archive/ajax-holds-on-to-one-point-in-eindhoven/ · Antara https://www.antaranews.com/berita/1156727/psv-tersungkur-di-markas-willem · Voetbalkrant https://www.voetbalkrant.com/nederland/nederlandse-eredivisie/2019-2020/kalender/speeldag-13/willem-ii/psv · NOS https://nos.nl/artikel/2322176 · Oceania https://oceaniafootballcenter.org/2020/02/08/ryan-thomas-scores-his-first-goal-for-psv/ · VVV https://historie.vvv-venlo.nl/en/wedstrijden/06-10-2019/PSV

## 4. 상대 Elo·라벨
- 181행: 같은 경기 다른 선수 자료 86, 기존 팀×시즌 76, 직접 라벨 19(13개 팀-시즌). 스크래치: `league_rank_apply.py` 바뀌는 행 0, 리그 도구 네 개 이동 0(second_tier의 1997-98 −1·1991-92/2000-01/2022-23 +1·포르투갈 2부 2015-16 −3은 기존 값, 학포 시즌 아님), `elo_table.js` 선수 366명 값이 여럿인 팀-시즌 0.
- 직접 라벨(순위 출처 raw/ranks.txt·raw/tables/):
  - 에레디비시 2019-20 빌럼 II 5위(중단 시점, 기존 라벨 꼬리 '시즌 중단·우승 팀 없음, 중단 시점 순위'), 2021-22 고어헤드 13위·빌럼 II 17위, 2022-23 위트레흐트 7위·RKC 9위(TM 표).
  - 에이르스터 디비시 2018-19 RKC 8위/20팀(TM 정규 리그 표; 승격 PO로 승격).
  - 네덜란드 3부 2018-19 엑셀시오르 마슬라위스 2위/18팀, 2019-20 GVVV 13위/18팀(중단 시점; 스파켄뷔르흐 라벨 꼬리와 같게).
  - 키프로스 1부 2019-20 아폴론 4위/12팀(아포엘 라벨 꼬리와 같게; 경기 2019-08-22 = 2019-20).
  - 슬로베니아 1부 2020-21 무라 1위/10팀(우승), 노르웨이 1부 2020 로센보르그 4위/16팀(en.wiki 2020 Eliteserien 최종표 B/G·MOL·VAL·ROS), 이스라엘 1부 2021-22 마카비 텔아비브 3위/14팀, 스위스 1부 2022-23 취리히 8위/10팀.
- **승점 표 map 추가 필요**(스크래치에 적용해 값 계산함):
  - `네덜란드 3부 2018-19 | Excelsior Maassluis | Excelsior Maassluis | [0, 1]`
  - `노르웨이 1부 2020 | Rosenborg BK | Rosenborg | [1, 3]`
  - `스위스 1부 2022-23 | FC Zürich | Zürich | [0, 7]`
  - `에레디비시 2019-20 | Willem II Tilburg | Willem II | [0, 4]`
  - `에레디비시 2021-22 | Go Ahead Eagles | Go Ahead Eagles | [0, 12]`
  - `에레디비시 2021-22 | Willem II Tilburg | Willem II | [0, 16]`
  - `에레디비시 2022-23 | FC Utrecht | Utrecht | [0, 6]`
  - `에레디비시 2022-23 | RKC Waalwijk | RKC Waalwijk | [0, 8]`
  - `에이르스터 디비시(네덜란드 2부) 2018-19 | RKC Waalwijk | RKC Waalwijk | [0, 7]`
  - `키프로스 1부 2019-20 | Apollon Limassol | Apollon Limassol | [0, 3]`
- 값(적용 후): 마슬라위스 1119, RKC 18-19 1225, 아폴론 1485, 빌럼 II 19-20 1640, GVVV 1057, 무라 1519, 로센보르그 2020 1506, 고어헤드 21-22 1564, 마카비 TA 1515, 빌럼 II 21-22 1495, RKC 22-23 1616, 취리히 1429, 위트레흐트 22-23 1661.
- 감점 시즌 해당 상대: 기존 라벨 재사용분(울브스·본머스·풀럼 2023-24 '감점 전 순위', LASK 2019-20)만, 새로 정한 시즌 없음.
- 현재 시즌(2026-27) 상대는 모두 다른 선수 자료의 같은 경기/팀-시즌 라벨 재사용.

## 5. 대회 코드·합산
- 리그 lg(에레디비시·프리미어리그). KNVB컵·FA컵·리그컵: 16강까지 dc, 8강 dk, 준결승 dsf, 결승 df(KNVB 결승 2022-04-17 골). 요한 크라위프 실드·커뮤니티 실드 df(괴체·살라 선례).
- 챔스 예선 clq, 유로파 예선 elq(2020-21 무라·로센보르그 단판 ko 1), 챔스 조별/리그 단계 clg·16강 cl16·8강 clk, 유로파 조별 elg·녹아웃 elk, 컨퍼런스 2021-22 녹아웃 PO·16강·8강 eck.
- 합산 12행/9경기: 유로파 예선 2019 아폴론(원정 다득점·연장), 챔스 예선 2021 미트윌란·벤피카, 2022 레인저스, 컨퍼런스 마카비 TA·코펜하겐(3행), 유로파 2024 스파르타 프라하 16강 2차전(2행), 리그컵 준결승 2024 풀럼·2025 토트넘(원정 다득점·연장 없음). 2021-07-01 이후 UEFA 원정 다득점 없음. 다른 차전 스코어 TM.

## 6. 같은 경기 다른 선수 대조(수정 없음)
- 학포 도움 → 타인 골(모두 같음, 21건): 살라 9, 이사크 5, 괴체 2, 소보슬러이 2, 디아스 1, 비르츠 1, 누녜스 1(2023-12-26 번리 6').
- 타인 도움 → 학포 골(모두 같음, 37건): 살라 11, 괴체 6, 알렉산더아놀드 5, 로버트슨 4, 맥알리스터 4, 누녜스 2, 키에사 1, 이사크 1, 디아스 1, 소보슬러이 1, 비르츠 1.
- 뺀 TM 도움의 타인 골: sal.js 2023-04-30 15'·2023-11-30 51'·2025-02-01 30'(살라 PK — 살라 파일도 도움자 없음, 일치).
- 같은 경기 Elo/lv/대회 코드 차이 0, 날짜 하루 차이 0. 공유 출전 경기 수: 살라 152, 맥알리스터 148, 소보슬러이 142, 로버트슨 123, 디아스 99, 알렉산더아놀드 95, 괴체 59, 비르츠 57, 키에사 43, 이사크 30, 피르미누 14, 바르콜라 10(상대 팀).
- **누녜스(이번 회차 병렬)**: players/nunez/nunez.json과 대조. 리버풀 공유 출전 109경기(2023-01-07~2025-05-25) 대회 코드 모두 같음. 두 사람 모두 기록이 있는 경기 17경기(2023-02-13 에버턴, 02-18 뉴캐슬, 03-05 맨유, 04-17 리즈, 10-26 툴루즈, 11-01 본머스, 12-20 웨스트햄, 12-26 번리, 2024-01-01 뉴캐슬, 01-10 풀럼, 01-21 본머스, 02-17 브렌트퍼드, 03-14 스파르타 프라하, 04-04 셰필드 U, 09-25 웨스트햄, 12-14 풀럼, 12-18 사우샘프턴) Elo·lv·대회·단판/합산·연장 모두 같음. 학포→누녜스 2023-12-26 6'(0-0), 누녜스→학포 2024-01-10 71'(1-1, 리그컵 준결승 1차전)·2024-09-25 90'(3-1, 리그컵 3R): 분·스코어·Elo·lv 모두 일치.

## 7. 우승·수상(hon)
- t: LG 24/25 리버풀, 17/18 PSV(1경기 출전, 1군 기록 있어 TM대로); DC 21/22 PSV(KNVB컵 결승 골); LC 2024 리버풀; SC 22/23·21/22 PSV(요한 크라위프 실드 2022·2021; TM 표기 'Dutch Super Cup 2023·2022'는 시즌 끝 연도). **KNVB컵 22/23 제외**(TM에 있으나 결승 2023-04 전 이적, 그 시즌 KNVB컵 출전 0).
- a: FOY '2022 PSV'(네덜란드 올해의 선수 2021-22, en.wiki Dutch Footballer of the Year 목록·De Telegraaf 2022-05-17; 타디치 '2021 아약스' 형식). TOP '24/25 리그컵 5골'(TM). 에레디비시 시즌 선수상 2021-22는 팀버라 해당 없음. 제외: 리그컵 준우승 2024-25, 커뮤니티 실드 2025(패), 유로 2024 득점 공동 1위(대표팀), 에레디비시 이달의 선수·BBC 이달의 골.

## 8. 통합 정보
- 키 psvcgk·livcgk(index.html에 없음 확인), 접두어 CGK(src/data에 cgk.js·CGK_ 없음). pos LW, flag NL(flagBody 'NL' 있음), retired false.
- 색: psvcgk ["#ED1C24","#FFFFFF"], livcgk ["#C8102E","#FFFFFF"](기존 PSV·리버풀 키와 같음).
- 스크래치 검증: add_players(앵커 richarlison) → build → verify check "통과(기존 365명 동일, 코디 학포 추가, 콘솔 오류 없음)".

## 9. 확인 못 한 것·약한 것
- 도움 근거 약함 2: 2019-02-24 페예노르트 로사노(경기 기록 2곳뿐, 기사 확인 못 함), 2019-11-10 빌럼 II 페레이로(Antara + Voetbalkrant).
- 뺀 도움 중 재검토 후보: 2019-10-06 VVV 말런(데이터 사이트 1곳만), 2019-04-04 즈볼러 말런(출처 충돌).
- 2019-09-14 비테서 PK를 누가 얻었는지 출처 없음(TM 'Penalty: Fouled player'만) — 어차피 PK 유도라 제외.
- 기사 원문은 WebFetch/검색 요약으로만 확인(VI·GhanaWeb·Hart van Nederland·Antara·Oceania는 요약).
