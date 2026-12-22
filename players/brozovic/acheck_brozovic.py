# 도움 개별 판정(build_brozovic.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 로코모티바·디나모(2014.8 전, Transfermarkt 단독 도움 선례) — 반박 자료가 있는 것만 뺌
    "2012-08-19|53": (False, "골키퍼 굴절 — Sportnet 경기 보고서 '블라제비치(하이두크 골키퍼)의 한 번 막은 동작으로 잠깐 끊긴 로코모티바 공격이 보라스에게 이어져 가까이서 뒤꿈치로 2-0'(브로조비치 이름 없음), Sportnet 선수 경기 기록 그 경기 도움 0, Transfermarkt 도움 유형 빈칸"),
    "2014-03-08|89": (True, "2014.8 전 Transfermarkt(크로스) 단독 — Sportnet 경기 보고서는 '에드손을 등에 지고 바이시클 킥으로 그물'(패스한 선수 없음, 바이시클 킥은 크로스와 맞음), Sportnet 선수 경기 기록 그 경기 도움 0(반박 자료는 아님). 다른 기사 못 찾음"),
    "2014-05-03|85": (False, "골키퍼가 쳐낸 공 — Sportnet 경기 보고서(https://sportnet.hr/vijesti/nogomet-supersport-hnl/u-otuznoj-atmosferi-dinamo-savladao-slaven-belupo-i-najavio-finale-kupa/472647/) '83분 핀투의 도움으로 수다니 골, 3분 뒤 골키퍼 펠린이 어설프게 쳐낸 공을 수다니가 이용해 3-0'(브로조비치 이름 없음), Sportnet 선수 경기 기록 그 경기 도움 1(39분 도움뿐), Transfermarkt만 크로스 도움"),
    # 디나모 2014-15(2014.8 이후)
    "2014-08-15|45": (True, "Sportnet 선수 경기 기록 그 경기 도움 1(경기 유일한 골 1-0) + Sportnet 경기 보고서 '초프가 20m에서 공을 받아 왼쪽 위 구석'"),
    "2014-10-18|37": (False, "출처 부족 — Sportnet 선수 경기 기록 그 경기 도움 0, Sportnet 경기 보고서 '퍄차가 페널티 지역 끝에서 공을 받아'(패스한 선수 없음), Novi list 경기 기사는 득점자·시각만. 디나모 공식 사이트는 접속 거부"),
    "2014-10-26|53": (False, "출처 부족 — Sportnet 선수 경기 기록 그 경기 도움 0, Sportnet 경기 보고서 '왼쪽에서 올라온 공을 수다니가 파비치를 넘어 헤더'(크로스한 선수 없음), Net.hr·Dnevno.hr 경기 기사는 득점자·시각만"),
    # 인테르 — Transfermarkt 유형 'Shot on goal' 둘
    "2015-05-16|9": (True, "같은 팀 선수가 슈팅 방향을 바꿔 넣은 골(득점자 이카르디) — 인테르 공식 문자 중계 '브로조비치가 박스 밖에서 슈팅, 이카르디에 맞고 굴절돼 골', AP 기사 '이카르디가 브로조비치의 중거리 슛을 가슴으로 넣음', Panorama 문자 중계 '이카르디가 가슴으로 브로조비치의 슈팅 방향을 바꿈', Sportmediaset '브로조비치 슈팅에 이카르디의 방향 전환', Settore Inter '광고판으로 가던 브로조비치 슈팅을 이카르디가 우연히 방향을 바꿔 넣음', ESPN 경기 기록 도움자 브로조비치"),
    "2015-12-15|81": (False, "슈팅 리바운드 — 인테르 공식 문자 중계 '브로조비치의 골대 맞은 슈팅 뒤 페리시치가 밀어 넣음'"),
    # 알나스르(사우디 리그·킹스컵·슈퍼컵) — Fox Sports 경기 기록 도움자
    "2023-10-06|3": (True, "Fox Sports 경기 기록 '3' Otavio scored a goal, assisted by M. Brozovic'"),
    "2023-11-11|39": (True, "Fox Sports 경기 기록 '39' A. Al Amri scored a goal, assisted by M. Brozovic'"),
    "2023-12-11|49": (True, "Fox Sports 경기 기록(킹스컵) '45+4' A. Ghareeb scored a goal, assisted by M. Brozovic'"),
    "2024-04-05|91": (True, "Fox Sports 경기 기록 '90+1' A. Laporte scored a goal, assisted by M. Brozovic'"),
    "2024-04-27|68": (True, "Fox Sports 경기 기록 '68' A. Laporte scored a goal, assisted by M. Brozovic'"),
    "2024-05-04|12": (True, "Fox Sports 경기 기록 '12' C. Ronaldo scored a goal, assisted by M. Brozovic'"),
    "2024-05-23|15": (True, "Fox Sports 경기 기록 '15' Otavio scored a goal, assisted by M. Brozovic'"),
    "2024-05-27|69": (True, "Fox Sports 경기 기록 '69' C. Ronaldo scored a goal, assisted by M. Brozovic'"),
    "2025-01-21|81": (True, "Fox Sports 경기 기록 '80' S. Alganham scored a goal, assisted by M. Brozovic'"),
    "2025-01-30|35": (True, "Fox Sports 경기 기록 '35' Cristiano Ronaldo scored a goal, assisted by M. Brozovic'"),
    "2025-02-21|65": (True, "Fox Sports 경기 기록 '65' M. Al Fatil scored a goal, assisted by M. Brozovic'"),
    "2025-04-04|49": (True, "Fox Sports 경기 기록 '45+4' A. Al-Hassan scored a goal, assisted by M. Brozovic'"),
    "2025-08-19|10": (True, "Fox Sports 경기 기록(사우디 슈퍼컵) '10' S. Mane scored a goal, assisted by M. Brozovic'"),
    "2025-09-14|81": (True, "Fox Sports 경기 기록 '81' I. Martinez scored a goal, assisted by M. Brozovic'"),
    "2025-12-27|48": (True, "Fox Sports 경기 기록 '45+3' Cristiano Ronaldo scored a goal, assisted by M. Brozovic'"),
    "2026-01-02|44": (True, "Fox Sports 경기 기록 '44' A. Al-Amri scored a goal, assisted by M. Brozovic' + 같은 분 코너킥 키커 브로조비치"),
    "2026-05-03|39": (True, "Fox Sports 경기 기록 '39' J. Felix scored a goal, assisted by M. Brozovic'"),
    # Fox Sports 경기 기록에 도움자가 없는 것 — 경기 기사로 확인
    "2023-12-30|35": (True, "Sporting Life 경기 기록 도움 브로조비치 + Gazeta Esportiva 경기 기사 '35분 브로조비치의 크로스 뒤 라포르트 헤더'(Fox Sports는 도움자 없음)"),
    "2025-02-13|88": (True, "사우디 프로리그 공식 경기 기사 '브로조비치가 하프라인 바로 앞에서 두란에게 연결'(Fox Sports는 도움자 없음, Transfermarkt 유형 빈칸)"),
    "2023-08-22|11": (True, "Arab News 경기 기사 '11분 브로조비치가 왼쪽 코너킥을 띄워 줌' + AFP 기사 '탈리스카가 브로조비치의 코너킥을 헤더'(Transfermarkt 유형 빈칸)"),
    "2023-09-19|62": (False, "상대 자책골 — ESPN 경기 기록 '에스마에일리파르 자책골', 영어 위키백과 대회 문서(AFC 경기 보고 링크) 자책골, AFP 기사(Khaleej Times) '가리브의 막힌 슈팅 … 에스마에일리파르 자책골', AP 기사 '가리브의 막힌 슈팅이 에스마에일리파르에 맞고 들어감'(The National 기사는 '브로조비치의 컷백에서 굴절된 가리브 슈팅')"),
})
# Transfermarkt에 도움자가 없지만 ESPN 경기 기록 도움자 + 경기 기사로 확인한 도움: (gameId, TM 골 시각) -> 근거
ADD_A.update({
    ("3229301", "16"): "2019.12.1 스팔전 16분 라우타로 골 — ESPN 경기 기록 도움자 브로조비치 + 인테르 공식 경기 기사(https://www.inter.it/en/news/2019-12-01-inter-spal-serie-a-2019-2020) '브로조비치가 중원에서 공을 되찾아 라우타로에게 앞으로 연결' + 인테르 공식 문자 중계(https://www.inter.it/it/match_center/4475) '브로조비치가 중원에서 공을 되찾아 라우타로에게'(Transfermarkt 'Without assist')",
})
# 넣지 않음: 2016.4.23 우디네세전 90+5분 에데르 골(Transfermarkt 도움자 없음) — ESPN 경기 기록·ESPN 기사는 브로조비치,
# 인테르 공식 경기 보고(https://www.inter.it/it/match_center/4158)는 '페리시치가 에데르에게 침투 패스' → 출처가 갈리고 같은 매체(ESPN) 밖 확인 없음.
