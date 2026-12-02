# 존 테리 판정 기록 (2026-12-02)

TM id 3160 · 프리셋 `terry` · 접두어 `JTE` (jte.js / JTE_E·JTE_M·JTE_NOTE — src/data·index.html에 없음 확인) · 은퇴(마지막 경기 2018.5.26 챔피언십 PO 결승 풀럼전) · CB(라모스와 같은 코드) · ENG.
재현: `SOC_ROOT=<복사본> python3 players/terry/build_terry.py --out <복사본>/src/data` (`--stat` `--debug` `--ties`). 직접 라벨 `man_terry.py`, 설명 `note_terry.py`.
하셀바잉크 build 스크립트(같은 수집기 raw 형식)를 고쳐 씀.

## 결과
- 759경기 68골(PK 0) 22도움, 65,252분. E 90행(두 경기 합산 5행/5경기).
- 클럽: 첼시 717·67·21 (61,601분) / 노팅엄 포리스트(임대) 6·0·0 (480분) / 애스턴 빌라 36·1·1 (3,171분).
- 스크래치 check(v1.320, 기존 340명 + 테리): 통과(기존 선수 수치·탭 글자 동일, 콘솔 오류 없음). rank_apply 바뀌는 행 0, Elo 통합표(341명) 충돌 0.
- SOC 137.32(341명 중 285위), 3-peak 16.25(2004-05 20.81·2011-12 14.04·2014-15 13.90), 5-peak 14.53(+2009-10 12.52·2005-06 11.36), SOC-CAR 99.44.
- 클럽 SOC: 첼시 134.95, 애스턴 빌라 2.37, 포리스트 0.

## 1. 범위
- 첼시 1998-2017(TM 631, 한 키 `chejte`, 임대 복귀도 같은 키), 노팅엄 포리스트 임대 2000.3.21~5.8(TM 703, 풋볼 리그 1부리그 = 잉글랜드 2부, 프로 → 포함), 애스턴 빌라 2017-18(TM 405, 챔피언십 + FA컵 + 승격 PO 3경기 → PO는 리그(lg), 그릴리시·왓킨스 선례).
- 첼시 U21/U23(TM 9250) 2경기(2013.1.10, 2016.11.21, 0/0) 제외. 대표팀 제외.
- 총합: TM API = en.wiki 경력 표(클럽·시즌·대회별 경기·골 차이 없음, D1). soccerbase 1998-99~2015-16 709경기 골 수 같음.

## 2. 경기·출전 분·날짜
- 출전 분 TM API. D8: 퇴장 7경기는 퇴장 시각(API) 그대로. 2005.10.26 리그컵 찰턴(승부차기, 선발·교체 없음) 120분(API 90), 2011.9.21 리그컵 풀럼(52분 투입, 연장) 68분(API 38). 2000.2.20 질링엄 JSON의 '0분 교체'는 오류로 보고 API 90분.
- D7 날짜:
  - 2000.1.30 FA컵 5라운드 레스터: TM 1.31(시각 없는 경기, 베를린 0시) → en.wiki·soccerbase 1.30으로 고침(다른 선수 자료에 이 경기 없음).
  - 2004 챔스 8강 2차전 아스널 원정: TM 4.7, en.wiki·soccerbase 4.6. 기존 램퍼드·크레스포·더프·하셀바잉크 자료가 4.7 → **4.7 유지(일관성)**. 실제 날짜는 4.6(화)일 가능성이 큼 → 5명 동시 수정 여부는 오케스트레이터 결정(보고).
  - 2006 웨스트햄 홈 4-1: TM·ESPN 4.8, en.wiki·soccerbase·경기 기사(RTE 2006/0409, whufc.com 2006/april/09-april, oneindia 2006/04/09, 웹 검색 요약 '일요일 4월 9일') 4.9. 기존 램퍼드·드로그바·크레스포·로번 자료 4.8 → **4.8 유지(테리 54분 골 행 포함)**, 교차 수정 후보로 보고.
  - 첫 경기 1998.10.28 리그컵 빌라(TM UTC 10.27 23시 = 현지 10.28).
