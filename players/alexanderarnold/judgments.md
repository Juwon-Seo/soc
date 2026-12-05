# 트렌트 알렉산더아놀드 (alexanderarnold, TAA) — 판정 기록

자료: `raw/`(수집 2026-12-01, 자료 기준일 2026-12-01). Transfermarkt 선수 id **314353**. final_scores: `alexanderarnold:TAA:314353`.
빌드: `python3 players/alexanderarnold/build_alexanderarnold.py [--out <data 폴더>]` (판정 표 `alexanderarnold_manual.py`, 설명 `note_alexanderarnold.py`).
접두어 확인: `src/data/taa.js` 없음, `TAA_` 상수 없음(index.html·src/data 전체 grep 0건).

## 결과
- 398경기 23골(PK 0) 94도움, 30,852분. 기록 117행(골 23·도움 94), 두 경기 합산 행 8개(7경기).
- 리버풀 354경기 23골 86도움 28,176분 / 레알 마드리드 44경기 0골 8도움 2,676분.
- 대회별 출전: 리그 288, 챔스 조별(리그 단계 포함) 36, 16강(2025-26 녹아웃 플레이오프 포함) 17, 국내컵 16강까지 13, 클럽 월드컵 7, 8강 9 등.

## 범위
- 성인 1군 공식 경기 398경기(TM performance-game, 모두 `team_level=senior`). TM 출전 분은 경기 JSON 선발·교체 시각과 398경기 모두 일치(raw/tm_minutes_check.csv), ESPN 선발 여부와도 모두 일치.
- 뺀 경기: 리버풀 유소년·2군 19경기 4골 4도움(UEFA 유스리그 2, FA 유스컵 3, PL2 14). EFL 트로피 출전 없음. 친선경기 없음(수집 단계에서 제외).
- 경기 수·골: TM = 영어 위키백과 = 스페인어 위키백과(시즌·대회별, raw/tm_vs_wiki.csv).

## 골
- 23골 모두 TM·ESPN 같은 득점자(raw/espn_taa_check.csv 'ESPN scorer = TAA'), PK 골 없음, 자책골 없음.
- **D3** TM '굴절된 슈팅'(Deflected shot on goal) 4골 — 2017.10.17 마리보르 90분, 2022.7.30 커뮤니티 실드 맨시티 21분, 2024.12.29 웨스트햄 54분, 2025.2.19 애스턴 빌라 61분: TM·ESPN 모두 알렉산더아놀드 득점(자책골 아님) → **본인 골 유지**. 동료 자료(쿠티뉴·살라)의 도움 행과도 같음.

## 도움 (TM 100개 → 94개)
- **D1** 상대 자책골 유도 5개 **제외**(자책골 규칙): 2021.9.15 AC 밀란 9분 토모리(TM 유형 빈칸; ESPN은 participant 2로 살라를 적음), 2022.10.1 브라이턴 63분 웹스터(코너), 2023.12.3 풀럼 20분 레노(프리킥), 2024.1.7 FA컵 아스널 80분 키비오르(프리킥), 2025.4.27 토트넘 69분 우도기(패스). 스페인어 위키백과도 이 시즌들 리그 도움이 TM보다 1개씩 적음.
- 2014.8 전 도움 없음(첫 경기 2016.10). TM 'Shot on goal'·PK 유도·'Deflected' 유형 도움 없음. 본인 PK 본인 도움 없음.
- TM+ESPN 같이 적은 도움 93개 → 넣음.
- **D2-a** 2019.5.7 챔스 준결승 2차전 바르셀로나전 54분 베이날뒴(TM 'Cross', ESPN 도움자 없음) → **뺌**.
  - 경기 기사: ESPN/Reuters "drove home a low cross from Trent Alexander-Arnold", Sky Sports "a low drive from 12 yards from Trent Alexander-Arnold's cross", AFP(Jakarta Post) "Turning in Trent Alexander-Arnold's cross", anfield-online "A low cross from Trent Alexander-Arnold".
  - 그러나 Sports Mole 문자 중계 "Alexander-Arnold's low cross from the right is deflected into the path of Wijnaldum", SI(Anatomy of a Miracle) "whose cross was deflected into the path of Wijnaldum", NBC "It took a slight deflection and ended up at the oncoming Wijnaldum's feet".
  - 굴절시킨 선수를 적은 출처는 찾지 못함. 리버풀 선수가 건드렸다는 기사는 없고, Opta 계열 ESPN 기록이 도움을 주지 않음(동료 굴절이면 보통 동료나 알렉산더아놀드에게 도움이 감) → 상대 굴절로 판단, 규칙상 도움 아님. **확인 못 한 항목**: 영상으로 굴절 선수를 확인하면 바뀔 수 있음(동료가 건드린 것이면 도움으로 넣는 쪽). 베이날뒴은 계산기에 없어 다른 선수 자료 영향 없음.
