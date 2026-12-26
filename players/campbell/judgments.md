# 솔 캠벨 판정 기록

- 프리셋 `campbell`, 접두어 `SCB`(scb.js), TM 3198, CB(TM 보조 포지션 CF), 잉글랜드, 은퇴(2012.5.2 발표, 마지막 공식 경기 2011.3.19 스토크 대 뉴캐슬).
- 결과: 646경기 29골(PK 0) 17도움, 출전 55,997분. 기록 행 46(골 29·도움 17), 두 경기 합산 2행 2경기. 행 목록은 build_campbell.py 출력(campbell.json).
- 클럽별(경기·골·도움·분): 토트넘 315·15·9·26,840 / 아스널 197·11·4·17,371 + 14·1·1·1,225(2010 복귀) / 포츠머스 111·2·3·9,975 / 노츠 카운티 1·0·0·90 / 뉴캐슬 8·0·0·496.
- 클럽 키: totsc · arssc(두 시기) · porsc · ntcsc · newsc. 시즌 구분은 모두 8월 1일 기준(예외 없음).
- final_scores 한 줄: `campbell:SCB:3198`

## 범위
- TM performance-game 1군 공식 경기 645경기 + TM에 빠진 1경기 = 646(en.wiki 경력표 646경기 29골과 같음).
- **추가**: 2000-09-19 리그컵 2R 1차전 브렌트퍼드 원정 0-0, 선발(주장)·36분 교체(어깨 탈구). soccerbase 경기 페이지 291588(선발, 괄호 36)·spurs-odyssey br190900 명단 "Campbell (Capt) (sub Vega, 36)"·thfcdb 2000-01 격자 "started, subbed off"·en.wiki 경력표 2000-01 리그컵 1경기. 분이 두 출처로 확인돼 36분(90분 추정 표시 없음). 2차전(9.26)은 미출전.
- 범위 밖: 잉글랜드 대표·U21·U18, 아스널·뉴캐슬 2군, 친선.

## 날짜·출전 분
- TM 날짜 오류 4경기 고침(DATE_FIX): 1994-02-26→**03-02** 빌라 홈(soccerbase·thfcdb·topspurs), 2004-04-07→**04-06** 챔스 8강 2차전 첼시(UEFA·ESPN·soccerbase·동료 8명), 2006-03-25→**04-12** 포츠머스 원정(연기 경기, soccerbase 경기 페이지 89분 교체=TM 교체 시각·ESPN UK 196033·arsenal.com·동료 6명 ead·hen·kto·lju·rey·van), 2006-04-29→**05-01** 선덜랜드 원정(soccerbase·동료 9명). 모두 저장소 다른 선수 날짜와 같아짐(DATE_DIFF 0).
- topspurs 날짜 차이 9건은 topspurs 오기(TM·thfcdb·soccerbase 일치) — 그대로.
- 출전 분 TM 그대로, 커뮤니티 실드 2003-08-10·2008-08-10 맨유전만 120→**90**(연장 없이 승부차기, ESPN 기간 1·2·5).
- 연장 경기: 1994-01-19 피터버러(연장·승부차기, 69분 교체), 1996-03-09 포리스트·1999-04-11 뉴캐슬·2006-01-24 위건·2008-10-02 기마랑이스 120분.
- TM대로 둔 차이(사용자 확인 불필요한 작은 차이): 1994-01-12 리그컵 빌라(TM 교체 아웃 분 0 = 미상, playedMinutes 90; thfcdb 교체 아웃), 1994-02-27 첼시 원정 투입 TM 27분 / soccerbase 19분, 1995-10-04 체스터 원정 TM 풀타임 / thfcdb 교체 아웃, 1994-09-12 사우샘프턴 TM 75분 퇴장(RSSSF 퇴장 기록과 같음) / thfcdb full game.

