# 도움 판정 근거: A_CHECK["경기id|TM 분"] = (넣음 여부, 근거). build_bacca.py가 exec로 읽음.
# PK 유도·상대 자책골 유도·'Shot on goal'은 build의 assist_reason에서 자동 제외. 2014.8 전 정상 유형 TM 도움은 반박 출처가 없으면 단일 출처 허용(선례).
# 2014.8 이후 TM 단독 도움(ESPN 경기 기록 도움자 없음)은 TM 외 독립 출처 2곳이 있어야 넣음.
A_CHECK = {
 "2341290|26": (False, "2014.3.23 오사수나전 26분 하이로 골(TM 'Pass'): ESPN(Opta) 경기 기록·문자 중계는 'Assisted by Vitolo'로 비톨로 도움 — 반박 출처가 있어 2014.8 전이라도 TM 단독 도움을 넣지 않음(LaLiga·Público 기사는 역습 뒤 하이로 개인 돌파로만 서술)"),
 "2475180|44": (False, "2014.8.23 발렌시아전 44분 알레이스 비달 골(TM 'Pass'): ESPN 도움자 없음, LaLiga 공식 기사는 바카가 왼쪽에서 시작한 패스를 골키퍼 디에구 알베스가 먼저 쳐낸 뒤 골이 났다고 서술(리바운드 가능성) — 2014.8 이후 단일 출처라 뺌"),
 "2642627|50": (True, "2015.12.17 코파 이탈리아 16강 삼프도리아전 50분 니앙 골(TM 'Pass', ESPN 도움자 없음): 삼프도리아 구단 공식 기사('바카가 니앙을 수비 뒤로 침투시킴')·FourFourTwo 경기 기사('pass from Carlos Bacca') → 넣음"),
 "2647470|29": (True, "2016.1.13 코파 이탈리아 8강 카르피전 29분 니앙 골(TM 'Pass', ESPN 도움자 없음): Sky Sports 경기 기사(바카 왼쪽 크로스를 니앙이 가까이서 마무리)·FourFourTwo 경기 기사(바카가 골문 앞으로 내준 패스) → 넣음"),
}
# ESPN에만 있는 도움(TM 도움자 없음): ESPN 외 독립 출처 2곳으로 확인해 넣음. (경기id, 분, 골 전 우리, 골 전 상대, pk, 득점자, 근거)
ADD_A = [
 ("2726770", 41, 0, 1, 0, "Mario Pasalic", "2017.4.2 페스카라전 41분 파샬리치 골: ESPN 경기 기록('Assisted by Carlos Bacca')·Sky Sports 경기 기록(도움 바카)·FotMob 경기 기록(도움 바카). Transfermarkt는 도움자 없음"),
 ("3884869", 70, 1, 0, 0, "Nelson Deossa", "2022.7.23 산타페전 70분 데오사 골: ESPN 경기 기록('Assisted by Carlos Bacca')·Colombia.com 경기 기사(바카가 받아 데오사에게 도움)·Win Sports 기사(바카가 관여한 데오사 골) → 넣음. Transfermarkt는 도움자 없음"),
]
