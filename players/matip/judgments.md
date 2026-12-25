# 조엘 마티프 (Joël Matip) 판정 기록

- 데이터셋 선수 id 82105 · 프리셋 `matip` · 접두어 `MTP`(mtp.js) · 클럽 키 s04mtp·livmtp
- 결과: 459경기 34골(PK 0) 17도움 36,816분. 샬케 04 258·23·11 / 리버풀 201·11·6. SOC 73.52

## 1. 경기·분
- 459경기: 데이터셋 339 + DFB 데이터센터 109 + UEFA(유로파리그 예선) 2 + LFChistory(리그컵) 9. 시즌별 경기·골 수가 위키백과와 모두 일치(위키 합계 463경기 35골은 샬케 2군 4경기 1골 포함이라 뺌).
- 다른 선수 자료와 겹친 457경기의 대회 구분 일치. 골을 더한 분(91~96분)은 다른 파일의 추가시간 포함 표기라 고치지 않음.
- 2012-03-08 트벤테: DFB 60분 퇴장(UEFA 기록은 61분 1초) → 60분.
- 승부차기 경기는 실제 스코어: 2011-07-23 0-0(연장 없음), 2019-08-04 1-1(연장 없음), 2019-08-14 2-2, 2022-02-27 0-0, 2022-05-14 0-0.
- 2011-12-01 상대는 같은 경기 다른 선수 자료 표기(Steaua Bucharest)를 씀.

## 2. 골 34 (모두 넣음)
- 2010-02-14 쾰른: 45+1분. DFB는 45분이지만 2009-10~2013-14 DFB 경기 페이지에는 추가시간 표기가 한 번도 없음(모두 45·90으로 적음). 수록 선수에 같은 골 없음.
- 2011-08-21 마인츠: DFB 82분. src/data/rau.js의 같은 골 도움은 81분(고치지 않음, 보고).
- 2013-09-28 호펜하임: 13분(DFB·데이터셋). 2011-10-20 라르나카: 40분(UEFA 40:59, DFB 40분).
- 2015-03-14 헤르타: 90분. DFB 2014-15 페이지는 추가시간을 90+2처럼 적는데(2015-02-21 브레멘전) 이 골은 90. Sport1 "Den späten Schalker Ausgleich erzielte Joel Matip (90.)" https://www.sport1.de/fussball/bundesliga/2015/03/25-spieltag-der-bundesliga-hertha-bsc-fc-schalke-04 , Sports Mole 90' https://www.sportsmole.co.uk/football/bundesliga/hertha-berlin-vs-schalke-04_game_38095.html , Voetbalkrant 90'. 샬케·헤르타 구단 보고는 찾지 못함.

## 3. 도움: 넣음 17 / 뺌 3
쟁점
1. 2015-08-15 브레멘 34 **뺌**: 게브레 셀라시에 자책골 유도(규칙).
2. 2011-10-20 라르나카 22 홀트비 **뺌**: UEFA 공식 경기 기록에 도움 항목이 있음 — 골 22:54 Lewis Holtby, 도움 23:13 Jermaine Jones(같은 경기 훈텔라르 골도 골 34:56, 도움 35:05 Fuchs로 도움이 골 뒤에 적힘. raw의 UEFA 자료 ev_2007342). 수집표의 'UEFA 도움 항목 없음'은 분이 달라(22·23) 짝을 못 지은 것. UEFA 기사는 도움자를 적지 않음 https://www.uefa.com/uefaeuropaleague/news/newsid=1669302.html
3. 2013-03-12 갈라타사라이 17 노이슈테터 **넣음**: 데이터셋(Pass) + Irish Times "Joel Matip played the ball back to Neustadter, who slotted home with his left foot." https://www.irishtimes.com/sport/soccer/champions-league/impressive-galatasaray-shock-schalke-1.1323737 + IBTimes "Bendikt Howedes saw his header blocked by a defender" "Joel Matip got to the ball ahead of Fernando Mulera" https://www.ibtimes.com/video-galatasaray-3-2-schalke-4-3-agg-highlights-gala-take-champions-league-quarterfinal-place-after . 반대: Sports Mole 문자 중계는 무슬레라가 공을 흘렸다고 적음, UEFA 기록에 도움 항목 없음.
4. 2015-09-13 마인츠 61 훈텔라르 **넣음**: 데이터셋 + Gazeta Esportiva "O holandês Huntelaar aproveitou passe de Matip e tocou no canto esquerdo" https://www.gazetaesportiva.com/?p=2071691 (독립 2곳) + 독일어 위키백과 "mit einem Tor und einer Torvorlage". 반대: Voetbalkrant·StatMuse 도움 없음. taz·Sports Mole은 준 선수를 안 적음. src/data/hun.js에는 같은 골(61분, 1-1)이 있고 도움자 언급 없음.
5. 2014-03-28 헤르타 16 오바시 **뺌**: 데이터셋은 마티프, foot-direct 경기 기록은 "16' C. Obasi (P.D S. Kolašinac)" https://www.foot-direct.com/live/4972562591813544978-schalke-04-vs-hertha-bsc . 헤르타 구단 보고 "a solo run took him inside the Berlin box" https://www.herthabsc.com/en/news/2014/03/185-hertha-bsc-lose-0-2-at-schalke-04 . StatMuse 도움 목록에도 없음. 검색 요약만: bundesliga.com 보고가 콜라시나츠의 횡패스로 적음(사이트 403, 직접 열지 못함).
6. 2010-09-22 프라이부르크 87 훈텔라르 **넣음**: 기존 선수 폴더의 도움 기록 + StatMuse 분데스리가 도움 경기 목록. 추가 조사(2026-12-25)로 장면 확인: Trivela "Pela direita, Joël Matip mandou a bola para a pequena área. E Huntelaar completou para as redes" https://trivela.com.br/alemanha/schalke-04-consegue-primeira-vitoria-na-bundesliga/ + foot-direct "87' K. Huntelaar (P.D J. Matip)" https://www.foot-direct.com/live/7599971199249079858-fribourg-vs-schalke-04 . (Malta Today·24ur는 도움 언급 없음, Sky Sports 경기 페이지 404)