## 골 (TM 29 = 29, PK 0)
- 2000-09-11 웨스트햄 67분: TM·soccerbase·thfcdb·spurs-odyssey·Sky Sports·premierleague.com 캠벨 골, topspurs만 히슬롭 자책골 → **골로 넣음**(헤더가 크로스바·히슬롭 맞고 들어감).
- 골 시각 고친 4개(EV_MIN_FIX, soccerbase·ESPN·en.wiki 경기 상자 세 곳 같은 값): 2003-08-27 빌라 56→57, 2004-12-19 포츠머스 76→**75**(**pvi.js 비에이라 도움 행 76 → 75 정정 후보**), 2006-12-23 셰필드 Utd 55→54, 2008-01-01 레딩 8→9.
- 그대로: 2002-12-21 미들즈브러 45(TM·soccerbase, ESPN·위키 45+1).
- 본인 자책골 2(1997-02-01 첼시 1분, 2007-11-03 뉴캐슬 16분) 골 아님.
- 29골 모두 두 번째 출처 1곳 이상 분 일치(goals_check 등급 A).

## 도움 (TM 19 → 17)
뺀 2:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 1994-11-26 리버풀 | 77 | 러덕(자책골) | 상대 자책골 유도(TM Cross) |
| 2003-11-01 리즈 원정 | 50 | 질베르투 | TM 단독(Pass). arsenal.com 'Invincibles week' 경기 보고: "Pires fired in a low cross which Sol Campbell mis-kicked", 공이 먼 쪽 포스트 질베르투에게 흘러감. Leeds United-mad 경기 보고: 베르흐캄프 프리킥 → 피레스 컷백 → 질베르투. 헛발질이라 패스 아님. statmuse는 캠벨 도움으로 적음 → 사용자 확인 |

넣은 17(모두 2014.8 전, TM 선례). 기사·경기 기록으로 장면 확인:
- 2000-05-14 선덜랜드 73 셔우드 — spurs-odyssey su140500 "Freund throw that was headed on by Sol Campbell".
- 2002-04-01 찰턴 원정 16 앙리 — spurs-odyssey review0102 rev33 "Campbell dispossessed Euell and sent Henry away", statmuse 캠벨 도움.
- 2005-11-05 선덜랜드 12 판 페르시 — 경기 기사 "Sol Campbell pumped a long ball forward…", statmuse 캠벨 도움.
- 2005-11-19 위건 원정 11 판 페르시 — 경기 기사 "Van Persie collected a short pass from Sol Campbell in midfield".
- 2006-09-09 위건 49 베나니 — BBC 경기 보고 "Campbell's towering defensive header", Irish Times "took Campbell's booming header", statmuse.
- 2008-01-05 FA컵 입스위치 원정 51 뉴전트 — TWTD 경기 보고 "Sol Campbell pumped a long ball forward between Town's central defensive pair, sending Nugent through".
- 2006-10-28 레딩 52 카누, 1997-05-03 리버풀 원정 5 앤더턴 — statmuse 캠벨 도움(장면 기사는 원문 확인 못 함).
- 쟁점으로 넣음: 2010-03-27 버밍엄 원정 81 나스리 — TM 캠벨(Pass), statmuse는 **클리시** 도움. ESPN summary는 다른 경기 자료라 못 씀. 장면 기사 없음. TM대로 넣음(빼면 16도움) → 사용자 확인.
- 장면 기사 못 찾아 TM 단독으로 넣은 8: 1993-11-27 QPR 87 앤더턴, 1993-12-11 맨시티 88 도젤(유형 빈칸), 1995-01-29 FA컵 선덜랜드 57 셰링엄(스로인), 1995-10-25 리그컵 코번트리 2 암스트롱, 1996-01-13 맨시티 66 암스트롱, 1996-04-08 미들즈브러 84 암스트롱, 1996-11-24 아스널 원정 57 신턴, 2004-03-06 FA컵 포츠머스 원정 45 콜로 투레(코너킥 뒤 투레 낮은 슈팅 — 캠벨 역할 기사 없음). 반박 기사 없음.

