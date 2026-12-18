# 프렝키 더용 판정 기록

- 프리셋 `frenkiedejong`, 접두어 `FDJ`(fdj.js), TM 326330, ESPN 219022, CM(보조 DM·CB), 네덜란드, 현역(바르셀로나).
- 결과: 396경기 25골(PK 0) 39도움, 출전 29,000분. 기록 행 64(골 25·도움 39), 두 경기 합산 3행 3경기. 행 목록은 build_frenkiedejong.py 출력(frenkiedejong.json).
- 클럽별(경기·골·도움·분): 빌럼 II 3·0·0·75 / 아약스 89·5·9·6,443 / 바르셀로나 304·20·30·22,482.

## 범위
- TM performance-game 1군 공식 경기 396경기 전부. TM에 없는 경기 추가 0, 뺀 경기 0. 모든 경기에 두 번째 경기 단위 출처(ESPN 명단 395·UEFA 85·afc-ajax.info 1 — 2018-09-02 비테서전은 ESPN 명단이 비어 afc-ajax.info).
- 범위 밖: 욍 아약스(에이르스터 디비시 2015-16 15경기 2골·2016-17 31경기 6골), 빌럼 II·아약스 유소년, 네덜란드 대표·U21·U19, 친선.
- en.wiki Career statistics(2026-11-29 기준) 시즌·대회별 경기·골 전부 일치(차이는 욍 아약스 행뿐).

## 날짜·출전 분
- 날짜: TM 현지 날짜 그대로(CET 자정 자리표시 0). UEFA·ESPN 킥오프·같은 경기 다른 선수 자료 386경기와 날짜 차이 0.
- 출전 분: TM 그대로. 교체·퇴장 계산과 차이 0, ESPN·UEFA와 1분 안.
- 연장 12경기(ESPN 기간 3·4 모두 있음): 연장 포함 분 — 2018-12-19 로다(KNVB) 120, 2021-01-13 레알 소시에다드(수페르코파, 승부차기) 120, 2021-01-17 아틀레틱(수페르코파 결승) 120, 2021-02-03 그라나다(국왕컵 8강) 120, 2021-03-03 세비야(국왕컵 준결승 2차전) 120, 2022-01-20 아틀레틱(국왕컵) 61분 투입 59, 2024-01-24 아틀레틱(국왕컵) 120, 2025-05-06 인테르(챔스 준결승) 120. 연장 전 교체 4경기는 그 분(2017-12-20 트벤테 70, 2022-01-12 레알 마드리드 46, 2023-01-12 베티스 63, 2025-04-26 국왕컵 결승 85).
- 퇴장 4(경고 누적 3, 직접 1)는 TM 분.

## 골 (25, PK 0)
- 모두 TM + 두 번째 출처 2곳 이상(goals_check 등급 A 25, 분 1분 안). 시각 고친 것 없음.
- 2017-10-25 더 데이크 16분: en.wiki 경기 상자 'F. de Jong 16' 일치(raw의 '26||31' 차이 표시는 시엄 더용 골).
- 2021-02-03 그라나다 108분 = 연장 골(et 1). 본인 자책골 0.

## 도움 (TM 44 → 39)
모두 2014.8 이후 → TM + 두 번째 출처 필요.

넣은 39:
- 29개: TM + ESPN keyEvent 도움자 더용(그중 4개는 UEFA 경기 API도 ASSIST: 2020-10-20 페렌츠바로시, 2022-03-17 갈라타사라이, 2022-04-07 프랑크푸르트, 2026-01-21 슬라비아). 자동 판정.
- 12개(ESPN에 에레디비시 도움 정보 없음 + 레가네스) 개별 판정(build A_CHECK) → 10개 넣고 2개 뺌(아래 '근거 보완 조사'). 두 번째 출처로 **Sporting Life 문자 중계**(sportinglife.com/football/live/<번호>/commentary, ESPN 문자 중계와 같은 형식의 'Goal! … Assisted by …' 줄)를 새로 찾아 씀 — 번호는 build의 `SL`.

| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2017-09-09 PEC | 88 | 훈텔라르 | Sporting Life(32900) + afc-ajax.info 'assist: Frenkie de Jong' |
| 2017-10-25 더 데이크(KNVB) | 26 | 시엄 더용 | nhnieuws.nl/nieuws/214087 '프렝키 더용의 섬세한 패스 뒤' + afc-ajax.info. ESPN 해설은 도움 문구 없음 |
| 2017-11-18 NAC | 75 | 판더베이크 | Sporting Life(32971) + ajaxdaily.com/2017/ajax-scored-eight-goals-nac-breda '지예흐와 2대1 뒤 더용이 박스를 가로질러 빈 판더베이크에게'. afc-ajax.info 도움 없음 |
| 2017-11-26 로다 | 60 | 클라위버르트 | Sporting Life(32976) 도움 더용. **쟁점**: eredivisie.com '멋진 단독 골(25m)', Sky Sports '왼쪽에서 안으로 들어와 25야드', nhnieuws '멋진 중거리 슛', afc-ajax.info 도움 없음 — 패스한 선수 언급이 없을 뿐 제외 사유(리바운드·굴절·PK 유도·자책골)는 아님 |
| 2017-11-26 로다 | 75 | 판더베이크 | nhnieuws '더용의 크로스로 발리' + eredivisie.com 'a Frenkie de Jong cross' + Sporting Life + afc-ajax.info |
| 2017-11-26 로다 | 85 | 클라위버르트 | Sporting Life 도움 더용 + NOS(2204677) '교체 투입된 프렝키 더용의 도움들'(복수, 60분이 단독 골이면 75분 말고 이 골), nhnieuws '침투 패스를 잡아 안으로 들어와 슛'(패스한 선수 이름 없음), afc-ajax.info 도움 없음 |
| 2017-12-10 PSV | 64 | 쇠네 | Goal.com(2017-12-11) '쇠네가 더용의 패스를 받아 견제를 버티고 슈바프를 제친 뒤 슛' + Sporting Life(32999). vi.nl '좋은 개인 동작 뒤 강슛', afc-ajax.info 도움 없음 |
| 2017-12-24 빌럼 II | 63 | 클라위버르트 | Sporting Life(33025). **쟁점**: eredivisie.com '페널티 박스 가장자리에서 멋진 단독 골', afc-ajax.info 도움 없음 |
| 2018-12-02 ADO | 43 | 더리흐트 | **뺌(아래 근거 보완 조사)** Sporting Life(56983) 'from outside the box … Assisted by Frenkie de Jong'. 기사(Hart van Nederland 등)는 득점자만, afc-ajax.info 도움 없음 |
| 2019-02-24 ADO 원정 | 74 | 지예흐 | **뺌(아래 근거 보완 조사)** Sporting Life(57096) 도움 더용. **쟁점**: vi.nl·nhnieuws(240965) '지예흐의 중거리 슛'(패스 언급 없음), afc-ajax.info 'no assist given'. nhnieuws는 2분 뒤 돌베리 1-4 골에 더용의 침투 패스(판더베이크 경유, 2차 도움)를 적음 |
| 2019-04-06 빌럼 II | 14 | 판더베이크 | NOS(2279318) '도움을 준(aangever) 프렝키 더용과 타디치의 연계 끝' + afc-ajax.info 'Assist: Frenkie de Jong' + Sporting Life(57080) 'Assisted by Frenkie de Jong with a headed pass'. 수집 때 본 Sky Sports 검색 요약은 '더용의 띄운 패스를 타디치가 헤더로 돌려주고 판더베이크'로 읽힘 — 세 곳이 더용이라 넣음 |
| 2020-01-30 레가네스(국왕컵) | 59 | 메시 | Sports Mole 경기 기사 '더용의 수비를 가르는 패스 → 메시 질주 → 슈팅이 두어 번 굴절' + Goal.com 스페인어('더용의 공간 패스가 로드리 타린에 맞고 3-0')·프랑스어('더용의 깊은 패스'). FC 바르셀로나 공식 보고서 '굴절로 3-0'. ESPN·Sporting Life 도움자 없음. 굴절은 메시 슈팅 쪽(Sports Mole)이라 도움 유지 |

