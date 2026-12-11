# 은골로 캉테 (N'Golo Kanté, TM 225083) — 판정 기록

자료: raw/ (2026-12-08 수집, 기준일 2026-12-07). 빌드: `python3 players/kante/build_kante.py` → `players/kante/ngk.js`, `kante.json` (NOTE는 note_kante.py, 직접 라벨은 man_kante.py). 카세미루 build(같은 수집기 형식)를 고친 것.
스크래치: `SOC_ROOT=<복사본> python3 players/kante/build_kante.py --out <복사본>/src/data` (map 줄은 `--applymap`으로 복사본에만 넣음).
**접두어** NGK: src/data/ngk.js 없음, `NGK_` 상수 없음. 클럽 키 boungk·caengk·leingk·chengk·ittngk·fenngk 미사용(grep 0).
final_scores 인자 `kante:NGK:225083`. ESPN 선수 id 173556.

## 결과
539경기 32골(PK 0) 38도움, 43,482분. 기록 70개(합산 2행/2경기).
클럽별(경기·골·도움·분): 불로뉴 1·0·0·11 / 캉 82·6·8·7,025 / 레스터 40·1·4·3,193 / 첼시 269·13·16·20,742 / 알이티하드 107·10·10·9,347 / 페네르바흐체 40·2·0·3,164.

## 1. 범위
- TM 1군 580경기 36골 40도움 중 불로뉴 2012-13(Championnat National 37경기 3골 + 쿠프 드 프랑스 4경기 1골, 0도움, 3,412분) 41경기를 뺌.
  근거: judge.md v1.159 사용자 규칙(France National and below 제외, 리그·컵 모두) + 선례 gir.js(지루 이스트르 2007-08 나시오날 시즌 34경기 14골 전부 뺌, '리베리·발부에나·페페 등 다른 선수의 나시오날 시즌과 같은 처리'). 따라서 불로뉴 골 4개(TM만 경기 단위 출처)의 단일 출처 문제는 해당 없음.
- 불로뉴 2011-12 리그2 1경기(2012.5.18 모나코전 11분) 넣음(프로 리그).
- 2군(CFA 2)·유소년 기록 TM에 없음.
- 현역: 마지막 경기 2026.12.5 바샥셰히르 원정(쉬페르리그 14R, 81분). 기준일 2026-12-07.

## 2. 출전 분
- TM playedMinutes 그대로, 예외 1: 2015.1.4 쿠프 드 프랑스 디종전(연장 2-3 패) TM 90 → **120**. TM 경기 JSON 선발·교체 없음(tm_minutes_check 120), ESPN 410308 선발·교체 없음, 캉은 56'·78'·78' 교체 3명 소진 → 연장 끝까지 뜀.
- 승부차기 직행 대회(커뮤니티 실드 2017, 리그컵 2018-19 SF 2차전, 2020-21 R4)는 90분 기준 TM 그대로.
- TM JSON 라인업 빈 5경기(2021 FA컵 결승, 2022 리그컵 결승, 2023.8.5 아랍컵 알힐랄, 2025.5.11 알파이하, 2025.8.19 사우디 슈퍼컵): API 선발·분 그대로(ESPN 있는 경기 선발 일치).
- 퇴장: 2014.8.30 렌 29분, 2024.3.5 알힐랄 66분.

## 3. 대회 코드·합산·시즌
- FR1·FR2·GB1·SA1·TR1 lg. FRC·FRL·CGB·FAC·SAKC·TRP: ~16강 dc, 8강(FA컵 6R 포함) dk, 준결승 dsf, 결승 df. 쿠프 드 프랑스 TM 라운드명('Fifth/Sixth/Seventh Round', 'Round of 16')은 실제 7R~16강 → 모두 dc(라운드 번호 해석과 무관). TRP 2025-26 'Group C'(리그식 조별) dc ko0.
- GBCS·USC df. SASS 준결승 dsf/결승 df(벤제마 선례). KLUB cwc(단계 무관, 하베르츠·풀리식·벤제마 선례 M 코드와 같음). AFCL/ACLE 조별·16강 acl, 8강 aclk(벤제마 선례). ARBC 조별 arab, 8강 arabk(벤제마 선례).
- CL clg/cl16/clk/clsf/clf(2026-27 'Group Stage' = 리그 페이즈 clg), CLQ clq, EL elg/elk(32강·녹아웃 PO 'intermediate stage' 포함)/elsf/elf. 같은 경기 다른 선수 M 행 대회 코드 차이 0.
- 합산(E 행): 2019.1.24 리그컵 SF 2차전 토트넘 [2,1,0,1,0,0](2018-19부터 원정 다득점·연장 없음, 실제로 승부차기), 2022.2.22 CL 16강 1차전 릴 [1,1,0,0,0,1]. CLQ 2026-27 페어링(슈투름 2-0·1-0, 리옹 1-1·2-1)은 E 행 없음(코드에는 넣어 둠).
- 시즌: 알이티하드 jul10(벤제마 itb 선례) → 2023.7.27·8.5 아랍 클럽 챔피언스컵 = 2023-24(TM 22/23과 다름, 위키백과와 같음). 나머지 8월 1일. seasonOf 특수 분기 필요 없음(add_players jul10 목록으로 충분).

