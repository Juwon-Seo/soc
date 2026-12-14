#!/usr/bin/env python3
"""다비즈 통합 때 정본에 같이 넣을 변경(judgments.md 7절). 판정 에이전트는 복사본에만 적용해 검증함.

  python3 players/davids/canon_patch.py <루트>      # 루트 = 저장소(또는 복사본) 최상위

elo/league_points_other.json: 새 팀×시즌(순위 라벨을 새로 단 상대)의 map 줄 — 표 행은 이미 있음(영어 위키백과 시즌 순위표).
라벨 순위 N과 표 행 위치(N번째 행)가 맞는지 확인하고 넣음.
"""
import json, re, sys, os

ROOT = sys.argv[1]
P = os.path.join(ROOT, "elo", "league_points_other.json")
ADD = [  # (승점 표 키, 데이터 팀 이름, 라벨 순위, 표 이름)
    ("에레디비시 1993-94", "Roda JC Kerkrade", 6, "Roda JC"),
    ("오스트리아 분데스리가 1994-95", "Red Bull Salzburg", 1, "Austria Salzburg"),
    ("잉글랜드 4부 2012-13", "Southend United", 11, "Southend United"),
]
src = open(P, encoding="utf-8").read()
d = json.loads(src)
for key, team, rank, tname in ADD:
    e = d["seasons"][key]
    if team in e["map"]:
        print("이미 있음", key, team, e["map"][team]); continue
    rows = e["tables"][0]["rows"]
    assert rows[rank - 1][0] == tname, (key, team, rows[rank - 1][0])
    e["map"][team] = [0, rank - 1]
    print("추가", key, team, [0, rank - 1])
open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=0) + ("\n" if src.endswith("\n") else ""))   # 원래 파일 형식(indent 0) 유지
