# 도움 판정 근거: A_CHECK["경기id|TM 분"] = (넣음 여부, 근거). 2014.8 이후 TM 단독 도움(ESPN 경기 기록 도움자 없음)은 TM 외 독립 출처 2곳이 있어야 넣음.
# PK 유도·상대 자책골 유도·'Shot on goal' 리바운드는 build의 assist_reason에서 자동 제외. 2014.8 전 정상 유형 TM 도움은 단일 출처 허용(선례).
_M = "마요르카 세군다 2014-15: ESPN 세군다 경기 기록에 도움자 없음, 웹 검색(LaLiga·Mallorca Magazin·Vavel·Última Hora 검색 요약)에서 아센시오 도움으로 적은 독립 출처 못 찾음 → TM 단독"
A_CHECK = {
 "2477963|64": (False, "2014.8.23 바야돌리드전 64분 센드로스 골(TM 'Corner'). " + _M),
 "2477984|23": (False, "2014.9.7 레가네스전 23분 아구스 골(TM 'Corner'). " + _M),
 "2478005|54": (False, "2014.9.21 오사수나전 54분 셰포비치 골(TM 'Pass'). " + _M + "(Mallorca Magazin 기사는 아센시오 프리킥 골만 적음)"),
 "2478037|68": (False, "2014.10.11 알라베스전 68분 아브돈 골(TM 'Pass'). " + _M),
 "2478069|46": (False, "2014.11.1 루고전 46분 셰포비치 골(TM 'Pass'). " + _M + "(LaLiga 기사도 득점 과정 언급 없음)"),
 "2478081|44": (False, "2014.11.9 라싱 산탄데르전 44분 셰포비치 골(TM 'Shot on goal', 골 유형 'Tap-in'): Última Hora 기사 요약은 골대를 맞은 기회를 셰포비치가 밀어 넣었다고 적어 리바운드로 봄(동료가 슈팅 방향만 바꾼 경우라는 출처 없음), 게다가 TM 단독"),
 "2478335|50": (False, "2015.4.25 테네리페전 50분 시스코 골(TM 'Pass'). " + _M),
 "2478369|14": (False, "2015.5.16 누만시아전 14분 하비 로스 골(TM 'Pass'). " + _M),
 "2594518|18": (False, "2015.9.22 발렌시아전 18분 빅토르 알바레스 골(TM 'Free kick'): LaLiga 공식 경기 기사 — 아센시오 프리킥을 상대 산티 미나가 걷어낸 뒤 알바레스 헤더(걷어낸 공, 도움 아님), ESPN 도움자 없음"),
 "4647854|21": (True, "2025.10.27 가지안테프전 21분 엔네시리 골(TM 'Pass'): beIN Sports(미국) 기사·Sporx 문자 중계 모두 아센시오 패스"),
 "4647910|88": (True, "2025.11.23 리제스포르전 88분 아치 브라운 골(TM 'Pass'): Yeni Şafak·beIN Sports 튀르키예 경기 요약(아센시오의 수비 뒤 패스), CNN Türk·Sporting Life도 도움"),
 "4647862|64": (True, "2025.12.6 바샥셰히르전 64분 슈크리니아르 골(TM 'Corner'): Fanatik 기사·Sporx 문자 중계(아센시오 오른쪽 코너킥을 머리로)"),
 "4647873|37": (True, "2025.12.15 코냐스포르전 37분 탈리스카 골(TM 'Pass'): Fanatik('1골 1도움')·Habertürk 경기 기사(아센시오 패스)"),
 "4647912|75": (True, "2025.12.20 에윕스포르전 75분 두란 골(TM 'Pass'): Sporting Life 경기 기록·Minuto30 기사(아센시오 패스)"),
 "4766986|48": (True, "2026.1.10 슈퍼컵 결승 갈라타사라이전 48분 오스테르볼데 골(TM 'Corner'): NTV·Fotomaç(아센시오 코너킥을 가까운 포스트에서), Goal.com 튀르키예 기사 도움"),
 "4647927|78": (True, "2026.1.18 알란야스포르전 78분 탈리스카 골(TM 'Pass'): Sporting Life 경기 기록·Fanatik 문자 중계"),
 "4647955|27": (True, "2026.2.9 겐체를레르비를리이전 27분 케렘 골(TM 'Pass'): Sporx·Goal.com 튀르키예·Daily Sabah(아센시오 뒤꿈치 패스)"),
 "4647963|34": (True, "2026.2.14 트라브존스포르전 34분 케렘 골(TM 'Pass'): Habertürk 경기 기사(아센시오 패스를 케렘이 원터치 슈팅)·Fox Sports 경기 기록(도움 아센시오)·beIN Sports·DHA 경기 요약. Fanatik 칼럼은 이스마일 이으크-아센시오 연계로 적음"),
 "4647981|63": (True, "2026.3.1 안탈리아스포르전 63분 셰리프 골(TM 'Cross'): Fanatik·Türkgün(아센시오 크로스를 헤더)"),
 "4647987|89": (True, "2026.3.8 삼순스포르전 89분 넨 골(TM 'Pass'): Sporting Life 경기 기록·NTV 경기 기사(침투 패스)"),
 "4648007|59": (True, "2026.3.17 가지안테프전 59분 캉테 골(TM 'Pass', 골 유형 '굴절된 슈팅'): 아센시오 패스는 캉테에게 바로 갔고 굴절은 캉테 슈팅이 상대에 맞은 것 — Daily Sabah·Planetsport 문자 중계·Fox Sports 기록"),
 "4648007|79": (True, "2026.3.17 가지안테프전 79분 넨 골(TM 'Pass'): 하프라인 부근 아센시오 패스 — Posta·NTV·DHA 등 튀르키예 경기 기사, Fox Sports·Sporting Life 기록"),
}
# ESPN에만 있는 도움(TM 도움자 없음): ESPN 외 독립 출처 2곳으로 확인해 넣음
ADD_A = [
 ("2899604", 10, 0, 0, 0, "Dani Ceballos", "2017.9.23 알라베스전 10분 세바요스 골: ESPN 경기 기록('Assisted by Marco Asensio')·Bleacher Report 경기 기사(아센시오가 세바요스에게 패스)·AP 기사(Daily Herald 게재: 'Ceballos received a pass from Marco Asensio')·Sky Sports 기사. Transfermarkt는 도움자 없음"),
]