뺀 3: PK 유도(TM 'Penalty: Fouled player') — 2017-11-18 NAC 66 쇠네 PK(ajaxdaily '더용이 파울을 얻어'), 2019-05-15 더 흐라프스합 68 타디치 PK, 2021-02-16 PSG 27 메시 PK.
- 2021-01-13 수페르코파 레알 소시에다드 51분 오야르사발 PK: TM 사유 '상대 핸드볼'(더용 핸드볼로 준 PK) — 상대 골, 도움 아님.
- 수집 보고의 '반박 2건'(로다 60·ADO 74)은 반박이 아니라 장면 기사에 패스한 선수가 없는 경우로 판단(Sporting Life가 도움자로 적음). 미확인(로다 85)은 Sporting Life·NOS로 보완. '검색 요약만 근거' 4건(NAC·PSV·빌럼 II 2017·ADO 2018)은 Sporting Life를 직접 열어 확인했고 NAC·PSV는 장면 기사도 찾음.
- 접속하지 않은 곳: worldfootball·fbref·sofascore 등 금지 사이트(검색 결과에 보여도 근거로 쓰지 않음).

## 근거 보완 조사 (2026-12-18, 도움 6건 재조사)
| 항목 | 결론 | 근거 |
|---|---|---|
| 2017-11-26 로다 60 클라위버르트 | 넣음 유지 | Goal.com 프랑스어 기사(goal.com/fr/news/le-fils-de-kluivert-soffre-un-coup-de-chapeau/7vneu7dzenz51r9osjew626jc) 'deux fois au retour des vestiaires sur des services de … Frenkie De Jong'(후반 클라위버르트 두 골 모두 더용 패스) + Foot Mercato 문자 중계(footmercato.net/live/72496271572633668-ajax-vs-roda-jc) '3-1 J. Kluivert (PD F. de Jong)' + Sporting Life. '단독 골·중거리' 기사는 패스한 선수를 적지 않았을 뿐 |
| 2017-11-26 로다 85 클라위버르트 | 넣음 유지 | 위 Goal.com 프랑스어 기사 + Foot Mercato '5-1 J. Kluivert (PD F. de Jong)' + Sporting Life + NOS '도움들'. 장면 묘사(패스 종류)는 nhnieuws '침투 패스를 잡아'(패스한 선수 이름 없음)뿐 |
| 2017-12-24 빌럼 II 63 클라위버르트 | 넣음 유지 | ELF Voetbal(elfvoetbal.nl/article/275500 '프렝키 더용의 빌럼 II전 다섯 경기') 'De Jong leverde de assist voor de 1-1 van Justin Kluivert' + Sporting Life. eredivisie.com '단독 골', Sports Mole·Hart van Nederland 도움 언급 없음 |
| 2018-12-02 ADO 43 더리흐트 | **뺌**(출처 부족) | Sporting Life만. Hart van Nederland '전반 끝나기 전 더리흐트 3-1', Eurosport/TNT '멋진 중거리 슛'(패스 언급 없음), afc-ajax.info 도움 없음. Goal.com 문자 중계 검색 요약에 도움 더용이 보였으나 페이지 404로 확인 못 함(같은 경기 기록 업체 자료일 가능성) |
| 2019-02-24 ADO 74 지예흐 | **뺌**(출처 부족) | Sporting Life만. vi.nl 'Hakim Ziyech met een schot van afstand', Omroep West 'Vanaf rand zestien knalde hij raak', nhnieuws 중거리 슛, eredivisie.com·Sky Sports·Sports Mole 도움 없음, afc-ajax.info 'no assist given' |
| 2019-04-06 빌럼 II 14 판더베이크 | 넣음 유지 | vi.nl '더용이 공격을 시작, 타디치에게 공을 돌려받아 판더베이크에게 헤더로(kopte vervolgens door op Donny van de Beek)' + nhnieuws(243548) '타디치의 띄운 공을 더용이 헤더로 되돌려(terugkopte) 판더베이크 발리' + NOS·afc-ajax.info·Sporting Life. Sky Sports 리그 정리 기사만 반대 순서('더용의 띄운 패스를 타디치가 헤더로') — 다섯 곳이 마지막 패스 더용 |
- 결과: 41 → 39도움(아약스 11 → 9). 경기·골·분 변화 없음. 기록 행 66 → 64(빠진 두 행 모두 에레디비시 2018-19 ADO 덴하흐 9위 상대, 1508).
- 접속 실패(403·404): fcupdate.nl·sportface.it·voetbalflitsen.nl·ajaxshowtime·Goal.com 영어 문자 중계·Sky Sports 명단 페이지. 금지 사이트(worldfootball 등)는 검색 결과에 보였으나 근거로 쓰지 않음.

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 386경기 코드, 나머지 10경기는 리그 5(lg) + 경기별 5(build CUP_CODE: KNVB 2015-16 2라운드 고어헤드·2016-17 2라운드 코작컨 보이스·16강 캄뷔르·2017-18 2라운드 더 데이크 dc, 유로파 2016-17 조별 파나시나이코스 elg).
- 같은 날 다른 경기 행 거름: 동료 이름 비교에서 '데포르티보'를 일반 단어로 처리(2026-11-29 라코루냐 원정 ↔ 사울(srd.js)의 같은 날 데포르티보 과달라하라 mlp 행 분리).
- 합산 3행 3경기(모두 유로파 2021-22 토너먼트, TM 차전 정보 그대로): 2022-02-24 나폴리 원정 2차전(1차전 1-1), 2022-03-17 갈라타사라이 원정 2차전(1차전 0-0), 2022-04-07 프랑크푸르트 원정 1차전. 수동 합산 0.