## 4. 골
- 32골 모두 ESPN 득점자 = 캉테. PK·자책골 없음. 분은 TM(ESPN과 1~3분 차: 퐁타를리에 7/10, 이스트르 63/65, 디종 17/18).

## 5. 도움 (TM 40 → 38)
- TM+ESPN 일치 26개 넣음.
- 2014.8 이전 TM 일반/빈칸 유형 3개 넣음: 2013.8.2 디종 85' 코지아(ESPN·FotMob 도움자 없음, 반대 기사 없음), 2014.2.11 릴 29' 코이타(Pass), 2014.5.2 CA 바스티아 72' 뒤아멜(빈칸).
- **뺌** 2014.1.21 아작시오 63' 오트레(TM Cross): Corse Net Infos 기사 'Koita sert Autret' — 반대 출처.
- TM+FotMob(다른 수집기 캐시) 일치 3개 넣음: 2025.2.22 알힐랄 베르흐베인, 2025.5.20 알샤바브 베르흐베인, 2026.1.26 알오크두드 아우아르(aou.js와 같음).
- TM 단독(2014.8 이후) + 다른 출처 2곳 확인 6개 넣음 (Fox Sports·Sporting Life·Betfred·thefishy 같은 박스스코어 피드는 합쳐 1곳):
  - 2023.8.28 알와흐다 63' 호마리뉴: Fox Sports 박스스코어 + Sportsbrief 기사.
  - 2023.9.21 알파테흐 38' 호마리뉴: Fox/Sporting Life(1곳) + br.soccerway.com 기사('fez ótima jogada individual e rolou para Romarinho empatar', 직접 확인).
  - 2023.10.26 알하젬 26' 벤제마: dailysports.net + Vavel. (bzm.js 같은 골 행과 분·스코어·Elo 같음)
  - 2024.2.7 알타이 87' 호마리뉴: 사우디 프로리그 공식 기사(spl.com.sa 'Al Ittihad return to action with win at Al Tai' — 검색 결과 요약 인용 'Romarinho latching onto a slide pass from N'Golo Kante'; 페이지 직접 열람은 404) + Sporting Life. **근거 중간(공식 기사 본문 직접 확인 못 함)**.
  - 2024.3.16 알파테흐 45+4' 조타: Fox/Sporting Life(1곳) + Vavel 문자 중계("Kante's assist for the Portuguese", 직접 확인).
  - 2025.2.1 알콜루드 47' 카데시: Betfred(피드) + Win Sports 기사('gran asistencia de N'Golo Kanté a su compañero Hassan Kadesh', 직접 확인).
- **뺌** 2024.10.28 킹스컵 알잔달 4' 알비시: TM 단독, 검색으로 다른 출처 못 찾음.
- 실수 기록: 알잔달 경기 확인 중 fotmob.com 경기 페이지를 WebFetch로 한 번 열었음(브리프 금지 사항). 결과(도움자 표기 없음)는 판정 근거로 쓰지 않음.

