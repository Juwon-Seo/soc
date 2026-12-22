# 메디 베나티아 판정 기록 (B-420, TM 45124, 프리셋 benatia, 접두어 MBN)

## 범위
- TM performance-game 1군 공식 출전 403경기(투르 29·로리앙 1·클레르몽 62·우디네세 97·로마 37·바이에른 46·유벤투스 59·알두하일 66·카라귐뤼크 6) + TM 선수 목록 밖 2경기 = **405경기 25골(PK 0) 5도움 32,949분**.
- 마르세유(2006-07 등록, 인터토토 명단 밖만) 1군 출전 0. 모로코 대표 제외. 2021.11.7 갈라타사라이전이 마지막 공식 경기, 2021.12.9 은퇴 발표 → `retired: true`.
- TM 같은 경기 두 줄(2019.12.7 카타르 스타스컵 알아라비 원정 3466359 played / 3466377 not in squad): 출전 목록(tm_games.csv)에는 한 줄뿐 → 한 경기.

## 추가한 경기(EXTRA_M)
1. 2006.8.18 리그2 5R 그르노블 원정 1-2: TM game 58079 JSON 원정 선발 11명 + ESPN 207693 선발·교체 없음 → 90분(추정 표시 없음). 위키 3곳 리그 29 = TM 28 + 이 경기. 그 경기 다른 선수 득점 시각 차이(TM 29·45/74, ESPN 32·45/79)는 베나티아 기록과 무관.
2. 2019.1.31 카타르 스타스컵 결승 알가라파 0-1(홈): QSL 공식 보고서 "Medhi Benatia made his debut" + The Peninsula 2019.2.1 경기 기사 "Moroccan Medhi Benatia made his debut for Al Duhail ... made his presence felt with solid defence" — 출처 2곳. TM은 injured. 선발·교체 시각 없음 → 90분 추정(다섯째 값 1). 대회 코드 df(국내컵 결승, 스타스컵 = 리그컵 → 다른 선수 자료 kjc·caz는 스타스컵 조별을 국내컵으로 씀). fr.wiki 리그컵 1·it.wiki 코파 델레 스텔레 1과 맞음.
- 넣지 않음: QSL 2019-20 최종전 서술(시즌 서술일 뿐), 카타르컵 2021 준결승 프리뷰(TM 명단 밖).

## 두 번째 명단 출처 없는 TM 63경기
투르 리그2 12, 로리앙 리그컵 1, 클레르몽 컵 5(쿠프 드 프랑스 3·리그컵 2), 알두하일 카타르 국내 45 — TM 단독으로 넣음(저장소 선례: 다른 선수 카타르 국내 경기). 시즌·대회별 수는 위키 통산과 대조(coverage_by_season.csv). 설명에 밝힘.

## 출전 분
- TM 그대로(교체·퇴장 계산 차이 0). 고친 것 1: **2012.8.28 챔스 PO 2차전 브라가 120분**(UEFA lineup/events: 베나티아 선발·교체 없음. 우디네세 교체 46(윌리안스·바두)·69(페레이라·파스콸레)·81(파브리니·마이코수엘), 브라가 교체 60·94·107(연장 전후반), 1-1 연장 뒤 승부차기 4-5; TM 90).
  - 같은 경기 디 나탈레(dnt.js) M 행도 90(UEFA상 디 나탈레도 교체 없음 → 120이 맞아 보임). 고치지 않고 보고.
- 2012.10.25 영 보이스 81분 교체 아웃(사유 407, 들어온 선수 없음 = 우디네세 교체 3장 소진 뒤 부상) → TM대로 81.
- 2015.8.1 DFL 슈퍼컵: 연장 없이 바로 승부차기(ESPN 기간 1·2) → 90. 이제르·도르트문트 120.

