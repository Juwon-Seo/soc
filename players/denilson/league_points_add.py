#!/usr/bin/env python3
"""league_points_add.json 만들기: 데닐손의 골·도움 상대 가운데 저장소 승점 표에 팀 대응이 없는 것 + 새로 더할 표(스페인 3부 2003-04 4조, 베트남 1부 2009, 둘 다 RSSSF)"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("SOC_ROOT") or os.path.dirname(os.path.dirname(H))
S = json.load(open(ROOT + "/elo/league_points_other.json"))["seasons"]
def rows(f): return [[n] + [int(x) for x in v] for n, *v in (l.strip().split("|") for l in open(f"{H}/raw/{f}", encoding="utf-8") if l.strip())]
SP, VN = rows("span3_0304_g4.txt"), rows("viet_0900.txt")
for nm, t in (("스페인 4조", SP), ("베트남", VN)):
    for r in t: assert r[1] == r[2] + r[3] + r[4], r
    print(nm, len(t), "득실 합", sum(r[5] for r in t), sum(r[6] for r in t), "승패", sum(r[2] for r in t), sum(r[4] for r in t), "무", sum(r[3] for r in t))
APP = {"스페인 3부 2003-04": [{"name": "Group IV > League table", "rows": SP}]}
NEW = {"베트남 1부 2009": {"src": "https://www.rsssf.org/tablesv/viet09.html", "tables": [{"name": "V.League 1 2009 Final Table", "rows": VN}], "map": {"Hoàng Anh Gia Lai": [0, 5]}, "note": "", "check": "rsssf_only", "league": "Vietnam|1"}}
nt = len(S["스페인 3부 2003-04"]["tables"])
MAP = {"스페인 3부 2003-04": {"CD Badajoz": [nt, 3], "CD Badajoz (- 2012)": [nt, 3]}}
for r in json.load(open(H + "/denilson.json"))["E"]:
    q = re.match(r"(.+? \d{4}(?:-\d\d)?) (\d+)위", r[12])
    if not q or q.group(1) in APP or q.group(1) in NEW or q.group(1) not in S or S[q.group(1)].get("skip") or r[1] in S[q.group(1)]["map"]: continue
    k, n = q.group(1), int(q.group(2)); row = S[k]["tables"][0]["rows"]
    if n > len(row): continue
    if r[1] not in MAP.setdefault(k, {}): print(k, r[1], "->", n, row[n - 1], "ongoing" if S[k].get("ongoing") else "")
    MAP[k][r[1]] = [0, n - 1]
json.dump({"설명": "elo/league_points_other.json에 더할 것: seasons는 새 시즌, append_tables는 기존 시즌의 tables 뒤에 붙일 표, map은 팀 [표 번호, 행 번호]", "seasons": NEW, "append_tables": APP, "map": {k: v for k, v in MAP.items() if v}}, open(H + "/league_points_add.json", "w"), ensure_ascii=False, indent=1)
