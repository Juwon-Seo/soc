# 마르셀로 브로조비치 판정 기록 (B-427, TM 156617, 프리셋 brozovic, 접두어 MBZ)

빌드: `python3 players/brozovic/build_brozovic.py [--out <data 폴더>]`(SOC_ROOT=<복사본>로 복사본 elo 사용). 경기별 대회 코드 `cups_brozovic.py`, 손 라벨 `man_brozovic.py`, 도움 개별 판정 `acheck_brozovic.py`, 설명 `note_brozovic.py`.
Fox Sports 경기 기록은 api.foxsports.com bifrost(scoreboard/segment/c{groupId}d{날짜} → event/{id}/data keyPlays; 사우디 프로리그 113, 킹스컵 124, 사우디 슈퍼컵 134)에서 읽음.

## 1. 범위·결과
- TM performance-game 1군 공식 615경기 + TM에 없는 크로아티아 컵 3경기 = **618경기 59골(PK 2) 79도움 48,303분**. 90분 추정 없음.
- 클럽별: 드라고볼리아츠 23·1·0(1,819분), 로코모티바 34·6·2(2,975), 디나모 99·13·12(7,588), 인테르 330·31·43(25,137), 알나스르 129·8·22(10,673), 알사드 3·0·0(111).
- 기록 행 138(골 59 + 도움 79), 두 경기 합산 7행/6경기. en.wiki 통산(2026.5.12 기준) 615경기 59골과 시즌·대회별 같음(알사드 3경기 별도).
- 범위 밖: 크로아티아 대표·U21·U20·U19. 현역(2026.9.13 알사드, 마지막 공식 경기 2026.12.7 ACLE 알쿠와 알자위야 25분) → retired false.

