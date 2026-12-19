#!/usr/bin/env python3
"""이바노비치 통합 때 정본에 같이 넣을 변경(judgments.md 7절). 판정 에이전트는 복사본에만 적용해 검증함.

  python3 players/ivanovic/canon_patch.py <루트>      # 루트 = 저장소(또는 복사본) 최상위. add_players.py 를 돌린 뒤 실행

1) elo/league_points_other.json: 새 팀×시즌의 map 줄 12개 — 표 행은 이미 있음(위키백과 시즌 순위표).
2) src/index.html seasonOf: 제니트 키 zenivn 을 아즈문 제니트(zenaz) 묶음(7월 1일 기준 + 2020년 7월은 2019-20)에 추가.
   add_players.py 의 'jul1' 목록으로는 2020년 7월 예외를 못 넣어서 따로 고침.
3) tools/elo_table.js NEVER: 'moscow'(FC 모스크바, 2004~2010) ≠ 'spartak moscow' — 지금 통합표 별칭이 니콜라스(nvi.js)의 FC 모스크바 2004를
   스파르타크에 묶어 두었고, 이바노비치 자료에 FC 모스크바 2007·스파르타크 2007이 함께 들어가면 같은 팀-시즌 값 충돌이 생김.
"""
import json, sys, os
ROOT = sys.argv[1]

# 1) 승점 표 map
P = os.path.join(ROOT, "elo", "league_points_other.json")
ADD = [  # (키, 데이터 팀 이름, 표 팀 이름, 라벨 순위)
    ("러시아 1부 2006", "Luch Vladivostok", "Luch-Energiya Vladivostok", 7),
    ("러시아 1부 2006", "Amkar Perm", "Amkar Perm", 13),
    ("러시아 1부 2007", "Spartak Moscow", "Spartak Moscow", 2),
    ("러시아 1부 2007", "FC Moscow", "FC Moscow", 4),
    ("러시아 1부 2007", "Dynamo Moscow", "Dynamo Moscow", 6),
    ("러시아 1부 2007", "Krylya Sovetov Samara", None, 13),
    ("러시아 1부 2016-17", "Ural Yekaterinburg", "Ural Yekaterinburg", 11),
    ("러시아 1부 2017-18", "FC Ufa", "Ufa", 6),
    ("러시아 1부 2017-18", "FC Tosno", "Tosno", 15),
    ("러시아 1부 2019-20", "CSKA Moscow", "CSKA Moscow", 4),
    ("세르비아·몬테네그로 2005-06", "FK Partizan Belgrade", "Partizan", 2),
    ("불가리아 1부 2005-06", "Lokomotiv Plovdiv", "Lokomotiv Plovdiv", 5),
]
src = open(P, encoding="utf-8").read()
d = json.loads(src)
for key, team, row, rank in ADD:
    e = d["seasons"][key]
    if team in e["map"]:
        print("이미 있음", key, team, e["map"][team]); continue
    rows = e["tables"][0]["rows"]
    if row is None: row = rows[rank - 1][0]   # 표 이름 표기가 달라 순위 자리로 확인
    hit = [i for i, r in enumerate(rows) if r[0] == row]
    assert hit == [rank - 1], (key, team, row, hit)
    e["map"][team] = [0, hit[0]]
    print("추가", key, team, row, [0, hit[0]])
open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=0) + ("\n" if src.endswith("\n") else ""))

# 2) seasonOf
IDX = os.path.join(ROOT, "src", "index.html")
s = open(IDX, encoding="utf-8").read()
a = 'club==="zenaz"){if(d>="2020-07-01"&&d<"2020-08-01")return "2019-20"'
if 'club==="zenivn"' in s: print("seasonOf 이미 있음")
else:
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, 'club==="zenaz"||club==="zenivn"){if(d>="2020-07-01"&&d<"2020-08-01")return "2019-20"')
    open(IDX, "w", encoding="utf-8").write(s); print("seasonOf zenivn 추가")

# 3) elo_table.js NEVER
T = os.path.join(ROOT, "tools", "elo_table.js")
t = open(T, encoding="utf-8").read()
a = "const NEVER = [['los angeles', 'los angeles galaxy'],"
if "['moscow', 'spartak moscow']" in t: print("NEVER 이미 있음")
else:
    assert t.count(a) == 1
    t = t.replace(a, a + " ['moscow', 'spartak moscow'],")
    open(T, "w", encoding="utf-8").write(t); print("NEVER moscow≠spartak moscow 추가")
