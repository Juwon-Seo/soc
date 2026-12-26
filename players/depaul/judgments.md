# 로드리고 데 폴 판정 기록

- 프리셋 `depaul`, 접두어 `RDP`(rdp.js — src/data·final_scores_specs 접두어와 겹치지 않음, `dep.js`는 멤피스 데파이), TM 255901, ESPN 174466. CM(보조 AM·RM — TM API player/255901: 주 Central Midfield, 보조 Attacking Midfield·Right Midfield; tools/tm_positions.json에는 없음), 아르헨티나(AR), **현역**(마지막 공식 경기 2026-11-27 MLS 플레이오프 콜럼버스 원정 0-1 풀타임).
- 결과: 547경기 66골(PK 10) 87도움, 출전 38,615분. 기록 행 153(골 66·도움 87), 두 경기 합산 3행 3경기. (보완 조사 뒤에도 합계 같음: 도움 2개 빼고 2개 넣음)
- 클럽별(경기·골·도움·분): 라싱 2013~2014 57·6·5·4,288 / 발렌시아 44·2·4·1,742 / 라싱 2016 15·1·2·789 / 우디네세 184·34·35·14,534 / 아틀레티코 187·14·25·12,032 / 인터 마이애미 60·9·16·5,230.
- 클럽 키: racrdp(라싱, ~2014-07-01 그리고 2016-02-01~2016-07-01, 같은 키) · valrdp(~2016-02-01) · udirdp(~2021-07-01) · atmrdp(~2025-07-01) · miardp.

## 범위
- TM performance-game 1군 공식 경기 547경기 전부. 추가 0·제외 0. en.wiki Career statistics(2026-11-27까지)와 시즌·대회별 경기·골 일치.
- 경기 단위 두 번째 명단 출처 544경기(ESPN·UEFA). 없음 3: 2013-08-28 수다메리카나 라누스 원정(La Gaceta 기사: 선발, 후반 14분 교체 = 59분, TM 58분 → TM대로), 2016-05-25 코파 아르헨티나 힘나시아 이 티로(Vavel: 후반 15분 투입, TM과 같음), 2017-08-12 코파 이탈리아 프로시노네(TM 선발 90분; 보완 조사에서 Tutto Udinese·Mondo Udinese 문자 중계 선발 명단·교체 목록에 데 폴 교체 없음 확인).
- 출전 분은 TM 그대로(교체·퇴장 계산 차이 0). 출처 간 분 차이(2013-05-26·06-09, 2015-12-13 교체 시각, 2013-08-18 선발 여부)는 TM 기본 규칙대로. 이 경기들은 다른 선수 자료에 데 폴 출전 분이 없어 맞출 값 없음.

## 날짜(현지 날짜)
- 2013-10-29 → **2013-10-28** 올림포 원정(이니시알 13라운드): es.wiki 결과표·ESPN 20:10 ART(=23:10Z 10-28), Diario de Cuyo·Infobae '13라운드를 마감한 바이아블랑카 1-0'. Infobae URL 날짜(10-27)는 기사 날짜가 아닌 것으로 봄.
- 2013-11-03 → **2013-11-02** 힘나시아 LP 원정(14라운드): es.wiki·ESPN 20:20, Perfil 442 기사 URL 2013-11-02.
- 2026-03-10 → **2026-03-11** CCL 16강 1차전 내슈빌 원정: ESPN 2026-03-11 23:30Z(중부 18:30 = 3월 11일), en.wiki 시즌 상자 March 11, 저장소 mes.js 같은 날. TM 날짜(03-10 23:30Z)만 하루 앞.
- 2015-04 그라나다·라요, 2018-03-17 사수올로: TM=ESPN(en.wiki 시즌 상자만 하루 다름) → TM대로, ota.js·pol.js와 같음.
- 다른 선수 파일과 차이: brb.js·duf.js의 라싱-아르세날 경기 2013-08-24 — 데 폴 자료는 2013-08-23(금 20:10 ART, es.wiki·TM). 그쪽이 UTC 날짜로 보임(고치지 않음, 보고).

