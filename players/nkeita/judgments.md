# 나비 케이타 판정 기록

- 프리셋 `nkeita`, 접두어 `NKT`(nkt.js), TM 302215, CM(보조 DM·AM — TM 주 Central Midfield, 보조 Defensive Midfield·Attacking Midfield; tools/tm_positions.json에는 아직 없음), 기니(GN, 기존 국기 — 기라시와 같음), **현역**(마지막 공식 경기 2026-09-20 NB I 니레지하저 원정 1-1 선발 85분, 2026-12-21까지 출전 없음).
- 결과: 349경기 52골(PK 0) 42도움, 출전 22,011분. 기록 행 94(골 52·도움 42), 두 경기 합산 6행 6경기. (보완 조사로 도움 3개 추가: 2015-10-17 아드미라 44·53분, 2015-12-01 볼프스베르크 63분 — 아래 도움 절)
- 클럽별(경기·골·도움·분): 이스트르 24·4·9·1,960 / 잘츠부르크 81·20·9·5,945 / 라이프치히 71·17·14·5,478 / 리버풀 129·11·7·6,504 / 브레멘 5·0·0·107 / 페렌츠바로시 39·0·3·2,017.
- 클럽 키: istnkt(이스트르, ~2014-07-01) · rbsnkt(잘츠부르크, ~2016-07-01) · rblnkt(라이프치히, ~2018-07-01) · livnkt(리버풀, ~2023-07-01) · svwnkt(브레멘, ~2025-01-01) · fernkt(페렌츠바로시).

## 범위
- TM performance-game 1군 공식 경기 349경기 전부. 추가 0·제외 0. en.wiki Career statistics(2025-10-23 경기까지)와 시즌·대회별 경기·골 일치(그 뒤 페렌츠바로시 16경기는 TM만, MLSZ·UEFA 경기 단위 명단으로 확인).
- 경기 단위 두 번째 명단 출처 348경기(ESPN 255·UEFA 60·austriasoccer.at 68·MLSZ 26·soccerbase 306 등). 없음 1: 2013-12-07 쿠프 드 프랑스 베지에(이스트르 4-1, TM 선발 90분; ESPN 경기는 있으나 명단 없음 — 시즌 합계는 en.wiki와 같음). 골·도움 없는 경기라 TM대로 둠.
- 범위 밖: 기니 대표·올림픽, 친선.

## 시즌 구분 (seasonOf 손 예외 — add_players.py가 넣지 않는 것 포함)
- 잘츠부르크 `rbsnkt`: 7월 10일 기준(저장소 rbs* 관례, add_players `jul10`). 2014-07-26·07-30, 2015-07-18~ 경기는 새 시즌, 2015-06-03 ÖFB컵 결승은 2014-15 — TM 시즌 표기·en.wiki와 같음.
- 리버풀 `livnkt`: **7월 30일 기준 무리**(`lvps·livta·livar·livvj·livthi`)에 손으로 추가. 이유: ① 2022-07-30 커뮤니티 실드가 같은 경기 다른 리버풀 선수 11명 중 9명(살라·알렉산더아놀드·판데이크·로버트슨·루이스 디아스·밀너·티아고·헨더슨·누녜스)과 같은 2022-23(8월 1일 기준이면 파비뉴·피르미누와 같은 2021-22) ② 7월 10일 무리(livjhd 등)에 넣으면 2020-07-11~07-26 리그 4경기(골 1 포함, 2020-07-22 첼시)가 2020-21로 감 — 7월 30일 기준은 2019-20 유지. TM 시즌 표기와 전부 일치.
  - index.html 손 수정: `if(club==="lvps"||club==="livta"||club==="livar"||club==="livvj"||club==="livthi"){const s=d.slice(5)>="07-30"` → `...||club==="livthi"||club==="livnkt"){const s=d.slice(5)>="07-30"`
- 페렌츠바로시 `fernkt`: **7월 1일 기준**(add_players `jul1`). 7월 10일 기준이면 2026-07-09 유로파 예선 보이보디나 원정(도움 1)이 2025-26으로 감. 헝가리 리그는 7월 말 개막·5월 끝, 6월 공식 경기 없음 → 7월 1일로 2025-07-22·2026-07-09 예선이 새 시즌(TM 25/26·26/27과 같음). 선례: 7월 1일 기준 키(andskh·kubar·pernh·fenlgn 등).
- 이스트르·라이프치히·브레멘: 8월 1일 기본(7월 경기 없음).

