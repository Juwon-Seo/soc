#!/usr/bin/env python3
"""Diagnostic: list RSSSF lines with a score-like token that produced no row. usage: TXTDIR ROWS.jsonl [file]"""
import json, os, re, sys
d, rows = sys.argv[1], sys.argv[2]
only = sys.argv[3] if len(sys.argv) > 3 else None
used = {}
for l in open(rows):
    r = json.loads(l); used.setdefault(r['file'], set()).add(r['line'])
for f in sorted(os.listdir(d)):
    if not f.startswith('ascup') or (only and only not in f): continue
    for i, l in enumerate(open(os.path.join(d, f)), 1):
        l = l.rstrip()
        if i in used.get(f, ()): continue
        if re.match(r'^\s*(\d+\.|-\.)', l) or l.strip().startswith('[') or re.match(r'^\s{2,}\S', l) and not re.match(r'^\s{6,}\S.*\d-\d\s*$', l): continue
        if re.search(r'(?<![\d-])\d{1,2}-\d{1,2}(?![\d-])', l) and not re.search(r'\d+\s+\d+\s+\d+\s+\d+\s+\d+-', l):
            print(f, i, l[:110])