## 골
- 66골 모두 TM. 65골은 ESPN·UEFA·en.wiki 상자·동료 자료로 분 일치. PK 10(모두 우디네세).
- 2014-03-29 라파엘라 원정: TM 53분·알베르텐고 골 뒤(골 전 0-1) → **51분·선제골(골 전 0-0)**. ESPN 51분 첫 골, Télam 계열(minutouno 등) '데 폴 후반 5분, 알베르텐고 후반 7분, 바스티아 후반 14분'. 기사 다수 쪽(EV_PATCH).

## 도움 (TM 91 → 87)
- 2014.8 전 라싱 TM 단독 3개 중 2개는 선례대로 넣음(뉴웰스전은 보완 조사에서 뺌 — 아래 보완 조사 1): 2013-04-28 뉴웰스 47분 비에토(**당초 쟁점**: Diario de Cuyo는 61분 3-3 골을 '데 폴·캄포라 왼쪽 플레이 뒤 캄포라 패스'로 묘사, 47분 골 도움자를 적은 다른 출처 없음 — TM이 골을 잘못 짝지었을 수 있음), 2013-08-14 수다메리카나 라누스 64분 비올라, 2013-11-02 힘나시아 36분 캄피(Perfil 기사는 도움자 언급 없음).
- 2014.8 뒤 TM + ESPN keyEvent 도움자(또는 UEFA) 일치 75개 넣음(로마 2020-07-02 12분 'Shot on goal' 1개는 따로 — 보완 조사 4).
- TM 단독 → 기사 장면 확인해 넣음 4: 2016-08-13 스페치아 89분 사파타(Football Italia '사파타가 데 폴의 도움을 머리로'), 2019-08-18 쥐트티롤 50분 라사냐(calciomercato.com 기록표 '도움 후반 5분 데 폴' + LiveSoccerTV), 2020-10-25 피오렌티나 43분 오카카(Corriere dello Sport '데 폴의 오른쪽 돌파 뒤 43분 오카카' + Sky Sport '굴절의 도움을 받은 데 폴의 패스를 오카카가 머리로' — 보완 조사에서 상대 굴절로 확인해 뺌, 아래 보완 조사 2), 2021-10-28 레반테 76분 쿠냐(아틀레티코 구단 기사 '데 폴의 패스를 받아' + Fox Sports 기록).
- TM 밖 추가 2: 2016-05-25 힘나시아 이 티로 90+2 리산드로 로페스(Diario de Cuyo '데 폴의 도움', Diario Jornada·Perfil 442 같은 장면; TM 도움자 빈칸), 2018-09-30 볼로냐 32분 푸세토(ESPN keyEvent·해설 'Assisted by Rodrigo de Paul' + blitzquotidiano '데 폴이 오른쪽에서 반대쪽 푸세토의 침투를 보고 보냄'; TM 도움자 빈칸).
- 뺀 것 6: 2025-09-24 NYCFC 83분 수아레스 PK(PK 유도), 2020-07-02 로마 12분 라사냐(TM 'Shot on goal' — ESPN은 도움이지만 Sky Sport '데 폴의 의도하지 않은(운 좋은) 도움' = 슈팅이 이어진 것), 2025-03-12 레알 1분 갤러거(UEFA·ESPN 없음, 기사: 데 폴 낮은 크로스를 G. 시메오네(또는 알바레스)가 건드린 뒤 갤러거), 2017-03-12 페스카라 51분 얀크토(ESPN은 할프레드손 도움, 기사 없음), 2017-08-12 프로시노네 72분 얀크토(Sporting Life·Sports Mole 득점자만), 2020-10-28 비첸차 64분 푸세토(Sporting Life·Eurosport 득점자만).
- 넣지 않은 후보: 2018-09-26 라치오 80분 바델리 자책골(상대 자책골 유도), ESPN 선수 통계에만 있는 4경기(2013-03-09·2013-05-11·2024-11-30·2024-12-08, 경기 기록·해설에 장면 없음). 2021-05-02 유벤투스 83분 호날두 PK(데 폴 핸드볼 유발, 상대 골).

