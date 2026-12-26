# 마이클 브래들리 (Michael Bradley) 판정 기록

- Transfermarkt 30593(API /player/30593: 1987-07-31 프린스턴, 중앙 MF, 보조 수비형·공격형 MF → POS_SUB `["DM","AM"]`; tools/tm_positions.json에는 없음), ESPN 41952.
- 접두어 **MBD**(src/data·players/*에 mbd.js 없음, index.html에 MBD_ 없음), 프리셋 **`mbradley`**(없음 확인), 화면 이름 **'마이클 브래들리'**, CM, 국기 US, **은퇴**(2023-10-17 발표, 마지막 공식 경기 2023-10-21 MLS 토론토 홈 올랜도 0-2, 선발 80분).
- 결과: **579경기 53골(PK 2) 39도움 48,108분**. 골·도움 기록 92행, 두 경기 합산 7행(6경기).
  | 클럽 | 기간(경기) | 경기·골·도움 | 분 |
  |---|---|---|---|
  | 메트로스타스 | 2005 | 32·1·1 | 2,808 |
  | 헤이렌베인 | 2006~2008 | 72·19·9 | 4,765 |
  | 묀헨글라트바흐 | 2008~2011 | 81·11·4 | 6,738 |
  | 애스턴 빌라 | 2011 | 4·0·0 | 100 |
  | 키에보 | 2011~2012 | 36·1·1 | 3,044 |
  | 로마 | 2012~2013 | 46·2·2 | 3,238 |
  | 토론토 FC | 2014~2023 | 308·19·22 | 27,415 |
- 빌드: `python3 players/mbradley/build_mbradley.py` (스크래치: `SOC_ROOT=<복사본> … --out <복사본>/src/data`). 미켈 build를 고친 것. 직접 라벨 `man_mbradley.py`(5행), 설명 `note_mbradley.py`.
  - **주의**: 정본에 넣을 mbd.js는 8절 league_points map 1줄(MLS 2021 D.C. United)을 넣은 elo로 만들어야 한다. map 없이 만들면 2021-07-03 D.C. 유나이티드 원정 도움 1행이 순위 곡선 값 1516, map 있으면 1541. (도움 재확인 뒤 정본 elo로 다시 만든 지금 players/mbradley/mbd.js는 이 행이 **1516** — 정본 반영 때 map 넣고 다시 빌드.)
- 클럽 키(모두 새 키): nymbr → heembr → bmgmbr → avlmbr → chvmbr → rommbr → tormbr. 경계 2006-01-01 / 2008-07-01 / 2011-01-31 / 2011-07-01 / 2012-07-01 / 2014-01-01. TM 클럽 id와 모든 경기 일치(빌드 확인).
- 시즌: **nymbr·tormbr 달력 연도**(integration.json calendar). 그 밖 8월 1일. TM 시즌 표기와 모든 경기 일치(예외: 북중미 챔스 TM 17/18 표기 → 토론토 달력 연도, 2020 캐나디안 챔피언십 결승 2022-06-04 TM 2020 → 2022).

## 1. 범위
- TM performance-game 시니어 클럽 공식 경기 579 그대로(추가 0, 제외 0). 애스턴 빌라 2군 1경기·메트로스타스 2004(출전 0) 제외. en.wiki 통산표 클럽별 합 579 = TM(합계 행 581은 위키 산술 오류).
- ESPN 명단 없는 30경기: 10경기는 위키 상자·라인업·기사·구단 리포트로 확인, 20경기(PONL 9 중 8·CAN 9·UEFA 조별 3 등)는 TM 단일 — TM 출전 선례대로 넣음.
- 2007-09-26 KNVB컵 아르곤 원정: ESPN 명단에 브래들리 없음, 그러나 nl.wiki 대회 경기표·VI 기사가 52분 골 → 출전.

## 2. 출전 분
- TM playedMinutes 대 교체·퇴장 계산 불일치 0.
- **고친 1경기**: 2019-09-25 캐나디안 챔피언십 결승 2차전 몬트리올 1-0(합계 1-1, 승부차기 1-3): MLS 리포트 "push the match to penalty kicks", en.wiki 결승·대회 문서에 aet 표기 없음, docs "캐나디안 챔피언십은 연장 없음" → **90**(TM 120).
- 그대로: 2014-05-14 CAN 준결승 2차전 밴쿠버 원정 **120**(en.wiki aet, fansided 기사 연장 2피리어드·승부차기, 브래들리 100·105분 장면) — **docs 427줄 '캐나디안 챔피언십은 연장 없음'과 다름**(2014 대회는 연장 있었음, jdf.js 같은 대결 tie도 연장 1). 2018-04-25 CCL 결승 2차전 90(ESPN 기간 1·2·5). 2022-06-04·2022-07-26 CAN 결승 90(승부차기).
- 교체 분 차이(다수 출처 없음 → TM): 2007-02-18 트벤테 투입 TM 63/ESPN 53, 2006-09-28 세투발 TM 73/ESPN 75, 2008-04-20 엑셀시오르 TM 64분 교체/ESPN 교체 표기 없음, 2008-09-20 헤르타 선발 여부(TM 선발 65분 교체, ESPN 65분 교체지만 비선발 표기 — 분 같음).

## 3. 골 (53, PK 2)
- 53골 모두 두 번째 출처(ESPN keyEvent 50, 나머지 3: 2007-09-26 아르곤(nl.wiki+VI, ESPN은 비렌스), 2014-05-07 밴쿠버(en.wiki 상자+AP, jdf.js 데포 도움과 같음), 2022-05-24 HFX(en.wiki 상자)).
- 2015-08-08 캔자스시티 22분: TM은 브래들리 골(1-0)을 같은 분 페일하버 PK 뒤에 적고 골 뒤 스코어가 어긋남 → ESPN 해설 "Toronto FC 1, Sporting Kansas City 1"대로 PK(0-1) 뒤 동점골, **골 전 0-1**(빌드 EV_ORDER).
- 2010-12-04 하노버 직접 프리킥: TM 19분/ESPN 17분, 골 전 0-0 같음 → TM 19.
- 2007-09-15 엑셀시오르 54분 골(ESPN 53분), 같은 경기 39·45분 도움 득점자(술레이마니·시본) TM = ESPN keyEvent 득점자.
- 본인 자책골 1(2008-11-29 코트부스 17분) 골 아님.

## 4. 도움 (TM 40 → 38, + TM 밖 1 = 39)
- 뺀 2: PK 유도 2(2013-01-20 인테르 토티 PK — tot.js 같은 골과 충돌 없음, 2018-09-29 뉴잉글랜드 바스케스 PK).
- **재확인(다른 기사 대조) 3건**:
  - **2014-09-21 치바스 USA 54분 질베르투 → 넣음**(처음엔 뺌). TM(Pass) + 토론토 FC 공식 기사 https://torontofc.ca/news/tfc-routs-chivas-usa-bmo-field "Michael Bradley setting up Gilberto for TFC's third goal" + theScore(STATS 경기 요약) https://www.thescore.com/mls/news/584529 "Toronto made it 3-0 from another corner kick in the 54th as Bradley redirected a low cross through traffic to the back post for an unmarked Gilberto to apply the final touch" + MLS 리포트 https://www.mlssoccer.com/competitions/mls-regular-season/news/toronto-fc-3-chivas-usa-0-mls-match-recap (러비츠 [코너킥]을 브래들리가 캘드웰 쪽으로 플릭, 캘드웰이 흘려 질베르투 탭인) + 토론토 FC 경기 리포트 https://www.torontofc.ca/news/match-recap-tfc-3-chv-0 (같은 서술). Globe and Mail https://www.theglobeandmail.com/sports/soccer/toronto-fc-snaps-six-game-winless-streak-with-easy-win-over-chivas/article20714363/ "The ball somehow evaded every Chivas defender en route to Gilberto"(브래들리가 그 코너킥의 'playmaker') — 수비수에 막힌 리바운드가 아니라 의도한 방향 전환(패스). ESPN(Opta) 'Attempt blocked. Michael Bradley … is blocked'·도움 없음과 다르지만 출처 넷이 패스로 서술. 참고: Chivas 구단 보도자료(oursportscentral) "cleaned up a low corner kick … that was redirected"(도움자 안 적음), AP(CBS·SI)는 장면 서술 없음.
  - **2009-02-21 하노버 43분 마린 → 넣지 않음**(그대로). TM 'Solo run'·도움 없음, SPOX https://www.spox.com/fussball/news/Gladbach-schlaegt-hannover-dank-traumtoren-und-neuville/250534 "erhöhte sieben Minuten später nach einem schönen Solo auf 2:0", DFB 데이터센터 https://datencenter.dfb.de/datencenter/bundesliga/2008-2009/21-spieltag/borussia-moenchengladbach-hannover-96-10687 도움 없음, 96koelsch.de 경기 기사에 브래들리 언급 없음. kicker 분석 페이지는 내용을 읽지 못함. ESPN(와 그것을 옮긴 statmuse) 외에 브래들리 도움 출처 없음.
  - **2013-02-24 아탈란타 원정 71분 토로시디스 → 넣음**(처음엔 넣지 않음, `ADD_A`). TM은 이 골 도움을 페로타(Cross)로 적음. ESPN keyEvent·해설 'Assisted by Michael Bradley with a through ball' + calciopro.com 평점 https://www.calciopro.com/serie-a-20122013-2/le-pagelle-di-atalanta-roma-2-3/ (브래들리 6: "in particolare quando serve a Torosidis la palla del definitivo 3-2", 페로타 6 "Dona vivacità al centrocampo" — 도움 언급 없음) + calcioblog.it 하이라이트 http://www.calcioblog.it/post/138733/atalanta-roma-2-3-highlights-serie-a-video-gol-livaja-marquinho-pjanic-torosidis "colpo di testa da posizione defilata che sorprende Consigli sull'assist pregevole di Bradley" — ESPN 외 두 곳 확인. 도움자 안 적은 기사: asromaultras.org 경기 기록("Il Greco in realtà voleva fare la sponda al centro"), calcioblog 경기 결과 기사, tportal.hr, Fox Sports. 분은 TM·ESPN keyEvent 71분(ESPN 해설·일부 기사 70·73분), 골 전 2-2. Gazzetta·Corriere dello Sport·AS Roma 공식 경기 기사는 찾지 못함, romatoday.it·siamolaroma.it는 403.
- 2014.8 전 TM 단독(선례대로 넣음) 10: 2005-09-17 뉴잉글랜드 매기, 헤이렌베인 9(2006-12-23·2007-04-29 닐손, 2007-09-15 술레이마니·시본, 2008-01-19·01-23 술레이마니, 2008-02-02 자위버룬, 2008-04-13 프라니치, 2008-05-12 PONL NAC 시본). 반박 자료 없음.
- 2014.8 전 ESPN 해설 확인 6(2009-12-04 바이에른 브라우어르스, 2010-10-17 호펜하임 이드리수, 2010-11-20 마인츠 로이스(reu.js 같음), 2010-12-17 함부르크 데 카마르구, 2011-09-25 제노아 펠리시에르, 2012-08-26 카타니아 로페스).
- 2014.8 이후 22: TM + ESPN keyEvent/해설 17, TM + 구단·MLS 기사·경기 요약(2014-09-21 질베르투, 위 재확인), TM + 기사(2017-06-27 지오빈코), TM + 캐나다 축구협회 타임라인(2018-08-15 리케츠), TM + 구단 리포트(2021-09-22 오켈로), **2021-06-23 내슈빌 81분 멀린스**(TM + MLS 공식 리포트 "headed home a Michael Bradley corner"; ESPN은 득점자 오켈로·도움 멀린스, 브래들리는 막힌 멀린스 헤더의 크로스 — 저장소에 이 경기 다른 선수 자료 없음) → 넣음.
- **넣지 않음**(TM 도움 없음, ESPN 단일): 2009-02-21 하노버 43분 마린 골(mrn.js 같은 골 행은 도움자 기록 없음, 위 재확인). 2013-02-24 아탈란타 토로시디스 골은 재확인 뒤 넣음(위).
- 2010-03-13 볼프스부르크 49분 제코 PK: TM passive(Handball (opponent)) = 브래들리 핸드볼로 내준 PK, 상대 골.
- 같은 경기 다른 선수 자료 대조: 브래들리 도움→타인 골(brd 2023-03-04, ins 2022-08-06, reu 2010-11-20) 같음, 타인 도움→브래들리 골(brd·ins 2022-07-23, jdf 2014-05-07, mrn 2009-02-14·03-14, reu 2010-09-25) 같음.

## 5. 상대 Elo
- 92행: 같은 경기 다른 선수 자료 17, 같은 팀×시즌 기존 값 70, 직접 라벨 5(`man_mbradley.py`):
  - `MLS 2005 2위/12팀`(뉴잉글랜드, en.wiki 2005 MLS 표 — 승점 표 없음, 순위 곡선).
  - `네덜란드 3부 2007-08 2위/14팀 (Hoofdklasse (Sunday) Hoofdklasse A, 리그 수준 추정)`(아르곤, en.wiki 2007–08 Hoofdklasse 일요일 A조 2위 48점). 승점 표 `네덜란드 3부 2007-08`은 있으나 토요일 B/C·일요일 B/C 두 표만 있고 일요일 A조가 없어 map 불가 → 순위 곡선 864.
  - `MLS 2021 16위/27팀`(D.C. 유나이티드, en.wiki 전체 16위, 승점 표 16번째 행 → map 필요).
  - `캐나다 1부 2021 4위/8팀 (Canadian Premier League)`(요크 유나이티드, TM 현재 이름 Inter Toronto FC), `캐나다 1부 2022 7위/8팀 (Canadian Premier League)`(HFX). 승점 표 없음, 1189·1129.
- 헬싱보리 2007: 기존 라벨 `스웨덴 1부 2007 8위/14팀 (추정, …)` 1415 그대로.
- 감점 시즌: 2012-04-07 카타니아 `세리에A 2011-12 12위 (감점 전 순위)` 기존 라벨 그대로(공식 11위). 새 감점 시즌 없음. TABLE_DIFF 0.

## 6. 대회 코드
- 271경기는 같은 경기 다른 선수 자료 코드(여러 값 0, 직접 규칙과 모두 같음). 나머지 308: 리그(MLS·에레디비시·PONL·분데스리가·세리에A) + 규칙(_cup):
  - MLS is Back 2020 조별 3 lg, 32강 NYCFC dc(나니 선례). KNVB컵·DFB-포칼(16강까지)·FA컵 dc. 코파 이탈리아 2012-01-25 시에나 = 8강 dk(같은 주 다른 8강 자료 dk).
  - UEFA컵 2006-07 1라운드 세투발 elq, 조별 elg. MLS 플레이오프 컨퍼런스 결승 mlpsf, MLS컵 mlpf, 그 앞 mlp(2019 단판 라운드 포함).
  - 캐나디안 챔피언십: 2021·2022 8강 dk, 준결승 dsf, 결승 df(2020 대회 결승 2022-06-04 포함). 북중미 챔스 16강 ccc·8강 ccck·준결승 cccsf·결승 cccf. 캄페오네스컵 df.
- 두 경기 합산 7행: 헬싱보리 1차전 2행 [1,1,0,0,1,1], PONL NAC 2차전 [2,0,2,0,1,1](1차전 홈 2-0), CAN 2014 준결승 1차전 [1,1,0,0,1,1](jdf.js와 같음), MLS 2016 동부 결승 1차전 [1,0,0,0,1,1], CAN 2017 결승 2차전 [2,1,1,1,1,0], CAN 2018 결승 2차전 [2,1,2,2,1,0].

## 7. 날짜
- 고친 3: 2015 MLS 넉아웃 몬트리올 원정 10-30 → **10-29**(ESPN 23:00Z, en.wiki, MLS URL), 2017 CAN 결승 1차전 6-19 → **6-21**, 2차전 6-26 → **6-27**(en.wiki 결승 상자, 기사, MLS URL).
- 다른 선수 파일과 차이(고치지 않음): **dro.js** 2015 넉아웃 같은 경기 2015-10-30(M·E 1행), **roo.js** 2019-05-15 토론토-D.C. 경기를 2019-05-16(M 1행만, E 없음). 둘 다 같은 시즌이라 고쳐도 SOC 변화 0(날짜 표시만).

## 8. 사용자 확인 항목
1. 2019-09-25 CAN 결승 2차전 90분(TM 120) — 연장 없음 판단. 120이면 출전 분 +30(SOC 영향 없음, SOC/90만).
2. 2014-05-14 CAN 준결승 2차전 연장 120분 — docs 서술 '캐나디안 챔피언십 연장 없음'에 2014 예외를 적을지.
3. 2014-09-21 치바스 질베르투 골 도움 — 다른 기사 재확인 뒤 넣음(4절).
4. 2021-06-23 내슈빌 멀린스 골 도움(ESPN 득점자 오켈로) — 넣음.
5. ESPN 단독 도움 2 — 재확인 뒤 2009-02-21 마린 뺌, 2013-02-24 토로시디스 넣음(TM 도움자 페로타와 다름, 4절).
6. 2016 캐나디안 챔피언십 우승(대회 출전 0) — 우승 목록에 넣음.

## 9. 정본에 반영할 것
- elo/league_points_other.json `MLS 2021` map에 `"D.C. United": [0, 15]`.
- (선택) `네덜란드 3부 2007-08` 표에 일요일 호프트클라서 A조(en.wiki 2007–08 Hoofdklasse) 추가 시 map `"SV Argon Mijdrecht"`.
- final_scores: `mbradley:MBD:30593`. TM 스코어 주의: 승부차기 경기 TM final은 승부차기 포함(2010-10-27 레버쿠젠 6-5, 2014-05-14 밴쿠버 5-3(실제 1-2 연장), 2016-12-10 MLS컵 4-5(0-0), 2018-04-25 CCL 4-5(2-1), 2019-09-25 2-3(1-0), 2022-06-04 6-5(1-1), 2022-07-26 4-6(1-1)) — 골·도움 행 있는 경기 아님.
- 클럽 색: integration.json colors(기존 같은 클럽 키 색 그대로).
- seasonOf: calendar nymbr·tormbr(add_players.py가 넣음).
- docs 427줄: 캐나디안 챔피언십 2014 대회는 연장 있음.