- **D2-b** 2025.7.5 클럽 월드컵 8강 도르트문트전 20분 프란 가르시아(TM 'Pass', ESPN 도움자 없음) → **넣음**. 독립 출처 3곳: Sky Sports 경기 기사("Alexander-Arnold fizzed a low pass across the box for fellow full-back Fran Garcia… Alexander-Arnold's assist for Fran Garcia"), AFP(theScore 게재 "a low Trent Alexander-Arnold cutback was swept in by Fran Garcia"), SI("Trent Alexander-Arnold with his second assist in two games"). 프란 가르시아는 계산기에 없음.
- ESPN에만 있는 알렉산더아놀드 골·도움: 없음. 동료가 그의 슈팅 방향만 바꾼 골(사용자 규칙 (a)): TM·ESPN 어디에도 그런 표기가 없음(체계적 영상 확인은 하지 않음).

## 상대 Elo
- 117행 모두 기존 값: 같은 경기 다른 선수 자료 101, 같은 팀×시즌 기존 값 16. 새 팀-시즌 없음, 라벨과 값 차이 0(TABLE_DIFF 없음), 승점 표 map 추가 필요 없음.
- 스크래치 복사본에서 `league_rank_apply.py --apply` → 바뀌는 행 0(taa.js 그대로), 리그 도구 네 개 실행(알렉산더아놀드 상대 리그·시즌 이동 0), `elo_table.js` → 값이 여럿인 팀-시즌 0.
- 2026-27 상대(말라가 2026.8.30): 기존 라벨 `라리가 2026-27 20위` 재사용(음바페·비니시우스·벨링엄 같은 경기).

## 대회 코드·합산
- GB1·ES1 리그. FA컵·리그컵: 16강까지 dc, 8강 dk, 준결승 dsf, 결승 df. 커뮤니티 실드·UEFA 슈퍼컵 df(살라·마네·피르미누 같은 경기).
- 챔스: 예선 플레이오프(2017 호펜하임) clq, 'Group A~E'·'Group Stage'(2024-25 리그 단계) clg, 16강·2025-26 'intermediate stage'(녹아웃 플레이오프) cl16(음바페·비니시우스 2026.2 벤피카전과 같음), 8강 clk, 준결승 clsf, 결승 clf. 유로파 조별 elg, 8강 elk.
- **D4** 클럽 월드컵: 2019(카타르, 준결승·결승) cwc 단판. 2025: 조별 cwc ko 0, 16강부터 ko 1(음바페 도르트문트전·벨링엄·발베르데·비니시우스 행과 같음). 날짜 미국 동부 현지(2025.6.26 잘츠부르크전 = UTC 6.27 01:00). 시즌: 레알 마드리드 키는 기본 8월 1일 기준이라 2025.6~7 클럽 월드컵은 2024-25(음바페 rma·비니시우스 rmv·벨링엄 rmb와 같음; TM 시즌 표기 '2025', 위키백과는 2024-25).
- 두 경기 합산: CL·EL·CLQ 2020-21까지 원정 다득점·연장, 2021-22부터 원정 다득점 없이 연장. 리그컵 준결승 2017-18까지 원정 다득점·연장, 2018-19부터 연장 없음(2022.1.20 아스널전 [2,0,0,0,0,0]).
- **D5** 승부차기 경기 5개(2019 커뮤니티 실드, 2019 UEFA 슈퍼컵, 2022 리그컵 결승, 2022 FA컵 결승, 2025 CL 16강 2차전 PSG전): 골 전 스코어는 경기 기록 순서(승부차기 제외), 이 경기들에 알렉산더아놀드 골·도움 없음. 최종 스코어(finals.js)는 승부차기 제외 값을 써야 함(ESPN 값; TM은 승부차기 포함).
- FA컵 재경기 전 첫 경기(2023.1.7 울버햄튼 2-2)도 단판 ko 1 — 살라 같은 경기와 같음(대조 차이 없음).