- 시즌: 모든 클럽 8월 1일 기준(TM 시즌 표기와 전 경기 일치 — build가 검사). 7월 경기 없음. seasonOf 수동 패치 불필요.

## 3. 골 (68, PK 0)
- 본인 자책골 6개(D6): 2003.3.25 아스널(FA컵 재경기) 25', 2003.12.13 볼턴 90', 2006.2.22 바르셀로나 72', 2014.3.29 팰리스 52', 2014.9.13 스완지 11', 2016.1.16 에버턴 50' → 골 아님.
- D5 2004.11.27 찰턴 원정: TM 51'·52', ESPN 47'·50', en.wiki 시즌 경기 상자 47'·50', friardale(PA) 'Chelsea took just two minutes of the second half to increase their lead when skipper Terry rose unchallenged to head home Duff's corner … In the 49th minute … again it was Terry' → **47'·50'**(ESPN·위키 일치, PA 47·49와 ±1). 
- D4 2000.2.20 질링엄 49'(ESPN 없음): soccerbase 1골, en.wiki 시즌 득점자 명단 → 유지. 2001.1.13 아스널 62': en.wiki 경기 상자 분 일치.
- D3 ESPN 오류 요약 4경기: 2006.4.8 웨스트햄 54'·2009.11.8 맨유 76' 골은 en.wiki·soccerbase로 확인(램퍼드 자료 2009.11.8 76' 도움 행과 일치).
- ESPN 대조: 64골(62경기) 득점자 테리 일치. 위키 경기 상자 67골 ±2분(찰턴 위 처리).

## 4. 도움 (TM 30 → 22)
TM API 30(JSON 31 — 2013.4.4 루빈 카잔 41' 나초 PK의 'Handball (opponent)' 행은 상대 골이라 처음부터 도움 아님, D2).
2014.8 이전 TM 일반 유형(패스·크로스·헤더·프리킥·빈칸)은 선례대로 유지, 기사가 반대하면 뺌. 'Shot on goal'은 사용자 결정 (a)(동료가 테리 슈팅 방향만 바꿈 = 도움)로 기사 확인.

뺌 8:
1. 2003.4.26 풀럼 39' 고마 — 상대 자책골(TM·ESPN 모두 자책골; PA '졸라 크로스가 크로스바 맞고 테리에게').
2. 2005.10.29 블랙번 14' 램퍼드 PK — PK 유도(PA 'Todd brought down John Terry').
3. 2006.3.7 바르셀로나 원정 90+2' 램퍼드 PK — PK 유도.
4. 2006.8.27 블랙번 원정 50' 램퍼드 PK — 유형 빈칸이나 PA 'Ooijer was adjudged to have manhandled John Terry' → PK 유도.
5. 2010.1.23 FA컵 프레스턴 47' 스터리지 — BBC(McNulty) 'Lonergan could only block John Terry's free header', PA 'came back out … whacked the rebound home' → 골키퍼 리바운드.
6. 2012.4.15 FA컵 준결승 토트넘 49' 마타 — 아이리시 타임스(가디언 기사) 'Luiz's near-post header was saved … Terry and Ledley King leapt to meet the rebound with the ball squirting away for Mata' → 골키퍼 선방 뒤 상대와 다툰 흐른 공(TM Header와 모순).
7. 2014.3.18 챔스 갈라타사라이 42' 케이힐 — PA 'Muslera saved but pushed the ball back … Cahill lashed it in' → 골키퍼 리바운드.
8. 2015.12.26 왓퍼드 32' 디에구 코스타 — 2014.8 이후, TM 테리(빈칸) vs ESPN 케이힐, PA 'Terry headed down off Cahill's back' → 두 출처 일치 없음·다른 독립 출처 2곳 없음 → 뺌(dco.js 행도 도움자 없음).

넣음(판정 필요했던 것):
- 2010.1.3 FA컵 왓퍼드 5' 스터리지 (TM 'Shot on goal'): PA(friardale/Sky/Fox/Irish Examiner 같은 통신 = 1곳) 'Alex headed down for John Terry to fire the ball into the six-yard box, where Sturridge pounced', Irish Times 'a predatory finish to turn in John Terry's wayward volley', myjoyonline(다른 통신) 'stabbed home a John Terry volley … Sturridge turned in at the back post' → 테리 발리를 동료가 방향만 바꿈(상대·골키퍼 접촉 언급 없음) → 사용자 규칙 (a) 도움.
- 2010.4.10 FA컵 준결승 빌라 67' 드로그바 (TM 'Shot on goal'): AP(foxsports) 'Malouda's badly directed corner was poorly cleared to Terry, whose left-foot drive appeared to be going wide but was turned in by Drogba from six yards', avfchistory 'Drogba turning in John Terry's shot', PA 'Dunne could only head the ball straight to Terry and his mis-hit shot fell to the unmarked Drogba' → 상대 접촉은 슈팅 전(던의 헤더가 테리에게), 슈팅 뒤는 드로그바 방향 전환 → 사용자 규칙 (a) 도움. (오케스트레이터 메모는 '반대 기사 없으면 제외'였으나 AP·빌라 기록 두 곳이 '테리 슈팅을 드로그바가 꺾어 넣음'으로 명시 → 규칙 (a) 적용. 다르게 보면 22→21.)
- 2012.1.2 울브스 54' 하미레스 (Header): PA 'Terry attacked a Juan Mata corner but managed only the slightest of touches and the ball broke to the Brazilian' — 테리 헤더의 살짝 닿은 터치가 마지막, 상대 접촉 언급 없음 → 유지.
- 2010.3.7 FA컵 스토크 35' 램퍼드 (빈칸): PA 'Terry laid the ball into the path of Lampard', AP(arabnews) 'set up for the shot by Terry' → 유지(lam.js 행 도움자 'John Terry'와 일치).
- 2014.10.21 마리보르 13' 레미, 2014.11.5 마리보르 73' 마티치, 2018.4.28 더비 84' 그래반: TM+ESPN 일치(2014.8 이후 규칙 충족).
- 2013.9.21 풀럼 84' 미켈: TM+ESPN+PA.
- TM 단독 유지 16개(2014.8 이전): 2002.1.20 구드욘센(PA 크로스), 2003.3.22 스타니치(PA 플릭온), 2003.4.21 그뢴키에르(PA 롱패스), 2003.12.13 크레스포(PA 헤더 떨굼), 2004.2.1 블랙번 88' 글렌 존슨(기사에 도움자 언급 없음, TM Pass), 2004.10.30 갈라스(PA), 2006.9.30 빌라 3' 드로그바(PA·avfchistory '로번 프리킥이 혼전을 만든 뒤 드로그바 발 앞에' — 테리 헤더 언급 없으나 반대도 아님, TM Header), 2006.10.31 바르셀로나 드로그바(PA 'with captain John Terry assisting'), 2006.11.5 토트넘 마켈렐레(기사 도움자 언급 없음), 2008.3.19 토트넘 드로그바(PA 'Terry set up the opener'), 2010.1.16 선덜랜드 애슐리 콜(PA), 2010.2.7 아스널 드로그바(PA 'set up … with a glancing header'), 2010.8.28 스토크 말루다(PA), 2010.9.15 질리나 아넬카(기사 도움자 없음), + 위의 울브스·스토크(A_CHECK 표기). 
- 확인 못 한 것(넣었음, 선례): 2004.2.1 존슨, 2006.9.30 드로그바, 2006.11.5 마켈렐레, 2010.9.15 아넬카 — 기사에 도움자 서술 없음.

## 5. 상대 Elo
- 같은 경기 다른 선수 자료 75행, 기존 팀×시즌 값 13행, 직접 라벨 2행(man_terry.py).
- 직접 라벨: 질링엄 1999-00 `잉글랜드 3부 1999-00 3위/24팀 (Football League Second Division, 리그 수준 추정)`(en.wiki 1999–2000 Football League table2, 3위 → PO 승격) → 1481(승점 모형); 스카버러 2003-04 `잉글랜드 5부 2003-04 15위/22팀 (Football Conference, 리그 수준 추정)`(en.wiki 2003–04 Football Conference) → 1194(텔퍼드 2003-04 라벨 형식과 같음).
- ranks_elo_check MISS의 나머지(바이킹 2002, 스파르타크 2010, 스테아우아 2013-14, 로센보리 2007 등)는 G/A 행이 없거나 이미 표에 있음(E 행은 질링엄·스카버러만 새 팀×시즌).
- 상대 이름 'FCSB' → 'Steaua Bucharest'(마타·오스카 등 같은 경기 표기).
- 스크래치: league_rank_apply 바뀌는 행 0, 리그 도구 4개 테리 행 관련 이동 없음(표시된 ±1~3은 기존: 세군다 1997-98 −1, 에이르스터 디비시 1991-92·2000-01·2022-23 +1, 포르투갈 2부 2015-16 −3), Elo 통합표 341명 값이 여럿인 팀-시즌 0.

### 승점 표 map 추가 필요
```
잉글랜드 3부 1999-00 | Gillingham FC | Gillingham | [0, 2]
```
(스크래치 elo/league_points_other.json에 적용한 뒤 값 계산.)

## 6. 대회·합산
- 리그 lg: GB1·GB2·EFD2(포리스트 2000)·POCC(빌라 PO 준결승 2경기·결승).
- FA컵·리그컵: 16강까지 dc(FA컵 5라운드 'Round of 16' 포함), 8강·6라운드·6라운드 재경기 dk, 준결승 dsf(리그컵 준결승 두 경기 포함), 결승 df. FA컵 재경기 단판(사우스엔드 2009.1.14 TM '3rd round 2nd leg'는 재경기 → 합산 아님, D9).
- 커뮤니티 실드·UEFA 슈퍼컵 2013 df(다른 선수 자료 같은 경기 df).
- UEFA컵 1라운드 elq(2001 레프스키·2002 바이킹), 2라운드 elk(2001 하포엘). 컵위너스컵 1999 8강 elk(아넬카 선례). 유로파리그 2012-13 32강·16강·8강 elk, 준결승 elsf(마타 자료와 같음). 챔스 clq·clg·cl16·clk·clsf·clf(2008 결승 120분 승부차기).
- 합산(원정 다득점·연장): UEFA 대회 전부, 리그컵 준결승. 챔피언십 PO 준결승은 원정 다득점 없음·연장. 2002 바이킹 두 경기는 TM 연결 없어 날짜로 짝지음(D9, 983072 2-1 / 983119 2-4).
- 합산 기록 5행: 레프스키 2001 2차전, 바이킹 2002 2차전, 바르셀로나 2005 16강 2차전, 나폴리 2012 16강 2차전, 스테아우아 2013 16강 2차전.

## 7. 같은 경기 기존 선수 대조
- 일치(분·스코어·대회·Elo·lv): 램퍼드→테리 골 14(2004.9.14·9.29, 2005.1.30·12.10, 2006.4.15, 2008.3.15·10.22, 2009.11.8, 2010.1.30·3.7, 2011.3.7·10.15·10.29, 2012.3.14), 테리→램퍼드 골 2010.3.7 35'(lam.js note 'John Terry'), 마타→테리 7, 파브레가스 4, 더프 3(2005.3.8·12.3·2006.3.22), 로번 3, 하셀바잉크 2, 오스카 2, 디에구 코스타 1(2014.12.26), 루카쿠 1(2012.5.13), 토레스 1, mrn.js 1(2013.3.30).
- **불일치(보고)**:
  1. duf.js 2004.11.27 찰턴 원정 더프 도움 행 51'(테리 골 1-0 → 2-0): 이 판정은 47'(ESPN·en.wiki·PA). 분 차이 4 → 더프 행을 47'로 고칠지 결정 필요(테리 골 스코어 1-0은 같음).
  2. 도움자 표기만 다름(값 영향 없음): dro.js 2006.9.30 3'·2006.10.31 93'·2008.3.19 3'·2010.2.7 8'·2010.4.10 67', mld.js 2010.8.28 32', anl.js 2010.9.15 28', crs.js 2003.12.13 22' — 득점자 행 note 0, 테리 자료는 도움. 원하면 note를 'John Terry'로.
  3. 날짜(2절): 2004 아스널 원정(4.6 추정)·2006 웨스트햄(4.9) — 기존 4명씩과 함께 고칠지.
- dco.js 2015.12.26 32' 도움자 없음 — 이 판정(뺌)과 일치. mat.js 2012.4.15 49' 도움자 없음 — 일치.
- 이번 회차 병렬(로버트슨·베인스·알라바·디마르코): 테리 자료에 G/A가 있는 공유 경기는 없음(테리 골 상대: 에버턴 2003.4.21 도움·2006.2.8 FA컵·2011.10.15·2016.1.16 — 베인스는 2007-08부터 에버턴, 2011.10.15·2016.1.16 에버턴전 공유 가능, 위건 2005.12.10·2009.2.28 테리 골 — 베인스 위건 2002-07 → 2005.12.10 공유 가능; 헐 시티 로버트슨 2014-17: 테리 G/A 없음; 알라바: 2012 챔스 결승 테리 결장, 2013 슈퍼컵 알라바 명단 외). 병렬 파일은 아직 없어 대조 못 함 → 같은 경기 Elo/lv는 통합표 값이라 같아야 함.

## 8. 시즌·클럽
- 모든 클럽 8월 1일 기준, 수동 seasonOf 패치 없음. 클럽 경계 TM 이적 기록: 포리스트 임대 2000.3.21~2000.5.8(until 2000-05-09), 빌라 2017.7.3.
- 새 클럽 키 3개: chejte(첼시, 두 번)·nfojte(노팅엄 포리스트 (임대))·avljte(애스턴 빌라). 색: 첼시 chejfh·포리스트 nfostj·빌라 avljgr 값 재사용.

## 9. 우승·수상 (TM 업적 + en.wiki)
- UCL 11/12(결승 정지 결장, 그 시즌 챔스 출전 → 사용자 규칙대로 포함), UEL 12/13(결승 명단 제외, 그 시즌 유로파 5경기 출전 → 포함), LG 16/17·14/15·09/10·05/06·04/05, DC 2012·2010·2009·2007·2000(1999-2000 FA컵 4경기 출전), LC 2015·2007·2005(TM '2005' 중복 1개 제거, D10), SC(커뮤니티 실드) 09/10·05/06.
- UEFA 슈퍼컵·클럽 월드컵 우승 없음(2012 클럽 월드컵 미출전·준우승, 2013 슈퍼컵 준우승).
- 개인: POY 04/05 프리미어리그 · PFA(선수협회), XI 14/15·05/06·04/05·03/04 프리미어리그 · PFA(선수협회)(en.wiki PFA Team of the Year 목록). FIFPro World XI·UEFA 올해의 수비수·UEFA 올해의 팀·월드컵 올스타는 기존 키/규칙에 없어 넣지 않음(카카 선례: 포지션별 상 제외).
- 준우승 제외.

## 10. 미확인
- 2004.2.1 존슨·2006.9.30 드로그바·2006.11.5 마켈렐레·2010.9.15 아넬카 도움: TM 단독(기사 도움자 언급 없음).
- 2010.4.10 드로그바 도움: 규칙 (a) 해석(슈팅이 빗나가던 공을 동료가 꺾음).
- 날짜 2건(2004.4.6/7, 2006.4.8/9) 교차 수정 여부.