## 날짜·출전 분
- 날짜: TM date_local(경기장 시간대) = ESPN·UEFA·MLSZ 날짜, 차이 0(킥오프 시각만 6경기 다름). CET 자정 자리표시 없음. 다른 선수 자료와 날짜 차이 없음(build DATE_DIFF 0).
- 출전 분: TM 그대로(tm_minutes_check 차이 0). 1분 차이 5경기(골·도움 없음): 2014-11-23 슈투름 투입 TM 82/AS 81, 2016-02-20 알타흐 투입 66/67(도움 경기, 분만), 2016-05-11 그뢰디히 66/65, 2025-05-10 팍시 투입 78/MLSZ 77, 2025-08-31 데브레첸 아웃 69/MLSZ 70. 같은 경기 다른 선수 자료가 케이타 분을 적은 것은 없음 → TM대로.
- 연장: 2014-10-29 바커 인스브루크·2015-06-03 ÖFB컵 결승 120, 2015-09-22 호른 90분 투입 30, 2016-08-20 드레스덴 89 아웃, 2017-10-25 포칼 바이에른 54분 퇴장, 2019-12-21 클럽 월드컵 결승 100 아웃, 2022-02-27 리그컵 결승 80 아웃, 2022-05-14 FA컵 결승 74 아웃(모두 TM = ESPN·austriasoccer). 바로 승부차기 4경기(커뮤니티 실드 2019·2020, 리그컵 2019-10-30 아스널·2021-12-22 레스터, ESPN 기간 1·2·5)는 90분 기준 TM 분.

