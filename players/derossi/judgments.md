# 다니엘레 데 로시 (Daniele De Rossi) 판정 기록

- Transfermarkt 5947, ESPN 16207. 접두어 DDR(src/data/ddr.js·DDR_ 상수 미사용 확인), 프리셋 `derossi`, 클럽 키 `romddr`·`bocddr`(미사용 확인), 국기 IT, 은퇴(2020.1.6 발표, 마지막 경기 2019.12.8 로사리오 센트랄 원정 71분).
- 결과: 623경기 64골(PK 8) 55도움 50,237분 — AS 로마 616·63·55(49,805분), 보카 주니어스 7·1·0(432분). 골·도움 기록 119행, 두 경기 합산 16행/14경기.
- 빌드: `python3 players/derossi/build_derossi.py` (스크래치: `SOC_ROOT=<복사본> … --out <복사본>/src/data`). 직접 라벨 `man_derossi.py`, 설명 `note_derossi.py`. 말디니 build를 고친 것(같은 수집기 raw 형식). `--stat`·`--debug`·`--ties`로 점검.

## 1. 범위
- TM performance-game 시니어 클럽 공식 경기 623경기 전부(세리에A 459, 코파 이탈리아 55, 수페르코파 4, 챔스 61 + 예선 2, UEFA컵 13, 유로파리그 18 + 예선 4, 아르헨티나 1부 5, 코파 아르헨티나 1, 리베르타도레스 1). 로마 유스·리저브 기록 없음. 모든 시즌 1부(프로).
- 시즌·대회별 경기·골은 en/it 위키백과 경력 표와 같음(tm_vs_wiki.csv 차이 없음). it.wiki 시즌 문서 합계 차이(D4: 2003-04 세리에A 16 vs 17, 2017-18 23 vs 22)는 경력 표·calcio-seriea가 TM과 같아 TM.