## 골 (25, PK 0)
- 24골은 ESPN·UEFA·en.wiki 상자·QSL 보고서·AFP 기사 제목·저장소 동료 자료 중 하나 이상으로 확인(goals_check A).
- **2009.11.21 쿠프 드 프랑스 7R 이제르 원정 36분**(TM만, B): 클레르몽 구단 기사 "Eliminés aux tirs au but"(clermontfoot.com) — Yzeure 1-1 Clermont(연장), 승부차기 4-3 이제르, 득점 Benatia 36', Boulate 49', '코너킥에서 골키퍼 콜라르가 공을 놓친 뒤 베나티아가 빈 골문에 발리' + fr.wiki 클레르몽 2009-10 시즌 문서 같은 득점자·시각 → 넣음. en.wiki 통산 기록은 이 컵 경기 0(누락). TM 스코어 4-5는 승부차기 포함, 경기 1-1.
- 본인 자책골 2(2008.12.19 샤토루 7분, 2011.1.9 밀란 78분) 제외.
- 골 시각: **2018.5.9 코파 결승 둘째 골 65→64**(ESPN·en.wiki 결승 문서·Sky Sports 64, TM 65; 퍄니치 자료는 첫 골 56만 있음). 1분 차이 나머지는 TM 유지: 칼리아리 43(dnt.js 43 · ESPN·en.wiki 42), 볼로냐 2013 26(tot.js 26 · 25), 밀란 2017 29(dal.js 29 · 30), 팔레르모 2013 83(TM·ESPN 83 · en.wiki 84).

## 도움 (TM 6 → 5)
| 날짜 | 골 | 판정 | 근거 |
|---|---|---|---|
| 2009.1.16 브레스트 9' 로리오 | 넣음 | 2014.8 전 TM 단독(유형 빈칸), ESPN 득점자만. 기사 검색으로 장면 못 찾음 |
| 2009.12.4 바스티아 43' 아캥 | 넣음 | 같음 |
| 2012.9.23 밀란 40' 라네지에 | 넣음 | TM(Header) + ESPN keyEvent 도움자·해설 'headed pass following a set piece' |
| 2015.4.28 포칼 도르트문트 29' 레반도프스키 | **뺌** | ESPN 해설은 골대 맞힌 첫 슈팅에 'Assisted by Benatia', 골 문장에는 도움 없음, ESPN 도움자 없음. Sports Mole 하프타임 기사 "denied by the post but he collected the rebound before slotting home from an incredibly tight angle", 문자중계 "rattles the post with his first effort before pouncing on the rebound" → 본인 슈팅 리바운드 골 |
| 2015.11.28 헤르타 34' 뮐러 | 넣음 | TM + ESPN keyEvent 도움자·해설 'following a corner' |
| 2016.4.23 헤르타 79' 더글라스 코스타 | 넣음 | TM + ESPN keyEvent 도움자·해설 |
- 2012.2.5 피오렌티나 39' 요베티치 PK: TM이 베나티아를 상대 PK 관여(Handball)로 적음 → 도움 아님.
- 2016.3.12 브레멘 86' 레반도프스키: ESPN keyEvents 참가자 목록만(해설·TM·ESPN 선수 통계 도움 없음) → 단일 출처라 넣지 않음.

## 상대 Elo
- 같은 경기 다른 선수 자료 20, 기존 팀×시즌 값 7, 직접 라벨 3(man_benatia.py).
- 직접 라벨: 리그2 2009-10 바스티아 20위/20팀·캉 1위/20팀(league_points_other 표 — 복사본 map에 'SC Bastia': [0,19], 'SM Caen': [0,0] 추가), 이제르 `프랑스 4부 2009-10 2위/18팀 (CFA Groupe C, 리그 수준 추정)`(fr.wiki CFA 2009-10 C조 2위 92점; 같은 조 보르도 2군 2점 감점은 이제르 아래 순위만 바꿈 → 감점 전 표기 불필요). 승점 표에는 A·B조만 있어 순위 곡선 값 1156. TM 표기 'Moulins-Yzeure Foot 03'(2022 합병 뒤 이름), 수집기 자동 매칭 'AS Moulins'(3부 17위)는 오탐.
- 감점 시즌: 체세나 2010-11 16위·볼로냐 2011-12 10위·팔레르모 2012-13 19위(감점 전 순위) — 저장소 라벨 그대로.
- 다른 선수 E 행(dal·dnt·pja·rib·tot·xal 9건 + dgc·mul 도움 대상 골)과 Elo·라벨·대회 코드 모두 같음(교차 점검 차이 0).

