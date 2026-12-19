#!/usr/bin/env python3
"""Compare lib_parse_early output with Wikipedia (lib_wiki_early.py JSON), 1960-1984.

usage: python3 -I lib_check_early.py <lib_early.raw.json> <wiki_early.json> <libertadores_early.csv>
Per season: matches on RSSSF (all / inter-country), on Wikipedia (sports tables + TwoLegResult, plus
football boxes not already covered: per key the max of the two counts), and the inter-country
differences as (home cc, away cc, score) keys. Then every final / semi-final row checked one by one.
"""
import collections, csv, json, sys

R = json.load(open(sys.argv[1])); W = json.load(open(sys.argv[2]))
rows = list(csv.DictReader(open(sys.argv[3], encoding='utf-8')))
key = lambda m: (m['hcc'], m['acc'], m['hg'], m['ag'])


def wiki_year(y):
    prim = collections.Counter(key(m) for m in W['matches'] if m['season'] == y and m['kind'] != 'box' and m['hg'] is not None)
    box = collections.Counter(key(m) for m in W['matches'] if m['season'] == y and m['kind'] == 'box' and m['hg'] is not None)
    return collections.Counter({k: max(prim[k], box[k]) for k in set(prim) | set(box)})


tot = collections.Counter()
print('season rsssf_all rsssf_x csv_x wiki_all wiki_x  only_rsssf / only_wiki (inter-country, home-away score)')
for y in range(1960, 1985):
    rs = collections.Counter(key(r) for r in R if r['season'] == y and r.get('hg') is not None)
    wk = wiki_year(y)
    rx = collections.Counter({k: v for k, v in rs.items() if k[0] != k[1]})
    wx = collections.Counter({k: v for k, v in wk.items() if k[0] != k[1]})
    cx = sum(1 for r in rows if int(r['season']) == y)
    a, b = rx - wx, wx - rx
    print(y, sum(rs.values()), sum(rx.values()), cx, sum(wk.values()), sum(wx.values()),
          ' '.join(f'{k[0]}-{k[1]} {k[2]}-{k[3]}' + (f' x{v}' if v > 1 else '') for k, v in a.items()) or '-', '/',
          ' '.join(f'{k[0]}-{k[1]} {k[2]}-{k[3]}' + (f' x{v}' if v > 1 else '') for k, v in b.items()) or '-')
    tot['rs'] += sum(rs.values()); tot['rx'] += sum(rx.values()); tot['csv'] += cx
print('total', dict(tot))
print()
print('finals / semi-finals (knockout and group) vs Wikipedia')
for r in R:
    if not (r['round'].startswith('final') or r['round'].startswith('sf')) or r.get('hg') is None: continue
    y = r['season']
    same = [m for m in W['matches'] if m['season'] == y and m['hg'] is not None and key(m) == key(r)]
    flip = [m for m in W['matches'] if m['season'] == y and m['hg'] is not None and
            (m['acc'], m['hcc'], m['ag'], m['hg']) == key(r)]
    if same:
        dd = [m.get('date') for m in same if m.get('date')]
        if r['round'].startswith('final') and dd and r['date'] not in dd:
            print('  DATE', y, r['round'], r['home'], r['away'], r['date'], 'wiki', dd)
        continue
    print('  DIFF', y, r['round'], r['date'], r['home'], r['hcc'], r['away'], r['acc'], f"{r['hg']}-{r['ag']}",
          'wiki reversed' if flip else 'not on wiki')
