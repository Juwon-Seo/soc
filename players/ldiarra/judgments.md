# 라사나 디아라 판정 기록 (B-423, TM 23914, 프리셋 ldiarra, 접두어 LSD)

## 범위
- TM performance-game 1군 공식 출전 337경기(르아브르 31·첼시 31·아스널 13·포츠머스 32·레알 116·안지 28·로코모티프 17·마르세유 45·알자지라 5·PSG 19) + TM 선수 목록 밖 1경기 = **338경기 7골(PK 0) 11도움 24,354분**.
- 프랑스 대표 제외. 마지막 공식 경기 2018-10-20 PSG 5-0 아미앵(교체 45분), 2019-02-21 PSG 계약 해지 뒤 은퇴 → `retired: true`.
- 로코모티프 2014-15 출전 0(2014-08 계약 해지).

## 추가한 경기(EXTRA_M)
- **2010-10-19 챔스 조별 3차전 레알 2-0 밀란, 83분 외질 대신 투입 7분**: UEFA match API 2002862(SUBSTITUTION 83:17 secondary Lassana Diarra) + ESPN 307874(athlete 67870 subbedIn) + soccerbase 627887(sub on 83). TM은 이 교체를 마하마두 디아라로 적음(라사나 in squad). 저장소 mdiarra 판정에서도 이 경기를 뺐음(mdr.js 2010-10-19 행 없음). 위키 en·fr·ru 2010-11 챔스 10 = TM 9 + 이 경기. 대회 코드 clg. Elo는 골·도움이 없어 필요 없음.

## 두 번째 명단 출처 없는 TM 36경기
르아브르 2004-05 31(리그2 29·CdF 1·CdL 1; ESPN·soccerbase에 2004-05 리그2 없음, statfootballclubfrance 403), 2009-11-10 코파 알코르콘(ESPN 명단 빈칸), 안지 러시아컵 8강(2013-04-17 디나모)·준결승(2013-05-08 제니트), 알자지라 2017-10-26 하타·11-03 샤바브 알아흘리 → TM 단독으로 넣음(저장소 선례). 시즌·대회별 수는 위키 통산과 모두 같음(coverage_by_season.csv). 2004-10-15 샤토루전은 TM in squad(미출전)이라 넣지 않음(금지 사이트 기반 검색 요약은 근거로 쓰지 않음).
- UAE 3경기 기사 근거: 09-15 아지만(Sport360 "made his Jazira bow"), 09-22 디바(Gulf News 17분 슈팅), 09-30 알나스르(The National 경기 기사·10-25 기사 "substituted at half time").
- 2010-02-13 시레스전은 soccerbase 경기 페이지 명단에 없으나 TM·ESPN 선발 → TM대로.

## 날짜
- 2012-12-09 → **2012-12-10** 러시아 1부 제니트 원정: ESPN 2012-12-10 20:00 MSK, soccerbase·en.wiki 안지 시즌 상자·eto.js 2012-12-10(TM은 UTC 13:00 저장). **hlk.js(헐크)는 2012-12-09로 적음 → 보고만.**
- 나머지 킥오프 시각 차이 14건은 날짜 같음.

