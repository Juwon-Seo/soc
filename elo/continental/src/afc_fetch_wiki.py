#!/usr/bin/env python3
"""Fetch English Wikipedia raw wikitext for AFC club competition editions.
usage: afc_fetch_wiki.py OUTDIR  (titles generated below; follows #REDIRECT; skips existing)"""
import os, re, sys, time, urllib.request, urllib.parse
OUT = sys.argv[1]
UA = {"User-Agent": "soc-research/1.0"}
def titles():
    acc = ["1985–86","1986","1987","1988–89","1989–90","1990–91","1991","1992–93","1993–94",
           "1994–95","1995","1996–97","1997–98","1998–99","1999–2000","2000–01","2001–02"]
    for s in acc: yield "ACC", s, f"{s} Asian Club Championship"
    acw = ["1990–91","1991–92","1992–93","1993–94","1994–95","1995","1996–97","1997–98","1998–99",
           "1999–2000","2000–01","2001–02"]
    for s in acw: yield "ACW", s, f"{s} Asian Cup Winners' Cup"
    for y in range(1995, 2003): yield "ASC", str(y), f"{y} Asian Super Cup"
    acl = ["2002–03"] + [str(y) for y in range(2004, 2017)]
    for s in acl:
        yield "ACL", s, f"{s} AFC Champions League"
        for sub in ["qualifying play-off", "qualifying play-offs", "group stage", "knockout stage", "qualifying stage", "preliminary round"]:
            yield "ACL", s, f"{s} AFC Champions League {sub}"
    for y in range(2003, 2008): yield "A3", str(y), f"{y} A3 Champions Cup"
    for y in (2008, 2009): yield "PPC", str(y), f"{y} Pan-Pacific Championship"
    for y in range(2004, 2017):
        yield "AFCC", str(y), f"{y} AFC Cup"
        for sub in ["qualifying play-off", "group stage", "knockout stage"]:
            yield "AFCC", str(y), f"{y} AFC Cup {sub}"
def get(title):
    u = "https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(title.replace(" ", "_")) + "&action=raw"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code in (403, 429): print("STOP", e.code, title); sys.exit(1)
        return None
only = set(sys.argv[2:])
for comp, s, t in titles():
    if only and comp not in only: continue
    fn = os.path.join(OUT, re.sub(r"[^\w\-]+", "_", t) + ".txt")
    if os.path.exists(fn): continue
    txt = get(t); time.sleep(1.1)
    hops = 0
    while txt and txt.lstrip().upper().startswith("#REDIRECT") and hops < 2:
        m = re.search(r"\[\[([^\]|#]+)", txt); t2 = m.group(1)
        txt = get(t2); time.sleep(1.1); hops += 1
        if txt: txt = f"<!-- redirected to {t2} -->\n" + txt
    if txt is None: print("missing", t); continue
    open(fn, "w").write(txt); print("ok", comp, s, len(txt), t)
