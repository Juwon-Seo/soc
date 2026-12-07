#!/usr/bin/env python3
"""QA: compare built rows (diag/all_rows.tsv) with Wikipedia football boxes of the same edition.
usage: afc_check_wiki.py ALL_ROWS.tsv WIKI.json [COMP]
Prints per edition: rows, boxes, matched, date mismatches, unmatched boxes (possible missing rows)."""
import json, sys, collections

cols = ['_id', 'comp', 'season', 'date', 'round', 'home', 'home_cc', 'away', 'away_cc', 'hg', 'ag', 'aet', 'neutral',
        'src', '_how', '_venue', '_sub', '_pens', '_datesrc', '_ed']
rows = []
for l in open(sys.argv[1]):
    f = dict(zip(cols, l.rstrip('\n').split('\t')))
    f['hg'], f['ag'] = int(f['hg']), int(f['ag'])
    f['d'] = json.loads(f['date'].replace('None', 'null')) if f['date'] not in ('None', '') else None
    rows.append(f)
wiki = json.load(open(sys.argv[2]))
only = sys.argv[3] if len(sys.argv) > 3 else None
byed = collections.defaultdict(list)
for r in rows:
    byed['%s|%s' % (r['comp'], r['_ed'])].append(r)


def dstr(d):
    return '-'.join('%02d' % x if x else '??' for x in d) if d else '?'


for ek in sorted(set(byed) | set(wiki)):
    if only and not ek.startswith(only):
        continue
    rs = byed.get(ek, [])
    bs, seen = [], set()
    for b in wiki.get(ek, {}).get('boxes', []):
        if not (b['score'] and b['c1'] and b['c2']):
            continue
        k = (str(b['date']), b['c1'], b['c2'], tuple(b['score']), b['t1'][:6])
        if k in seen:
            continue
        seen.add(k)
        bs.append(b)
    used = set()
    mism, unb = [], []
    matched = 0
    for b in bs:
        hit = None
        for i, r in enumerate(rs):
            if i in used:
                continue
            if r['home_cc'] == b['c1'] and r['away_cc'] == b['c2'] and [r['hg'], r['ag']] == b['score']:
                hit = i; break
            if r['home_cc'] == b['c2'] and r['away_cc'] == b['c1'] and [r['ag'], r['hg']] == b['score'] and r['neutral'] == '1':
                hit = i; break
        if hit is None:
            for i, r in enumerate(rs):
                if i in used:
                    continue
                if {r['home_cc'], r['away_cc']} == {b['c1'], b['c2']} and sorted([r['hg'], r['ag']]) == sorted(b['score']):
                    hit = i; break
        if hit is None:
            unb.append(b)
            continue
        used.add(hit)
        matched += 1
        r = rs[hit]
        if b['date'] and r['d'] and all(b['date']) and b['date'] != r['d'][:3]:
            mism.append((r['_id'], dstr(r['d']), dstr(b['date']), r['home'], r['away'], r['hg'], r['ag'], b['t1'], b['t2'], b['score']))
        elif r['home_cc'] != b['c1'] and r['neutral'] != '1':
            mism.append((r['_id'], 'HOME?', r['home'], r['home_cc'], r['away'], r['away_cc'], r['hg'], r['ag'], b['t1'], b['c1'], b['score'], b['stadium']))
    print('== %s rows=%d boxes=%d matched=%d datemismatch=%d unmatched_boxes=%d' % (ek, len(rs), len(bs), matched, len(mism), len(unb)))
    for m in mism:
        print('   MISM', *m)
    for b in unb:
        print('   NOBOX-MATCH', dstr(b['date']), b['t1'], b['c1'], b['score'], b['t2'], b['c2'], b['stadium'][:30], b['page'][:30])