## 상대 Elo
- 같은 경기 다른 선수 55, 기존 팀×시즌 8, 직접 라벨 3행(2팀×시즌, man_frenkiedejong.py). 통합표 차이(TABLE_DIFF) 0.
- 직접 라벨: PSV `에레디비시 2017-18 1위`(같은 시즌 PSV 행이 다른 선수 자료에 없음, en.wiki 2017–18 Eredivisie 1위 — 승점 표 행 이름 'PSV Eindhoven'과 같아 승점 모형 값 1787), 더 데이크 `네덜란드 3부 2017-18 17위/18팀 (Tweede Divisie, 리그 수준 추정)`(en.wiki 2017–18 Tweede Divisie 17위, 10승 0무 24패 강등) → 972.
- 감점 시즌 해당 없음. 새 감점 시즌 후보 없음.

## 시즌 구분
- 아약스 ajxfj: 7월 10일 기준(2017-07-26 니스·2018-07-25 슈투름 그라츠 챔스 예선 = 새 시즌; ajazy·ajahu 등 아약스 선례). add_players.py가 넣음.
- 바르셀로나 barfj: 기본 + 2020년 8월 공통 규칙(2020-08-08 나폴리·08-14 바이에른 = 2019-20, TM도 19/20).
- 빌럼 II wilfj: 기본(2015-05-10 = 2014-15, 2015-10 = 2015-16).

## 우승·수상(en.wiki Honours)
- 우승: LG 18/19 아약스, 22/23·24/25·25/26 바르셀로나; DC 18/19 아약스(KNVB), 20/21·24/25 바르셀로나(국왕컵); SC 22/23·24/25·25/26 바르셀로나(수페르코파 2023·2025·2026, 페드리 선례 시즌 표기).
- 개인: POY 18/19 에레디비시 · 사무국; XI 18/19 에레디비시 · 사무국, 18/19 챔피언스리그 · 사무국(시즌 스쿼드); EPOY 18/19 챔피언스리그 · UEFA 최우수 미드필더.
- 넣지 않음: 준우승(유로파 16/17), 요한 크라위프 트로피(유망주), 에레디비시 이달의 선수, FIFPro 월드 11·IFFHS·UEFA 올해의 팀(hon.js에 선례 없음), Premi Barça Jugadors, 에이르스터 디비시 유망주(2군), 네이션스리그(대표).

## 다른 선수 파일과의 차이(고치지 않음)
- 날짜 차이 0. 같은 경기 Elo·lv·대회·합산 차이 0.
- 동료 자료의 더용 도움 행(dem·grz·jba·jca·mes·rap·yam·ziy 등) 모두 같은 분·스코어. dta.js 2019-05-15 타디치 68분 PK, mes.js 2021-02-16 메시 PK — 도움 표기 없음, 더용 PK 유도 제외와 일관.
- 대회 코드 대조에서 나온 hlk.js 2023-03-12 'Athletic Club' dc는 다른 경기(헐크 소속 브라질 팀) — 차이 아님.

## 사용자 확인 필요
1. 출처 부족으로 뺀 2개(2018-12-02 ADO 43 더리흐트, 2019-02-24 ADO 74 지예흐 — 둘 다 TM + Sporting Life 문자 중계만). 넣으면 41도움.
2. 2019-04-06 빌럼 II 14 판더베이크: Sky Sports만 타디치를 마지막 패스로 적음. 빼면 38도움.
