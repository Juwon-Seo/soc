# 윌프리드 자하 (Wilfried Zaha) 판정 기록 (60라운드)

- 데이터셋 선수 id 145988 · 프리셋 `zaha` · 접두어 `WZH`(wzh.js) · 클럽 키 cpzah·munzah·carzah·galzah·lyozah·chazah
- 결과: 572경기 113골(PK 9) 64도움 44,255분. 팰리스 458·90·50 / 맨유 4·0·0 / 카디프 13·0·1 / 갈라타사라이 43·10·4 / 리옹 6·0·1 / 샬럿 48·13·8
- SOC 216.50(228위/566명), 3-peak 22.29(305위)·5-peak 21.23(275위)·10-peak 18.14(233위)·CAR 61.66(275위)

## 1. 경기·분
- 시즌별 경기·골 수는 영어 위키백과와 모두 같음(coverage_by_season.csv). 90분 추정 경기 없음.
- 2019-01-30 사우샘프턴 퇴장 87분(soccerbase·voetbalkrant·기사, 데이터셋 89분).
- 2011-02-19 상대는 셰필드 유나이티드(챔피언십). 같은 날 다른 선수 자료의 dc는 셰필드 웬즈데이 FA컵이라 다른 경기.

## 2. 골 113 (PK 9)
- 2022-04-10 레스터 65, 2022-08-20 애스턴 빌라 58: PK가 막힌 뒤 리바운드 → PK 아님(원자료 pk_word=1인 뒤쪽 것은 0으로 고침).

## 3. 도움 64 (원자료 67 − 3)
### 뺀 것
- 2011-02-01 왓퍼드 40 본: Holmesdale "collected the ball from Neil Danns". 자하는 위키백과 본문 한 곳뿐이고 리그 공식 합계 2는 QPR·왓퍼드(11-09)로 이미 참. 넣으면 SOC 217.21, CAR 같음.
- 2025-08-03 과달라하라 11 아바다: TUDN "Sepúlveda desvió la trayectoria del balón y lo mandó a propia puerta", El Imparcial·Global Sports Archive도 자책골. 리그스컵 공식은 아바다 골(도움 언급 없음). 도움은 MLS 공식 자료 한 곳뿐. 넣으면 SOC 216.96, CAR 61.71.
- 2026-03-07 오스틴 29 토클로마티(판단이 갈림): 오스틴 구단 "tapping in a deflected cross"·도움 없음, 스포팅 라이프 도움 없음. MLS 공식(indirect)·샬럿 구단 "a pass from teammate Wilfried Zaha"·AP(폭스) "played a cross ... to the back post"·WSOC는 도움. 굴절을 적은 자료가 있어 요시다 2023-09-20과 같게 뺌. 넣으면 SOC 217.20, CAR 같음.
- PK·자책골 유도, 본인 슛 리바운드, 이차 도움은 all_events의 not_assist·second_assist.
- 2011-08-16 코번트리 90·90+5 이스터: Holmesdale "low angled shot was parried by Murphy", "put away another Murphy parry from Zaha". 구단 https://www.cpfc.co.uk/news/club/on-this-day-jermaine-easter-crystal-palace-coventry-city-2011/ "initially kept out by Murphy", "another parry by Murphy" → 리바운드 확인. 2011-12 리그 공식 합계 5 = 3 + 이 둘.
### 쟁점이지만 넣은 것
- 2011-11-30 맨유 65 앰브로스: 구단 https://www.cpfc.co.uk/news/features/darren-ambrose-manchester-united-crystal-palace-memories "collecting the ball from Wilfried Zaha not far from the centre circle, he roamed forward". 스카이도 확인(6절). 빼면 SOC 214.93, CAR 61.50.
- 2012-03-27 돈캐스터 57 이스터: Holmesdale "after some neat footwork by Wilfried Zaha on the left", Sky(검색 요약만) "drilled the ball across to leave Easter with a tap-in". 반대: Sports Mole "Dikgacoi found Easter". 리그 공식 합계 5와 맞음. 빼면 SOC 215.68, CAR 61.58.
- 2025-03-01 애틀랜타 50 비엘: AP https://www.foxsports.com/articles/soccer/wilfried-zaha-has-goal-assist-in-his-debut-with-charlotte-keys-20-win-over-atlanta-united "threaded a perfect pass to a wide-open Pep Biel", Goal·theScore·MLS 공식·애틀랜타 구단("a goal and an assist"). 반대: 샬럿 구단 "half assist", 스포팅 라이프 도움 없음. 수비 접촉 기록 없음. 빼면 SOC 215.69, CAR 61.58.
- 2025-05-31 토론토 90 아계망(판단이 갈림): MLS 공식(indirect) + 샬럿 구단 "Zaha would play another delicious ball, this time leading a charging Patrick Agyemang with only one defender in his way. Pat caused enough ruckus without a foul to free the ball up". 반대: 스포팅 라이프 도움 없음, 캐나다 통신 "on a solo run". 빼면 SOC 216.41, CAR 61.65.
- 세 건을 모두 넣으면 SOC 218.36·CAR 61.71, 쟁점 네 건을 모두 빼면 SOC 213.19·CAR 61.38.
### 직접 연 자료가 한 곳뿐(2014년 8월 이전이라 넣음)
- 2011-09-13 위건 24·2011-09-20 미들즈브러 52·2011-10-01 웨스트햄 52(Holmesdale, Sky는 검색 요약만), 2012-11-10 피터버러 80(상대 구단 보고, 리그 공식 합계 8과 맞음).

