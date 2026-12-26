#!/usr/bin/env python3
"""아스필리쿠에타 통합 때 정본에 같이 넣을 변경(judgments.md 7절). 판정 에이전트는 복사본에만 적용해 검증함.

  python3 players/azpilicueta/canon_patch.py <루트>      # 루트 = 저장소(또는 복사본) 최상위

1) 쿠프 드 라 리그 2010-11 8강 날짜: Transfermarkt 2010-10-10 → 실제 2010-11-10
   (ESPN 경기 312176·312174 2010-11-10, 프랑스어 위키백과 OM 2010-11 시즌, maxifoot 경기 기사 VA 1-3 PSG 2010-11-10)
   aye.js(모나코전 출전·골)·aub.js(모나코 쪽 마르세유전)·cmk.js(발랑시엔-PSG) + finals.js ayew 항목. 같은 시즌 안 이동이라 수치 무변.
2) elo/league_points_other.json: 챔피언십 2014-15 map 에 Watford FC, 프랑스 4부 2011-12 에 CFA B조 표 + Bourg-Péronnas map.
"""
import json, re, sys, os

ROOT = sys.argv[1]
D = os.path.join(ROOT, "src", "data")

def fix_js(fn, old, new):
    p = os.path.join(D, fn); s = open(p, encoding="utf-8").read()
    m = re.search(r"const (\w+)_E=(\[.*?\]);\n", s, re.S); mm = re.search(r"const (\w+)_M=(\[.*?\]);\n", s, re.S)
    E, M = json.loads(m.group(2)), json.loads(mm.group(2))
    nE = sum(1 for x in E if x[9] == old); nM = sum(1 for x in M if x[0] == old)
    assert nM == 1, (fn, nM)
    assert not any(x[0] == new for x in M), (fn, "새 날짜에 이미 경기")
    for x in E:
        if x[9] == old: x[9] = new
    for x in M:
        if x[0] == old: x[0] = new
    E.sort(key=lambda x: x[9]); M.sort(key=lambda x: x[0])   # 안정 정렬: 같은 날짜 안 순서 유지
    J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    s = s[:m.start(2)] + J(E) + s[m.end(2):]
    mm = re.search(r"const (\w+)_M=(\[.*?\]);\n", s, re.S)
    s = s[:mm.start(2)] + J(M) + s[mm.end(2):]
    open(p, "w", encoding="utf-8").write(s)
    print(fn, "E", nE, "M", nM)

for fn in ("aye.js", "aub.js", "cmk.js"):
    # E·M 순서가 원래 날짜순인지 먼저 확인(아니면 멈춤)
    s = open(os.path.join(D, fn), encoding="utf-8").read()
    E = json.loads(re.search(r"const \w+_E=(\[.*?\]);\n", s, re.S).group(1)); M = json.loads(re.search(r"const \w+_M=(\[.*?\]);\n", s, re.S).group(1))
    assert all(a[9] <= b[9] for a, b in zip(E, E[1:])) and all(a[0] <= b[0] for a, b in zip(M, M[1:])), fn + " 날짜순 아님"
    fix_js(fn, "2010-10-10", "2010-11-10")

p = os.path.join(D, "finals.js"); s = open(p, encoding="utf-8").read()
m = re.search(r"(const FINALS=)(\{.*\})(;)", s, re.S); F = json.loads(m.group(2))
v = F["ayew"].split(";"); assert v.count("101010,2,1") == 1
v = sorted([("101110,2,1" if e == "101010,2,1" else e) for e in v], key=lambda e: e.split(",")[0])
F["ayew"] = ";".join(v)
s = s[:m.start(2)] + json.dumps(F, ensure_ascii=False, separators=(",", ":")) + s[m.end(2):]
open(p, "w", encoding="utf-8").write(s); print("finals.js ayew 101010 → 101110")

p = os.path.join(ROOT, "elo", "league_points_other.json"); raw = open(p, encoding="utf-8").read(); O = json.loads(raw)
ch = O["seasons"]["챔피언십 2014-15"]; assert ch["tables"][0]["rows"][1][0] == "Watford"
ch["map"]["Watford FC"] = [0, 1]
f4 = O["seasons"]["프랑스 4부 2011-12"]
if not any(t.get("name") == "Groupe B" for t in f4["tables"]):
    f4["tables"].append({"name": "Groupe B", "rows": [   # en.wikipedia 2011–12 Championnat de France Amateur Group B(17팀, 2012-06-02 최종; CFA 승점 4-2-1이지만 승·무·패만 씀)
        ["Lyon Reserves", 32, 19, 9, 4, 72, 35], ["Bourg-Péronnas", 32, 18, 8, 6, 56, 26], ["Lyon Duchère", 32, 17, 10, 5, 56, 33],
        ["Raon-l'Étape", 32, 16, 5, 11, 50, 29], ["Metz Reserves", 32, 13, 8, 11, 58, 40], ["Valence", 32, 12, 11, 9, 40, 31],
        ["Yzeure", 32, 11, 12, 9, 42, 36], ["Mulhouse", 32, 10, 13, 9, 44, 40], ["Moulins", 32, 11, 10, 11, 31, 30],
        ["Nancy Reserves", 32, 10, 12, 10, 34, 42], ["Belfort", 32, 9, 12, 11, 38, 42], ["Villefranche", 32, 9, 10, 13, 28, 51],
        ["Sochaux Reserves", 32, 8, 11, 13, 40, 45], ["Monts d'Or Azergues", 32, 9, 7, 16, 28, 49], ["Amnéville", 32, 7, 12, 13, 50, 61],
        ["Sarre-Union", 32, 6, 9, 17, 33, 69], ["Jura Sud", 32, 4, 7, 21, 31, 73]]})
gi = [i for i, t in enumerate(f4["tables"]) if t.get("name") == "Groupe B"][0]
f4["map"]["Football Bourg-en-Bresse Péronnas 01"] = [gi, 1]
assert json.dumps(json.loads(raw), ensure_ascii=False, indent=0) == raw   # 원래 형식(indent 0) 확인
open(p, "w", encoding="utf-8").write(json.dumps(O, ensure_ascii=False, indent=0))
print("league_points_other.json: Watford FC [0,1], Bourg-Péronnas [%d,1]" % gi)
