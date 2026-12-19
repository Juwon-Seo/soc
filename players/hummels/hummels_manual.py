# 후멜스 수동 판정 표 (build_hummels.py 가 exec). 근거 원문은 judgments.md, raw/web_checks.csv.
# ---- 출전 분 고침(없음: Transfermarkt 값 그대로. D8 차이는 judgments.md)
MIN_FIX = {}
# ---- ESPN에 없는 골: 없음(47골 모두 ESPN 득점자 후멜스)
NO_ESPN_GOAL = set()
# ---- 도움 판정(키 = TM gameId|분). (True, 근거) = 넣음, (False, 근거) = 뺌. PK 유도·상대 자책골·'슈팅'·굴절은 빌드가 규칙으로 뺌(아래 예외 제외).
A_CHECK = {
    "966694|22": (True, "2009.9.22 DFB 포칼 카를스루에전 22분 바리오스: 2014.8 전 Transfermarkt 도움(패스), ESPN 문자 중계 없음, schwatzgelb.de 경기 기사가 후멜스가 수비를 뚫고 바리오스에게 내준 공을 빈 골문에 넣었다고 서술"),
    "959139|37": (False, "2009.12.13 볼프스부르크전 37분 오우오모옐라: Transfermarkt '슈팅' 유형, 후멜스 헤더를 골키퍼 베나글리오가 막고 나온 공을 오우오모옐라가 넣음(schwatzgelb.de) — 골키퍼 리바운드라 도움 아님"),
    "1121097|71": (True, "2011.10.14 베르더 브레멘전 71분 오우오모옐라: Transfermarkt '슈팅' 유형이지만 후멜스의 슈팅에 동료 오우오모옐라가 발을 대 방향만 바꿔 넣은 골(schwatzgelb.de 경기 기사 '0:2 오우오모옐라(71분, 후멜스)', ESPN 키 이벤트·문자 중계 '도움 후멜스') — 동료가 슈팅 방향만 바꾼 경우는 도움(사용자 결정)"),
    "2321044|75": (True, "2013.8.18 브라운슈바이크전 75분 호프만: Transfermarkt 도움(패스), ESPN 문자 중계 '도움 후멜스'(ESPN 키 이벤트의 상대 선수 엘아브델라위 표기는 오류)"),
    "2613523|25": (False, "2015.8.27 유로파리그 플레이오프 오드전 25분 므키타랴: 2014.8 이후 Transfermarkt 단독(ESPN 도움자 없음, 문자 중계 없음, 확인 기사 없음)"),
    "2704277|62": (True, "2016.10.15 프랑크푸르트전 62분 키미히: Transfermarkt '슈팅' 유형이지만 골키퍼·골대·상대 몸에 맞은 공이 아니라 후멜스의 빗맞은 16m 슈팅이 바로 키미히에게 가 키미히가 7m에서 마무리(FC 바이에른 경기 기사), ESPN 키 이벤트·문자 중계 '도움 후멜스' — 동료에게 바로 간 슈팅이라 도움"),
    "2704542|65": (False, "2017.2.25 함부르크전 65분 코망: 2014.8 이후 Transfermarkt + FC 바이에른 경기 기사 1곳뿐(ESPN 도움자 없음, ESPN·PA 기사는 '주루의 실수를 틈타'로 서술) — 다른 출처 2곳 조건 미달"),
    "2982000|79": (False, "2018.2.20 챔피언스리그 베식타시전 79분 레반도프스키: Transfermarkt '슈팅' 유형, 후멜스 중거리 슈팅을 골키퍼 파브리가 쳐낸 공을 레반도프스키가 넣음(Sky Sports) — 골키퍼 리바운드라 도움 아님"),
    "2871791|81": (False, "2018.3.10 함부르크전 81분 리베리: Transfermarkt만 후멜스, ESPN 키 이벤트·문자 중계와 Sky Sports는 하비 마르티네스의 도움"),
    "3461818|68": (False, "2020.12.8 챔피언스리그 제니트전 68분 피슈체크: Transfermarkt '슈팅' 유형, 코너킥 뒤 후멜스 슈팅을 골키퍼 케르자코프가 막고 나온 공을 피슈체크가 넣음(Eurosport 문자 중계) — 골키퍼 리바운드라 도움 아님"),
}
# ---- 도움 행의 득점자 이름(다른 선수 자료와 같은 표기)
SCORER = {}
# 도움 받은 선수 → 그 선수 자료 파일(대조용)
SCORER_FILE = {"robert lewandowski": "lew.js", "marco reus": "reu.js", "mario gotze": "got.js", "jakub blaszczykowski": "bla.js", "jonas hofmann": "hof.js",
               "christian pulisic": "pul.js", "thomas muller": "mul.js", "joshua kimmich": "kim.js", "kingsley coman": "com.js", "serge gnabry": "gna.js",
               "jadon sancho": "sch.js", "erling haaland": "haa.js", "franck ribery": "rib.js", "arjen robben": "rob.js", "ilkay gundogan": "gun.js",
               "shinji kagawa": "kag.js", "pierre emerick aubameyang": "aub.js"}
# ---- 새 팀-시즌 순위 라벨. 키 = TM gameId 또는 (상대, 8월 기준 시즌). 값은 tools/league_rank_apply.py 가 라벨로 계산(승점 표 있으면 승점 방식)
FORCE = {
    ("Karlsruher SC", "2009-10"): "2. 분데스리가 2009-10 10위/18팀",   # 위키백과 2009-10 2. Bundesliga 최종 순위표(= 승점 표 '2. 분데스리가 2009-10')
}