## 출전 분 (MIN_FIX)
| 경기 | TM | 정한 값 | 근거 |
|---|---|---|---|
| 2007-08-05 커뮤니티 실드 맨유 | 52 | **22** | 연장 없이 바로 승부차기(ESPN 기간 1·2·5). TM 68분 투입(애슐리 콜 아웃 — ach.js 68분과 같음). ESPN·soccerbase 67분 투입(23분) — 저장소 콜 자료와 맞춰 68 |
| 2008-08-10 커뮤니티 실드 맨유 | 120 | **90** | 바로 승부차기. scb.js·jdf.js 90 |
| 2012-08-19 라리가 발렌시아 | 51 | **61** | ESPN·soccerbase 61, the42 "replaced Diarra with ... Benzema, on 61 minutes", Al Jazeera "with 30 minutes to go", StatMuse 61. **bzm.js(벤제마) 이 경기 39분(=51분 투입) → 29분이 맞아 보임, 보고만** |
| 2011-11-19 라리가 발렌시아 원정 | 84 | **86** | ESPN·soccerbase 86(그라네로 자료 없음) |
| 2013-03-10 러시아 1부 모르도비아 | 75 | **79** | ESPN·soccerbase 79(아흐메도프 자료 없음) |
| 2013-08-26 러시아 1부 로스토프 | 28(62 투입) | **26**(64 투입) | ESPN·soccerbase 64(미할리크 자료 없음) |
- 그대로: 2009-09-12 에스파뇰 85 투입(TM·kak.js 85, ESPN 81), 2009-03-22 알메리아 67 아웃(TM + Libertad Digital 문자 중계 "Min 67 entra Gago, sale Lass"; ESPN 교체 없음), 2009-01-04 비야레알 77(TM·vdv.js 13분, ESPN 78), 2007-03-19 FA컵 토트넘 90+3 아웃(90 어느 쪽이든), 2013-05-04 루빈 90+4 아웃(90, soccerbase 89).
- 연장: 2007-12-18 리그컵 블랙번 120, 2008-10-02 UEFA컵 기마랑이스 120, 2013-04-17 러시아컵 디나모 120(TM만, en.wiki aet), 2013-06-01 러시아컵 결승 115 교체(en.wiki 라인업), 2016-01-03 CdF 캉 120, 2016-01-13 CdL 툴루즈 100 교체(ESPN 연장 기간 확인).

## 골 (7, PK 0)
- 7골 모두 다른 출처 1곳 이상 분 일치(goals_check A). 본인 자책골 0.
- **2008-01-26 FA컵 플리머스 35→34**: ESPN·soccerbase 34, 같은 경기 다른 선수 골 행 없음.
- 2013-06-01 러시아컵 결승 74: en.wiki 결승 상자·wln.js 74. 2013-09-26 우랄 90+1(TM Long distance kick, 도움자 없음) → 91분, dm "90+1".

## 도움 (TM 11 → 11)
| 날짜 | 골 | 판정 | 근거 |
|---|---|---|---|
| 2007-03-06 포르투 48' 로번 | 넣음 | TM + UEFA ASSIST |
| 2009-01-25 데포르티보 39' 라울 | 넣음 | TM Cross + ESPN 해설 "Assisted by Lassana Diarra with a cross following a corner" |
| 2009-11-07 아틀레티코 4' 카카 | 넣음 | TM + ESPN 해설 |
| 2009-12-08 마르세유 80' 호날두 | 넣음 | TM + **UEFA 경기 기사**(uefa.com "Madrid march on as Marseille miss out": "Ronaldo latched on to a Lassana Diarra pass") — UEFA 경기 기록·ESPN 경기 기록 도움자 없음, ESPN 해설 "following a fast break" |
| 2010-09-21 에스파뇰 87' 벤제마 | 넣음 | TM + ESPN 해설 |
| 2010-12-08 오세르 72' 벤제마 | 넣음 | TM + ESPN 해설 + UEFA ASSIST |
| 2011-02-02 코파 준결승 세비야 90+3 아데바요르 | 넣음 | TM + **Libertad Digital 문자 중계**(2011-02-02 directo, 90+4: "La pone Lass desde la derecha y encuentra a Manolito, que controla con el pecho en boca de gol y fusila a Varas"; 같은 중계 90분 라스 투입). Sports.ru 문자 중계는 "측면 크로스를 가까이서" — 크로스한 선수 이름 없음 |
| 2011-11-22 디나모 자그레브 9' 이과인 | 넣음 | TM + UEFA ASSIST + hig.js 같음 |
| 2013-11-24 디나모 모스크바 65' 은도예 | 넣음(TM 단독) | 2014.8 전 TM 선례. Sports.ru 문자 중계 "페널티 지역 근처에서 공을 받아 수비수를 제치고 중앙으로 들어가 오른쪽 구석" — 패스한 선수 이름 없음, Sport-Express 경기 기록·SBS(AFP) 기사 "dazzling solo run"도 도움자 없음. 반대 근거(리바운드·굴절)는 없음 → **사용자 확인 항목** |
| 2015-09-13 바스티아 15' 멘디 | 넣음 | 2014.8 뒤 TM + ESPN keyEvent 도움자 |
| 2018-02-03 릴 87' 로 셀소 | 넣음 | 2014.8 뒤 TM + ESPN keyEvent 도움자 |

