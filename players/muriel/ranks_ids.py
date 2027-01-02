#!/usr/bin/env python3
"""raw/tables/tm_*.html → 순위표(클럽 id 포함). raw/scripts/ranks_tm.py 와 같은 해석(제목 연도 = 시즌) + 클럽 id.
출력: ranks_ids.txt  league|season|rank|teams|clubId|name"""
import re, html, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = []
for f in sorted(glob.glob(os.path.join(HERE, 'raw', 'tables', 'tm_*.html'))):
    c, y = os.path.basename(f)[3:-5].split('_')
    h = open(f, encoding='utf8').read()
    tabs = [m.group(1) for m in re.finditer(r'<table class="items">(.*?)</table>', h, re.S)]
    if not tabs: continue
    rows = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tabs[0], re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        if len(tds) < 4: continue
        rk = re.sub(r'<[^>]+>', '', tds[0]).strip()
        nm = re.search(r'<a title="([^"]+)" href="[^"]*/verein/(\d+)', tr)
        if not nm or not rk.split()[:1] or not rk.split()[0].isdigit(): continue
        rows.append((int(rk.split()[0]), nm.group(2), html.unescape(nm.group(1)).strip()))
    hh = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S); ht = re.sub(r'<[^>]+>', '', hh.group(1)).strip() if hh else ''
    mm = re.search(r'(\d\d)/(\d\d)$', ht)
    if mm: lab = ('19' if int(mm.group(1)) > 50 else '20') + mm.group(1) + '-' + mm.group(2)
    else:
        my = re.search(r'(\d{4})$', ht); lab = my.group(1) if my else 'UNKNOWN'
    for rk, cid, nm in rows: out.append(f'{c}|{lab}|{rk}|{len(rows)}|{cid}|{nm}')
open(os.path.join(HERE, 'ranks_ids.txt'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
print(len(out))
