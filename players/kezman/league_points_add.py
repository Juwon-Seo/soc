#!/usr/bin/env python3
"""league_points_add.json 만들기: 케주만의 골·도움 상대 가운데 저장소 승점 표에 팀 대응이 없는 것 + 새로 더할 표 둘"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(H))
S = json.load(open(ROOT + "/elo/league_points_other.json"))["seasons"]
APP = {"스페인 3부 2005-06": [{"name": "Group 1 > League table", "rows": []}], "프랑스 4부 2008-09": [{"name": "Groupe B", "rows": []}]}
for l in open(H + "/raw/span3_0506_g1.txt", encoding="utf-8"):
    n, p, w, d, x, gf, ga = l.strip().split("|"); APP["스페인 3부 2005-06"][0]["rows"].append([n, int(p), int(w), int(d), int(x), int(gf), int(ga)])
for l in open(H + "/raw/cfa_b_0809.txt", encoding="utf-8"):
    n, p, w, d, x, gf, ga = l.strip().split("|"); APP["프랑스 4부 2008-09"][0]["rows"].append([n, int(p), int(w), int(d), int(x), int(gf), int(ga)])
MAP = {"스페인 3부 2005-06": {"UD Las Palmas": [2, 2]}, "프랑스 4부 2008-09": {"Gazélec Football Club Olympique Ajaccio": [1, 8]}}
for k, a in APP.items():
    for t in a:
        for r in t["rows"]: assert r[1] == r[2] + r[3] + r[4], r
        print(k, t["name"], len(t["rows"]), "득실 합", sum(r[5] for r in t["rows"]), sum(r[6] for r in t["rows"]), "승패", sum(r[2] for r in t["rows"]), sum(r[4] for r in t["rows"]))
for r in json.load(open(H + "/kezman.json"))["E"]:
    q = re.match(r"(.+? \d{4}(?:-\d\d)?) (\d+)위", r[12])
    if not q or q.group(1) in APP or q.group(1) not in S or S[q.group(1)].get("skip") or r[1] in S[q.group(1)]["map"]: continue
    k, n = q.group(1), int(q.group(2)); row = S[k]["tables"][0]["rows"][n - 1]
    if r[1] not in MAP.setdefault(k, {}): print(k, r[1], "->", n, row, "ongoing" if S[k].get("ongoing") else "")
    MAP[k][r[1]] = [0, n - 1]
json.dump({"설명": "elo/league_points_other.json에 더할 것: append_tables는 기존 시즌의 tables 뒤에 붙일 표, map은 팀 [표 번호, 행 번호]", "seasons": {}, "append_tables": APP, "map": MAP}, open(H + "/league_points_add.json", "w"), ensure_ascii=False, indent=1)