나머지
- 2011-12-04 아우크스부르크 84, 2012-04-22 아우크스부르크 38, 2012-04-28 헤르타 32: 도움 기록 + StatMuse. 독일어 위키백과의 2011-12 리그 도움 4개와 수가 같음(이 셋 + 볼프스부르크). 추가 조사(2026-12-25)로 세 골 모두 foot-direct 경기 기록에서도 마티프의 도움(P.D = passe décisive):
  - 2011-12-04 "84' Raúl (P.D J. Matip)" https://www.foot-direct.com/live/1410264023184010930-schalke-04-vs-augsbourg . FourFourTwo·UEFA 기사는 라울의 득점만 적음.
  - 2012-04-22 "38' K. Huntelaar (P.D J. Matip)" https://www.foot-direct.com/live/5067152807194134002-augsbourg-vs-schalke-04 . 장면은 FourFourTwo "He chased down a deep cross and raced clear of two defenders with a stunning first touch before slotting in from 11 metres"(올린 선수 이름은 없음, 굴절·리바운드 언급 없음) https://www.fourfourtwo.com/news/schalke-draw-augsburg-consolidate-third
  - 2012-04-28 "32' K. Huntelaar (P.D J. Matip)" https://www.foot-direct.com/live/4931304510428465489-schalke-04-vs-hertha-bsc . 장면을 적은 기사는 찾지 못함(Libertad Digital은 언급 없음).
  - 셋 다 굴절·리바운드라는 반대 근거는 없음. 열지 않은 곳: sportschau·n-tv·rp-online·WAZ·아우크스부르거 알게마이네(검색에 이 경기 기사 없음 또는 robots.txt가 막음), bundesliga.com(403).
- 2012-02-19 볼프스부르크 10: StatMuse + Fox Sports "Farfan's corner was headed on by Matip to the far left post where Raul easily struck home".
- 2014-03-08 호펜하임 6: StatMuse·Voetbalkrant·Sports Mole "Joel Matip nodded down for Huntelaar".
- 2015-08-15 브레멘 68: StatMuse·Voetbalkrant·Sports Mole. 2016-04-30 하노버 80, 2016-05-14 호펜하임 14: StatMuse·Voetbalkrant.
- 리버풀 6: 모두 데이터셋 + LFChistory(2019 결승은 UEFA, 리그 5개는 StatMuse도).

## 4. 상대 Elo·시즌
- 51개 기록 모두 같은 경기나 같은 팀×시즌의 기존 라벨·값. 새 라벨·새 추정 없음.
- 두 클럽 모두 7월 10일 기준(2011-07-23 독일 슈퍼컵, 2011-07-31 포칼, 2022-07-30 커뮤니티 실드). 2020년 7~8월 출전 없음.

## 5. 우승·수상
- 넣음: 챔스 2018-19, UEFA 슈퍼컵 2019, 프리미어리그 2019-20, 포칼 2010-11, FA컵 2021-22, 리그컵 2021-22·2023-24(16강 본머스전 90분 출전, 결승 결장), DFL 슈퍼컵 2011, 커뮤니티 실드 2022(90분).
- 안 넣음: 클럽 월드컵 2019(출전 없음, 위키백과·LFChistory 우승 목록에도 없음), 이달의 선수(2022-02)·PFA 팬 이달의 선수(2019-09)·CAF 올해의 팀 2019(표에 맞는 칸 없음).

## 6. 수치 영향 (기본 SOC 73.52)
- 빼면: 2013-03-12 72.46, 2015-09-13 72.12, 2010-09-22 71.35 / 넣으면: 2014-03-28 74.45, 2011-10-20 74.17
