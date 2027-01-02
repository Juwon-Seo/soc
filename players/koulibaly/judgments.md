# 칼리두 쿨리발리 (Kalidou Koulibaly) 판정 기록

- Transfermarkt 93128(API /player/93128: 1991-06-20 Saint-Dié-des-Vosges, 국적 세네갈·프랑스, Centre-Back, 보조 포지션 없음). 접두어 **KOU**(src/data/kou.js·KOU_ 상수·index.html 미사용 확인), 프리셋 `koulibaly`(미사용 확인), CB, POS_SUB 없음, 국기 SN, 현역(알힐랄, 2026-12-11 알콜루드전까지 반영, 설명 '현역: 2026년 12월 16일까지 반영').
- 결과: **634경기 27골(PK 0) 20도움 55,375분**. 메스 46·1·0(3,889분), 헹크 92·3·4(8,127분), 나폴리 317·14·9(27,851분), 첼시 32·2·1(2,550분), 알힐랄 147·7·6(12,958분). 골·도움 기록 47행, 두 경기 합산 행 0.
- 빌드: `python3 players/koulibaly/build_koulibaly.py` (스크래치: `SOC_ROOT=<복사본> … --out <복사본>/src/data`). 조르지뉴 build(같은 수집기 raw 형식) + 칸셀루·밀린코비치사비치·미트로비치 build의 프랑스·벨기에·사우디·AFC 대회 코드. 직접 라벨 `man_koulibaly.py`(1 팀×시즌), 설명 `note_koulibaly.py`.
- 클럽 키(모두 새 키): metkou → gnkkou → napkou → chekou → hilkou. 경계 2012-07-01 / 2014-07-01 / 2022-07-16 / 2023-07-01(TM transfer/history API).
- 시즌: hilkou 7월 10일 기준(seasonOf jul10 목록, hilsmk·hiljca와 같음 — 아랍 클럽컵 2023.7.27~8.12 = 2023-24, 클럽 월드컵 2025.6.18~7.4 = 2024-25). 나머지 8월 1일(2012.7·2014.7·2022.7 경기 없음). TM 시즌 표기와 다른 것: ARBC 2023(TM 22/23), KLUB 2025(TM '2025') — 빌드 점검에서 예외 처리.
- 주의: players/koulibaly/kou.js·koulibaly.json은 아래 7절 map 줄을 넣은 복사본에서 만든 것(클레르몽 Elo 1398). 정본에서 map을 넣기 전에 다시 빌드하면 1412(순위 곡선)가 나옴.

## 1. 범위
- TM performance-game 시니어 클럽 634경기 = 영어 위키 합계(2010-11~2025-26 모든 시즌 경기·골 같음, 2026-27은 위키가 10.19까지). 추가 경기 없음, 뺀 경기 없음.
- 범위 밖: 메스 2군(CFA2·CFA, 위키 31경기 2골), 쿠프 가르바르델라 2009-10, 세네갈 대표, 친선.

