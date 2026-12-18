# 블레즈 마튀디 설명(NOTE) 문장. build_matuidi.py가 exec로 읽음(변수: ST·NG·NGo·NA·NPK·MIN_TOT·TM_A·NTIE·NTIEG·E·M·A_STATUS·judg).
first, last = M[0], M[-1]
def c3(v): return f"{v[0]}·{v[1]}·{v[2]}"
_GC = rd("goals_check.csv")
_GC = [r for r in _GC if r["role"] == "goal"] if "role" in _GC[0] else _GC
if len(_GC) != NGo: sys.exit(f"골 대조 수 다름 {len(_GC)} {NGo}")
_IN = [a for a in A_STATUS if not a[4].startswith("뺌")]
if len(_IN) != NA: sys.exit(f"도움 수 다름 {len(_IN)} {NA}")
A_ADD = [a for a in _IN if a[4].startswith("넣음(TM 밖)")]
A_PRE = [a for a in _IN if a[0] < GAP and a not in A_ADD]
A_PRE_2 = sum(1 for a in A_PRE if "ESPN 도움자" in a[4] or "UEFA" in a[4] or "maxifoot" in a[4])
A_PRE_1 = [a for a in A_PRE if "두 번째 출처를 찾지 못함" in a[4]]
A_POST = [a for a in _IN if a[0] >= GAP and a not in A_ADD]
A_POST_E = sum(1 for a in A_POST if "ESPN 도움자" in a[4])
A_POST_U = sum(1 for a in A_POST if "UEFA" in a[4])
A_OUT = [a for a in A_STATUS if a[4].startswith("뺌")]
N_PKX = sum(1 for j in judg if j[0] == "도움 제외" and "PK 유도" in j[-1])
N_REB = sum(1 for j in judg if j[0] == "도움 제외" and ("리바운드" in j[-1] or "굴절" in j[-1]))
N_SRC = sum(1 for j in judg if j[0] == "도움 제외" and "출처 부족" in j[-1])
if N_SRC != 2 or len(A_PRE_1) != 0 or A_PRE_2 != len(A_PRE): sys.exit(f"출처 부족 제외 수 다름 {N_SRC} {len(A_PRE_1)}")
if len(A_PRE) + len(A_POST) + len(A_ADD) != NA: sys.exit("도움 분류 합 다름")
if NA != TM_A - N_PKX - N_REB - N_SRC + len(A_ADD): sys.exit("도움 증감 합 다름")
NOTE_LINES = [
    f"블레즈 마튀디(트루아·생테티엔·파리 생제르맹·유벤투스·인터 마이애미)의 클럽 1군 공식 경기 {NG}경기"
    f"({d_(first[0])} 트루아 리그2 괴뇽 원정 ~ {d_(last[0])} 인터 마이애미 MLS 뉴잉글랜드 원정)에서 나온 {NGo}골 {NA}도움(PK 골 {NPK}개), "
    "친선경기·프랑스 대표팀과 연령별 대표 경기 제외. 2021년 11월 7일이 마지막 공식 경기(2022 시즌 인터 마이애미 경기는 모두 명단 밖), 2022년 12월 은퇴 발표",
    "클럽별 경기·골·도움: " + ", ".join(f"{n} {y} {c3(v)}" for n, y, v in ST) + f". 출전 분 합계 {MIN_TOT:,}분. "
    "2007년 여름 트루아에서 생테티엔, 2011년 8월 PSG, 2017년 8월 유벤투스, 2020년 9월 인터 마이애미로 이적",
    "출처: Transfermarkt 선수 경기 성적(경기 목록·출전 분)과 경기 기록(골 시각·골 순서·도움), ESPN 경기 기록·문자 중계(득점자·도움자), "
    "UEFA 경기 기록(유럽대회 81경기 출전 명단·골·도움), 영어 위키백과 선수 문서 통산 기록과 클럽 시즌 문서 경기 상자, 같은 경기 다른 선수 자료와 대조. "
    "도움 보완에는 maxifoot·FourFourTwo·AP·Sports Mole·UEFA.com·Europe 1·CulturePSG·유벤투스 구단 경기 기사를 씀. "
    "클럽·시즌·대회별 경기·골 수는 영어 위키백과 통산 기록(699경기 50골)과 모두 같음",
    f"골 판정: Transfermarkt {NGo}골 모두 두 번째 출처(ESPN·UEFA·위키백과 경기 상자·다른 선수 자료)로 득점자 확인, PK 골·본인 자책골 없음. "
    "골 시각은 Transfermarkt 기준(1분 차이는 그대로). 고친 것: 2013.10.27 생테티엔 원정 2-2 동점골 Transfermarkt 90분 → 90+4분(maxifoot 경기 기사 '90+4분', FourFourTwo 94분, 위키백과 경기 상자 90+4; ESPN은 90+3), "
    "2017.4.18 메스 원정 결승골 Transfermarkt 90분 → 90+3분(ESPN·위키백과 경기 상자 90+3, 같은 골 도움 기록이 있는 파스토레 자료 93분). "
    "2007.4.28 스당전 둘째 골은 Transfermarkt 82분(ESPN 83분), 2016.5.21 쿠프 드 프랑스 결승 마르세유전 골은 2분(위키백과 상자 3분)",
    f"도움: Transfermarkt 도움 {TM_A}개 가운데 {NA - len(A_ADD)}개 + Transfermarkt 밖 {len(A_ADD)}개. "
    f"2014년 8월 전 {len(A_PRE)}개는 모두 Transfermarkt와 ESPN 문자 중계·UEFA 경기 기록·경기 기사 가운데 하나 이상의 도움자가 같음. "
    "Transfermarkt 말고 다른 기록에 도움자가 없던 것은 경기 기사로 확인: 2007.9.15 캉전 21분 일란 골(maxifoot 경기 기사 '마튀디가 만들어 골문 앞으로 올린 크로스'), "
    "2008.10.2 UEFA컵 하포엘 텔아비브전 76분 고미스 골(UEFA.com 경기 기사 '마튀디의 패스를 받아'; UEFA 2008 경기 기록은 도움 미기록), "
    "2014.1.8 쿠프 드 프랑스 브레스트 원정 15분 티아고 모타 골(maxifoot 경기 기사 '마튀디가 뒤로 내준 공을 티아고 모타가 몸을 던져 발끝으로 넣음', 평점란 '15분 티아고 모타 골 도움'). "
    "2012.3.4 아작시오전 27분 파스토레 골은 Transfermarkt·ESPN 도움자에 maxifoot 경기 기사('30m 지점에서 공을 받은 파스토레가 마튀디와 2대1 패스 뒤 골')도 같음. "
    f"2014년 8월 뒤 {len(A_POST)}개는 Transfermarkt와 두 번째 출처가 같음: ESPN 도움자 {A_POST_E}개(그중 {A_POST_U}개는 UEFA 경기 기록도 같음), "
    "경기 기사 3개(2015.4.8 쿠프 드 프랑스 준결승 생테티엔전 81분 — maxifoot·CulturePSG '역습에서 마튀디가 깊숙이 찔러 준 공을 받아 루피에를 제치고 골', "
    "2016.5.21 쿠프 드 프랑스 결승 마르세유전 82분 — Europe 1 '마튀디가 혼자 치고 올라가 이브라히모비치 연결', 2019.8.31 나폴리전 19분 — 유벤투스 구단 경기 기사 '마튀디가 왼쪽으로 올라가 이과인에게 내줌'). "
    "Transfermarkt 밖에서 넣은 도움: 2014.2.23 툴루즈 원정 56분 라베시 골(ESPN 도움자 마튀디, FourFourTwo 경기 기사 '이브라히모비치의 패스를 마튀디가 라베시 앞으로 흘려 줌'; Transfermarkt 도움 칸 빈칸). "
    f"뺀 것: 출처 부족 {N_SRC}개(2005.10.2 스트라스부르전 71분 자지리 골 — 득점 분도 출처마다 71~79분, 2007.3.10 발랑시엔전 90+2분 질리오티 골 — Transfermarkt에만 있고 경기 기사·다른 경기 기록에서 도움자를 찾지 못함), "
    f"PK 유도 {N_PKX}개(2010.12.22 릴전 75분, 2012.8.11 로리앙전 89분, 2013.12.14 렌전 52분, 2018.2.28 코파 이탈리아 아탈란타전 75분), "
    "막히거나 굴절된 슈팅에서 나온 골 2개(2014.3.16 생테티엔전 14분 — AP·Sports Mole·UEFA.com·FourFourTwo 경기 기사는 마튀디 슈팅이 수비수에게 막히거나 굴절된 공을 이브라히모비치가 넣었다고 적고 maxifoot만 크로스로 적음, "
    "2018.10.2 챔스 영보이스전 34분 — ESPN 문자 중계·FourFourTwo 경기 기사 모두 마튀디 중거리 슈팅을 골키퍼가 제대로 쳐내지 못한 공을 디발라가 밀어 넣음; UEFA 경기 기록만 도움). "
    "ESPN만 마튀디 도움으로 적고 Transfermarkt가 다른 선수 도움으로 적은 것(2008.9.21 PSG전 14분 — Transfermarkt 마쓰이, 2010.11.20 오세르전 54분 — 사코, 2017.2.26 마르세유 원정 50분 — 쿠르자와)과 "
    "득점자부터 출처가 엇갈리는 2007.12.8 메스전(ESPN 개인 기록만 도움 1)은 넣지 않음",
    "날짜: Transfermarkt 현지 날짜 기준(같은 경기 다른 선수 자료와 모두 같음). 2005.1.8 쿠프 드 프랑스 64강 알비전은 Transfermarkt에 시각이 없으나 "
    "1월 9일 새벽 게재된 maxifoot 64강 결과 기사와 1월 9일자 voetbalkrant 결과 기사에 1-3 결과가 실려 1월 8일(토)로 둠. "
    "연장 출전: 2010.2.3 쿠프 드 프랑스 빌프랑슈전·2013.4.17 에비앙전은 연장까지 120분, 2012.11.27 쿠프 드 라 리그 생테티엔전·2020.6.17 코파 이탈리아 결승 나폴리전은 연장 없이 승부차기라 90분",
    "시즌 구분: 트루아·PSG는 7월 10일 기준(리그1 2005-06은 7월 30일 개막, 2017.7.29 트로페 데 샹피옹은 2017-18), 생테티엔·유벤투스는 8월 1일 기준(2020.8.1 세리에A 마지막 라운드 로마전은 2019-20), "
    "인터 마이애미는 달력 연도(MLS)",
    f"대회 비중: 쿠프 드 프랑스·쿠프 드 라 리그·코파 이탈리아는 단계별(16강까지·8강 이후·준결승·결승), 트로페 데 샹피옹·수페르코파 이탈리아나는 국내컵 결승 비중, "
    "2008-09 UEFA컵 1라운드(두 경기, 조별 리그 직전 단계)는 유럽대회 예선 비중, 2020 MLS컵 플레이오프 플레이인 내슈빌 원정은 MLS 플레이오프 단판. "
    f"두 경기 합산 {NTIEG}경기({NTIE}개 기록)는 원정 다득점·연장 규칙 적용. 1차전 스코어는 Transfermarkt 경기 기록",
    "상대 수준: 리그 상대는 그 시즌 최종 순위(승점 표가 있는 시즌은 승점·득실), 같은 경기·같은 팀 시즌의 다른 선수 자료가 있으면 그 값. "
    "MLS는 리그 전체 순위(2020년은 경기당 승점 순 26팀 중 순위). 2013.1.6 쿠프 드 프랑스 아라스전은 프랑스 5부(CFA 2) 순위",
    "우승·수상: PSG 리그1 2012-13~2015-16, 쿠프 드 프랑스 2014-15~2016-17, 쿠프 드 라 리그 2013-14~2016-17, 트로페 데 샹피옹 2013~2017(2014·2016은 출전 없음 — 그 시즌 소속 클럽 우승으로 넣음), "
    "유벤투스 세리에A 2017-18~2019-20, 코파 이탈리아 2017-18, 수페르코파 이탈리아나 2018(2019.1.16 경기)(영어 위키백과). "
    "개인상: 리그1 올해의 팀 2012-13·2015-16(UNFP 선수협회), 프랑스 올해의 선수 2015(France Football). 2018 월드컵 우승 등 대표팀 기록과 Globe Soccer 공로상·레지옹 도뇌르는 넣지 않음",
]
