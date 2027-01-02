#!/usr/bin/env python3
"""트리피어 통합 때 정본에 같이 넣을 변경(judgments.md 7절). 판정 에이전트는 복사본에만 적용해 검증함.

  python3 players/trippier/canon_patch.py <루트>      # 루트 = 저장소(또는 복사본) 최상위

elo/league_points_other.json: 새 팀×시즌(순위 라벨을 새로 단 상대)의 map 줄 — 표 행은 이미 있음(영어 위키백과 시즌 순위표).
라벨 순위 N과 표 행 위치(N번째 행)가 맞는지 확인하고 넣음.
"""
import json, re, sys, os, unicodedata

ROOT = sys.argv[1]
P = os.path.join(ROOT, "elo", "league_points_other.json")
ADD = [  # (승점 표 키, 데이터 팀 이름, 라벨 순위)
    ("챔피언십 2010-11", "Bristol City", 15), ("챔피언십 2010-11", "Middlesbrough FC", 12), ("챔피언십 2010-11", "Norwich City", 2),
    ("챔피언십 2010-11", "Nottingham Forest", 6), ("챔피언십 2010-11", "Doncaster Rovers", 21),
    ("잉글랜드 4부 2011-12", "Burton Albion", 17), ("잉글랜드 4부 2011-12", "Barnet FC", 22),
    ("챔피언십 2011-12", "Middlesbrough FC", 7),
    ("챔피언십 2012-13", "Millwall FC", 20), ("챔피언십 2012-13", "Sheffield Wednesday", 18), ("챔피언십 2012-13", "Cardiff City", 1),
    ("잉글랜드 3부 2013-14", "Preston North End", 5),
    ("챔피언십 2013-14", "Reading FC", 7),
    ("잉글랜드 3부 2015-16", "Colchester United", 23),
]
def n(x):
    x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"\b(fc|afc)\b", " ", x)
    return " ".join(x.split())
src = open(P, encoding="utf-8").read()
d = json.loads(src)
for key, team, rank in ADD:
    e = d["seasons"][key]
    if team in e["map"]:
        print("이미 있음", key, team, e["map"][team]); continue
    rows = e["tables"][0]["rows"]
    hit = [i for i, r in enumerate(rows) if n(r[0]) == n(team)]
    assert len(hit) == 1, (key, team, hit)
    assert hit[0] == rank - 1, (key, team, "행", hit[0] + 1, "라벨", rank)
    e["map"][team] = [0, hit[0]]
    print("추가", key, team, [0, hit[0]])
open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=0) + ("\n" if src.endswith("\n") else ""))   # 원래 파일 형식(indent 0) 유지