## 골 (TM 52 = 52, PK 0)
- 52골 모두 두 번째 출처(soccerbase·ESPN·UEFA·austriasoccer.at·en.wiki 상자) 득점자·분 일치(goals_check 등급 A).
- 고친 시각 2(EV_MIN_FIX):
  - 2014-11-27 유로파 조별 셀틱 원정(셀틱 파크) 3-1 셋째 골(골 전 2-1) **90 → 90+2**: UEFA API 90+2·ESPN 90'+2'·en.wiki 상자 90+2(TM·soccerbase 90). 보완 조사: Sports Mole 경기 기록 92분, The Scotsman(Celtic Wiki 인용) 'in the second minute of stoppage time', Celtic Wiki 문자중계 '90:00 -1:12'(경기 기록 목록은 90'). UEFA 경기 보고서는 시각 없이 'late third'. → 90+2 유지(https://www.thecelticwiki.com/2014-11-27-celtic-1-3-fc-salzburg-uefa-cup/ , https://www.sportsmole.co.uk/football/europa-league/celtic-vs-red-bull-salzburg_game_41084.html).
  - 2018-04-21 호펜하임전(라이프치히 홈 2-5) **58 → 59**: soccerbase 59·ESPN 59(TM 58). 같은 경기 다른 선수 자료(loo·wer·efo)에 이 골 행 없음. 보완 조사: 영어 위키백과 2017–18 TSG 1899 Hoffenheim season 경기 상자 59분(59), Eurosport.de 문자중계 58분·Footballia 58분(58). 59분 3곳(soccerbase·ESPN·en.wiki) 대 58분 3곳(TM·Eurosport·Footballia)으로 갈림 — 59 유지(기존 판정), 순서는 모든 출처가 케이타(1-3) 다음 우트(1-4, 59분)라 골 전 0-3 그대로. 58로 되돌려도 S·O·C 차이는 거의 없음.
- 그대로: 2015-10-27 ÖFB컵 2라운드 리트전 넷째 골(골 전 3-2) 90(TM·austriasoccer.at, en.wiki 2015–16 Austrian Cup 상자만 90+5). goals_check의 다른 '차이'(2016-02-28·2016-10-23·2017-04-01)는 같은 경기 두 골의 순서 짝 맞춤 문제일 뿐 분은 같음.
- 굴절 골 3(TM 'Deflected shot on goal'): 2016-02-28 아우스트리아 빈 33분(VIENNA.AT(APA) 기사 '라차로 크로스가 케이타에게, 옌스 라르센에 맞고 굴절' — 자책골 표기 없음), 2018-01-13 샬케 41분, 2019-04-09 챔스 8강 포르투 5분 — soccerbase·ESPN·UEFA·위키 모두 케이타 골, rfm.js(피르미누) 포르투전 같은 골도 케이타 골. 케이타 골로 둠.

## 도움 (TM 48 → 42: 뺀 6, 더한 0)
넣은 42:
- 2014.8 전 이스트르 9(TM 유형 빈칸): 선례대로 TM. ESPN 리그2 2013-14 keyEvents·Eurosport 경기 페이지는 득점자만, LFP 경기 기록(ligue2.fr feuille-match)은 ligue1.com으로 넘어가 열리지 않음. 보완 조사(2026-12-21):
  - 시즌 합계: Afrik-Foot 'Naby Keita, itinéraire d'un Guinéen surdoué' "En 23 matchs … 4 buts mais surtout délivrer 9 passes décisives"(https://www.afrik-foot.com/naby-keita-itineraire-d-un-guineen-surdoue), envertetcontretous.fr 2014-04-25 "4 buts et délivré sept passes décisives"(그날까지 TM 7개와 같음).
  - 2013-11-22 님 43분 말플뢰리: Foot224 "la passe décisive offerte à Geoffrey Mafleury à la 43e"(https://www.foot224.co/2013/11/23/istres-naby-keita-demarre-en-force/).
  - 2014-05-09 디종 57·80분 말플뢰리: dijon-sportnews.fr "Malfleury, bien servi par Keita, réduit l'écart (1-3, 57′)", "Keita qui centre pour Malfleury qui signe un doublé (2-3, 80′)" — 검색 결과 발췌, 본문은 403으로 직접 열지 못함(http://www.dijon-sportnews.fr/2014/05/09/le-dijon-fco-gagne-encore-et-envoie-le-fc-istres-en-national/86534/). ESPN·Eurosport는 말플뢰리 58·81분(TM 57·80).
  - 2013-12-19 랑스 원정 69분 디아라(쟁점): MadeInLens 문자중계 "la défense ne parvient pas à se dégager, cafouillant. Diarra reprend et trompe Rudy Riou d'une bonne frappe de 15 mètres", France 3 "après un mauvais dégagement … tir à ras de terre" — 케이타 장면 없음, 수비 혼전 뒤 슈팅. 2014.8 전 선례대로 넣되 사용자 확인 항목.
  - 2014-01-24 CA 바스티아 33분 르루아, 2014-01-31 크레테유 28분 다보·56분 디아라, 2014-02-21 라발 42분 디아라, 2014-03-28 니오르 44분 디아라: 경기 기사 장면 못 찾음(CA Bastia 구단 보고는 명단만, Foot Mercato는 득점자만). 반박 자료도 없음 → TM 선례.
- 2014.8 뒤 TM + ESPN keyEvent 도움자(+UEFA 기록) 23: 유로파 디나모 자그레브(UEFA 포함), 라이프치히 14(efo·wer·loo 같은 골 대조 '같음'), 리버풀 7(sal·man·rfm·ldz 같은 골 '같음'), 2026-07-09 보이보디나.
- 2014.8 뒤 TM + 경기 기사 장면 10(A_CHECK):
  | 날짜 | 분 | 득점자 | 기사 |
  |---|---|---|---|
  | 2015-04-04 아우스트리아 빈 홈 3-1 | 74 | 라차로 | SALZBURG24 "keine Minute später fixierte er nach Pass des überragenden Keita seinen ersten Bundesliga-Doppelpack" |
  | 2015-04-25 리트 홈 2-1 | 40 | 소리아노 | SV 리트 구단 기사 "Keita steckte den Ball perfekt durch auf Soriano (40.), der verlädt Gebauer und erhöhte … auf 2:0"(UnserTirol24 APA는 득점자만) |
  | 2015-09-26 마테르스부르크 홈 4-2 | 51 | 소리아노 | SALZBURG24 "Nach dem Seitenwechsel wurde Soriano von Keita mustergültig in Szene gesetzt … zum 2:2 (51.)" + tt.com(APA) 같은 장면(https://www.tt.com/artikel/10560225/fussball-vier-soriano-tore-bei-salzburgs-4-2-sieg-ueber-mattersburg-1) |
  | **2015-10-17 아드미라 홈 8-0** | 44 | 베리샤 | (보완 추가) bundesliga.at 공식 기사 "Berisha startete den Konterangriff, einen Doppelpass mit dem starken Keita später stand der Norweger vor Siebenhandl und schoss trocken zum 2:0 ein (44.)" — Sky Sport Austria 같은 문장(https://www.bundesliga.at/de/news/artikel/salzburg-nach-80-torfestival-gegen-admira-an-tabellenspitze , https://www.skysportaustria.at/bundesliga-at/saison2015-16-spieltag12-fc-red-bull-salzburg-admira/). 원투 패스의 리턴 패스가 마지막 패스 |
  | **2015-10-17 아드미라** | 53 | 소리아노 | (보완 추가) 같은 두 기사 "Dann tankte sich Keita durch den Strafraum und bediente Soriano, der den Ball aus kurzer Distanz problemlos über die Linie bugsierte (53.)" |
  | **2015-12-01 볼프스베르크 홈 1-1** | 63 | 소리아노 | (보완 추가) APA 기사 — Salzburger Nachrichten "Soriano schoss nach einer von Naby Keita per Kopf verlängerten Schwegler-Flanke aus spitzem Winkel wuchtig ein (63.)"(https://www.sn.at/sport/fussball/wac-ueberrascht-mit-11-bei-meister-salzburg-art-56660), UnserTirol24 같은 문장(https://www.unsertirol24.com/2015/12/01/wac-berrascht-mit-11-bei-meister-salzburg/). TM 유형 Header와 같음(머리로 이어 준 패스). SALZBURG24 "nach einem kapitalen Abwehrfehler"는 케이타 언급 없음 — 반박으로 보지 않음 |
  | 2015-12-13 라피드 홈 2-0 | 36 | 소리아노 | VIENNA.AT(APA) "Der Spanier traf nach Idealpass von Keïta ins … kurze Eck" + Sky Sport Austria 같은 문장(https://www.skysportaustria.at/bundesliga-at/saison2015-16-spieltag-20-red-bull-salzburg-sk-rapid-wien-2/) |
  | 2016-02-20 알타흐 홈 2-0 | 83 | 오베를린 | LAOLA1 "Die Vorarbeit zum zweiten Treffer leistet der kurz zuvor eingewechselte Naby Keita" + SALZBURG24 "Nach feinem Zuspiel von Keita schloss Oberlin zum 2:0 ab"(https://www.salzburg24.at/sport/fussball/red-bull-salzburg-gelang-befreiungsschlag-mit-20-sieg-gegen-altach-art-116357) |
  | 2025-08-09 니레지하저 원정 4-1 | 22 | 바르가 | fradi.hu "Keita broke forward, then passed to Barnabás Varga, who pushed the ball past Kersák", szon.hu 같은 묘사(23분) |
  | 2025-11-09 커진츠바르치커 원정(메죄쾨베슈드) 3-1 | 43 | 토트 | fradi.hu "received a good ball from Naby Keita, then curled it perfectly into the goal", csakfoci.hu "Keita passzolt Tóth Alexhez a 16-os előterében" |

뺀 6:
| 날짜 | 분 | 득점자 | 근거 |
|---|---|---|---|
| 2017-02-25 쾰른 홈 3-1 | 34 | 마로(자책골) | 상대 자책골 유도(TM 도움 표기, ESPN 해설에 케이타 도움 없음) |
| 2025-05-24 ETO 원정 2-1 | 54 | 조제프 | 슈팅 리바운드(TM 'Shot on goal'); 기사에서 케이타 장면 못 찾음 |
| 2025-08-16 푸슈카시 홈 1-2 | 24 | 카두 | 슈팅 리바운드(TM 'Shot on goal'); csakfoci.hu 경기 기사 "Levi passza után Keita még a védőbe lőtt, a kipattanót viszont Cadu 8 méterről … lőtte a bal alsó sarokba" |
| 2026-09-12 헝가리 컵 DEAC 원정 7-0 | 38 | 코바체비치 | 슈팅 리바운드(TM 'Shot on goal') |
| 2015-11-22 슈투름 홈 3-1 | 21 | 소리아노 | 출처 부족으로 뺌. TM 단독. APA 기사(SALZBURG24·oe24 https://www.oe24.at/sport/fussball/fussball-national/bundesliga/31-bullen-bleiben-an-austria-dran/212860121 ·Sky Sport Austria https://www.skysportaustria.at/saison2015-16-spieltag-16-fc-red-bull-salzburg-sk-sturm-graz/) "Nach schönem Doppelpass von Keita mit Valon Berisha wurde Soriano ideal freigespielt", ligaportal.at "nachdem Naby Keita und Valon Berisha die halbe Grazer Defensive stehen ließen (20.)"(https://www.ligaportal.at/bundesliga/spielberichte/1295-sbgstu), LAOLA1·Sky 문자중계는 득점자만. 원투 패스의 시작이 케이타라 마지막 패스도 케이타일 가능성이 크지만 누가 소리아노에게 줬는지 적은 기사 없음 → 사용자 확인 |
| 2025-03-02 ETO 홈 2-2 | 79 | 페시치 | TM + en.wiki 본문 한 문장(출처 없음). 보완 조사로 뺌 확정: ETO 구단 기사(페시치가 페널티 지역 앞에서 공을 가로로 끌고 가 17미터 슈팅, 골키퍼 페트라시 손에 맞고 들어감 — 도움 표기 없음)(https://www.eto.hu/hu/article/izgalmas-iksz-az-ulloi-uton), tempofradi.hu 문자중계 "Pesics vezette keresztbe a 16-os előtt a labdát"(https://tempofradi.hu/2025-iii-2-ferencvaros-eto-fc-gyor-2-2), nb1.hu·Magyar Nemzet는 득점자만 — 페시치가 혼자 끌고 가 슈팅. 84분 살다냐 골: eto.hu "Tóth Alex passzát Saldanha váltotta gólra", nb1.hu "Saldanha volt eredményes Tóth Alex centerezéséből", tempofradi.hu "a korábbi liverpooli Naby Keita okosan passzolt Tóth Alexhez … Tóth Alex passzolta be a kapu elé" — 도움은 토트, 케이타는 그 앞 패스. 79분 대신 84분을 넣는 안은 근거 없음(합산 변경 없음) |

## 상대 Elo·라벨
- 94행: 같은 경기 다른 선수 자료 47, 기존 팀×시즌 값 29, 직접 라벨 18(man_nkeita.py). 보완 조사로 더한 도움 3행(아드미라 2015-16 4위 1493·볼프스베르크 2015-16 6위 1460)은 같은 경기 골 행·다른 선수 자료와 같은 값, 복사본 league_rank_apply 적용 뒤 이동 0, Elo 통합표 충돌 0.
- 리그2 2013-14·오스트리아 분데스리가 2014-15·2015-16: 최종 순위(en.wiki = league_points_other 표) → 승점 모형. 표기는 통합표에 이미 있는 이름으로 맞춤(OPP_RENAME): CA Bastia→`Cercle Athlétique Bastiais`(처음 'CA Bastia'로 넣었더니 통합표에서 SC 바스티아로 묶여 충돌 1 — 바꾼 뒤 0), Chamois Niortais FC→`Niort`(마레즈 자료), Athlétic Club Arlésien→`AC Arles-Avignon`, 1. Fortuna Wiener Neustädter SC→`Wiener Neustadt`(마네 자료).
- 헝가리 1부 2025-26(en.wiki 순위표 끝난 시즌): 니레지하저 9위/12(승점 40, 7~9위 동률 득실차), 커진츠바르치커 12위/12. league_points_other에 2025-26 표 없음 → 순위 곡선.
- 보이보디나(2026-07-09 유로파 예선 1차전): 세르비아 1부 2026-27(14팀) 진행 중 — en.wiki 순위표 2026-12-10 경기까지 2위(18경기 38점, 3위 젤레즈니차르 동률). 라벨 `세르비아 1부 2026-27 2위/14팀 (Serbian SuperLiga, 2026년 12월 10일 현재 순위)`.
- 도르프메르킹겐(2017-08-13 포칼): wer.js 같은 경기 `독일 6부 2017-18 순위 없음 (Verbandsliga Württemberg; 리그 수준 추정)` 914 그대로(수집 자동 매칭의 Lotte 3부는 오탐).
- DEAC(2026-09-12 헝가리 컵): 도움을 뺐으므로 라벨 필요 없음(M 행만).
- 감점 시즌(penalty_seasons.json)에 해당하는 골·도움 상대 없음.
- 같은 경기 다른 선수 자료와 Elo·라벨·대회·단판/합산 차이 0(build CROSS).
- league_points_other.json map 추가(복사본에 반영, 정본 반영 필요):
  - `리그2 2013-14`: "AC Arles-Avignon": [0,12], "Nîmes Olympique": [0,14], "Tours FC": [0,7], "US Créteil Football": [0,10]
  - `오스트리아 분데스리가 2014-15`: "Wiener Neustadt": [0,9], "Austria Vienna": [0,6], "SK Sturm Graz": [0,3], "SV Ried": [0,5]
  - `오스트리아 분데스리가 2015-16`: "SCR Altach": [0,7], "SV Mattersburg": [0,8]

## 대회 코드
- 253경기 같은 경기 다른 선수 자료 코드(이름 끝 차이 'Ferencváros/Ferencvárosi TC'를 앞 6글자로 맞춰 거름), 96경기 리그 판정·CUP_CODE: 쿠프 드 프랑스 7라운드 dc, 챔스 2014-15 PO·2015-16 3차 예선·2025-26 2차 예선·PO clq, 유로파 2014-15 조별 elg·32강 elk, 2025-26 리그 단계 elg·16강 브라가 elk, 2026-27 예선 elq, ÖFB컵 2014-15 16강 dc·8강 dk, 헝가리 컵 2024-25 준결승 MTK dsf(fradi.hu 'next up cup final'), 2026-27 3라운드 DEAC dc. 커뮤니티 실드 df.
- 합산 6행: 셀틱 없음(조별), 유로파 제니트 1차전·마르세유 2차전, 챔스 포르투 1차전·벤피카 1차전·비야레알 준결승 2차전, 유로파 예선 보이보디나 1차전(TM 경기 기록에 차전 정보 없어 MANUAL_TIE, 2차전 홈 3-0).

## 우승·수상(hon) — TM 업적 API 404, en·hu·fr 위키 기준
- t: UCL 18/19 리버풀(결승 명단 밖, TM 관례·헨더슨 등과 같게), USC 19/20(출전 없음, 살라·로버트슨 선례), CWC 19/20(결승 선발 100분), LG 19/20 리버풀·15/16·14/15 잘츠부르크·24/25 페렌츠바로시, DC 2022 리버풀(FA컵)·15/16·14/15 잘츠부르크(ÖFB컵, en.wiki 목록엔 없고 hu·fr.wiki)·25/26 페렌츠바로시(헝가리 컵 — 대회 출전 없음, 결승 명단만), LC 2022 리버풀, SC 22/23 리버풀(2022 커뮤니티 실드 5분).
- a: POY 15/16 오스트리아 분데스리가 · 사무국(소보슬러이 선례 표기), XI 17/18 유로파리그 · 사무국, 16/17 분데스리가 · 사무국, FOY 2021·2015 기니.
- 넣지 않음: 준우승 5개, CAF 올해의 팀 2018(선례 없음), 대표팀.

## 사용자 확인 필요
(보완 조사 뒤) 도움 42. 복사본 check는 다시 돌리지 않음(지난 판정 기본값 SOC 95.49·CAR 42.17은 39도움 기준; 아드미라 44·53분, 볼프스베르크 63분 각각 넣었을 때 SOC/CAR 95.92/42.45, 95.61/42.25, 96.21/42.62였으므로 셋을 합치면 대략 SOC 96.7·CAR 43.0 안팎 예상).
1. 2015-11-22 슈투름 21분 소리아노 골 도움: 기사는 '케이타–베리샤 원투 패스 뒤 소리아노가 완벽하게 빠져나감'까지만 — 출처 부족으로 뺀 기본값(넣으면 지난 값 기준 SOC +0.67·CAR +0.43 정도).
2. 2013-12-19 랑스 원정 69분 디아라 골 도움(2014.8 전 TM 단독): 랑스 쪽 기사 두 곳이 '수비 혼전 뒤 디아라 슈팅'으로 적음 — 선례대로 넣은 기본값, 빼면 41도움.
3. 헝가리 컵 2025-26 우승(출전 0, 결승 명단만) 넣음.
4. 셀틱전 90+2(추가 출처로 확인)·호펜하임 59(출처 3 대 3으로 갈림) 시각 수정.
