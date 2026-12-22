# 도움 개별 판정(build_kessie.py가 exec로 읽음). key "현지 날짜|분" -> (넣음 여부, 근거). 근거 기사는 judgments.md 도움 절.
A_CHECK.update({
    # 체세나 세리에B 2015-16(ESPN 해설 없음) — 경기 기사로 장면 확인
    "2015-10-27|30": (True, "Datasport 경기 기사 'Kessie si scatena sulla destra ed entra in area pescando dall'altra parte l'accorrente Garritano' + Black White Skin 경기 기사(오른쪽에서 케시에 도움)"),
    "2015-11-21|28": (True, "SportVicentino 문자 중계 'Sugli sviluppi di una punizione la palla giunge a Kessie che serve Caldara a centro area' + VicenzaToday 경기 기사(케시에가 공을 따내 칼다라에게 뒤로 내줌)"),
    # 아탈란타
    "2016-10-23|88": (False, "PK 유도 — ESPN 문자 중계 '케시에가 페널티 지역에서 반칙을 얻어냄' 뒤 피니야 PK"),
    "2016-11-20|62": (False, "골키퍼 굴절 — AFP 경기 기사 '슈체스니가 케시에 크로스를 쳐낸 공이 칼다라 얼굴에 맞고 골', ESPN 경기 기사는 마놀라스의 잘못된 걷어내기를 칼다라가 넣음"),
    # 밀란
    "2018-11-25|78": (False, "상대 자책골 유도(라치오 왈라스 자책골, ESPN)"),
    "2020-01-28|106": (True, "Football Italia 경기 기사 'Calhanoglu ran on to a pass from substitute Franck Kessie'"),
    "2020-11-08|27": (False, "상대 자책골 유도(베로나 마냐니 자책골, ESPN)"),
    "2021-04-03|87": (True, "밀란 구단 경기 보고 'Hauge receiving the ball from Kessie' + beIN 경기 기사 'Ibrahimovic and Franck Kessie combined to release Hauge'"),
    # 알아흘리(사우디 리그·킹스컵) — Fox Sports 경기 기록 도움자 + 경기 기사
    "2023-11-05|52": (True, "Fox Sports 경기 기록 '52' R. Mahrez scored a goal, assisted by F. Kessie'"),
    "2023-11-30|20": (True, "Fox Sports 경기 기록 '20' G. Veiga scored a goal, assisted by F. Kessie'"),
    "2024-03-02|75": (True, "Fox Sports 경기 기록 도움자 케시에 + Sporting Life 경기 기록 도움(케시에의 빠른 프리킥에서 생막시맹)"),
    "2024-05-18|85": (True, "Fox Sports 경기 기록 '85' R. Mahrez scored a goal, assisted by F. Kessie' + Betfred 경기 기록 도움"),
    "2024-08-23|80": (True, "Fox Sports 경기 기록 도움자 케시에 + Arab News·Saudi Gazette 경기 기사(케시에 크로스를 피르미누가 가까이서 넣음)"),
    "2024-10-05|12": (False, "출처가 갈림 — Transfermarkt·beIN 기사는 케시에 패스, Arab News 경기 기사는 '센터 서클의 알부라이칸이 띄워 준 패스', Fox Sports 경기 기록은 토니 도움"),
    "2024-10-25|62": (True, "Fox Sports 경기 기록 도움자 케시에 + Sporting Life·Betfred 경기 기록 도움"),
    "2025-01-26|63": (True, "Arab News 경기 기사 'Firmino ... tapping home the third goal from Franck Kessie's pass'(Transfermarkt 도움 유형 빈칸)"),
    "2025-04-22|89": (True, "Fox Sports 경기 기록 도움자 케시에 + Panafrica Football 경기 기사(케시에의 칩 패스를 마레즈가 먼 포스트에서 발리)"),
    "2025-11-08|55": (True, "사우디 프로리그 공식 기사 '케시에가 오른쪽을 돌파해 준 크로스를 마레즈가 마무리' + 로이터 기사(케시에의 낮은 크로스)"),
    "2025-11-28|61": (False, "두 번째 출처 없음 — 구단·Okaz·Al Ittihad(UAE)·Goal 아랍어판 경기 기사 모두 아탕가나 골만 적고 패스한 선수 없음(Al Ittihad는 '박스 안 슈팅'), Fox Sports 경기 기록에 경기 내용 없음"),
    "2026-01-24|67": (True, "Fox Sports 경기 기록 '67' E. Millot scored a goal, assisted by F. Kessie' + Betfred 경기 기록 도움"),
    "2026-05-16|18": (True, "Fox Sports 경기 기록 도움자 케시에 + Sporting Life·Betfred 경기 기록 도움"),
    "2026-05-16|20": (True, "Fox Sports 경기 기록 도움자 케시에 + Sporting Life·Betfred 경기 기록 도움"),
})
# Transfermarkt에 도움자가 없지만 ESPN 경기 기록 도움자 + 경기 기사로 확인한 도움: (gameId, TM 골 시각) -> 근거
ADD_A.update({
    ("2726763", "83"): "2017.4.2 제노아 원정 83분 고메스 골 — ESPN 경기 기록 도움자 케시에(크로스) + Diario Nerazzurro 경기 기사 'Kessie mette di nuovo il turbo entrando in area e mandando in mezzo un pallone che Gomez ... tramuta' + FCUpdate 경기 기록",
    ("2897322", "9"): "2018.2.4 우디네세 원정 9분 수소 골 — ESPN 경기 기록 도움자 케시에 + Forza Italian Football 경기 기사 'Kessie ... played the ball into the Spaniard's feet from the centre circle'",
})
