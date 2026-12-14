#!/usr/bin/env python3
"""조르지뉴 통합 때 정본에 같이 넣을 변경(judgments.md 7절). 판정 에이전트는 복사본에만 적용해 검증함.

  python3 players/jorginho/canon_patch.py <루트>      # 루트 = 저장소(또는 복사본) 최상위

elo/league_points_other.json: 새 팀×시즌의 map 줄 — 표 행은 이미 있음(영어 위키백과 시즌 순위표, 감점 전 승점 순 재정렬된 표).
"""
import json, sys, os
ROOT = sys.argv[1]
P = os.path.join(ROOT, "elo", "league_points_other.json")
ADD = [("세리에B 2012-13", "Brescia Calcio", "Brescia", 6), ("세리에B 2012-13", "Modena FC", "Modena", 9)]   # (키, 데이터 팀 이름, 표 팀 이름, 라벨 순위)
src = open(P, encoding="utf-8").read()
d = json.loads(src)
for key, team, row, rank in ADD:
    e = d["seasons"][key]
    if team in e["map"]:
        print("이미 있음", key, team, e["map"][team]); continue
    rows = e["tables"][0]["rows"]
    hit = [i for i, r in enumerate(rows) if r[0] == row]
    assert hit == [rank - 1], (key, team, hit)
    e["map"][team] = [0, hit[0]]
    print("추가", key, team, [0, hit[0]])
open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=0) + ("\n" if src.endswith("\n") else ""))