## 2. 중단·무효·몰수 경기 (D1~D3)
| 경기 | 판정 | 근거 |
|---|---|---|
| D1 카타니아 원정(세리에A 2011-12 18라운드) | **날짜 2012-01-14**, 55분, 28분 골 | 1.14 65분(후반 20분) 1-1에서 폭우로 중단, 남은 25분을 2.8에 치름(재경기 아닌 재개, 1-1 그대로). 데 로시·토티는 1.14에 교체돼 2.8에는 없었음(l'Unità 2012.2.9 "la Roma non ha neppure portato Totti e De Rossi", Al Jazeera·Fox 2012.1.14, ilpallonaro). 선례: 중단 경기는 선수가 실제 뛴 날짜(fdm·nba 2024.12.1 피오렌티나전 시작일, avd 시작일, dim은 재개분 골이라 재개일, imu는 재개분만 뛰어 재개일). TM·ESPN 2.8, calcio-seriea·it.wiki 1.14 |
| D2 2008.10.29 삼프도리아전(5분 중단), 2011.1.30 볼로냐 원정, 2014.2.2 파르마전 | 넣지 않음, 재경기(2009.1.14·2011.2.23·2014.4.2)만 셈 | 무효 뒤 처음부터 재경기. 말디니 D2(1988 즈베즈다 안개)·D5 선례, TM·위키백과와 같음. 데 로시 골 없음(calcio-seriea) |
| D3 2004.9.15 챔스 디나모 키이우전 | 출전 45분만(골·도움 없음) | 하프타임 심판(프리스크) 피격으로 중단, 0-3 몰수. 말디니 2005.4.12 인테르 원정·rso 선례(출전 인정) |

**토티 자료와 불일치(보고):** tot.js는 같은 경기를 2012-02-08로 적음(E 행 `["a","Calcio Catania",1680,"lg",28,0,1,…,"2012-02-08",…,"Daniele De Rossi"]`, M 행 `["2012-02-08","Calcio Catania","lg",58]`). 선례대로면 토티도 1.14(토티도 1.14에 교체). 날짜만 바뀌고 같은 시즌·같은 Elo라 SOC 값은 그대로 — 오케스트레이터가 tot.js 두 행을 2012-01-14로 고칠지 결정 필요. 데 로시를 2.8로 맞추려면 build의 DATE_FIX 한 줄만 지우면 됨.
- finals.js: TM 날짜가 2.8이라 `final_scores.py`가 2012-01-14 Catania 행을 'TM에 없음'으로 냄 → 최종 1-1(데 로시 골이 마지막 동점골) `"2012-01-14|Catania FC":[1,1,0]`을 손으로 넣어야 함(토티 키도 함께 확인).

## 3. 날짜(현지)
- TM date_local 그대로. 자정 자리값(2003-12-16T23:00Z 팔레르모 CIT, 2010-05-04T22:00Z CIT 결승)은 현지 12-17·05-05(it.wiki·ESPN과 같음). 보카 저녁 경기(UTC 22~23시)는 아르헨티나 현지 날짜(알마그로 2019-08-13 = mac.js).
- 다른 선수 자료와 같은 상대·하루 차이 날짜 0.

## 4. 골 (64, PK 8)
- TM 64골 = it.wiki 시즌 경기 상자 = 위키 경력 표; ESPN 61골 같음(ESPN 없는 3경기: 2005.1.26 CIT 피오렌티나, 2007·2008 수페르코파), calcio-seriea 2002-03~2017-18 리그 42골 같음.
- 시각 차이(D5) 모두 TM: ESPN과 2분 넘게 다른 골 없음. it.wiki 2009.8.30 유벤투스 49분(TM·ESPN 35) 등은 TM.
- PK 8(TM penGoals = it.wiki 'rig'), 2015.1.20 CIT 엠폴리 114분 연장 PK 포함. 자책골 2018.4.4 바르셀로나 38분 제외. 승부차기 킥(2002.12.17 트리에스티나, 2008.8.24 인테르) 제외.

## 5. 도움 (TM 경기 JSON 61 → 55)
| 날짜 | 골 | TM 유형 | 판정 |
|---|---|---|---|
| 2011-01-22 칼리아리 22' | 토티 PK | Penalty: Fouled player | 뺌(PK 유도) |
| 2013-03-03 제노아 16' | 토티 PK | Penalty: Fouled player | 뺌 |
| 2014-10-18 키에보 33' | 토티 PK | Penalty: Fouled player | 뺌 |
| 2015-04-12 토리노 58' | 플로렌치 PK | Penalty: Fouled player | 뺌 |
| 2012-03-24 밀란 53' | 이브라히모비치 PK(상대 골) | Handball (opponent) | 도움 아님(API 도움 수에도 없음) |
| 2010-11-10 피오렌티나 51' | 보리엘로 | Pass | **뺌**: ESPN 중계 글 "Assisted by Jérémy Menez", FotMob도 메네즈 — 2014.8 이전이라도 두 출처가 반박 |
| 2010-03-24 볼로냐 48' | 리세 | Shot on goal | **넣음**(사용자 규칙 a): ESPN 중계 글 "De Rossi shot … blocked" 뒤 "Goal … Riise … Assisted by Daniele De Rossi", 블리츠 쿠오티디아노 평점 기사 "Trova la rete del vantaggio con una deviazione"(리세가 방향을 바꿈) — **확인 필요**(블록이 상대 수비였다면 리바운드라 빼야 함) |
| 2012-03-24 밀란 44' | 오스발도 | Shot on goal | **넣음**(사용자 규칙 a): UEFA.com "Osvaldo popped up to redirect Daniele De Rossi's shot past Christian Abbiati", AP(폭스스포츠) "De Rossi, whose shot was turned in by Osvaldo", ESPN·FotMob 데 로시 도움. ESPN 중계 글은 직전 "Attempt blocked"로 적음 — **확인 필요** |
| 2013-03-17 파르마 7' | 라멜라 | Shot on goal | **넣음**(사용자 규칙 a): 블리츠 쿠오티디아노 경기 기록 "tiro-cross di De Rossi, Lamela in scivolata devia in rete", 평점 "Suo l'assist per il gol di Lamela". ESPN 중계 글 "De Rossi shot … misses to the left" 뒤 라멜라 근거리 골 |
- 나머지: TM+ESPN 같이 17개(2011-12 이후; 2014.8 이후 도움 10개는 모두 TM+ESPN, 2012.12.22 라멜라는 FotMob 도움 없음이나 TM+ESPN 두 출처라 넣음), 2014.8 이전 TM 단독 35개(일반 유형, 반박 없음 — FotMob이 2010.9.25 부치니치·2010.9.28 보리엘로·2011.4.23 페로타 3개 확인).
- ESPN 단독 도움(D8) 2개 넣지 않음: 2018.4.28 키에보 65' 엘 샤라위(ESPN·FotMob=같은 Opta 계열; AS 로마 공식 보고서 "runs at the Chievo box from the left … cuts inside", 스카이 이탈리아 "coast to coast" — 반박), 2018.9.26 프로시노네 2' 윈데르(ESPN만; AS 로마 공식 보고서 "impressive individual goal", 사커웨이는 데 로시 표시 — 집계 사이트). els.js 2018-04-28 65분 골 행은 도움자 칸이 없어 불일치 없음.

## 6. 출전 분
- TM API 그대로(610경기 JSON 선발·교체와 같음, 13경기 차이 = 퇴장 12 + 중단 1(D3)). ESPN과 다른 2004.5.9 교체 시각(TM 83 / ESPN 79)은 TM.

## 7. 대회 코드·합산
- IT1·AR1N lg. CIT: 16강·Round of 16 dc, 8강 dk, 준결승 dsf, 결승(단판·두 경기) df. SCI df. ARCA 2라운드 dc(mac.js와 같음). CLI 8강 2차전 libk(mac.js 같음).
- CL: 조별 clg, 16강 cl16, 8강 clk, 준결승 clsf; CLQ clq. UEFA컵: First Round elq(말디니 선례), 2·3라운드·intermediate·16강 elk, 조별 elg. ELQ elq, EL: 조별 elg, Second Round(2009-10 32강)·intermediate stage(32강)·16강 elk.
- 합산: UEFA 대회·CIT 원정 다득점+연장(말디니 선례), 리베르타도레스 2019 원정 다득점·연장 없음(mac.js [1,0,0,0,1,0]과 같음). 16행 모두 다른 차전 TM. finals: 2010-02-04 CIT 준결승 1차전 우디네세 '2차전 못 찾음'(final_scores 출력) — 1차전 단독 표시로 충분한지 오케스트레이터 확인.
- 같은 경기 다른 선수 출전 행 대회 코드 불일치 0(토티 362·제코 116·메네즈 99·엘 샤라위 89·몬텔라 87·카사노 68·제르비뉴 68·살라 60 등 20개 파일). 상대 팀 선수(로마를 상대로 한 행, 네스타·칸나바로·퍼디낸드·키엘리니·말디니·카푸 등) 대회 코드 불일치 0.

## 8. 상대 Elo
- 119행: 같은 경기 다른 선수 자료 59, 같은 팀×시즌 값 59, 직접 라벨 1.
- 직접 라벨: `불가리아 1부 2009-10 2위/16팀 (A Group)` CSKA 소피아(en.wiki 2009–10 A Group: 리텍스 우승, CSKA 2위) → 1483(league_era_normalize 불가리아 2009-10 이동 0).
- 이름: TM 'FC VSS Kosice (2005 - 2017)' → 'MFK Kosice'(같은 경기 tot.js·men.js 표기, 값 1335). SAME 줄 필요 없음.
- 수집기 MISS 5개 중 Gaziantepspor 2003-04·Tromsø 2005·Spezia 2015-16은 골·도움 없는 경기라 라벨 불필요. 
- 감점 시즌: 기존 라벨 재사용(세리에A 2005-06·2006-07·2010-11·2011-12·2014-15 '감점 전 순위'). 세리에B 2015-16(스페치아, 노바라 −2·란차노 −4)은 골·도움 행이 없어 해당 없음. 새 감점 사례 없음.
- 승점 표 map 추가 필요: 없음. league_rank_apply --apply 바뀌는 행 0, elo_table.js 값이 여럿인 팀-시즌 0.

## 9. 다른 선수 자료 대조(모두 같음)
- 데 로시 골에 다른 선수 도움 10: tot×8(2005.8.28·2007.4.10·2009.8.6·2009.9.20·2010.9.11·2011.9.11·2011.12.12·2013.8.25), dze(2017.5.28), mac(2019.8.13).
  - tot 2012-02-08 카타니아 28분 도움 → 데 로시 골은 2012-01-14(2절, 날짜만 다름).
- 데 로시 도움 → 다른 선수 골 13: tot×6(2006.11.26·2007.3.11·2007.10.7·2009.8.20·2010.5.1·2016.5.2), dze×2(2017.2.7·2018.4.10), csn×2(2003.10.19·2004.2.22), men×2(2008.12.6·2008.12.21), mnt(2004.9.12), sal(2016.10.15) — 날짜·분·스코어·대회·Elo·lv·합산 같음.
- 뺀 TM 도움의 타인 골: tot 2011.1.22·2013.3.3·2014.10.18 PK(토티 자료 골 행만, 도움자 칸 영향 없음).
- 이번 회차 병렬: 네스타(nes.js, 라치오 더비 15경기)·칸나바로(fcn.js 7경기)·퍼디낸드(rfe.js 맨유 5경기) — 로마 상대 출전 행 대회 코드 같음, 공유 골·도움 행 없음. 마케렐레 공유 경기 없음(파일 없음 시점).

## 10. 클럽·시즌·포지션
- romddr(AS 로마, 2001~2019, until 2019-07-01), bocddr(보카 주니어스, 2019, until null). 시즌 jul10(토티 romtt·맥알리스터 bocma와 같음; 2009.7.30 유로파 예선 겐트 1차전 = 2009-10). 색 romddr ["#990A2C","#FBB900"], bocddr ["#103F79","#F3B229"](기존 로마·보카 키와 같음).
- POS DM, POS_SUB ["CM","CB"] (TM API player/5947: 주 Defensive Midfield, 보조 Central Midfield·Centre-Back; tools/tm_positions.json에는 없음).

## 11. 우승·수상
- 영어 위키백과 Honours(TM 업적 미사용). DC 06/07·07/08 로마, SC 07/08 로마(2007.8.19 결승 골), LG "2020 보카"(아르헨티나 1부 2019-20, 리그 5경기 출전 → 사용자 규칙대로 넣음; 맥알리스터 표기와 같음).
- FOY "2009 로마"(세리에A 이탈리아 올해의 선수, AIC 오스카 델 칼초 — 델 피에로·토티 FOY 선례). 넣지 않음: 세리에A 올해의 젊은 선수 2006(분류 없음), 이탈리아 올해의 운동선수 2010, 불가렐리 넘버 8 2017, 명예의 전당 등. 대표팀 기록 제외.

## 12. 스크래치 검증
- 최소 복사본(src·tools·elo·tests·package*.json, node_modules 링크)에서 add_players(앵커 maldini) → 리그 도구 5개(이동 0; 세군다 1997-98 −1·포르투갈 2부는 기존 행, 무관) → league_rank_apply --apply(바뀌는 행 0, ddr.js 동일) → elo_table.js(값 여럿 0) → ddr.js 재빌드 동일 → build → verify check.

## 13. 검증 결과 (복사본)
- verify.js check: 기준 405명 동일(탭 글자 달라진 선수 0), 추가 다니엘레 데 로시, 콘솔 오류 0 — 통과.
- 합계 SOC 137.97 · 623경기 64골 55도움 · 50,237분. 로마 137.51(616·63·55), 보카 0.46(7·1·0).
- 3-peak 14.92 · 5-peak 13.39 · 10-peak 11.06 → SOC-CAR ≈ 39.37.
- 최고 시즌: 2009-10 17.98, 2007-08 14.56, 2008-09 12.23, 2005-06 11.11, 2010-11 11.06, 2016-17 11.04, 2004-05 10.12.