## 2. 경기 추가·제외
| 날짜 | 경기 | 판정 | 근거 |
|---|---|---|---|
| 2010-09-22 | 컵 1라운드 이스트라 원정 1-3(드라고볼리아츠) | 넣음, 90분 | Sportnet 2010.9.22 컵 종합 기사 라인업(교체 표시 없음) + en/it.wiki 2010-11 컵 1경기 + hr.wiki 2010-11 컵 문서 결과(Istra 1961 3:1 Hrvatski dragovoljac). 보완: HNS 세마포르 컵 경기 목록 검색 요약에 '22.09.2010 NK Istra 1961 3:1 NK Hrvatski dragovoljac', 브로조비치 90분 표시(페이지 자체는 Cloudflare 확인이라 열지 않음 — 확인 불가) |
| 2012-08-29 | 컵 예비 라운드 슬라비야 플레테르니차 홈 7-0(로코모티바) | 넣음, 46분 + 43분 골(골 전 2-0) | Sportnet 경기 보고서(득점자·'46분 교체'), 선수 로그 45분, 위키 로코모티바 2012-13 컵 1경기 1골(통산 59 = TM 58 + 1). 보완: HNS 세마포르 브로조비치 선수 페이지(https://semafor.hns.family/en/players/19211/marcelo-brozovic/) 검색 요약 '29.08.2012 17:00 NK Lokomotiva (Z) 7:0 NK Slavija Pleternica, Hrvatski nogometni kup 1 0 / 0 45'(골 1·카드 0/0·45분으로 읽힘, 열 이름 미확인 — 페이지는 Cloudflare라 열지 않음). 골을 적은 독립 기사는 못 찾음 |
| 2012-09-25 | 컵 1라운드 브르사르 원정 3-0(디나모) | 넣음, 28분(62분 투입) | Sportnet 보고서 '62분 투입'(로그 29), 위키 디나모 2012-13 컵 1경기. 코바치치 자료 같은 경기(코바치치 62분). 보완 조사로 다른 경기 단위 출처 못 찾음(en.wiki 시즌 문서는 크르스타노비치 3골만) |
| 2014-11-22 | 디나모-하이두크 리그 | 뺌 | 하이두크 미입장으로 경기 취소·몰수(tportal). Sportnet 로그만 90분, TM not in squad, en.wiki 리그 14경기(TM과 같음) |
| 2009-10 | 2. HNL 드라고볼리아츠 8경기 | 뺌 | it.wiki·national-football-teams 시즌 합계뿐(경기 단위 근거 없음) |
- 컵 예비 라운드 골은 단판(ko 1), 대회 코드 dc.

## 3. 출전 분
- TM 그대로(교체·퇴장 계산 차이 0).
- 2014-05-17 하이두크전 TM 85 vs Sportnet 로그 90: Sportnet 경기 보고서 "Poslije 71 minute nogometne igre (ukupno 85) glavni sudac Ivan Bebek prekinuo je" — 관중 구호로 경기 시계 85분에 경기 종료, 결과 1-0 유지 → **TM 85가 맞음**. 같은 경기 다른 선수 파일 없음.
- 2026-12-03 알아흘리(카타르) 퇴장 경기 TM 62분 투입·90+1 다이렉트 레드 그대로.
- 연장 14경기 TM 분 = ESPN 기간·교체와 맞음. 크로아티아 슈퍼컵 2013·사우디 슈퍼컵 2025 결승은 연장 없이 승부차기(90).

## 4. 골 (59, PK 2)
- TM 58골 모두 goals_check A. 자책골 0. 시각 고침 없음(GOAL_MIN_DIFF 표시는 같은 경기 두 골 짝 맞춤 오탐. 2017-05-28 우디네세 34분은 ESPN·en.wiki 36이지만 TM·페리시치 자료 34 — TM 유지).
- PK: 2013-11-02 로코모티바 37분, 2016-03-02 유벤투스 82분.
- TM 밖 1골: 2012-08-29 슬라비야 43분.

## 5. 도움 (TM 84 → 79: TM 78 + TM 밖 1) — 보완 조사(2026-12-22) 뒤
### 2014.8 전(크로아티아 12, TM 선례로 넣음 — 반박 자료 있는 1개만 뺌)
- 뺌: **2012-08-19 하이두크 53분 보라스**(TM 유형 빈칸) — Sportnet 보고서 "Akcija Lokomotive koju je jednom intervencijom nakratko prekinuo i Blažević završila je kod Ivana Borasa, koji je ... petom, povisio na 2:0"(골키퍼 한 번 막은 뒤), Sportnet 로그 그 경기 도움 0 → 골키퍼 굴절로 뺌.
- 넣음(쟁점): 2014-03-08 슬라벤 89분 초프(TM 크로스; Sportnet 로그 0, 보고서 "Bio je to treći pogodak Čopa, koji s domaćim Edsonom na leđima škaricama para mrežu" — 바이시클 킥, 패스한 선수 없음. 크로스와 모순 없음, 반박 자료 아님. 다른 기사 못 찾음).
- **뺌(보완 조사로 변경)**: 2014-05-03 슬라벤 85분 수다니 — Sportnet 보고서 전문(https://sportnet.hr/vijesti/nogomet-supersport-hnl/u-otuznoj-atmosferi-dinamo-savladao-slaven-belupo-i-najavio-finale-kupa/472647/) "Prvo je u 83. minuti bio precizan nakon asistencije Pinta, a tri minute kasnije koristi jednu loptu koju je Pelin nespretno odbio i postavlja konačnih 3:0" → TM 85분 골은 골키퍼 펠린이 쳐낸 공(골키퍼에 맞고 바뀐 공 = 도움 아님, 2012-08-19 보라스 골과 같은 처리). Sportnet 로그 그 경기 도움 1 = 39분("Brozović asistira za Soudanija")과도 맞음. 다른 기사(Index.hr·tportal·Slaven Belupo 구단 기록)는 찾지 못함/접속 거부.
- 장면 확인된 것: 2012-08-24 슬라벤 3·17분("Kramarić ... kojem je loptu dopremio Brozović", "ovaj pronalazi Borasa"), 2014-04-22 드라고볼리아츠 50분("Brozović je proigrao Čopa"), 2014-05-03 39분, 2014-07-18 슬라벤 57분("Brozović lijepo petom uzvraća asistenciju Soudaniju").
### 2014.8 이후 크로아티아·유럽
- 2014-08-15 스플리트 45분 초프: 넣음 — Sportnet 로그 그 경기 도움 1(경기 유일한 골 1-0) + TM. 보고서는 "Čop je primio loptu na dvadesetak metara"(패스한 선수 없음).
- 2014-10-18 자다르 37분 퍄차, 2014-10-26 오시예크 53분 수다니: **뺌(출처 부족)** — Sportnet 로그 0, 보고서에 패스한 선수 없음("Pjaca je primio jednu loptu na rubu šesnaesterca i iznenadio vratara Matkovića koji je mogao i bolje reagirati", "Lopta je bila ubačena s lijeve strane, a Soudani nadvisuje Pavića i glavom postiže pogodak"). 보완 조사: Novi list(https://www.novilist.hr/sport/nogomet/dinamo-porazio-zadar-s-31/ "Strijelci: 1-0 Pešić (23), 1-1 Pjaca (37)…")·Net.hr(https://net.hr/sport/nogomet/dinamo-s-50-nadigrao-osijek-u-sjeni-mogucih-nereda-08ad5e5c-b1c3-11eb-a495-0242ac130061)·Dnevno.hr(https://www.dnevno.hr/sport/nogomet/i-dinamo-nekog-razbio-zrtva-se-naravno-zove-osijek-135846/)는 득점자·시각·라인업만. 디나모 공식(gnkdinamo.hr 403, povijest.gnkdinamo.hr 네트워크 허용 밖), HNS 세마포르(Cloudflare 확인 페이지 → 열지 않음), Jutarnji·Večernji·24sata(검색 도구 접근 불가), tportal·Index.hr 해당 경기 기사 검색 안 됨.
- 2014-11-06 잘츠부르크 60분·2014-12-11 셀틱 50분·2021-11-03 셰리프 82분: TM + ESPN keyEvent 도움자(UEFA 기록엔 도움 없음) → 규칙대로 넣음. 셀틱 50분 골은 UEFA 기사 "a stunning strike from range"(퍄차 해트트릭 셋째 골).
### 'Shot on goal' 2
- 2015-05-16 유벤투스 9분 이카르디: **넣음(유지)** — 인테르 공식 문자 중계(https://inter.it/en/match_center/4081) "Brozovic shoots from outside the box, it takes a deflection off Icardi and flies into the goal!", AP "Icardi chested in Brozovic's long-range strike", ESPN 도움자. 보완: Panorama 문자 중계(https://www.panorama.it/lifestyle/inter-juventus-moviola-diretta-tabelllino) "Di nuovo Icardi, che di petto devia un tiro di Brozovic e mette fuori gioco Storari", Sportmediaset(https://www.sportmediaset.mediaset.it/calcio/inter/inter-juventus-1-2-marchisio-e-morata-rimontano-icardi_1065989-201502a.shtml) "Nerazzurri in vantaggio al 9' con una deviazione di Icardi su tiro di Brozovic", Settore Inter(https://www.settoreinter.it/2015/05/16/inter-juventus-1-2/) "deviava casualmente in rete un tiro di Brozovic destinato ai tabelloni pubblicitari"(빗나가던 슛을 우연히 가슴으로 바꿈). 득점자는 모든 출처(인테르 공식·ESPN·TM·AP)에서 이카르디. 의도적 방향 전환인지는 출처가 갈림(Panorama '가슴으로 방향을 바꿈' vs Settore Inter '우연히') — 같은 팀 선수가 빗맞은/빗나가는 슈팅을 곧바로 이어 넣은 경우(v1.311)로 보아 넣음, 사용자 확인 후보 유지.
- 2015-12-15 칼리아리(코파) 81분 페리시치: **뺌** — 인테르 공식(https://www.inter.it/it/match_center/4163) "Dopo il palo di Brozovic arriva il tap-in di Perisic"(골대 리바운드).
### ESPN만 있던 TM 밖 도움 2 — 스팔 넣음, 우디네세 뺌(보완 조사로 변경)
- 2016-04-23 우디네세 90+5분 에데르: **뺌(변경)** — ESPN keyEvent "Assisted by Marcelo Brozovic following a fast break"·ESPN 기사 "Brozovic put Eder through on goal"(같은 매체). 인테르 공식 경기 보고(https://www.inter.it/it/match_center/4158) "Il numero 1 sloveno rilancia l'azione, Perisic serve in profondità Eder che brucia il diretto marcatore e con l'esterno anticipa l'uscita di Karzenis" — 도움자를 페리시치로 적음(페리시치 64분 투입). 이전에 근거로 쓴 Forza Italian Football 기사는 URL을 다시 찾지 못해 확인 불가. ANSA·Sky Sport·Corriere dello Sport·FourFourTwo·Reuters·Interlive는 '역습'만, 패스한 선수 없음. TM 도움자 없음 → 출처 충돌·ESPN 밖 독립 확인 없음으로 뺌(넣으면 80도움). 시각 고침(90+5)도 행이 빠져 쓰지 않음.
- 2019-12-01 스팔 16분 라우타로(TM 'Without assist'): 넣음 — ESPN keyEvent + 인테르 공식 기사 https://www.inter.it/en/news/2019-12-01-inter-spal-serie-a-2019-2020 "Brozovic won the ball back in midfield and played it forward to Lautaro Martinez" + 인테르 공식 문자 중계 https://www.inter.it/it/match_center/4475 "Brozovic recupera palla a centrocampo e con una grande giocata serve Lautaro, che punta l'area e incrocia sul secondo palo". 라우타로 자료(lau.js) 같은 골.
### 알나스르·아시아(두 번째 출처 없던 21)
- Fox Sports 경기 기록 도움자 브로조비치 17: 2023-10-06 아브하 3', 11-11 알웨흐다 39', 12-11 킹스컵 알샤바브 45+4', 2024-04-05 다막 90+1', 04-27 알칼리즈 68', 05-04 알웨흐다 12', 05-23 알리야드 15', 05-27 알이티하드 69', 2025-01-21 알칼리즈 81'(Fox 80'), 01-30 알라에드 35', 02-21 알이티파크 65', 04-04 알힐랄 45+4', 08-19 슈퍼컵 알이티하드 10', 09-14 알홀루드 81', 12-27 알오크두드 45+3', 2026-01-02 알아흘리 44', 05-03 알카디시야 39'.
- Fox에 도움자 없음 → 기사로 넣음: 2023-12-30 알타아원 35분 라포르트(Sporting Life 경기 기록 도움 + Gazeta Esportiva https://www.gazetaesportiva.com/?p=3449050 "Laporte, de cabeça, depois do cruzamento de Brozovic"), 2025-02-13 알아흘리 88분 두란(사우디 프로리그 공식 https://www.spl.com.sa/en/news/518867/ "Marcelo Brozovic fed Duran just before the halfway line").
- ESPN 없는 ACL 플레이오프: 2023-08-22 샤바브 알아흘리 11분 탈리스카(TM 유형 빈칸) — Arab News https://www.arabnews.com/node/2359816 "After 11 minutes, Brozovic floated the ball over from a left-side corner" + AFP(Dhaka Tribune 등) "headed in Marcelo Brozovic's corner" → 넣음.
- **2023-09-19 페르세폴리스 62분(TM 가리브 골)**: 뺌(유지) — 보완: AFP(Khaleej Times https://www.khaleejtimes.com/sports/football/ronaldo-helps-al-nassr-win-historic-asian-champions-league-match-in-iran) "the Portuguese instigating the move that led to Abdulrahman Ghareeb's blocked shot … through a Danial Esmaeilifar own goal"(호날두가 시작한 공격, 브로조비치 언급 없음). J.League 사이트 ACL 경기 데이터(https://www.jleague.jp/en/match/acl/2023/091903/)는 득점자 'Unknown'. ESPN keyEvent "Own Goal by Danial Esmaeilifar", en.wiki 2023–24 AFC Champions League group stage(AFC 보고 링크) "Esmaeilifar 62' o.g.", AP "Ghareeb's blocked shot cannoned off ... Esmaeilifar". The National은 "Ghareeb scoring the opener through a deflected strike from the Croatian's cutback" → 상대 자책골로 뺌, 사용자 확인 후보.
- 2024-02-14 알파이하 81분·2025-02-03 알와슬 88분: ESPN keyEvent.
- 2023-11-07 알두하일 80분: TM 'Handball (opponent)' 상대 골 — 도움 아님.

## 6. 상대 Elo
- 같은 경기 다른 선수 자료 91, 기존 팀×시즌 값 45, 직접 라벨 4(man_brozovic.py):
  - 슬라벤 벨루포 `크로아티아 1부 2011-12 3위/16팀`(1481), 루치코 `13위/16팀`(1339) — 승점표(바라주딘 뺀 15팀) 순위 = 16팀 순위(코바치치 자료 형식). 바라주딘 2011-12는 시즌 중 기권·몰수라 감점 예외 아님(공식 16/16, 표 없음 → 순위 곡선, 기존 mkv 값과 같음).
  - 슬라비야 플레테르니차 `크로아티아 3부 2012-13 3위/16팀 (3. HNL 동부, 리그 수준 추정)`(1093) — RSSSF Croatia 2012/13 Third Level Group East 3위(30경기 15승 4무 11패 49점).
  - 올보르 `덴마크 1부 2014-15 5위/12팀 (Danish Superliga)`(1461) — league_points_other 표 AaB.
- 크로아티아 2010-11·2013-14 상대는 모두 저장소 다른 선수 자료(크라마리치·코바치치) 같은 팀×시즌 값. 2022-23 밀란은 저장소 라벨(감점 전 순위) 그대로. 페르세폴리스 2023-24·카타르 상대는 골·도움 없음(라벨 불필요).
- 승점표 map 추가(복사본): 크로아티아 1부 2011-12 "Slaven Belupo Koprivnica" [0,2]·"NK Lucko" [0,12], 덴마크 1부 2014-15 "Aalborg BK" [0,4].

## 7. 대회 코드·단판·합산
- 리그: KR1·IT1·SA1·QSL. 크로아티아 슈퍼컵·수페르코파 = df.
- 다른 선수 자료에 없거나 이름이 달라 자동 연결 안 된 경기(cups_brozovic.py): 디나모 2013-14 챔스 PO clq·유로파 조별 elg, 크로아티아 컵 2013-14 dc/dk/dsf/df, 2014-15 챔스 예선 clq·유로파 PO elq·조별 elg, 아랍 클럽 챔피언스컵 2023 8강 arabk·준결승 arabsf(호날두·마네 자료와 같은 경기, 상대 표기 다름), AFC 챔스 2023-24 조별 acl, 킹스컵 2023-24 준결승 dsf, ACLE 2024-25 리그 스테이지 acl.
- 두 경기 합산: CIT 2021-22까지 (원정 다득점 1, 연장 1)(라우타로·페리시치 같은 경기 값), KRC (1,0), UEFA·AFC 기존 규칙. TM 차전 정보 없는 2경기 MANUAL_TIE: 2013-08-27 아우스트리아 빈 2차전(1차전 홈 0-2), 2014-07-30 올보르 1차전.

## 8. 시즌·클럽
- 크로아티아 세 클럽 7월 1일 기준(코바치치 dinkv·크라마리치 lokakr 같은 방식). add_players가 jul1 예외를 넣지 않아 복사본 index.html seasonOf에 손으로 넣음: `if(club==="hdvmbz"||club==="lokmbz"||club==="dinmbz"){const s=d.slice(5)>="07-01"?y:y-1;return s+"-"+String(s+1).slice(2)}` (dinkv 줄 바로 뒤).
- 나머지 8월 1일 기본. 아랍 클럽 챔피언스컵 2023(7.31~8.12, TM 22/23)은 계산기 기본 그대로: 7.31 조별 모나스티르전은 2022-23(알나스르 시즌 목록에 1경기짜리 22-23이 생김), 8월 경기는 2023-24 — 호날두 자료(2023.7.28·7.31 = 2022-23)와 같은 처리. 알나스르 키를 7월 1일 기준 예외에 넣으면 2023-24로 합쳐짐(사용자 확인 항목).
- 클럽 키: hdvmbz(until 2011-07-01)·lokmbz(2012-09-01)·dinmbz(2015-01-15)·intmbz(2023-07-01)·nasmbz(2026-07-01)·sadmbz.

## 9. 우승·수상(위키 en/it/hr + 기사, TM HTML 안 씀)
- LG 12/13·13/14 디나모, 20/21 인테르, 25/26 알나스르. DC 21/22·22/23 인테르(두 결승 출전). SC 13/14 디나모(크로아티아 슈퍼컵 2013 출전), 21/22 인테르(수페르코파 2021, 120분). o: 아랍 클럽 챔피언스컵 23/24 알나스르 — 보완 확인: TM 경기 목록 대회 5경기 모두 선발(7.31 모나스티르 90·8.3 자말레크 90·8.6 8강 라자 90·8.9 준결승 알쇼르타 90·8.12 결승 알힐랄 2-1 연장 120분), en.wiki 결승 문서 라인업 선발. 7.28 첫 경기 알샤바브전은 명단 제외(TM not in squad). 대회 출전·결승 출전 모두 있어 넣음.
- a: EPOY "21/22 세리에A · 사무국 최우수 미드필더"(인테르 공식 2022.5.21, 리그 발표), XI "21/22 세리에A · AIC(선수협회)"(인테르 공식 그란 갈라 2022 Top 11), XI "19/20 유로파리그 · 사무국"(en/it.wiki 시즌의 팀).
- 뺌: 수페르코파 2022(명단만, 대회 출전 0), hr.wiki 디나모 2014-15 리그·컵(2015.1 이적, 컵 출전 0 — 리그는 14경기 뛰었으나 en/it.wiki 목록에 없음), it.wiki 알사드 슈퍼실드 2027(미래 연도·출전 0), 준우승, 세리에A 이달의 선수(2022.4), 대표팀.

## 10. 다른 선수 파일과의 차이(고치지 않음)
- 같은 골·도움 행(ahk·akr·avd·axs·can·chl·dze·god·ica·jfx·lau·luk·man·nba·per·ron) Elo·라벨·대회 코드 모두 같음. 교차 표시 'dze 2023-05-03 스코어'·'lau 같은 골 다른 도움자'·'man/ron 2025-04-04'는 2분 안 다른 골 오탐.
- per.js 2015-12-15 81분 페리시치 골: 우리는 브로조비치 도움을 뺌(리바운드) — per.js는 득점만이라 모순 없음.
- ron.js·man.js hon에 아랍 클럽 챔피언스컵 2023 우승 없음(hon.js의 ronaldo·mane 항목 'o'가 빈 목록). 두 선수 모두 대회에 출전(ron.js 6경기·결승 115분, man.js 4경기·결승 120분)했으므로 저장소 규칙(대회 출전 있으면 넣음)으로는 넣을 대상 — TM 업적 페이지 기반으로 만든 옛 항목이라 빠진 것으로 보임(고치지 않음, 보고만).
- 2016-04-23 우디네세 90+5분 에데르 골: 저장소 per.js·ica.js에 이 골 도움 행 없음(페리시치 25분·이카르디 79분 출전만). 인테르 공식 보고는 페리시치 도움 — per.js에 넣을지는 페리시치 자료 판정 문제(보고만).

## 11. 사용자 확인 필요
(보완 조사 2026-12-22 뒤 기준 79도움)
1. 2015-05-16 유벤투스 9분 이카르디 골 도움 넣음(브로조비치 슛이 이카르디 가슴에 맞고 들어감, 득점자 이카르디 — Settore Inter는 '우연히') — 빼면 78도움.
2. 2023-09-19 페르세폴리스 62분 도움 뺌(ESPN·대회 기록·AFP 자책골, The National만 가리브 굴절 골) — 넣으면 80도움.
3. 2014-10-18 자다르·2014-10-26 오시예크 도움 뺌(출처 부족 — 추가 기사도 장면 묘사 없음) — 넣으면 +1씩.
4. 2014-03-08 89분 도움 넣음(2014.8 전 TM 단독, 반박 없음) — 빼면 −1. 2014-05-03 85분 도움은 Sportnet 장면 묘사(골키퍼가 쳐낸 공)로 **뺌으로 바꿈** — 넣으면 +1.
5. TM 밖 도움: 스팔 라우타로 넣음(ESPN + 인테르 공식 기사·문자 중계), 우디네세 에데르는 **뺌으로 바꿈**(인테르 공식 보고는 페리시치 도움) — 넣으면 80도움.
6. Sportnet만 경기 단위 근거인 크로아티아 컵 3경기(골 1) 넣음 — 빼면 615경기 58골.
7. 알나스르 2023.7.31 아랍 클럽 챔피언스컵 모나스티르전이 2022-23 시즌(1경기)으로 따로 보임(호날두 자료와 같은 처리). 7월 1일 기준 예외로 2023-24에 합칠지.
8. 아랍 클럽 챔피언스컵 2023 우승을 hon에 넣음 — 호날두·마네 hon에는 없음(TM 업적 기반 시절 자료). 빼면 기타 우승 0.
