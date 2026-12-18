# 헨리크 라르손 판정 기록 (larsson, HLR, Transfermarkt 3514)

결과: 629경기 353골(PK 29) 94도움, 51,034분 · SOC 357.36(336명 중 77위) · 최고 3시즌 48.87 · 5시즌 41.73.
클럽별: 헬싱보리 106·51·23(1992 인터토토 2경기 + 2006~09 104경기), 페예노르트 136·39·11, 셀틱 315·241·56, 바르셀로나 59·19·4, 맨유(임대) 13·3·0.
재현: `SOC_ROOT=<복사본(elo/league_points_other.json에 mapneed.txt 69줄 반영)> python3 players/larsson/build_larsson.py --out <복사본>/src/data`. 맵을 안 넣은 원본 elo로 돌리면 69개 팀-시즌이 순위 곡선 값이 됨(hlr.js는 맵 반영본).

## 1. 범위
- 회가보리 BK 1989~91: 스웨덴 4부(디비전 3) 아마추어(sv.wiki: 레저 지도사로 일하며 뜀) → 프로 리그 규칙(v1.159)으로 제외(위키 64경기 23골). 2012 로 IF·2013 회가보리 복귀 각 1경기도 아마추어 → 제외.
- 헬싱보리 1992(디비전 1 쇠드라 = 2부)·1993(알스벤스칸): 2부 프로 여부 애매 → v1.163 경계 규칙: 통산 기록(en/sv 위키 61경기 51골, TM 통산)에 들어가므로 포함. 다만 경기 단위 출처는 TM의 1992 인터토토컵 3경기뿐(리그·컵 경기 목록·득점 시각을 RSSSF·위키·웹에서 못 찾음) → 크레스포·리켈메·즐라탄 말뫼 선례대로 경기 단위 자료가 있는 것만 넣고 나머지(1992 31경기 34골, 1993 30경기 17골)는 NOTE에 공백으로 적음.
- 1992.7.5 인터토토 브뢴뷔전(4-3, 라르손 4골): TM 리포트에 골 순서만 있고 분이 모두 0. 웹 검색(위키 1992 인터토토, 덴마크·스웨덴어 검색)으로 분을 못 찾음 → 라울 선례(골 시각 없는 경기는 경기째 뺌)로 제외. **사용자 확인 요청**: 원하면 순서대로 추정 분으로 넣을 수 있음(골 전 스코어 0-0·1-0·2-0·3-0은 확정).
- 옛 인터토토컵(1992, UEFA 공식화 전 조별리그): 엘베르(1992 그라스호퍼)·네드베드(1994 스파르타) 선례대로 공식 경기로 보고 유로파 예선 비중.
- 로열 리그 2006-07(헬싱보리 3경기 2골, wiki 'other'): 북유럽 3개국 리그 단체가 만든 상업 대회(UEFA·각국 협회 주관 아님), 선례 없음, TM에도 없음 → 제외(NOTE 기재).
- 코파 카탈루냐(4경기 3골): 지역 대회 → 제외(선례).
- 스벤스카컵 2006 결측 3경기 3골(7.6 함마르뷔 3-1, 7.27 데예르포르스 3-0, 8.19 엘프스보리 4-4 승부차기 — en.wiki 2006 Svenska Cupen·RSSSF zwedcup06은 결과만, 스웨덴 라디오 기사는 엘프스보리전 '둘째 골'만): 골 시각 출처 없어 제외. 2007·2008 컵 각 1경기(위키 표만)도 제외.
- 페예노르트 KNVB컵 결측(위키 29경기 7골 vs TM 14경기 2골): 경기 단위 출처 못 찾음 → 제외, NOTE.
- **추가**: 1999.1.23 스코틀랜드컵 3R 셀틱 3-1 에어드리어니언스, 라르손 3분(0-0) — en.wiki 1998-99 셀틱 시즌 문서 + thecelticwiki 경기 문서(Larsson 3, Stewart 49 og, O'Donnell 51) 두 출처. 출전 90분 추정. 상대: 1998-99 스코틀랜드 2부 4위/10팀(en.wiki 표, SPFL 기록 인용).
- 셀틱 1998-99 리그 TM 28골 vs 위키 29골: 어느 경기인지 특정 못 함 → TM, NOTE.

## 2. 날짜
- 3828600 셀틱 5-0 던펌린: TM 2002.6.8 → 2002.2.9(en.wiki 시즌 문서, BBC 1808229 링크, 라르손 12·32·43분).
- 55666 아스널-맨유 TM 2007.1.20 → 1.21, 55693 토트넘-맨유 2.3 → 2.4(긱스·스콜스·호날두·루니·박지성 자료와 같은 날, 실제 일요일 경기).
- 자정(22~23시 UTC) 108경기: 경기장 시간대로 바꾼 TM 날짜 유지(페예노르트 60경기가 일요일 — 당시 에레디비시 관례와 맞음, 코파 델 레이 1.26·2.1은 en.wiki와 같음). 페예노르트 데뷔 비테서전 TM 11.21 vs nl.wiki·soccerway 11.20: 출전 행만이라 TM 유지, NOTE 기재(**확인 필요**).
- 동료 자료와 날짜 대조: 위 맨유 2경기 외 차이 없음.

## 3. 골
- TM 356 − 브뢴뷔 4 + 에어드리 1 = 353. PK 29(TM penGoals와 같음). 1997.8.26 티롤전 45+1 자책골 제외.
- 1995.9.14 리에파야전: TM 2골(2·61분) vs RSSSF 선수 목록 1골. 보고서 못 찾음(DFB 데이터센터 접속 불가). TM 경기 기록은 7골 전체 순서가 있고 위키 시즌 합계 13골도 TM과 같음 → TM 유지(**불확실**, NOTE).
- 위키 시즌 문서와 다른 경기(1998.2.2 애버딘 TM1/위키3, 1998.9.29 기마랑이스 TM1/위키2·RSSSF1, 2000.12.23 세인트 미렌 TM0/위키1, 2001.5.6 히버니언 TM2/위키1, 2003.1.25 세인트 미렌 TM2/위키1): 시즌 합계가 TM과 같거나 RSSSF가 TM과 같아 TM.
- 1997.8.23 세인트 존스턴전 TM 최종 스코어 0-3은 오류(이벤트 0-2, thecelticwiki 0-2) — 라르손 44분 골(0-0)에는 영향 없음.
- ESPN과 분 차이 8개(1~7분): TM 유지(NOTE에 목록). 2008.11.9 예테보리전 TM 54분/ESPN 61분이 최대.
- 1997.8.19 리그컵 연장전 TM 90분(교체 기록 없음): 그대로.

## 4. 도움 (TM 106 → 94)
- 뺌: PK 유도 6, 'Shot on goal' 4(2002.8.17 페트로프, 2002.12.1 발헤런 'Tap-in', 2004.1.24 피어슨, 2006.5.7 호나우지뉴 — 사용자 규칙 (a)의 동료 방향 전환 근거를 못 찾음; 발헤런 건은 Irish Examiner 기록에 72분 골만 있음), 상대 자책골 1(2003.10.18 스탬프), 실비뉴 2006.5.13(soccer-spain: 본인 크로스가 그대로 들어감, 라르손 언급 없음). 2001.11.25 본인 PK 본인 도움 표기는 도움 아님.
- 남김: 2014.8 전 TM 정상/빈칸 유형 94개(빈칸 33: 페예노르트 11, 셀틱 97/98 2, 헬싱보리 20). 기사 확인 8개(assist_checks.py). 2006 챔스 결승 에투 76분: UEFA.com '라르손의 플릭', ESPN 해설 '이니에스타의 스루패스'(라르손을 거친 앞 단계) → 최종 패스는 라르손으로 보도한 다수 기사·TM 따라 넣음. 벨레티 81분: UEFA.com + ESPN 해설 → 넣음.
- statscrew 시즌 도움(2006 2, 2007 11, 2008 7, 2009 2)은 시즌 합계만이라 참고만(TM 2006 0·2007 13).

## 5. 대회 코드·합산
- 리그: NL1·SC1·SCPM(스플릿 뒤 경기)·ES1·GB1·SE1. 국내컵(16강까지 dc/8강 dk/준결승 dsf/결승 df): KNVB컵·스코틀랜드컵(4R 재경기 포함)·스코틀랜드 리그컵(비두카 선례)·코파 델 레이·FA컵(6R = dk)·스벤스카컵. 슈퍼컵(요한 크라위프 스할·수페르코파 2005 2차전·스웨덴 슈퍼컵) = df.
- 유럽: ITC·UEQ·ELQ·UEFA 1R = elq, UEFA 2R/3R/16강/8강 = elk, 2007-08 조별 = elg, 준결승·결승 elsf/elf; 컵위너스컵 elk/elsf(네드베드 선례); CLQ·CL 단계별.
- 두 경기 합산 61행/43경기: UEFA 대회·코파 델 레이·수페르코파 모두 원정 다득점·연장(전부 2021 전). 다른 차전 스코어는 TM 경기 기록(필드 없는 옛 경기는 tm_two_leg_ties_extra의 performance-game 다른 차전).

## 6. 상대 Elo
- 순서: 같은 경기 다른 선수 자료(41) → 기존 팀×시즌(92) → TM 순위표 → 라벨(295) → 직접 라벨(19). rank_apply --apply 변경 0, 리그 도구 4개 이동량(기존과 같은 에이르스터·포르투갈 2부 4행 외) 0, Elo 통합표 충돌 0.
- TM 순위표를 승점 표(elo/league_points_other.json) 순위로 고침: 스코틀랜드 2001-02(리빙스턴 3·애버딘 4·하츠 5·던펌린 6·던디 Utd 8·던디 9; TM은 순서 틀림). 스웨덴 2006·2008·2009는 en.wiki 표와 대조해 일치. 리투아니아 2002 쉬두바는 TM 1위 → en.wiki 6위/9팀(우승 FBK 카우나스)로 고침. 헝가리 2003-04 MTK는 스플릿 뒤 6위(라벨에 명시).
- 순위표 밖 직접 라벨(출처: en/nl 위키 시즌 표): 잘기리스 1994-95 2위/12(우승 결정전 패), DAG 리에파야 1995 8위/10(강등 그룹), 바로니 1996-97 네덜란드 3부 Hoofdklasse 일요 B 1위/14, 베릭 1997-98 스코틀랜드 4부 6위/10, FC 티롤 인스브루크(TM 'FC Wacker Innsbruck') 1997-98 6위/10, 세인트 패트릭스 1997-98 1위/12(7월 예선 → 직전 시즌), 죄네스 에슈 1999-2000 3위/12(챔피언십 스테이지), 에어드리어니언스 1998-99 2부 4위/10, 제스타포니 2008-09 4위/11(7월 예선 → 직전 시즌).
- 순위 없음 라벨: 없음(브리프의 11개 미보유 상대 중 E행 있는 9개는 위처럼 순위 확인, 그라메네트 2004-05·AFC 에스킬스투나 2009는 출전만이라 Elo 불필요).

### 승점 표 map 추가 필요 (69줄, 모두 새 팀-시즌 — 기존 선수 행에 영향 없음 확인)
스웨덴 1부 2007 | AIK | AIK | 4
스웨덴 1부 2007 | Djurgårdens IF | Djurgårdens IF | 2
스웨덴 1부 2007 | GAIS | GAIS | 10
스웨덴 1부 2007 | Gefle IF | Gefle IF | 9
스웨덴 1부 2007 | Halmstads BK | Halmstads BK | 6
스웨덴 1부 2007 | Hammarby IF | Hammarby IF | 5
스웨덴 1부 2007 | Kalmar FF | Kalmar FF | 1
스웨덴 1부 2007 | Trelleborgs FF | Trelleborgs FF | 12
스웨덴 1부 2007 | Örebro SK | Örebro SK | 11
스코틀랜드 1부 1997-98 | Aberdeen FC | Aberdeen | 5
스코틀랜드 1부 1997-98 | Dundee United FC | Dundee United | 6
스코틀랜드 1부 1997-98 | Dunfermline Athletic FC | Dunfermline Athletic | 7
스코틀랜드 1부 1997-98 | Heart of Midlothian FC | Heart of Midlothian | 2
스코틀랜드 1부 1997-98 | Hibernian FC | Hibernian | 9
스코틀랜드 1부 1997-98 | Kilmarnock FC | Kilmarnock | 3
스코틀랜드 1부 1997-98 | Motherwell FC | Motherwell | 8
스코틀랜드 1부 1997-98 | St. Johnstone FC | St Johnstone | 4
스코틀랜드 1부 1998-99 | Dunfermline Athletic FC | Dunfermline Athletic | 9
스코틀랜드 1부 1998-99 | Motherwell FC | Motherwell | 6
스코틀랜드 1부 1998-99 | Rangers FC | Rangers | 0
스코틀랜드 1부 1998-99 | St. Johnstone FC | St Johnstone | 2
스코틀랜드 1부 2000-01 | Aberdeen FC | Aberdeen | 6
스코틀랜드 1부 2000-01 | Dundee United FC | Dundee United | 10
스코틀랜드 1부 2000-01 | Dunfermline Athletic FC | Dunfermline Athletic | 8
스코틀랜드 1부 2000-01 | Heart of Midlothian FC | Heart of Midlothian | 4
스코틀랜드 1부 2000-01 | Hibernian FC | Hibernian | 2
스코틀랜드 1부 2000-01 | Kilmarnock FC | Kilmarnock | 3
스코틀랜드 1부 2000-01 | St. Johnstone FC | St Johnstone | 9
스코틀랜드 1부 2000-01 | St. Mirren FC | St Mirren | 11
스코틀랜드 1부 2001-02 | Aberdeen FC | Aberdeen | 3
스코틀랜드 1부 2001-02 | Dundee FC | Dundee | 8
스코틀랜드 1부 2001-02 | Dundee United FC | Dundee United | 7
스코틀랜드 1부 2001-02 | Dunfermline Athletic FC | Dunfermline Athletic | 5
스코틀랜드 1부 2001-02 | Heart of Midlothian FC | Heart of Midlothian | 4
스코틀랜드 1부 2001-02 | Hibernian FC | Hibernian | 9
스코틀랜드 1부 2001-02 | Kilmarnock FC | Kilmarnock | 6
스코틀랜드 1부 2001-02 | Livingston FC | Livingston | 2
스코틀랜드 1부 2001-02 | Motherwell FC | Motherwell | 10
스코틀랜드 1부 2001-02 | Rangers FC | Rangers | 1
스코틀랜드 1부 2001-02 | St. Johnstone FC | St Johnstone | 11
스코틀랜드 1부 2002-03 | Aberdeen FC | Aberdeen | 7
스코틀랜드 1부 2002-03 | Dundee FC | Dundee | 5
스코틀랜드 1부 2002-03 | Dundee United FC | Dundee United | 10
스코틀랜드 1부 2002-03 | Dunfermline Athletic FC | Dunfermline Athletic | 4
스코틀랜드 1부 2002-03 | Heart of Midlothian FC | Heart of Midlothian | 2
스코틀랜드 1부 2002-03 | Hibernian FC | Hibernian | 6
스코틀랜드 1부 2002-03 | Kilmarnock FC | Kilmarnock | 3
스코틀랜드 1부 2002-03 | Livingston FC | Livingston | 8
스코틀랜드 1부 2002-03 | Motherwell FC | Motherwell | 11
스코틀랜드 1부 2002-03 | Partick Thistle FC | Partick Thistle | 9
스코틀랜드 1부 2002-03 | Rangers FC | Rangers | 0
스코틀랜드 1부 2003-04 | Aberdeen FC | Aberdeen | 10
스코틀랜드 1부 2003-04 | Dundee FC | Dundee | 6
스코틀랜드 1부 2003-04 | Dundee United FC | Dundee United | 4
스코틀랜드 1부 2003-04 | Dunfermline Athletic FC | Dunfermline Athletic | 3
스코틀랜드 1부 2003-04 | Heart of Midlothian FC | Heart of Midlothian | 2
스코틀랜드 1부 2003-04 | Hibernian FC | Hibernian | 7
스코틀랜드 1부 2003-04 | Kilmarnock FC | Kilmarnock | 9
스코틀랜드 1부 2003-04 | Livingston FC | Livingston | 8
스코틀랜드 1부 2003-04 | Motherwell FC | Motherwell | 5
스코틀랜드 1부 2003-04 | Partick Thistle FC | Partick Thistle | 11
스코틀랜드 2부 1998-99 | Airdrieonians FC | Airdrieonians | 3
아르메니아 1부 2009 | MIKA Ashtarak | Mika | 1
에레디비시 1996-97 | AZ Alkmaar | AZ | 17
에레디비시 1996-97 | FC Utrecht | FC Utrecht | 11
에레디비시 1996-97 | PSV Eindhoven | PSV | 0
에레디비시 1996-97 | SC Heerenveen | SC Heerenveen | 6
이스라엘 1부 1999-00 | Hapoel Tel Aviv | Hapoel Tel Aviv | 0
포르투갈 1부 1998-99 | Vitória Guimarães SC | Vitória de Guimarães | 6

## 7. 시즌·클럽
- 셀틱 celhl = 7월 10일 목록(나카무라 celnk 선례; 1998.7.22/29·2003.7.30 예선과 7월 하순 리그 개막이 새 시즌). 헬싱보리 hifhl(세 시기 한 키) = 달력 연도. 페예노르트 feyhl·바르셀로나 barhl·맨유 munhl = 기본 8월 1일. seasonOf 수동 패치 불필요.
- 클럽 경계: TM 이적일(1993.11.1, 1997.7.25, 2004.7.1, 2006.7.1, 맨유 임대 2007.1.1~ 마지막 경기 3.10 → until 2007-03-12).

## 8. 동료·동시 라운드 대조
- 기존 자료의 라르손 관련 행: 데쿠 2004.9.11, 에투 2006.2.18·2.25, 지울리 2006.1.22, 이니에스타 2006.2.5, 호나우지뉴 2005.10.26·11.22·2006.3.5·3.12·3.19, 호날두 2007.3.7, 루니 2007.1.7·1.31, 비두카 1999.8.29, 사비 2004.10.3 — 날짜·분·스코어·대회·Elo·lv 모두 같음. 라르손 도움 → 에투 2004.9.26 39분·2006.5.17 76분, 호나우지뉴 2005.12.11 77분, 비두카 1999.8.29 17분 모두 같음.
- 호나우지뉴 자료(rdg.js)는 행 끝에 0이 하나 더 붙어 있어 대조 스크립트가 '단판/합산 0/00'으로 표시 — 값 차이 아님.
- TM에서 뺀 라르손 도움에 해당하는 기존 골: 호나우지뉴 2006.5.7 에스파뇰전 50분(호나우지뉴 자료에는 도움자 표기 없음 — 불일치 아님).
- 같은 라운드: 카위트(리버풀) 2007.3.3 리버풀-맨유 — 둘 다 출전, 라르손 골·도움 없음(대회 코드 lg 같음). 하셀바잉크·하베르츠·그릴리시와 공유 경기 없음.

## 9. 우승·수상 (TM 업적 페이지 + 위키 공식 명단)
- t: UCL 05/06 바르셀로나; 리그 06/07 맨유(임대 시즌, 1군 기록 있음 규칙)·05/06·04/05 바르셀로나·03/04·01/02·00/01·97/98 셀틱; 국내컵 2006 헬싱보리·03/04·00/01 셀틱·94/95·93/94 페예노르트; 리그컵 2001·1997 셀틱(결승 연도, 비두카 '2000 셀틱' 형식); 슈퍼컵 05/06 바르셀로나.
- a: GBOOT 00/01 셀틱 35골, FOY(굴드볼렌) 2004 바르셀로나·1998 셀틱(이브라히모비치 형식), POY SPFA 98/99·00/01(en.wiki PFA Scotland Players' Player of the Year 명단 확인), TOP 스코틀랜드 리그 득점왕 5회(공식 골 수 29·35·29·28·30; TM 업적 페이지의 골 수 35·37·33·35·34는 리그 골이 아니라 쓰지 않음)·UEFA컵 02/03 11골. SFWA 올해의 선수(1998·2001)는 EPOY 허용 목록에 없어 넣지 않음(**확인 필요**).

- (2026-12-18 보완) 1995-08-16 요한 크라위프 스할 아약스전 동점골: 정본 hlr.js 27분 → 72분(Delpher 1995-08-17 Trouw "twee minuten eerder had Kanu de bal op maat gelegd voor Ronald de Boer", AD "kwam al na twee minuten" — 데 부르 70분 2분 뒤). 다시 빌드할 때 같은 수정 필요.