TM 밖 도움 후보(넣지 않음):
- 2004-09-29 챔스 로젠보리 원정 6분 륭베리: UEFA API ASSIST·Sporting Life 통계 "Sol Campbell (Asst)". 그러나 Irish Times 경기 기사는 앙리 코너킥 → 비에이라가 뒤로 → "the Arsenal captain prodded it back into the six-yard box"(그날 주장은 비에이라), UEFA.com 기사는 캠벨 언급 없음. lju.js 같은 골 도움자 없음. 엇갈려 넣지 않음(넣으면 18도움) → 사용자 확인.
- 2005-09-14 챔스 툰 90+2 베르흐캄프: UEFA API만 캠벨. 사진 설명 "캠벨의 걷어내기 → 피레스 → 베르흐캄프", UEFA.com·arsenal.com은 베르흐캄프가 수비 사이를 뚫고 마무리 — 캠벨은 그 앞 단계라 도움 아님. dbk.js와 같음(도움자 없음).
- 2006-05-07 위건 8분 피레스(ESPN 선수 통계 goalAssists 1, 어느 골인지 미상): 검색 요약은 "Campbell nodded down and Pires scored at the second attempt", Irish Times는 "Gilberto Silva flicked on from Reyes's corner, Pires forced in at the second attempt" — 엇갈리고 피레스 본인 두 번째 슈팅. 넣지 않음.

## 대회·합산
- 대회 코드: 같은 경기 다른 선수 자료 399경기, 나머지는 리그(GB1·노츠 카운티 GB4)·커뮤니티 실드 df·토트넘 컵 48경기 경기별(CUP_CODE: FA컵 3~5R·재경기 dc, 6R 1999 반즐리 dk; 리그컵 2~4R dc, 5R 1994 빌라 dk, 1998-99 준결승 윔블던 dsf·결승 레스터 df; UEFA컵 1999-2000 2R 카이저슬라우테른 elk(다른 선수 1999-2000 2R 선례)).
- 합산: 1998-09-23 리그컵 2R 2차전 브렌트퍼드(MANUAL_TIE, 1차전 9.15 원정 3-2, soccerbase·thfcdb·topspurs), 2010-02-17 챔스 16강 포르투 1차전(TM 차전 정보).

## 상대 Elo
- 같은 경기 다른 선수 18, 기존 팀×시즌 25, 직접 라벨 3(man_campbell.py). TABLE_DIFF 0.
- 직접 라벨: 블랙번 `프리미어리그 1993-94 2위 (리그 수준 추정)`(통합표에 블랙번 1993-94 없음), 선덜랜드 `챔피언십 1994-95 20위/24팀`(FA컵 4R), 브렌트퍼드 `잉글랜드 4부 1998-99 1위/24팀 (Football League Third Division, 리그 수준 추정)`(en.wiki 1998–99 Third Division 우승 85점, 승점 표 없음).
- 선덜랜드 1996-97: 기존 라벨 `프리미어리그 1996-97 19위 (감점 전 순위; 리그 수준 추정)`(penalty_seasons에 있음, 미들즈브러 3점 감점).
- 판버러 2002-03: 같은 경기 다른 선수 자료 `잉글랜드 5부 2002-03 13위/22팀 (Football Conference, 리그 수준 추정)` 1082.
- **league_points_other map 필요**: `챔피언십 1994-95` 표에 `Sunderland AFC` (지금은 순위 곡선 값 1379).

## 우승·수상(en.wiki Honours, TM 업적 페이지는 수집하지 않음)
- 우승: LG 03/04·01/02 아스널, DC 2008 포츠머스·2005·2003·2002 아스널, LC 1999 토트넘, SC 02/03 아스널(2002 커뮤니티 실드, 출전).
- 2005 FA컵: 결승 미출전(그 대회 1경기 출전) — 위키 Honours대로 넣음(사용자 확인).
- 개인: XI 03/04·02/03·98/99 프리미어리그 · PFA. 뺀 것: 프리미어리그 명예의 전당(hon.js에 선례 없음), 발롱도르 후보, 월드컵·유로 올스타(대표팀), 유소년 대회, 토트넘 올해의 선수(위키 navbox에만, 연도 미확인), 챔스 준우승 2005-06.

## 사용자에게 물을 것
1. 2003-11-01 리즈 질베르투 골 도움 제외(arsenal.com 헛발질) — 넣으면 18도움.
2. 2010-03-27 버밍엄 나스리 골 도움(TM 캠벨 / statmuse 클리시) — 넣음, 빼면 16도움.
3. 2004-09-29 로젠보리 륭베리 골(UEFA·Sporting Life 캠벨, Irish Times 비에이라 쪽) — 뺌, 넣으면 +1.
4. 2004-12-19 포츠머스 골 75분(3곳) vs TM·pvi.js 76분 — pvi.js 정정 여부.
5. 2005 FA컵 우승(결승 미출전) 포함 여부.