## 4. 시즌·대회·상대
- 샬럿은 달력 연도, 나머지는 8월 1일 기준. 챔피언십 플레이오프는 리그 비중, 2013-05-13은 두 경기 합산(1차전 0-0, 연장 있음).
- 새 라벨: QPR 2010-11 1위(1639)·왓퍼드 2010-11 14위(1534)·웨스트햄 2011-12 3위(1624)·브리스틀 시티 2011-12 감점 전 21위(1470, 공식 20위)·레딩 2011-12 1위(1629)·크롤리 4부 2011-12 3위(1277)·엑서터 4부 2012-13 10위(1201).

## 5. 우승·수상
- 쉬페르리그 2023-24, 커뮤니티 실드 2013(61분). PFA 챔피언십 올해의 팀 2012-13: 위키백과 + Sports Mole https://www.sportsmole.co.uk/football/crystal-palace/news/pfa-championship-team-of-the-year_81910.html
- 튀르키예 슈퍼컵 2023(2024-04-07 벤치)은 출전이 없어 뺌. 다만 지예흐는 그 경기 출전이 없는데도 들어 있음.
- 챔피언십 플레이오프 승격(그릴리시·미트로비치 선례), 구단 올해의 선수 3회, 2부 올해의 선수 2013(PFA 올해의 선수는 1부만), 풋볼리그 영플레이어 2012는 항목이 없어 안 넣음.

## 6. 추가 조사 (통합 직전, 64도움 그대로)
- 2011-11-30 맨유 65 앰브로스 확인: https://www.skysports.com/football/news/7343560/united-stunned-by-palace "There seemed little danger as Ambrose received the ball from Zaha but he launched a vicious shot from 35 yards" → 구단 글과 함께 두 곳.
- 2012-11-10 피터버러 80 모리츠, 출처가 갈림: 피터버러 구단 보고 "a stunning piece of individual work from Zaha saw him flick the ball into the path of substitute MORITZ". 반대: https://www.cpfc.co.uk/news/features/2012-13-part-four-holloways-arrival/ "Holloway sent on Moritz and Aaron Wilbraham and the two combined for the former's equaliser". PA(https://www.football.co.uk/amp_3607756.shtm)는 누가 줬는지 없음 "received the ball on the left-hand side of the penalty area". 경기 당일 보고이고 리그 공식 합계 8이 이 도움을 넣어야 맞음 → 넣음 유지.
- 2011-09-13 위건 24·2011-09-20 미들즈브러 52·2011-10-01 웨스트햄 52: 새로 연 문서에 도움자 언급 없음. 스카이 경기 페이지는 첫 화면으로 돌아감(검색 요약: 위건 "Zaha raced to the byline and pulled the ball back for Ambrose"), rednbluearmy.co.uk는 연결 안 됨(검색 요약: 미들즈브러 "looped a cross to the back stick. Calvin Andrew ..."). 열어 본 곳: thepieatnight(명단·득점만), upthehammers(한 줄), 스카이 라운드업(경기 장면 없음) → 연 문서는 Holmesdale 한 곳, 넣음 유지.
- 2025-05-31 토론토 90: 새 기사 없음(CFJC 캐나다 통신 "on a solo run" 재확인, 토론토 구단 보고에 도움자 없음, Waking the Red는 검색에서 경기 뒤 기사를 못 찾음) → 넣음 유지, 여전히 판단이 갈림.
- 2026-03-07 오스틴 29: https://verdeallday.com/match-recap-cltvatx-030726/ "Bell was accountable ... first failing to clear a ball in the box ..., and then failing to snuff out Zaha's cross that found Toklomati at the far post". 굴절 언급 없음. 오스틴 구단의 "deflected cross"를 뒤집는 문구도 아님 → 뺌 유지, 여전히 판단이 갈림. 넣으면 65도움, SOC 217.20, CAR 같음. KXAN·qcnews는 429라 그만둠.
- 자동 접속이 막혀 열지 않은 곳: croydonadvertiser·newsshopper·gazettelive·cityam(robots).