## 2. 날짜·출전 분
- 날짜: TM date_local 그대로. TM 자리표시(베를린 0시) 사우디 4경기(2023-12-21 아브하·2024-03-30 알샤바브·2024-04-05 알칼리즈·2025-01-16 알파테흐)는 수집 단계에서 현지 날짜로 고쳐져 있고 ESPN·amt.js·smk.js·jca.js와 같음. 클럽 월드컵 2025 미국 저녁 경기 2개(파추카 6.26, 맨시티 6.30)는 현지 날짜.
- **2013-10-06 헨트 원정**: nl.wiki 'KRC Genk in het seizoen 2013/14'만 10월 5일 14:30, TM·ESPN(2013-10-06T18:30Z)·voetbalkrant 경기 보고서('Genk smeert Gent eerste thuisverlies aan', 2013-10-06 22:25 게재, 일요일 저녁 경기, 득점 30' 프리바·53' 보센·59' 쿨리발리) → 10.6.
- 다른 선수 자료와 날짜 차이 0(build DATE_DIFF 빈 목록).
- **출전 분 수정 0**(TM 그대로). 연장 경기 11개(raw/extra_time_shootout_check.csv): 쿠프 드 프랑스 2010-11-21 르메(0-0 연장, 승부차기 4-2 — TM 스코어 4-2는 승부차기 포함)·2011-11-19 보베·2012-01-08 테농 에비앙 120, 벨기에컵 준결승 2차 2013-03-02 안데를레흐트(합계 1-1, 연장·승부차기 7-6) 120, 8강 2차 2014-01-15 오스텐더 원정 120, 수페르코파 2014-12-22 120, 킹스컵 2025-01-07·2026-03-18 120, 클럽 월드컵 2025-06-30 맨시티 120, 아랍 클럽컵 결승 2023-08-12 83분 교체, 킹스컵 결승 2024-05-31 90분 퇴장. 2020-06-17 코파 이탈리아 결승은 연장 없이 승부차기(ESPN periods 2만) 90.
- 퇴장 11경기는 TM 퇴장 시각까지(README 목록).

## 3. 골 (TM 27 = 위키 27, PK 0)
- ESPN 득점 기록 24골과 득점자·순서 같음. ESPN에 없는 벨기에 리그 3골: 2012-12-23 안데를레흐트 61'(voetbalkrant 라이브 'Doelpunt van Kalidou Koulibaly (Khaleem Hyland)', 보고서 'aan de tweede paal binnentikte'), 2013-10-06 헨트 59'(voetbalkrant 보고서·nl.wiki 60'), 2013-10-19 리르서 45+2(voetbalkrant·nl.wiki).
- 시각 차이(TM 씀): 2011-04-15 클레르몽 TM 34/ESPN 33, 2018-01-06 베로나 TM 66/ESPN 65.
- 2025-06-30 맨시티 94'(연장 전반, 2-2 → 2-3) et 1.
- 본인 자책골 3개(골 아님): 2019-04-11 아스널 25', 2019-08-31 유벤투스 90+2, 2026-09-07 네옴 15'.

## 4. 도움 (TM 22 → 20: 3개 빼고 1개 더함)
- **뺌**
  - 2012-12-16 쥘터 바레험 원정 37' 고도 자책골: TM 'Shot on goal' + 자책골, voetbalkrant 'Godeau kan een bal van Koulibaly niet meer van de lijn halen' → 상대 자책골 유도(도움 아님).
  - 2025-05-26 알카디시야 25' 미트로비치 PK: TM 'Penalty won' → PK 유도. amt.js(미트로비치) 같은 골 행과 충돌 없음.
  - **2015-12-16 코파 이탈리아 16강 베로나 12' 메르턴스**: TM 단독(2014.8 이후), ESPN 도움자 없음, 기사(코리에레 델로 스포르트·football-italia·thesirenssong·forzaitalianfootball 검색 요약)는 하프라인부터 단독 돌파('crazy run all the way from midfield', 'wonderful solo goal') → 두 번째 출처 없음. mer.js 같은 골 행은 도움자 칸이 없는 형식이라 충돌 없음.
- **넣음(판정)**
  - **2021-09-20 우디네세 원정 35' 라흐마니**: TM 'Shot on goal'. ESPN 문자 중계 35' 'Attempt missed. Kalidou Koulibaly left footed shot from the left side of the box misses to the right' 직후 라흐마니 'header from very close range', ESPN 득점 기록 도움자 쿨리발리. 90min 기사 'Koulibaly che colpisce male ma serve il centrale ex Verona … abile nell'insaccare di testa a portiere battuto', goal.com 평점 'Suo anche l'assist per Rrahmani' → 골키퍼·골대·상대 몸에 맞은 리바운드가 아니라 빗나가던 슈팅을 동료가 방향만 바꾼 골 = 도움(워커·마르키뉴스·칸셀루 킨 골 선례, 사용자 규칙 (a)). **빼면 19도움.**
  - **2017-09-23 SPAL 원정 83' 굴람(2-2 → 2-3 결승골)**: TM 도움자 없음. ESPN keyEvent 두 번째 참가자·문자 중계 'Assisted by Kalidou Koulibaly'·선수 통계 goalAssists 1, footmercato 경기 기록 '83' F. Ghoulam (PD K. Koulibaly)', wartaekonomi 기사 '굴람이 쿨리발리에게 공을 받아 박스 밖 슈팅' → 2출처 이상, 더함. (fantagazzetta 공식 판타지 도움은 Antenucci·Callejón·Ghoulam만 — 판타지 규칙이라 참고만.) cal.js·ins.js 같은 경기에 이 골 행 없음. **빼면 19도움(둘 다 빼면 18).**
- 확인된 나머지 18개: 벨기에 4개(2012-09-23 보센, 2012-10-07 데 쾰라르, 2012-11-11 플레트, 2014-04-13 스흐레이버르스)는 TM + voetbalkrant 라이브 'Doelpunt van … (Kalidou Koulibaly)'(2014.8 이전). 2023-10-27 알아흘리 1' 밀린코비치사비치는 TM + arabnews 2398921(쿨리발리 긴 패스; smk.js 같은 골과 일치). 2025-11-22 알파테흐 26' 누녜스(dnz.js 같은 골과 일치)·2026-08-20 알페이하 46' 만다시는 TM + ESPN 선수 통계 goalAssists 1(사우디 리그 ESPN keyEvent에 도움자 칸 없음). 나머지 11개는 TM + ESPN keyEvent 도움자·문자 중계.
- TM 도움 칸이지만 도움 아님(원래 TM 22에 안 셈): 2013-03-16 몽스 33'·2021-11-21 인테르 25' 상대 PK(쿨리발리가 내줌).
- **2025-09-25 알오크두드전(홈)**: ESPN 선수 통계만 goalAssists 1, keyEvent에 도움자 없음. TM은 마르쿠스 레오나르두 45·79 도움자 없음, 테오 에르난데스 45+4 도움 카이우 세자르 → 골 특정 불가, 단일 출처 → 넣지 않음.
- 같은 경기 동료 자료(cal·ham·ins·jrg·mer·ney·pol·smk·wat·dnz)와 득점·도움 짝 모두 같음.

## 5. 상대 Elo
- 골·도움 47행: 같은 경기 다른 선수 자료 34, 기존 팀×시즌 12, 직접 라벨 1.
- 직접 라벨: **Clermont Foot 63 리그2 2010-11 7위/20팀** — 영어 위키 2010–11 Ligue 2(12승 16무 10패 52점, 감점 없음). 승점 표 '리그2 2010-11'(check ok)에 map 줄 필요(7절) → 넣으면 승점 모형 1398, 안 넣으면 순위 곡선 1412.
- 벨기에 1부 2012-13(승점 표 skip): 기존 라벨 그대로 — 샤를루아 11위(1465)·브뤼허 3위(1638)·몽스 7위(1534, '플레이오프·스플릿 뒤 최종 순위': 정규 7위, 플레이오프 II 섞인 조라 정규 순서 유지 — 다른 선수 자료 설명 '몽스 7위'와 같음)·안데를레흐트 1위(1821). 2013-14 헨트 7위·리르서 12위·스탕다르 2위 기존 값.
- 진행 중 2026-27 라벨은 smk.js·wat.js 같은 경기 라벨('2026년 12월 15일 현재 순위') 그대로.
- 복사본 rank_apply 드라이런 바뀌는 행 0, 리그 도구 넷 이동량 0(포르투갈 2부 −3·−6·−5·+2·+1은 정본에도 있는 기존 차이), Elo 통합표 값이 여럿인 팀-시즌 0.

## 6. 대회 코드
- 리그 lg: FR2·BE1·EJPL(벨기에 챔피언십 플레이오프)·IT1·GB1·SA1.
- 국내컵: FRC·CCB·CIT·FAC·CGB·SAKC(16강까지 dc, 8강 dk, 준결승 dsf, 결승 df). 슈퍼컵 SCI·BESC df, SASS 준결승 dsf·결승 df.
- 유럽: CLQ clq, CL clg·cl16·clk, ELQ elq, EL elg·elk. 아시아: AFCL·ACLE 조별·16강 acl, 8강 aclk, 준결승 aclsf. ARBC arab·arabk·arabsf·arabf. KLUB cwc(조별 ko 0).
- 합산 규칙: UEFA·코파 이탈리아 원정 다득점·연장(2021·2022 여름 전), 벨기에컵 원정 다득점·연장, AFC 연장만. 골·도움이 있는 합산 경기는 없음.

## 7. 정본에 같이 반영할 것
- elo/league_points_other.json '리그2 2010-11' map: `"Clermont Foot 63": [0, 6]`.
- seasonOf 7월 10일 목록에 `hilkou`(integration.json season.jul10).
- clubcolors: metkou ["#7A0F25","#FFFFFF"](기존 메스 색), gnkkou ["#007AFF","#FFFFFF"], napkou ["#1E8EC9","#FFFFFF"], chekou ["#034694","#FFFFFF","#DBA111"], hilkou ["#0000DF","#FFFFFF"](기존 같은 클럽 색).
- final_scores: `koulibaly:KOU:93128`.
- 감점 시즌 새 후보 없음.
- 다른 선수 파일 차이(고치지 않음): bzm.js 2026-02-13 알에티파크전 91분(TM 이 경기 연장 없음, 쿨리발리 90).

## 8. 사용자 확인 항목
1. 2021-09-20 우디네세 라흐마니 골 도움(넣음 — 빗나간 슈팅 방향만 바꾼 골). 빼면 19도움.
2. 2017-09-23 SPAL 굴람 골 도움(TM에 없음, ESPN+footmercato로 넣음). 빼면 19도움.
3. 2025-11-22 알파테흐·2026-08-20 알페이하 도움(TM + ESPN 선수 통계만, 넣음). 빼면 각 −1.
4. 수상: 세네갈 올해의 선수 연도 — 위키 'Golden Lion 2017·2018', TM 'Footballer of the Year' 시즌 2016·2017. 위키 연도로 넣음. CAF·IFFHS 올해의 팀(XI 분류에 대륙 연맹 항목 선례 없음)·이달의 선수는 넣지 않음. 사우디 프로리그 올해의 팀 2023-24는 위키만(TM 업적에 개인상 없음).
