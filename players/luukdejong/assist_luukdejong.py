# 경기 기사·경기 기록으로 판정한 Transfermarkt 도움(build_luukdejong.py가 exec로 읽음). 근거 링크는 judgments.md 3절.
# 2014-15~2018-19 에레디비시·KNVB컵: ESPN 경기 기록에 도움자가 없어 Transfermarkt 단독 → 다른 독립 출처 2곳이 있어야 넣음.
# 출처 묶음: Voetbalkrant(=Walfoot, 벨기에 경기 기록 한 곳), Footmercato(=Fichajes·Fussballtransfers, 같은 경기 기록 한 곳), 스카이스포츠 경기 기록,
#           경기 기사(NOS·VI·Omroep Brabant·eredivisie.com·NL Times·Sportsmole 등). worldfootball은 금지 출처라 세지 않음.
# '근거 약함' = 경기 기사 없이 서로 다른 경기 기록 사이트 2곳(학포 판정 선례: 스카이 + Ontour).
A_CHECK = {
 # 넣음
 "2500762|49": (True, "2014.10.29 KNVB컵 알메러 시티 원정 49분 베이날뒴 골: TM(유형 공란) + Omroep Brabant·VI 경기 기사(더 용의 도움)"),
 "2459779|48": (True, "2015.2.7 위트레흐트전 48분 나르싱 골: TM 'Shot on goal'이지만 FotMob(다른 수집기 저장본)이 더 용 도움으로 적고 Sportsmole 기사도 '더 용이 나르싱에게 내줌'(패스) — 리바운드가 아닌 패스로 판단"),
 "2589002|12": (True, "2015.11.21 빌럼 II 원정 12분 페레이로 골: TM 패스 + Voetbalkrant 경기 기록 + 스카이스포츠 경기 기록(검색 요약) — 근거 약함(Omroep Brabant는 '페레이로가 스스로 시작한 공격'이라고만 씀)"),
 "2589060|79": (True, "2016.1.24 트벤테전 79분 요제프손 골: TM 패스 + Voetbalkrant + Footmercato(Fussballtransfers) + 스카이스포츠 경기 기록 — 근거 약함(기사 없음)"),
 "2589067|48": (True, "2016.1.27 엑셀시오르 원정 48분 헨드릭스 골: TM 패스 + Voetbalkrant + Footmercato 경기 기록 — 근거 약함(Omroep Brabant 기사는 도움자 없음)"),
 "2589088|15": (True, "2016.2.7 위트레흐트 원정 15분 아리아스 골: TM 패스 + Footmercato(직접 확인) + Voetbalkrant + 스카이스포츠 경기 기록 — 근거 약함(기사 없음)"),
 "2589097|67": (True, "2016.2.14 NEC 원정 67분 로카디아 골: TM + Omroep Brabant 기사 '더 용이 로카디아에게 기회를 만들어 줌' + Voetbalkrant + 스카이스포츠"),
 "2589145|43": (True, "2016.4.2 AZ 원정 43분 판깅컬 골: TM 패스 + Footmercato + Voetbalkrant 경기 기록 — 근거 약함(기사 없음)"),
 "2589183|15": (True, "2016.5.1 캄뷔르전 15분 판깅컬 골: TM 패스 + VI 기사 '더 용의 패스(op aangeven van De Jong)로 빈 골대에' + Voetbalkrant + Footmercato"),
 "2700647|22": (True, "2016.8.20 PEC 즈볼러 원정 22분 이시마미랭 골: TM 헤더 + Footmercato(직접 확인) + Voetbalkrant 경기 기록 — 근거 약함(기사 없음)"),
 "2700664|4": (True, "2016.9.10 NEC 원정 4분 람셀라르 골: TM 패스 + Footmercato + Voetbalkrant 경기 기록 — 근거 약함(기사 없음)"),
 "2700664|10": (True, "2016.9.10 NEC 원정 10분 페레이로 골: TM 크로스 + Footmercato + Voetbalkrant 경기 기록 — 근거 약함(기사 없음)"),
 "2700709|77": (True, "2016.10.22 스파르타전 77분 람셀라르 골: TM 패스 + Voetbalkrant + Footmercato + 스카이스포츠 경기 기록 — 근거 약함(Omroep Brabant 기사는 도움자 없음)"),
 "2700808|41": (True, "2017.2.4 AZ 원정 41분 페레이로 골: TM 헤더 + Voetbalkrant(직접 확인) + Footmercato(Fussballtransfers) 경기 기록 — 근거 약함(기사 없음)"),
 "2700823|55": (True, "2017.2.12 위트레흐트전 55분 베르흐베인 골: TM 패스 + Voetbalkrant + Footmercato 경기 기록 — 근거 약함(위트레흐트 구단 기사는 도움자 없음)"),
 "2864960|87": (True, "2017.8.20 NAC 원정 87분 헨드릭스 골: TM 패스 + Footmercato + Voetbalkrant(Walfoot) 경기 기록 — 근거 약함(Omroep Brabant 기사는 도움자 없음)"),
 "2865073|23": (True, "2017.10.15 VVV 원정 23분 로카디아 골: TM 패스 + Voetbalkrant + Fichajes(Footmercato) 경기 기록 — 근거 약함(기사 없음)"),
 "2877282|45+1": (True, "2018.1.21 헤라클레스 원정 45+1분 베르흐베인 골: TM 헤더 + Footmercato + Voetbalkrant 경기 기록 — 근거 약함(기사 없음)"),
 "2877325|17": (True, "2018.2.7 엑셀시오르전 17분 로사노 골: TM 패스 + 스카이스포츠 기사 '더 용의 절묘한 플릭' + 에레디비시 공식 사이트 기사 + Voetbalkrant"),
 "2877340|56": (True, "2018.2.10 스파르타 원정 56분 베르흐베인 골: TM 헤더 + VI 기사(더 용이 헤더로 떨어뜨려 줌) + Omroep Brabant 기사 'op aangeven van Luuk de Jong' + Voetbalkrant"),
 "3052145|49": (True, "2018.9.1 빌럼 II전 49분 피르허버르 골: TM 헤더 + Voetbalkrant + FCUpdate 경기 기록 — 근거 약함(Omroep Brabant 기사는 도움자 없음)"),
 "3077239|77": (True, "2018.11.10 더흐라프스합 원정 77분 말런 골: TM 패스 + Omroep Brabant 기사 '더 용의 도움' + Voetbalkrant"),
 "3077247|66": (True, "2018.11.24 헤이렌베인전 66분 로사노 골: TM 패스 + Footmercato + Voetbalkrant + Mediotiempo 기사(로사노 두 골 중 한 골 더 용 도움) — 근거 약함"),
 "3077276|33": (True, "2018.12.15 헤라클레스 원정 33분 슈바프 골: TM 헤더 + 경기 기사(코너킥을 더 용이 헤더로 연결) + Voetbalkrant"),
 "3131100|47": (True, "2018.12.22 AZ전 47분 사딜레크 골: TM 크로스 + Omroep Brabant 기사 '더 용이 왼쪽에서 내준 공을 뒤꿈치로' + 다른 네덜란드 기사(더 용 크로스)"),
 "3141206|89": (True, "2019.5.15 헤라클레스전 89분 말런 골: TM 패스 + Voetbalkrant + Footmercato 경기 기록 — 근거 약함(NOS·Omroep Brabant 기사는 도움자 없음)"),
 "3852685|41": (True, "2023.2.19 위트레흐트 원정 41분 바카요코 골: TM 크로스 + NL Times 기사 '더 용의 크로스를 먼 쪽 포스트에서' + Voetbalkrant(ESPN은 도움자 없음)"),
 # 뺌
 "2629035|61": (False, "2015.10.27 KNVB컵 헤네뮈이던전 61분 페레이로 골: TM 패스, 금지 출처(worldfootball)만 더 용 — Voetbalprimeur 기사는 도움자 없음"),
 "2589020|90": (False, "2015.12.5 피테서 원정 90분 헨드릭스 골: TM 패스 + Voetbalkrant 한 곳뿐(Omroep Brabant·Sportsmole 기사는 도움자 없음)"),
 "2642407|90+1": (False, "2015.12.16 KNVB컵 헤라클레스 원정 90+1분 로카디아 골: TM 패스, 금지 출처(worldfootball)와 출처가 불분명한 요약 기사('더 용이 페널티 지역에서 공을 받은 뒤')뿐"),
 "2589156|68": (False, "2016.4.9 빌럼 II전 68분 판깅컬 골: TM 헤더 + Voetbalkrant 한 곳뿐(그 밖에는 금지 출처 worldfootball)"),
 "2589183|39": (False, "2016.5.1 캄뷔르전 39분 페레이로 골: VI 기사 '페레이로가 리바운드로 득점' — 리바운드, Voetbalkrant도 도움자 없음"),
 "2865073|72": (False, "2017.10.15 VVV 원정 72분 마우루 주니오르 골: TM 'Shot on goal'(리바운드), Voetbalkrant 등 다른 출처 도움자 없음"),
 "2865128|90+3": (False, "2017.11.19 PEC 즈볼러 원정 90+3분 이시마미랭 골: TM 'Shot on goal' — VI는 더 용 헤더를 막은 공의 리바운드, NOS는 판깅컬 헤더의 리바운드(출처 충돌, 어느 쪽이든 리바운드)"),
}
# Transfermarkt에 도움자가 없지만 다른 출처로 판정한 도움: (gameId, TM 분) -> (넣음?, 이유) — 해당 없음
# (2013.11.9 뉘른베르크전 87분 헤르만 골은 ESPN만 더 용, TM은 크라머 — ESPN 이벤트 문구가 다른 장면이라 넣지 않음, judgments.md)
EXTRA_A = {}
CHG_DATES = set()   # 판정으로 바뀐 경기 날짜는 build에서 judg로 채움