## 대회 코드·단판
- 리그 FR2·IT1·L1·QSL·TR1, DFL 슈퍼컵·수페르코파 = df, 쿠프 드 프랑스·쿠프 드 라 리그(전부 16강까지) dc, 에미르컵 2021 8강 dk·준결승 dsf(en.wiki 2021 Emir of Qatar Cup), 에미르컵 2019 결승·카타르컵 결승 df(다른 선수 자료), 스타스컵 조별 dc, 클럽 월드컵 2020 cwc, AFC 챔스 조별 acl(리그식 ko 0, 다른 선수 자료와 같음), 2019 16강 acl.
- 두 경기 합산 1행: 2015.5.12 챔스 준결승 2차전 바르셀로나(1차전 0-3).

## 시즌·클럽
- 투르 7월 10일 기준(2006.7.28 개막전 → 2006-07). 나머지 8월 1일 기본(알두하일 2020.7.25·8월 리그 = 2019-20, index 기본 규칙). 2019.8.6 AFC 챔스 16강 = 2019-20(8월 1일 기준).
- 클럽 키: toumbn·lormbn·clfmbn·udimbn·rommbn·baymbn·juvmbn(until 2019-01-20)·duhmbn·kgkmbn.

## 우승·수상 (TM 업적 API 없음 → en·fr 위키, AIC 수상은 it.wiki 2014 문서)
- LG: 14/15·15/16 바이에른, 16/17·17/18·18/19 유벤투스, 19/20 알두하일. DC: 15/16 바이에른(결승 미출전), 16/17(미출전)·17/18 유벤투스, 2019 알두하일(에미르컵 결승 출전). SC: 18/19 유벤투스(수페르코파 2018, 2019.1.16, 부상 미출전).
- 뺌: DFL 슈퍼컵 2016(2016.8.14, TM 바이에른 마지막 행 2016.5.21, fr.wiki만), 준우승, CAF 올해의 팀(선례 없음), IFFHS 10년 팀, 아랍 선수상, QSL 시즌 팀 2019-20(en.wiki만, 원문 QPA 기사 확인 못 함), Gran Galà 최우수 중앙 수비수(it.wiki 2014 문서에 그런 상 없음 — 시즌 팀만).
- a: XI 13/14 세리에A · AIC(선수협회)(it.wiki Gran Galà 2014 시즌 팀 수비수), FOY 2013·2014 모로코(마르스 도르, en·fr wiki), FOY 13/14 로마(시즌 최우수 선수, en·fr wiki).

## 사용자 확인 필요
1. 2019.1.31 스타스컵 결승 출전(90분 추정) 넣음 — 빼면 404경기·32,859분.
2. 2015.4.28 도르트문트 도움 뺌(리바운드) — 넣으면 6도움.
3. 브라가 120분(TM 90) — 디 나탈레 자료도 90이라 함께 고칠지.
4. 클레르몽 2009 도움 2개(TM 단독, 2014.8 전 선례) 넣음 — 빼면 3도움.
5. 수페르코파 2018(미출전)·독일 포칼 2015-16·코파 2016-17(결승 미출전) 우승 포함, DFL 슈퍼컵 2016 제외.