## 대회·합산
- 대회 코드는 같은 경기 다른 선수 자료(466경기) 우선, 없는 81경기 중 리그 밖 10경기는 cup_depaul.py(수다메리카나 2013 라누스 csa, 리베르타도레스 2016 볼리바르 lib 조별, 코파 델 레이·코파 이탈리아·코파 아르헨티나 초반 라운드 dc).
- 합산 3: 2013 수다메리카나 라누스 홈 1차전(원정 다득점 있고 연장 없음), 2014-15 코파 델 레이 32강 라요 원정 1차전(원정 다득점·연장), 2023-24 챔스 8강 도르트문트 홈 1차전(TM 차전 정보).
- 리그스컵 조별(lcg)은 메시·수아레스 자료처럼 단판(ko 1). **csm.js 2026-08-08 몬테레이 도움 행은 ko 0**(카세미루 설명은 '리그스컵 조별은 단판'이라 csm 쪽 행이 설명과 어긋남) — 데 폴은 1로 둠, 보고.

## 상대 Elo (같은 경기 다른 선수 70, 기존 팀×시즌 74, 직접 라벨 9)
- 라싱 시기 아르헨티나 상대는 통합표의 단계별 시즌 표기만 봄(피날 2013 = '2012-13', 이니시알 2013 = '2013', 피날 2014 = '2014/Torneo Final'·'2014' 중 '피날 2014' 라벨, 2016). '2013-14'로 찾으면 잉글랜드 Arsenal FC 등과 섞이고, '2014'는 트란시시온 2014(8~12월) 값이 섞여 2014-04-01 에스투디안테스가 트란시시온 6위로 잡혔던 것을 막음.
- 직접 라벨(man_depaul.py, 순위는 en.wiki 시즌 순위표 = league_points_other 표):
  - 2013-03-09 산마르틴 SJ `아르헨티나 1부 2012-13 피날 9위/20팀 (Torneo Final 2013 최종 순위)` 1712
  - 2013-08-14 라누스(수다메리카나, 이니시알 2013 개막 8.2 뒤) `아르헨티나 1부 이니시알 2013 2위/20팀` 1753
  - 2013-11-24 리버 `아르헨티나 1부 이니시알 2013 17위/20팀` 1668
  - 2014-03-29 라파엘라 `아르헨티나 1부 피날 2014 16위/20팀 (Torneo Final 2014)` 1647
  - 2014-04-01 에스투디안테스 `아르헨티나 1부 피날 2014 3위/20팀 (Torneo Final 2014)` 1741
  - 2016-02-24 볼리바르 `볼리비아 1부 2015-16 5위/12팀 (Liga de Fútbol Profesional Boliviano, 연간 합산 순위)` 1462 — 같은 대회 tvz.js(2016-04-07) 라벨 그대로. 경기 날짜엔 2015-16 클라우수라 진행 중이나 저장소에 연간 합산 표만 있음.
  - 2016-05-25 힘나시아 이 티로 `아르헨티나 3부 2016 15위/25팀 (Torneo Federal A 전체 순위, 1단계 D조 3위/5팀, 리그 수준 추정)` 1235 — en.wiki 2016 Torneo Federal A(2.7~6.26).
  - 2019-08-18 쥐트티롤 `이탈리아 3부 2019-20 4위/20팀 (Serie C Girone B, 리그 수준 추정)` 1174 — calcioefinanza·en.wiki B조 표(코로나로 6.8 종료). league_points_other '이탈리아 3부 2019-20'엔 A조 표만 있어 map 못 넣음(순위 곡선 값).
  - 2026-04-11 레드불 뉴욕 `MLS 2026 22위/30팀 (Major League Soccer, 정규리그 최종 순위)` 1523.
- 감점 시즌: 키에보 2018-19(−3)는 elo/penalty_seasons.json에 없음. 감점 전 승점 20도 19위 프로시노네(25)보다 낮아 20위 그대로 → 라벨 변화 없음. 콜론 이니시알 2013(−6)은 데 폴 골·도움 상대가 아님.

## 시즌 구분
- 라싱 2013~2014·발렌시아·우디네세·아틀레티코 8월 1일(2020-08-02 사수올로는 저장소 공통 '2020년 8월 = 2019-20'). 인터 마이애미 달력 연도(add_players calendar). 라싱 2016 임대 복귀는 달력 연도 — 밀리토 racml(2014~2016) 관례. 같은 키라 index.html 손 수정: `||club==="miardp")return String(y);` → `||club==="miardp"||(club==="racrdp"&&y>=2016))return String(y);`.

