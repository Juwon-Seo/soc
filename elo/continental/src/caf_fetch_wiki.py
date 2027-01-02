#!/usr/bin/env python3
"""Fetch English Wikipedia raw wikitext for CAF club competition editions (check source).
usage: python3 -I caf_fetch_wiki.py OUTDIR [COMP...]   (follows #REDIRECT; skips existing; stops on 403/429)"""
import os, re, sys, time, urllib.request, urllib.parse
OUT = sys.argv[1]
UA = {"User-Agent": "soc-research/1.0 (club football statistics)"}
SUBS = ["qualifying rounds", "group stage", "knockout stage", "preliminary round", "first round", "qualifying round"]
def titles():
    for y in [1964] + list(range(1966, 1997)): yield "CAFCL", y, f"{y} African Cup of Champions Clubs"
    for y in range(1997, 2017):
        yield "CAFCL", y, f"{y} CAF Champions League"
        if y < 2009: yield "CAFCL", y, f"{y} CAF Champions League group stage"
        if y >= 2009:
            for s in SUBS: yield "CAFCL", y, f"{y} CAF Champions League {s}"
    for y in range(1975, 2004): yield "CAFCW", y, f"{y} African Cup Winners' Cup"
    for y in range(1992, 2004): yield "CAFCUP", y, f"{y} CAF Cup"
    for y in range(2004, 2017):
        yield "CAFCC", y, f"{y} CAF Confederation Cup"
        if y < 2009: yield "CAFCC", y, f"{y} CAF Confederation Cup group stage"
        if y >= 2009:
            for s in SUBS: yield "CAFCC", y, f"{y} CAF Confederation Cup {s}"
    for y in range(1993, 2018): yield "CAFSC", y, f"{y} CAF Super Cup"
def get(title):
    u = "https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(title.replace(" ", "_")) + "&action=raw"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code in (403, 429): print("STOP", e.code, title); sys.exit(1)
        return None
only = set(sys.argv[2:])
os.makedirs(OUT, exist_ok=True)
for comp, y, t in titles():
    if only and comp not in only: continue
    fn = os.path.join(OUT, re.sub(r"[^\w\-]+", "_", t) + ".txt")
    if os.path.exists(fn) or os.path.exists(fn + ".missing"): continue
    txt = get(t); time.sleep(8)
    hops = 0
    while txt and txt.lstrip().upper().startswith("#REDIRECT") and hops < 2:
        m = re.search(r"\[\[([^\]|#]+)", txt); t2 = m.group(1)
        txt = get(t2); time.sleep(8); hops += 1
        if txt: txt = f"<!-- redirected to {t2} -->\n" + txt
    if txt is None: open(fn + ".missing", "w").close(); print("missing", t); continue
    open(fn, "w").write(txt); print("ok", comp, y, len(txt), t)