## 6. 상대 Elo·라벨
- 기록 70개: 같은 경기 다른 선수 자료 39, 기존 팀×시즌 24, 직접 라벨 7.
- 직접 라벨(순위표: raw/ranks.txt, raw/tables): 리그2 2013-14 17위/20팀(Stade Lavallois), 리그2 2013-14 20위/20팀(CA Bastia → 데이터 이름 'Cercle Athlétique Bastiais'), 프랑스 5부 2013-14 4위/14팀(CA Pontarlier, CFA 2 Groupe C, 프랑스어 위키백과), 리그1 2014-15 18위(Thonon Évian — 기존 FC Évian Thonon Gaillard 라벨과 같음), 리그2 2014-15 4위/20팀(Dijon), 이라크 1부 2023-24 2위/20팀(Al-Quwa Al-Jawiya, team_order QWJ 2번째), 사우디 2부 2023-24 6위/18팀(Al-Faisaly, team_order FSY 6번째).
- 'CA Bastia' 이름 변경 이유: v1.362 tools/elo_table.js 정규화가 'CA Bastia'를 'SC Bastia'(리그1 2013-14 1584)와 같은 팀으로 묶어 충돌 1건(차이 342)이 났음. CA 바스티아(Cercle Athlétique Bastiais, 2부)는 다른 팀이라 정식 이름으로 씀 → 충돌 0. (대안: elo_table.js RAW_KEY에 'CA Bastia' 추가 — 오케스트레이터 판단)
- 2013.8.2 디종(2013-14)은 rot.js 같은 경기 라벨 '리그2 2013-14 6위/20팀 (추정, 프랑스 2부 평균 1540 모형)' 1399 재사용.
- 스크래치 rank_apply --apply: 바뀌는 행 0. 리그 도구 5개: 내 행 이동 0(표시된 ±는 포르투갈 2부 등 기존 행). elo_table: 값이 여럿인 팀-시즌 0.

### 승점 표 map 추가 필요
```
리그2 2013-14 | Cercle Athlétique Bastiais | CA Bastia | [2, 19]
리그2 2013-14 | Stade Lavallois | Laval | [2, 16]
리그2 2014-15 | Dijon FCO | Dijon | [1, 3]
사우디 2부 2023-24 | Al-Faisaly FC | Al-Faisaly | [0, 5]
이라크 1부 2023-24 | Al-Quwa Al-Jawiya | Al-Quwa Al-Jawiya | [0, 1]
```
감점 시즌: 해당 없음(내 상대 리그·시즌이 penalty_seasons.json에 없음).

## 7. 동료 교차 대조 (모두 '같음')
캉테 도움→동료 골: 마레즈 2015.12.5·2016.2.6, 바디 2016.4.17, 아자르 2017.4.8, 페드로 2018.3.18(105' 연장)·2018.12.2, 이과인 2019.2.2 ×2, 베르너 2020.11.7, 지루 2020.12.2, 풀리식 2022.1.2·2022.2.22, 지예흐 2022.1.18, 하베르츠 2022.3.10, 벤제마 2023.10.26, 아우아르 2026.1.26.
동료 도움→캉테 골: 페드로 2016.10.23, 아자르 2018.12.8·2019.4.22, 디아비 2024.10.24, 벤제마 2024.11.30·2025.3.6, 아센시오 2026.3.17.
공유 경기 많은 자료: ped 128, haz 127, gir 87, fab 81, pul 80, bzm 77, khv 74, wer 69, ziy 60, amo 59, dia 49, luk 48, aou 45 …, mas(아센시오, 페네르바흐체) 17. 대회 코드·Elo·lv 차이 0. 이번 회차 다른 판정(busquets·kimmich·pique·vela)과 공유 경기: 피케/부스케츠 바르셀로나 v 첼시(2018.2.20·3.14 CL 16강) — 캉테 E 행 없음, M 행만.

## 8. 통합 정보
- pos DM, POS_SUB ["CM"](TM 주 DM, 보조 CM; add_players가 pos_sub를 넣지 않으면 손으로), flag FR(있음), retired false.
- 색: 새 키 6개 integration.json colors(캉·레스터·첼시·알이티하드·페네르바흐체는 기존 키 값 재사용, 불로뉴는 빨강·검정).
- 우승(TM 업적 + en.wiki): UCL 20/21, LG 24/25 알이티하드·16/17 첼시·15/16 레스터, USC 21/22, UEL 18/19, CWC 21/22, DC 2018 첼시·24/25 알이티하드(사우디 컵). 페네르바흐체 2025-26 슈퍼컵은 입단 전이라 없음.
- 개인: FOY 2017 첼시(France Football 프랑스 올해의 선수), POY 16/17 PL 사무국·PFA, EPOY 16/17 FWA, XI 15/16·16/17 PFA, 18/19 유로파리그 사무국(그리말도·하베르츠 선례). 넣지 않음: UCL 시즌 스쿼드 20/21(기존 자료에 선례 없음), UCL 미드필더 오브 더 시즌 20/21(해당 키 없음), UNFP 해외 최우수 프랑스 선수, ESM·레퀴프 팀, FIFPro 월드11.