## 우승·수상 (TM 업적 API 경로 없음 — tmapi-alpha player/255901/achievements 404, 위키 3종 기준)
- o: MLS컵 "24/25 마이애미"(2025), 캄페오네스컵 "25/26 마이애미"(2026) — 메시·수아레스·카세미루 hon 표기 관례.
- 넣지 않음: 리그스컵 2025 준우승, MLS 동부 콘퍼런스(플레이오프), 대표팀 우승, 코파 아메리카 베스트 팀·IFFHS, 라리가 TOTS(EA 게임 이벤트), MLS 올스타, 구단 이달의 선수.

## 사용자 확인 필요 (보완 조사 뒤)
1. 2020-07-02 로마 12분 라사냐(빗맞은 슈팅이 곧바로 동료에게, TM 'Shot on goal') — 같은 팀 선수가 이어받은 슈팅 규칙으로 넣음. 빼면 도움 86.
2. 2016-05-25·2018-09-30 TM 밖 도움 2개 — 독립 출처 2곳 이상 확인해 넣음. 빼면 85.

## 보완 조사 (근거 보강, 2026-12-22)
1. **2013-04-28 뉴웰스 47분 비에토 도움 → 뺌.** Diario de Cuyo 두 기사(https://www.diariodecuyo.com.ar/noticias/en-un-partidazo-newells-vencio-a-racing-4-a-3-753468.html 'al minuto y medio empató con una gran jugada de Iván Pillud por la derecha', https://www.diariodecuyo.com.ar/noticias/newells-gano-sobre-la-hora-754239.html 'jugada de Pillud para una gran definición de Vietto'), Río Negro(https://www.rionegro.com.ar/newell-s-hecho-una-fiera-FRRN_1152202/ 'Vietto, en una gran jugada por derecha, le ganó al fondo'), Página12(도움자 없음). 2-2 골은 피유드(또는 비에토 개인 돌파) 쪽. 61분 3-3 골은 Diario de Cuyo가 '데 폴과 캄포라의 왼쪽 플레이, 캄포라가 비에토에게'로 적음 — 마지막 패스는 캄포라(TM도 캄포라 도움)라 데 폴 도움 아님. TM이 데 폴을 2-2 골에 잘못 붙인 것으로 판단. (TM은 45분 골 도움자를 알레한드로 가르시아로 적지만 기사들은 하인체 실수 뒤 비에토 — 데 폴과 무관해 손대지 않음.)
2. **2020-10-25 피오렌티나 43분 오카카 도움 → 뺌(상대 굴절).** Corriere dello Sport 문자 중계(https://www.corrieredellosport.it/live/partita/fiorentina-udinese-2137405) 43분 'Traversone basso di de Paul, Caceres devia il pallone che diventa buono per Okaka', Sky Sport(https://sport.sky.it/calcio/serie-a/2020/10/25/fiorentina-udinese-risultato-gol) 'favorito da una deviazione, raccoglie il passaggio di De Paul'. 저장소 규칙(v1.113·v1.116·v1.309·v1.311): 상대·골대·골키퍼에 맞은 굴절·리바운드는 도움 아님(같은 팀 선수가 방향만 바꾼 것은 도움). 상대 수비 카세레스가 건드린 크로스라 굴절로 뺌.
3. **TM 밖 도움 2개 → 유지(근거 보강).**
   - 2016-05-25 힘나시아 이 티로 90+2 로페스: Diario de Cuyo 기사는 'Redacción Diario de Cuyo' 자체 기사('La asistencia de Rodrigo De Paul y la exquisita resolución de Lisandro López'), 442 Perfil 기사(http://442.perfil.com/2016-05-25-448549-racing-le-gano-a-gimnasia-y-tiro-de-salta-por-la-copa)는 DyN 통신문('a los 46', tras una destacada habilitación de Rodrigo De Paul ... picó la pelota') — 문장이 달라 서로 베낀 것 아님(독립 2곳). Diario Jornada는 403으로 열지 못해 통신문 여부 확인 못 함. La Nación 기사는 득점자만.
   - 2018-09-30 볼로냐 32분 푸세토: Sky Sport(https://sport.sky.it/calcio/serie-a/2018/09/30/bologna-udinese-risultato-gol) 'Al 32' de Paul taglia benissimo per Pussetto con un cambio di campo', il Resto del Carlino(https://www.ilrestodelcarlino.it/bologna/bologna-udinese-a7568c2a) 'Al 33' Pussetto servito da un bel lancio di De Paul', Foot Mercato 경기 기록 '32' (PD R. De Paul) I. Pussetto' + 기존 ESPN·blitzquotidiano.
4. **2020-07-02 로마 12분 라사냐 → 넣음(같은 팀 선수가 이어받은 슈팅).** Corriere dello Sport(https://www.corrieredellosport.it/news/calcio/serie-a/2020/07/02-71362107/roma-udinese_0-2_lasagna_e_nestorovski_fonseca_affonda) 'Prima scatta sulla sinistra, poi crossa in mezzo all'area per De Paul e infine sfrutta il tiro sbagliato dell'argentino', 우디네세 구단(https://www.udinese.it/news/squadra/roma-udinese-0-2) 'L'argentino non colpisce benissimo ma ne scaturisce un assist per lo stesso Lasagna'(두 걸음 앞에서 미란테를 넘김), Sky '의도하지 않은 도움', ESPN 도움. 상대·골키퍼·골대 접촉 언급 없음 → v1.311 결정(슈팅이라도 상대·골대·골키퍼에 맞지 않고 같은 팀 선수가 이어받은 골은 도움)에 해당. **사용자 확인 권장**(빗맞은 슈팅이 곧바로 동료에게 간 경우 — 빼면 86).
5. **뺀 도움 2개 재조사.**
   - 2017-08-12 프로시노네 72분 얀크토 → 계속 뺌: Mondo Udinese 문자 중계(http://www.mondoudinese.it/news-calcio/coppa-italia/live-tim-cup-udinese-frosinone-le-probabili-formazioni/) 후반 27분 'ottima verticalizzazione dell'Udinese con Bajic che pesca Jankto libero sulla sinistra'(도움 바이치), Tutto Udinese 문자 중계(https://www.tuttoudinese.it/primo-piano/relive-coppa-italia-udinese-frosinone-3-2-finita-passa-l-udinese-54737) 'Ennesima bella palla in mezzo ... Jankto in scivolata'(패스한 선수 없음), ESPN API 도움자 없음. 출전 근거로 두 문자 중계 선발 명단 추가.
   - 2020-10-28 비첸차 64분 푸세토 → 넣음: Udinese Blog(https://www.udineseblog.it/udinese/blog-bianconeri/udinese-vicenza-3-1/) 'Nacho Pussetto che, servito da De Paul, a tu per tu con il portiere, non sbaglia', Biancorossi.net 문자 중계(https://www.biancorossi.net/2020/10/28/udinese-l-r-vicenza-coppa-italia-in-tempo-reale-71608/) 63분 'terzo gol dell'Udinese con Pussetto ... servito da De Paul'. 우디네세 구단 기사는 'Deulofeu-Pussetto' 연속 골만. 두 곳(우디네세 팬 매체·비첸차 팬 매체) 장면 일치 + TM Pass.
     - 새 상대 행: LR Vicenza 2020-10-28 `세리에B 2020-21 12위/20팀`(en.wiki 표 = league_points_other '세리에B 2020-21' 12번째 행 Vicenza 11-15-12 48:53). 복사본에서 map에 `"LR Vicenza": [0, 11]` 추가 → Elo 1461.
6. **우승·수상 → 변화 없음.** TM 업적 JSON 경로는 앞서 404(새 HTML 요청 안 함). MLS 공식(https://www.mlssoccer.com/news/inter-miami-cf-win-2025-mls-cup-presented-by-audi: 2025.12.6 MLS컵 결승 3-1, 데 폴 71분 결승골)·인터 마이애미 공식(https://www.intermiamicf.com/news/match-recap-inter-miami-cf-crowned-2026-michelob-ultra-campeones-cup-champions-with-2-0-victory-over-cruz-azul: 2026.9.16 캄페오네스컵 크루스 아술 2-0, 데 폴 선발)으로 두 우승 확인.

도움 87 그대로(−뉴웰스 −피오렌티나 +로마 +비첸차). 클럽별: 라싱 2013~2014 도움 6→5, 우디네세 34→35.