## 시즌 구분 (index.html 수동 패치 필요)
- 리버풀 키 `livta`: **살라 `lvps`와 같은 7월 30일 기준**이 필요. 2020.7.2~7.26 리그 경기는 2019-20, 2022.7.30 커뮤니티 실드(맨시티전 21분 골)는 2022-23이어야 함. add_players의 jul10은 2020년 7월 경기를 2020-21로 보내므로 못 씀 → `seasonOf`의 `if(club==="lvps"){` 를 `if(club==="lvps"||club==="livta"){` 로 바꿈(스크래치에서 적용·확인). 기본 8월 1일 규칙이면 2022.7.30 골이 2021-22로 감.
  - 참고: 피르미누 `livfi`는 2022.7.30 커뮤니티 실드(59분, 골·도움 없음)가 기본 규칙으로 2021-22에 들어가 있음(살라와 다름, 출전 분 시즌 배정만 차이) — 보고만 함.
- 레알 마드리드 키 `rmta`: 기본(8월 1일) — 기존 레알 선수들과 같음. 2026년 7월 경기 없음.

## 동료 자료 대조 (다른 파일 수정 없음)
- 알렉산더아놀드 도움 → 기존 선수 골: 살라 13, 마네 12, 피르미누 7, 루이스 디아스 3, 음바페 3, 샤키리 1, 미나미노 1, 소보슬러이 1, 비니시우스 1 — 날짜·분(±2)·골 전 스코어·대회·Elo·lv·합산 모두 **같음**.
- 기존 선수 도움 → 알렉산더아놀드 골: 쿠티뉴 1(2017.10.17), 마네 1(2019.12.26), 피르미누 2(2021.12.16, 2022.8.27), 살라 6(2019.9.22, 2021.11.7, 2022.7.30, 2023.5.15, 2023.11.25, 2025.2.19), 소보슬러이 1(2025.1.11) — 모두 **같음**.
- 같은 경기 출전 행 대회 코드 차이 없음, 같은 경기 Elo/lv 차이 없음. 불일치 0.
- 맥 알리스터·벨링엄·발베르데·호드리구·키에사·모드리치·베르나르두 실바·조르디 알바와도 같은 경기가 있으나 골·도움 주고받음 없음.
- 기존 선수 중 TM 도움을 뺀 골 없음(베이날뒴·자책골은 계산기 선수 아님).

## 이번 라운드 다른 선수와 같은 경기
- 테오 에르난데스(AC 밀란): 2021.9.15 챔스 조별(알렉산더아놀드 도움은 토모리 자책골이라 뺌), 2024.9.17 챔스 리그 단계(23분 코나테 도움).
- 그리말도: 2022.4.5 챔스 8강 1차전 벤피카전(그리말도 벤피카), 2024.11.5 챔스 레버쿠젠전.
- 하키미(PSG): 2025.3.5·3.11 챔스 16강(2차전 승부차기).
- 람: 겹치는 경기 없음(람 2017 은퇴).

## 우승·수상 (integration.json hon)
- TM 업적 페이지(raw/tm_honours.html, honours.csv): 챔스 18/19, 프리미어리그 19/20·24/25, UEFA 슈퍼컵 19/20, 클럽 월드컵 2019(표기 19/20), FA컵 2022, 리그컵 2022·2024, 커뮤니티 실드 22/23. 살라 hon과 같은 표기. 리그컵 2024(2023-24) 시즌 리그컵 2경기 출전 기록 있음.
- 레알 마드리드: 우승 없음(음바페·비니시우스 hon에 25/26 우승 없음). 준우승(챔스 17/18·21/22, 유로 2024)·대표팀 참가는 뺌.
- XI: PFA 올해의 팀(프리미어리그) 18/19·19/20·21/22 — en.wikipedia `PFA_Team_of_the_Year_(2010s)` 2018-19 Premier League, `PFA_Team_of_the_Year_(2020s)` 2019-20·2021-22 Premier League에 이름 확인.
- 넣지 않음: PFA·프리미어리그 영 플레이어상 2019-20(young-player 상은 규칙상 제외), 챔스 시즌의 팀, IFFHS·ESM·UEFA 팬 팀, 이달의 선수.

## 통합 정보
- preset `alexanderarnold`, 이름 트렌트 알렉산더아놀드, 접두어 TAA, 포지션 RB(다니 아우베스 선례), 국기 ENG(케인 선례), 현역.
- 클럽: livta 리버풀 2016~2025(until 2025-06-01, TM 이적일), rmta 레알 마드리드 2025~.
- 색: livta ["#C8102E","#FFFFFF"](lvps 재사용), rmta ["#FFFFFF","#FEBE10","#00529F"](rma 재사용).
