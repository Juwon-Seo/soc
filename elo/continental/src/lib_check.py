#!/usr/bin/env python3
"""Checks for libertadores.csv + parser dump: aggregates, leg dates, duplicates, per-season counts.
usage: python3 -I lib_check.py <lib.raw.json> <libertadores.csv>"""
import json, csv, re, sys, collections
R = json.load(open(sys.argv[1]))
rows = list(csv.DictReader(open(sys.argv[2], encoding='utf-8')))
# 1 aggregate of two-leg ties vs RSSSF aggregate column
ties = collections.defaultdict(list)
for r in R:
    if r['ko']: ties[(r['season'], r['line'])].append(r)
bad = 0
for (y, line), legs in ties.items():
    toks = [t for t in line.split() if re.match(r'^\*?\d+-\d+[a-z*]*\*?$', t)]
    nleg = len([l for l in legs])
    if nleg == 2 and len(toks) >= 3 and all(l['hg'] is not None for l in legs):
        a = re.match(r'^\*?(\d+)-(\d+)', toks[2])
        t1 = legs[0]['home']
        g1 = sum(l['hg'] if l['home'] == t1 else l['ag'] for l in legs)
        g2 = sum(l['ag'] if l['home'] == t1 else l['hg'] for l in legs)
        if (g1, g2) != (int(a.group(1)), int(a.group(2))):
            bad += 1; print('AGG', y, line)
    if nleg == 2 and legs[0]['date'] and legs[1]['date'] and legs[0]['date'] >= legs[1]['date']:
        print('LEGDATE', y, legs[0]['date'], legs[1]['date'], line)
print('agg mismatches', bad)
# 2 duplicates
c = collections.Counter((r['season'], r['date'], r['home'], r['away']) for r in rows)
print('dups', [k for k, v in c.items() if v > 1])
# 3 date range / format
for r in rows:
    if not re.match(r'^\d{4}(-\d\d(-\d\d)?)?$', r['date']): print('DATEFMT', r)
    elif abs(int(r['date'][:4]) - int(r['season'])) > (1 if r['round'] == 'prelim' else 0): print('DATEYR', r)
# 4 counts
cnt = collections.Counter((int(r['season']), r['round']) for r in rows)
rs = sorted(set(k[1] for k in cnt))
print('season ' + ' '.join(f'{x[:8]:>8}' for x in rs) + '   total')
for y in sorted(set(k[0] for k in cnt)):
    print(y, '  ' + ' '.join(f'{cnt.get((y, x), 0):8d}' for x in rs), f'{sum(v for k, v in cnt.items() if k[0] == y):7d}')
print('total', len(rows), 'aet', sum(r['aet'] == '1' for r in rows), 'neutral', sum(r['neutral'] == '1' for r in rows))
