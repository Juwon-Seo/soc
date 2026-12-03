# Transfermarkt 선수 경기 기록에 없는 경기. build_bacca.py가 exec로 읽음.
# 날짜는 현지(콜롬비아 = UTC−5). ev: (유형, 분, 표시 분, 골 전 우리, 골 전 상대, pk, 득점자)
EXTRA += [
 # 2009 아페르투라(1단계·쿠아드랑굴라르·결승): ESPN 경기 기록(출전 = ESPN 명단 교체 시각, 골 = ESPN 경기 기록) — 영어 위키백과: 2009.3.1 파스토전 데뷔 2골
 {"date": "2009-03-01", "opp": "Asociación Deportivo Pasto", "oid": "10090", "cid": "COLP", "comp": "lg", "ko": 0, "min": 34,
  "ev": [("g", 63, 0, 0, 0, 0, 0), ("g", 76, 0, 1, 0, 0, 0)]},
 {"date": "2009-04-23", "opp": "Envigado FC", "oid": "7136", "cid": "COLP", "comp": "lg", "ko": 0, "min": 33},
 {"date": "2009-04-29", "opp": "CD La Equidad", "oid": "17425", "cid": "COLP", "comp": "lg", "ko": 0, "min": 45},
 {"date": "2009-05-02", "opp": "CD América de Cali", "oid": "2352", "cid": "COLP", "comp": "lg", "ko": 0, "min": 40},
 {"date": "2009-05-23", "opp": "Deportivo Cali", "oid": "9961", "cid": "COLF", "comp": "lg", "ko": 0, "min": 8,
  "ev": [("g", 85, 0, 1, 2, 0, 0)]},
 {"date": "2009-05-27", "opp": "Envigado FC", "oid": "7136", "cid": "COLF", "comp": "lg", "ko": 0, "min": 11},
 {"date": "2009-06-21", "opp": "Deportivo Cali", "oid": "9961", "cid": "COLF", "comp": "lg", "ko": 0, "min": 26},
 {"date": "2009-06-24", "opp": "Once Caldas", "oid": "6984", "cid": "COLF", "comp": "mlpf", "ko": 0, "min": 9},
 {"date": "2009-06-28", "opp": "Once Caldas", "oid": "6984", "cid": "COLF", "comp": "mlpf", "ko": 0, "min": 27},
 # 코파 콜롬비아 2011: 스페인어 위키백과 'Copa Colombia 2011' 경기 기록(대회 공식 문자 중계 출처)에 바카 골이 있는 3경기만, 출전 90분 추정
 {"date": "2011-07-13", "opp": "Once Caldas", "oid": "6984", "cid": "COPO", "comp": "dc", "ko": 0, "min": 90, "est": 1, "tie": [1, 0, 0, 0, 0, 0],
  "ev": [("g", 29, 0, 0, 1, 0, 0)]},
 {"date": "2011-07-20", "opp": "Once Caldas", "oid": "6984", "cid": "COPO", "comp": "dc", "ko": 0, "min": 90, "est": 1, "tie": [2, 1, 1, 1, 0, 0],
  "ev": [("g", 45, 0, 0, 1, 0, 0)]},
 {"date": "2011-09-07", "opp": "Valledupar FC", "oid": "", "cid": "COPO", "comp": "dk", "ko": 0, "min": 90, "est": 1, "tie": [2, 0, 0, 0, 0, 0],
  "ev": [("g", 45, 0, 0, 0, 0, 0)]},
 # 2018.1.4 코파 델 레이 16강 1차전 레가네스 원정: TM '명단만'이나 ESPN 문자 중계 61분 'Carlos Bacca replaces Enes Ünal'·영어/스페인어 위키백과 2017-18 컵 3경기 → 29분
 {"date": "2018-01-04", "opp": "CD Leganés", "oid": "1244", "cid": "CDR", "comp": "dc", "ko": 0, "min": 29},
]