## 보완 조사 (근거 보완 차례, 2026-12-22) — 합계 변화 없음
1. **2019.1.31 스타스컵 결승 출전 — 유지(90분 추정)**. 세 번째 출처: Goal 아랍어판 경기 기사(2019.1.31) "وشهدت المباراة الظهور الأول، للمدافع المغرب مهدي بنعطية" + "بعد تسع دقائق من هدف الغرافة الأول، حصل بنعطية على أول بطاقة صفراء"(13분 PK 골 9분 뒤 경고 → 22분 무렵 경기장에 있었음) — https://www.goal.com/ar/أخبار/الغرافة-بطلا-لكأس-قطر-على-حساب-الدحيل-في-الظهور-الأول-لبنعطية/p2zvu3wybgjw18lug6j5xzd3d . QSL 보고서(https://qsl.qa/en/al-gharafa-beat-al-duhail-stay-qsl-cup-champions)·The Peninsula(https://thepeninsulaqatar.com/article/01/02/2019/Al-Gharafa-retain-QSL-Cup-title) 모두 데뷔만, 선발·교체 시각 없음. Gulf Times·QNA·Al Raya·Al Sharq 기사는 검색에 나오지 않음. 출전이 아니라는 출처 없음.
2. **2015.4.28 포칼 도르트문트 29분 레반도프스키 골 도움 — 뺌 유지**. taz 경기 기사(https://taz.de/Halbfinale-DFB-Pokal/!5010402/): "Nach einem Fehlpass Kagawas geht es schnell, Benatia spielt einen langen Pass auf Lewandowski, der in der 30. Minute erst den Pfosten und dann aus spitzem Winkel das Tor trifft" → 본인 슈팅 골대 뒤 리바운드(Sports Mole과 같은 묘사, 출처 2곳). fcbayern.com 경기 보고는 403.
3. **클레르몽 2009 도움 2개 — 유지(2014.8 전 TM 단독 선례)**. 검색으로 La Montagne·Le Télégramme·Corse-Matin·clermontfoot.com 기사 못 찾음. 경기 결과 자료(ESPN·fr.wiki 클레르몽 2009-10 시즌 문서)는 득점자만(브레스트전 로리오 9'·브루 66', 바스티아전 야타바레 4'·브라히미 17'·아캥 43'·하레크 56'). 남은 TM 단독 도움 목록: 2009-01-16 브레스트 9' 로리오, 2009-12-04 바스티아 43' 아캥(Nicolas Haquin).
4. **2016.3.12 브레멘 86분 레반도프스키 골 — 넣지 않음 유지**. Weser-Kurier 경기 기사(https://www.weser-kurier.de/werder/profis/kapitulation-am-rollenden-ball-doc7e3b3rxg0cxpltx817o): 갈베스가 "mit einem verunglückten Rückpass Robert Lewandowski auf den Weg zum 4:0 (86.) brachte" → 상대 실수 골, 베나티아 패스 묘사 없음. ESPN 문자중계도 도움 없음. fcbayern.com 보고 403, bundesliga.com 410.
5. **우승·수상 — 변경 없음**. TM JSON API(tmapi-alpha) 업적 경로 player/45124/achievements·successes·titles, achievements/player/45124 모두 404(No route) → 공식/기사로 대조.
   - XI 13/14 AIC: UEFA.com 2014.12.15 "Pirlo named Serie A player of the year again" — https://uefa.com/news-media/news/021c-0e8ec11beb74-98e7c2d3c079-1000--pirlo-named-serie-a-player-of-the-year-again ("Medhi Benatia (AS Roma, now FC Bayern München)"), Aujourd'hui le Maroc 2014.12.17 https://aujourdhui.ma/?p=175742 (선수·감독·기자 심사). Football Italia 검색 요약에 '최우수 센터백(Chiellini·Astori 제침)' 표현이 있으나 원문 404로 확인 못 함 — 별도 수상 아니라 올해의 팀 포지션 투표로 보고 넣지 않음.
   - FOY 13/14 로마: TelQuel 2014.5.1 https://telquel.ma/2014/05/01/benatia-elu-meilleur-joueur-de-son-club_135696 · bladi.net https://www.bladi.net/mehdi-benatia-meilleur-joueur-as-rome.html (검색 요약 기준).
   - FOY 2013·2014 모로코(마르스 도르): Medias24 2014.4.15 https://medias24.com/2014/04/15/mars-dor-le-palmares-des-champions-de-lannee-2013/ , Le Matin 2015 https://lematin.ma/journal/2015/mars-d-or-2015_et-les-gagnants-sont-badr-hari-walid-regragui-mehdi-benatia-et-adam-lamhamdi/220884.html , TelQuel 2015.3.31.
   - 출전 없는 우승(수페르코파 2018·포칼 2015-16·코파 2016-17)은 그대로 둠(명단 소속 우승, hon.js 선례) — 사용자 확인 항목 유지.