ESPN 해설에만 "Assisted by"가 있는 추가 후보 3개 — 모두 **넣지 않음**:
- 2009-01-04 비야레알 32' 로번: UEFA 기사 "running at the defence with purpose before curling in", soccer-spain.com 경기 보고 "Cut in from right wing and curled shot" — 개인 돌파 골로 묘사, 패스한 선수 없음.
- 2009-05-31 오사수나 11' 이과인: 기사에서 장면 묘사 못 찾음(두 번째 출처 없음).
- 2010-12-04 발렌시아 87' 호날두(역습): Periódico de Ibiza 경기 기사 "un nuevo latigazo, a la contra" — 패스한 선수 없음. 같은 경기에 마하마두 디아라도 82분 투입(mdr.js 8분)이라 블로그의 'Diarra' 서술은 누구인지 불분명.

## 상대 Elo
- 같은 경기 다른 선수 자료 14, 기존 팀×시즌 값 3(플리머스 2007-08·우랄 2013-14·바스티아 2015-16), 직접 라벨 1.
- **디나모 모스크바 2013-14**: `러시아 1부 2013-14 4위/16팀 (Russian Premier League)`(en.wiki 순위표 = league_points_other 표 0번 4행). 복사본 `elo/league_points_other.json` 키 `러시아 1부 2013-14` map에 `"Dynamo Moscow": [0, 3]` 추가 → 1660.
- 크로아티아 1부 2011-12: 표 15행은 바라주딘이 24경기 뒤 시즌 중 퇴출돼 표에서 뺀 것(표 note). 저장소 라벨 1위/16팀 그대로(같은 경기 다른 선수 자료 값 1675).
- 감점 시즌 해당 없음(penalty_seasons.json 조회 0).
- 2008-09-18 UEFA컵 1R 1차전 기마랑이스(TM 경기 기록 차전 정보 없음) → MANUAL_TIE [1,1,0,0,1,1](jdf.js와 같음).

## 시즌·클럽
- 안지·로코모티프: 7월 1일 기준(`jul1`) — 안지 2013-07 리그 4경기가 2013-14(TM 시즌과 같음). 저장소 다른 러시아 클럽 키(anzwln·lokakr·rubaz 등) 관례.
- 알자지라 2017-09~11만 → 기본 8월 1일로 2017-18.
- 클럽 키: havlsd·chelsd·arslsd·porlsd·rmalsd·anzlsd·loklsd·omlsd·jazlsd·psglsd.

## 우승·수상 (en.wiki·fr.wiki, TM HTML 안 씀)
- LG: 05/06 첼시(fr.wiki만, 리그 3경기 출전), 11/12 레알, 17/18 PSG, 18/19 PSG(fr.wiki만, 10월까지 리그 3경기 출전).
- DC: 2007 첼시(FA컵 결승 미출전, 그 시즌 FA컵 4경기 출전), 2008 포츠머스(결승 출전), 10/11 레알(코파 결승 명단 밖, 그 시즌 코파 3경기), 17/18 PSG(CdF 결승 미출전, 그 시즌 CdF 2경기; en.wiki만).
- LC: 2007 첼시(결승 90분), 17/18 PSG(결승 9분).
- SC: 18/19 PSG(트로페 2018 64분).
- 뺌: 수페르코파 2012(1·2차전 출전 없음), 준우승 전부, 첼시 올해의 젊은 선수 2005-06(젊은 선수상 제외 선례), UNFP 이달의 선수 2015.9, 툴롱 대회(대표).
- a.XI: 15/16 리그1 · UNFP(선수협회).

## 다른 선수 파일과의 차이(고치지 않음)
1. hlk.js 2012-12-09 Anzhi Makhachkala(→ 현지 날짜 2012-12-10, eto.js와 다름).
2. bzm.js 2012-08-19 Valencia CF 39분 → 61분 투입이면 29분(ESPN·soccerbase·the42·Al Jazeera).
