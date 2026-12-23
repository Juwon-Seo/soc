#!/usr/bin/env python3
"""승점 표(elo/league_points_other.json)에 이 선수의 새 상대를 넣는다: python3 points_map_miranda.py <league_points_other.json 경로>. 두 번 돌려도 같다."""
import json, sys
f = sys.argv[1]; raw = open(f, encoding="utf-8").read(); O = json.loads(raw); S = O["seasons"]
MAP = {"브라질 4부 2010": {"Botafogo FC": [0, 32]},
       "브라질 세리에 A 2007": {"Esporte Clube Juventude": [0, 17], "América FC (RN)": [0, 19]},
       "브라질 세리에 A 2022": {"Red Bull Bragantino": [0, 13]},
       "중국 슈퍼리그 2020": {"Guangzhou City": [2, 5], "Dalian Professional": [2, 6]}}
WANT = {"Botafogo FC": "Botafogo-SP", "Esporte Clube Juventude": "Esporte Clube Juventude", "América FC (RN)": "América Futebol Clube (RN)",
        "Red Bull Bragantino": "Red Bull Bragantino", "Guangzhou City": "Guangzhou R&F", "Dalian Professional": "Dalian Pro"}
for k, m in MAP.items():
    for t, v in m.items():
        if S[k]["tables"][v[0]]["rows"][v[1]][0] != WANT[t]: sys.exit(f"행 확인 {k} {t} {S[k]['tables'][v[0]]['rows'][v[1]]}")
        S[k]["map"][t] = v
# 페루 2022: 지금 표는 클라우수라뿐이라 아페르투라 표를 두 번째로 추가(en.wiki 2022 Liga 1 (Peru), 승·무·패·득·실)
AP = [["FBC Melgar", 18, 13, 2, 3, 23, 11], ["Sport Huancayo", 18, 12, 4, 2, 35, 18], ["Sporting Cristal", 18, 11, 5, 2, 35, 20], ["Club Alianza Lima", 18, 10, 3, 5, 28, 16],
      ["Cienciano", 18, 9, 5, 4, 37, 22], ["Escuela Municipal Deportivo Binacional", 18, 10, 1, 7, 24, 19], ["Club Deportivo Universidad César Vallejo", 18, 8, 6, 4, 25, 15],
      ["Alianza Atlético", 18, 9, 3, 6, 26, 27], ["Club Universitario de Deportes", 18, 8, 4, 6, 24, 19], ["Deportivo Municipal", 18, 7, 4, 7, 30, 36],
      ["Universidad Técnica de Cajamarca", 18, 6, 2, 10, 29, 32], ["Carlos A. Mannucci", 18, 5, 5, 8, 19, 22], ["Atlético Grau", 18, 4, 6, 8, 20, 23], ["Sport Boys", 18, 5, 3, 10, 17, 32],
      ["Asociación Deportiva Tarma", 18, 3, 7, 8, 14, 24], ["Academia Cantolao", 18, 4, 3, 11, 18, 32], ["Club Deportivo Universidad de San Martín de Porres", 18, 4, 3, 11, 21, 37],
      ["FC Carlos Stein", 18, 3, 5, 10, 18, 31], ["Ayacucho FC", 18, 3, 3, 12, 25, 32]]
P = S["페루 1부 2022"]
assert all(r[1] == r[2] + r[3] + r[4] for r in AP) and sum(r[2] for r in AP) == sum(r[4] for r in AP) and sum(r[5] for r in AP) == sum(r[6] for r in AP), "아페르투라 표 내부 점검"
if len(P["tables"]) == 1: P["tables"].append({"name": "2022 Liga 1 (Peru) — Torneo Apertura > Standings", "rows": AP})
P["map"]["Ayacucho FC"] = [1, 18]
out = json.dumps(O, ensure_ascii=False, indent=0)
open(f, "w", encoding="utf-8").write(out + ("\n" if raw.endswith("\n") else ""))
print("승점 표 map 추가 완료")
