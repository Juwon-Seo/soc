# 레온 고레츠카 판정 기록

- 프리셋 `goretzka`, 접두어 `LGZ`(lgz.js), TM 153084, ESPN 174550, CM(보조 AM·DM), 독일, 현역(애스턴 빌라, 2026-12-13 코번트리전 7분 부상 교체가 마지막 출전).
- 클럽 키: `boclg` 보훔(~2013-07-01) · `s04lg` 샬케 04(~2018-07-01) · `fcblg` 바이에른 뮌헨(~2026-07-01) · `avllg` 애스턴 빌라.
- 결과: 510경기 76골(PK 1) 64도움, 출전 33,857분. 기록 행 140(골 76·도움 64), 두 경기 합산 7행 7경기. 행 목록은 build_goretzka.py 출력(goretzka.json).
- 클럽별(경기·골·도움·분): 보훔 36·4·8·3,132 / 샬케 147·19·12·10,330 / 바이에른 312·51·44·19,859 / 애스턴 빌라 15·2·0·536.

## 범위
- TM performance-game 1군 공식 경기 510경기 전부. TM에 없는 경기 추가 0, 뺀 경기 0. 모든 경기에 두 번째 경기 단위 출처(ESPN 명단 510, 유럽 경기·UEFA 슈퍼컵 96경기는 UEFA API도).
- 범위 밖: 샬케 04 II(2015-02-28 레기오날리가 1경기), 보훔 유소년, 독일 대표·연령별·올림픽 대표, 친선.
- en.wiki 시즌·대회별 경기·골 일치. 차이: 바이에른 2022-23 유럽 대회 en.wiki 통산 표 8 vs TM 9(en.wiki 2022-23 바이에른 시즌 문서는 9) — TM대로.

## 날짜·출전 분
- 날짜: TM 현지 날짜 그대로(CET 자정 자리표시 0, 시각 미정 0). 다른 선수 자료 같은 경기 441경기와 날짜 차이 0(build DATE_DIFF 0). ESPN 킥오프 시각만 1~15분 다른 8경기(날짜 같음). 2025-06-20 클럽 월드컵 보카전은 미국 현지 날짜(TM UTC 6-21).
- 출전 분: TM 그대로(교체 계산 차이 0, ESPN·UEFA 교체 시각 차이 0). 연장 3경기(2017-04-20 아약스 84분 교체, 2019-02-06 헤르타 포칼 120, 2020-09-24 세비야 UEFA 슈퍼컵 99분 교체)는 ESPN 연장 기간 3·4 확인. 바로 승부차기 경기 없음.

