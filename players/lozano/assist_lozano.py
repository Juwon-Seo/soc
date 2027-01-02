# 2014.8 이후 ESPN 득점 이벤트에 도움자가 없는 Transfermarkt 도움 판정(build_lozano.py가 exec로 읽음). 키 = "TM 경기 id|TM 분".
# 규칙: TM 단독 도움은 다른 독립 출처 2곳(경기 기사·서로 다른 경기 기록)이 같은 도움을 적어야 넣음. ESPN 자체 경기 기사(crónica)는 ESPN 출처로 셈(TM+ESPN).
# PK 유도·'Shot on goal'·상대 자책골은 assist_reason()이 먼저 뺌. 근거 상세는 judgments.md 3절.
A_CHECK = {
 "2528977|68": (False, "2015.2.24 북중미 챔스 몬트리올전 68분 나우엘판 골: 경기 기사(vavel·ESPN 블로그)는 왼쪽에서 낮게 들어온 공이 굴절돼 들어간 것으로 적고 로사노를 적지 않음 — 다른 출처 2곳 없음"),
 "2650026|66": (False, "2016.1.30 몬테레이전 66분 보타 골: ESPN 경기 기사는 골키퍼 오로스코가 공을 놓친 뒤 빈 골대에 넣은 것으로 적음 — TM 도움과 맞지 않음"),
 "2653746|81": (False, "2016.2.14 푸에블라전 81분 피사로 골: ESPN 득점 이벤트·경기 기록은 에릭 구티에레스 도움 — TM 로사노 도움과 다름(로사노 도움은 89분 하라 골)"),
 "2848813|83": (False, "2017.4.26 북중미 챔스 결승 티그레스전 83분 하라 골: ESPN·SI 기사 — 로사노의 31야드 슈팅을 골키퍼 구스만이 잡지 못하고 흘린 공을 하라가 넣음(슈팅 리바운드, TM 유형 'Shot on goal')"),
 "2864960|61": (False, "2017.8.20 NAC전 61분 판긴켈 골: Foot Mercato 경기 기록만 로사노 도움(코너킥), Sporting Life·VI·Omroep Brabant는 도움자 없음 — 다른 출처 2곳 없음"),
 "2865041|49": (True, "2017.9.24 위트레흐트전 49분 로카디아 골: Foot Mercato 문자 기록('PD H. Lozano') + LiveSoccerTV 경기 기록('Assist: Hirving Lozano') — 경기 기록 2곳(기사 확인 못 함, 근거 약함)"),
 "2865090|57": (True, "2017.10.29 비테서전 57분 로카디아 골: Notimex 경기 기사(로사노의 패스로 1-3) + Foot Mercato 문자 기록('PD H. Lozano')"),
 "2870884|43": (True, "2017.12.23 비테서전 43분 슈바프 골: fcupdate.nl 기사(로사노의 프리킥을 슈바프가 헤더) + Foot Mercato 문자 기록('PD H. Lozano')"),
 "2877309|45+3": (True, "2018.2.3 즈볼러전 45+3분 더용 골: ESPN 경기 기사(로사노가 골라인까지 가서 먼 포스트로 올린 공을 더용이 헤더, 이 경기 도움 2개) — TM+ESPN. Omroep Brabant도 먼 포스트 헤더로 적음(도움자 언급 없음)"),
 "2877309|65": (True, "2018.2.3 즈볼러전 65분 더용 골: Omroep Brabant('Lozano is de aangever') + ESPN 경기 기사(도움 2개)"),
 "2877814|34": (True, "2018.2.17 헤이렌베인전 34분 아리아스 골: Mediotiempo·goal.com 기사(로사노 코너킥을 아리아스가 헤더) + LiveSoccerTV 경기 기록"),
 "2888352|74": (True, "2018.4.7 AZ전 74분 페레이로 골: Sky Sports 경기 기록(도움 74분) + Foot Mercato 문자 기록"),
 "3052138|41": (True, "2018.8.25 즈볼러전 41분 더용 골: Omroep Brabant 문자 중계(로사노 크로스를 헤더) + NOS 기사('Kort voor rust verzorgde de Mexicaan de assist')"),
 "3061075|29": (True, "2018.10.20 에먼전 29분 더용 골: eredivisie.com 기사('Lozano found Luuk de Jong') + TUDN 기사(왼쪽에서 올린 크로스) + Omroep Brabant 문자 중계"),
 "3061075|36": (True, "2018.10.20 에먼전 36분 더용 골: TUDN 기사(로사노 코너킥 뒤 더용 골, 이 경기 도움 2개) + Omroep Brabant 문자 중계(두 헤더 모두 로사노) — eredivisie.com은 코너킥 골로만 적음(근거 약함)"),
 "3077232|69": (True, "2018.11.3 비테서전 69분 더용 골: eredivisie.com 기사(로사노가 6야드 박스로 보냄) + Omroep Brabant('indraaiende voorzet van Lozano')"),
 "3077247|52": (True, "2018.11.24 헤이렌베인전 52분 더용 골: Sky Sports 기사(로사노 크로스를 바이시클 킥) + fcupdate 경기 기록"),
 "3077276|79": (True, "2018.12.15 헤라클레스전 79분 둠프리스 골: 네덜란드 경기 기사('na een voorzet van Lozano') + Sky Sports 경기 기록 + TUDN"),
 "3141168|77": (True, "2019.4.4 즈볼러전 77분 더용 골: LiveSoccerTV 경기 기록('Assist: H. Lozano') + Foot Mercato 문자 기록('PD H. Lozano') — 경기 기록 2곳(근거 약함)"),
 "3141180|20": (True, "2019.4.21 ADO전 20분 둠프리스 골: Fox Sports 경기 기록(도움 로사노) + Quadratín 기사('larga asistencia hacia su compañero Denzel Dumfries')"),
}