## 골 (76, PK 1)
- 모두 TM + 두 번째 출처(ESPN·UEFA·en.wiki 경기 상자·같은 경기 동료 자료, goals_check 등급 A 76). PK는 2017-10-14 헤르타 54분 1개(ESPN 'Penalty - Scored').
- 시각은 TM: 2019-01-18 호펜하임 35·45(ESPN 34·45+1, dab.js 도움 45), 2024-03-09 마인츠 19(en.wiki 20). 2022-10-12 플젠·2025-01-18 볼프스부르크·2026-05-02 하이덴하임 두 골 경기의 분 차이 표시는 서로 다른 골 교차일 뿐.
- 2016-03-18 묀헨글라트바흐 83분: TM 골 유형 'Deflected shot on goal'이지만 득점자는 TM·ESPN·en.wiki 상자·san.js(자네 도움 83') 모두 고레츠카 → 골(상대 자책골 아님).
- 본인 자책골 2(2015-11-21 바이에른 9분, 2019-02-15 아우크스부르크 1분 — ESPN Own Goal 일치) → 골 아님.

## 도움 (TM 77 → 64)
뺀 13:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2015-11-05 스파르타 프라하(EL) | 20 | 게이스 PK | PK 유도(TM 'Penalty: Fouled player') |
| 2018-01-27 슈투트가르트 | 19 | 아리트 PK | PK 유도 |
| 2020-01-19 헤르타 | 73 | 레반도프스키 PK | PK 유도 |
| 2020-05-17 우니온 | 40 | 레반도프스키 PK | PK 유도 |
| 2021-03-17 라치오(CL) | 33 | 레반도프스키 PK | PK 유도 |
| 2017-04-28 레버쿠젠 | 18 | 쇠프 | TM 'Pass'지만 Weser-Kurier "Torwart Bernd Leno parierte zwar zweimal gegen Goretzka, allerdings nur zu dem Preis, dass Schöpf aus drei Metern Entfernung abstauben konnte", The Germanz 같은 서술 → 골키퍼 리바운드. ESPN 도움자 없음(수집 raw의 ESPN 문자 중계 칸은 같은 경기 6분 골 문장이 잘못 붙은 것) |
| 2018-04-07 함부르크 | 63 | 부르크슈탈러 | TM 'Shot on goal'. hsv.de 경기 보고·ran.de 문자 중계: 폴러스베크가 막은 고레츠카 슈팅의 리바운드 |
| 2018-12-08 뉘른베르크 | 27 | 레반도프스키 | TM 'Shot on goal'. fcbayern.com 경기 보고·Abendzeitung: 고레츠카 슈팅이 크로스바(브레들로 터치) 맞고 나온 공 |
| 2020-06-20 프라이부르크 | 24 | 레반도프스키 | TM 'Shot on goal'. ESPN 경기 기사·fcbayern.com: 슈볼로가 막은 고레츠카 슈팅 리바운드 |
| 2020-10-24 프랑크푸르트 | 90 | 무시알라 | TM 'Shot on goal'. fcbayern.com 경기 보고: 트라프가 막은 고레츠카 슈팅 리바운드 |
| 2020-05-30 뒤셀도르프 | 52 | 데이비스 | 2014.8 이후 TM 단독(유형 빈칸). ESPN 경기 기사 "weaving his way through three defenders", 캐나다 통신 기사 요약(데이비스가 박스 앞에서 공을 빼앗음). 고레츠카 패스 언급 없음 |
| 2024-01-27 아우크스부르크 | 23 | 파블로비치 | 2014.8 이후 TM 단독(Header). fcbayern.com 독일어 경기 보고(검색 결과 요약) '게헤이루 코너 뒤 티에츠의 걷어내기가 파블로비치 앞에', bundesliga.com 영어 문자 중계 "A Bayern set piece from the right is flicked on. Phillip Tietz wrestles with Kingsley Coman on the line and the ball rolls back for Aleksandar Pavlović" — 고레츠카 언급 없음, 상대 걷어낸 공 |
| 2024-02-03 묀헨글라트바흐 | 70 | 케인 | TM 'Cross', ESPN 도움자 없음. fcbayern.com "Nicolas failed to hold a Goretzka cross, with Kane capitalising on the mix-up to nod into an unguarded net", Sky Sports "Kane pounced on a mistake from Gladbach goalkeeper Moritz Nicolas" → 골키퍼가 놓친 공(알라바·아르샤빈·만주키치 선례). kan.js 같은 골 행에 도움자 표기는 확인만(고치지 않음) |

넣은 쟁점(사용자 확인 대상 포함):
- 2018-08-18 포칼 드로흐터젠 81분 레반도프스키(TM 'Shot on goal', ESPN 도움): fcbayern.com 독일어·영어 경기 보고(검색 결과 요약) — 고레츠카 슈팅에 레반도프스키가 발을 대 방향을 바꿈 → 동료가 방향만 바꾼 골 = 도움(사용자 규칙 (a)). lew.js 같은 골 행 있음. 직접 열람은 fcbayern.com 403으로 막힘(근거: 검색 결과 요약 + ESPN).
- 2019-04-24 포칼 준결승 브레멘 63분 뮐러(TM 'Shot on goal', ESPN 도움): deichstube.de 문자 중계 "Goretzka zieht aus der Distanz ab, sein verunglückter Schuss landet bei Müller, der den Ball in typischer Müller-Manier annimmt und zum 2:0 versenkt" — 상대·골키퍼 맞음 없이 빗맞은 슈팅이 동료에게 → 도움(후멜스 2016-10-15 키미히 골 선례). 빼면 63도움.
- 2018-02-10 바이에른전 29분 디산토(TM 'Shot on goal', ESPN 도움): miasanrot.de "Die zweite Flanke von Embolo wollte Goretzka per Seitfallzieher verwerten, traf die Kugel aber nicht sauber. Dadurch kam Di Santo zum Schuss", Sky Deutschland "unter Beteiligung Goretzkas der Ausgleich". Eurosport 문자 중계는 '고레츠카 가속 뒤 엠볼로 크로스'로만 적음 → 빗맞은 바이시클 킥이 동료에게 간 경우로 보고 넣음(경계 사례). 빼면 63도움(둘 다 빼면 62).
- 2015-11-08 도르트문트 71분 훈텔라르(TM 'Cross', ESPN 없음): bvb.de 경기 보고 득점 줄 "Huntelaar (71., Goretzka)", ran.de·SPOX 문자 중계(검색 결과 요약) "Die Flanke in die Mitte unterschätzt Sokratis am Elfmeterpunkt komplett. So rutscht die Kugel zu Huntelaar durch" — 소크라티스가 건드리지 못함, 굴절 아님 → 넣음. hun.js 같은 골 행 있음.
- 2026-03-21 우니온 43분 올리세(TM 'Pass', ESPN 없음): fcbayern.com 경기 분석 "pinpoint pass from Goretzka", Yahoo Sports 경기 요약 고레츠카 도움(수집 단계 검색 결과).
- 2022-10-12 플젠 10분 마네: TM 유형 빈칸이지만 ESPN·UEFA 모두 도움 → 자동으로 넣음.
- 2014.8 전(TM 선례):
  - 2012-12-19 포칼 1860 뮌헨 30분 데디치: sportal.de 문자 중계 "Nach einem langen Ball legt Goretzka, der Bülow überspringt, per Kopf ab auf DEDIC" → 넣음.
  - 2012-12-19 같은 경기 78분 말트리츠(보완 조사 뒤 확정): freenet.de 경기 데이터 득점 줄(검색 결과 요약 "3:0 Marcel Maltritz … L. Goretzka 78. Kopfball")에 더해 miasanrot.de 관전 문자 중계(https://miasanrot.de/bochum-tsv1860-wie-ihr-habt-gewonnen/ , 2012-12-23 게재 게스트 글) 20:32 항목 "Goretzka verlängert den Ball zu dem unfassbaren Magic Maltritz der am zweiten Pfosten wieder per Kopf einnickt"(르자트코프스키 코너킥 → 고레츠카 머리로 연장 → 먼 쪽 골대 말트리츠). 같은 글 20:30 항목 2:0은 르자트코프스키 코너 → 진키에비치 → 말트리츠 플라잉 헤더로 TM(진키에비치 도움)과 일치. sportal.de 문자 중계만 3:0 연결자를 다브로프스키로 적음 → TM·freenet·miasanrot 세 곳 대 한 곳, 넣음(64 유지). SPOX 경기 기사(http://www.spox.com/de/sport/fussball/dfbpokal/saison-2012-2013/achtelfinale/bochum-1860/vfl--tsv-1860--spielbericht-bochum-wirft-die-loewen-aus-dem-pokal-und-steht-im-viertelfinale.html)는 "Maltritz traf dann aber noch zweimal aus kurzer Distanz per Kopf"만, rtvslo.si(https://www.rtvslo.si/sport/nogomet/dedic-zadel-bochum-z-visoko-zmago-v-cetrtfinale/298443)는 '코너 뒤 헤더'만 — 연결자 없음. TNT Sports·Eurosport 경기 페이지는 득점자·분(77·79)만. 30분 데디치 도움은 SPOX(고레츠카 헤더 연결)·rtvslo.si("Leon Goretzka je podal do Dedića")도 확인.
  - 2012-10-30 포칼 하벨제 30분 이아시빌리: SPOX 2라운드 정리 기사 '25미터 강슛', DFB 데이터센터 도움자 없음(분 46 표기는 오류) — 반박 아님, TM대로.
  - 2012-12-08 드레스덴 25분 다브로프스키: kopane.de 경기 기사 "In der 25. Spielminute legte Dabrowski zum 0:2 nach"(장면 없음), ESPN 문자 중계 세트피스 뒤 슈팅(도움자 없음) — 반박 아님, TM대로.
  - 나머지 5개(2012-11-18 산트하우젠·12-16 파더보른·2013-04-14 코트부스·04-19 장크트파울리, 2014-04-20 슈투트가르트 살러이)는 ESPN 문자 중계 'Assisted by Leon Goretzka'도 있음. 2014.8 전 합계 9개.
- 2014.8 이후 도움 55개 가운데 50개는 TM + ESPN keyEvent 도움자 고레츠카(그중 UEFA API 도움도 같은 것 9개, TM 유형 빈칸 플젠 포함), 5개는 위 쟁점(드로흐터젠·브레멘·바이에른전·도르트문트·우니온).
- 넣지 않은 다른 출처 단독: 2020-11-25 챔스 잘츠부르크 52분 코망 골(보완 조사 뒤 확정, 뺌 유지): ESPN keyEvent·문자 중계만 고레츠카 도움. TM 'Deflected shot on goal' 도움자 없음, UEFA API(raw/uefa_events.csv, 경기 2029423)는 코망 골·도움 행 없음. 장면: 고레츠카가 공을 빼앗아 코망에게 → 코망이 왼쪽에서 안으로 들어와 박스 가장자리 슈팅이 뵈버 맞고 크게 굴절. DFB 데이터센터(https://datencenter.dfb.de/en/data-center/champions-league/18385/group-a/2320118) 52분 'Maximilian Wöber' 자책골, bundesliga.com 문자 중계(https://www.bundesliga.com/en/bundesliga/news/bayern-munich-red-bull-salzburg-champions-league-live-line-ups-stats-lewandowski-13656) "a strike that takes a heavy deflection … it has now gone down as a Maximilian Wöber own goal", 90min.de(https://www.90min.de/posts/3-1-gegen-salzburg-fc-bayern-schon-sicher-gruppenerster) "sein Schuss von Wöber unhaltbar abgefälscht … Eigentor", 득점 목록 '2:0 Wöber (52., Eigentor)'. fcbayern.com 경기 보고(검색 결과 요약, 본문 403)도 52분 Wöber (OG). → 굴절·상대 자책골이라 도움 규칙상 제외. 넣으면 65도움. 참고: com.js 같은 경기 52분 코망 골 행은 독일 쪽 기록(자책골)과 다르나 UEFA·TM은 코망 골 — 다른 선수 자료라 고치지 않고 보고만.

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 441경기 코드, 나머지 69경기는 리그(L1·L2·GB1 → 리그), DFL-슈퍼컵 → 국내컵 결승, 컵·유럽 대회 12경기 경기별(build CUP_CODE: DFB-포칼 1·2라운드·16강 dc, 2012-13 8강 슈투트가르트 dk, 2017-18 준결승 프랑크푸르트 dsf, 챔스 조별 FCSB·2026-27 리그 단계 바이킹 clg, 유로파 조별 아스테라스·크라스노다르 elg, 리그컵 2026-27 4라운드 본머스 dc). UEFA 슈퍼컵 2020(세비야)은 lew.js 등 같은 경기 코드(결승 비중).
- 2025 클럽 월드컵: 보카(조별, 리그식)·플라멩구(16강 단판, 고레츠카 41분 골)·PSG(8강) — 같은 경기 김민재·무시알라 등 자료 코드.
- 합산 7행 7경기(EL 2016-17 묀헨글라트바흐 1·2차전, 아약스 2차전(연장), CL 2020-21 라치오 1차전, 2022-23 PSG 2차전, 2023-24 아스널 1차전, 2024-25 인테르 2차전). TM 차전 정보로 자동, 수동 합산 없음. 2020-21까지 원정 다득점.

## 상대 Elo
- 같은 경기 다른 선수 102, 기존 팀×시즌 26, 직접 라벨 12(man_goretzka.py). 통합표 차이(TABLE_DIFF) 0, 복사본 league_rank_apply 바뀌는 행 0, 다른 도구 이동량 0.
- 직접 라벨: 2. 분데스리가 2012-13 드레스덴 16위·파더보른 12위·1860 뮌헨 6위·잉골슈타트 13위·코트부스 8위·장크트파울리 10위(/18팀, elo/league_points_other.json 표 순서와 같음), 하벨제 `독일 4부 2012-13 2위/18팀 (Regionalliga Nord …)`(en.wiki 2012–13 Regionalliga 표 2위, 18팀 중 VfB 뤼베크·FC 오버노이란트 결과 무효 0경기), 잘츠부르크 `오스트리아 분데스리가 2016-17 1위/10팀`, BFC 디나모 `독일 4부 2017-18 4위/18팀 (Regionalliga Nordost …)`(en.wiki 2017–18 Regionalliga 표).
- 자동 매칭 오류 수정분 확인: 하벨제(자동 TSV Bützow 6부 → 직접 라벨), 드로흐터젠(같은 경기 lew.js 라벨 `독일 4부 2018-19 5위/18팀 (Regionalliga Nord …)` 사용 — 자동 표시 Dortmund II는 표 1 매칭 오류), PSG 2026-12-08(같은 경기 다른 선수 라벨 `리그1 2026-27 1위/18팀 (2026년 12월 15일 현재 순위)`, 자동 Saint-Étienne 오류), 맨유 2026-11-08 `프리미어리그 2026-27 19위/20팀 (2026년 12월 15일 현재 순위)`(같은 경기 자료). 1860 뮌헨(바이에른과 모호)·뉘른베르크·아틀레티코는 수동/기존 라벨.
- 코트부스 2019-20(2019-08-12 포칼, 골·도움): 같은 경기 그나브리·코망·레반도프스키 자료 라벨 `독일 4부 2019-20 3위/18팀 (Regionalliga Nordost …)` 그대로. league_points_other 표는 17팀(로트바이스 에르푸르트 2020년 1월 탈퇴, 결과 삭제 뒤 코로나 중단 시점 표) — 팀 수 18 vs 17 차이는 기존 자료 문제라 고치지 않음(정본 결정 필요 시 보고).
- 승점 표 map 필요(league_points_other.json, 정본 반영): `2. 분데스리가 2012-13` "SG Dynamo Dresden" → [0,15], "SC Paderborn 07" → [0,11], "TSV 1860 Munich" → [0,5], "FC Ingolstadt 04" → [0,12], "FC Energie Cottbus" → [0,7], "FC St. Pauli" → [0,9]; `오스트리아 분데스리가 2016-17` "Red Bull Salzburg" → [0,0]. `독일 4부 2012-13`(표는 레기오날리가 노르트오스트뿐)·`독일 4부 2017-18`(표는 레기오날리가 베스트뿐)에는 하벨제·BFC 디나모를 넣지 말 것(순위 곡선 값). map을 넣으면 그 행 값이 승점·득실 모형으로 바뀜(복사본 값은 순위 곡선).
- 감점 시즌: 상대 시즌 중 elo/penalty_seasons.json 해당 없음. 새 감점 시즌 후보 없음(하벨제 2012-13·코트부스 2019-20의 탈퇴 팀은 '시즌 중 퇴출' 제외 유형).

## 시즌 구분
- 기본 8월 1일. 2020년 8월(챔스 8강~결승 리스본: 바르셀로나 8-14, 리옹 8-19, PSG 8-23)은 공통 규칙대로 2019-20. 2025 클럽 월드컵(6-20·6-29·7-5)은 기본 규칙대로 2024-25(TM 시즌 표기 '2025', 김민재·무시알라 등 기존 바이에른 선수와 같음, build SEASON_OK). seasonOf 예외 추가 필요 없음.

## 우승·수상(en.wiki Honours)
- 우승: LG 18/19·19/20·20/21·21/22·22/23·24/25·25/26, DC 18/19·19/20·25/26, SC(DFL-슈퍼컵) 18/19·20/21·21/22·25/26, UCL 19/20, USC 20/21, CWC 20/21(키미히·무시알라 표기와 같음). 2020 DFL-슈퍼컵·2020-21 클럽 월드컵은 TM상 부상으로 출전 없음 — en.wiki가 우승으로 적어 넣음.
- 개인: XI 17/18·20/21 분데스리가 사무국, 20/21 VDV, 19/20 챔피언스리그 사무국.
- 넣지 않음: kicker 시즌 베스트 11 2020-21(기존 표기 없음), 컨페더레이션스컵 우승·실버 부트·브론즈 볼(대표팀), 올림픽 은메달·U-17 유로 준우승, 프리츠 발터 메달(유소년). 준우승 없음 목록.

## 다른 선수 파일과의 차이(고치지 않음)
- 날짜 차이 0. 같은 경기 Elo·lv·대회·합산 차이 0.
- 교차 점검 경고는 모두 ±2분 비교의 겉보기 차이: gna.js 2021-10-17 37분 골(앞 스코어 4-0, TM과 같음; mul.js 35분 그나브리 골 도움과 근처), kan.js 2024-11-22 90+5 골(앞 스코어 2-0, TM과 같음), oli.js 2026-04-11 54분 골(고레츠카 53분 골 바로 뒤, 고레츠카 도움). 실제 불일치 없음.
- 뺀 도움에 해당하는 동료 골 행(lew.js 2018-12-08·2020-01-19·2020-05-17·2020-06-20·2021-03-17, mus.js 2020-10-24, kan.js 2024-02-03, adv.js 2020-05-30)은 다른 선수 자료라 그대로.

## 사용자 확인 필요
1. 빗맞은 슈팅이 동료에게 간 2개(2018-02-10 디산토, 2019-04-24 뮐러) 넣음. 둘 다 빼면 62도움.
2. (보완 뒤 해소) 2012-12-19 1860 뮌헨 78분 말트리츠 골 도움: TM·freenet·miasanrot 관전 문자 중계 세 곳이 고레츠카 연결, sportal만 다브로프스키 → 넣음 확정. 빼면 63도움.
3. 2024-02-03 케인 골(골키퍼가 놓친 크로스) 뺌. 넣으면 65도움.
4. (보완 뒤 해소) 2020-11-25 잘츠부르크 52분 골: 크게 굴절, DFB 데이터센터·bundesliga.com·90min.de는 뵈버 자책골 → 뺌 확정. 넣으면 65도움.
5. 하벨제 라벨 팀 수 18(탈퇴 2팀 포함) / 코트부스 2019-20 기존 라벨 18팀 대 표 17팀.
