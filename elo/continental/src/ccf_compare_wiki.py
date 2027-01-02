"""Compare built rows (debug json) against Wikipedia football boxes (jsonl). Prints unmatched / differing games."""
import sys, json, re, unicodedata
from datetime import date


ALIAS = {'uanl': 'tigres uanl', 'unam': 'pumas unam', 'xelaju': 'xelaju mc', 'vancouver whitecaps fc': 'vancouver whitecaps', 'd.c. united': 'dc united', 'cibao': 'cibao fc', 'la galaxy': 'los angeles galaxy', 'independiente': 'c a i', 'settle': 'seattle', 'coloraro': 'colorado'}


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    for a, b in ALIAS.items(): s = s.replace(a, b)
    s = re.sub(r'\b(fc|cf|cd|csd|cs|sc|club|deportivo|dep|ld|ca|the|united|de|futbol|club)\b', ' ', s)
    return re.sub(r'[^a-z0-9]+', '', s)


def sim(a, b):
    a, b = norm(a), norm(b)
    return a[:5] == b[:5] or a in b or b in a


def d(s):
    y, m, dd = map(int, s.split('-')); return date(y, m, dd)


rows = [r for r in json.load(open(sys.argv[1])) if r['comp'] in ('CCL', 'CCC')]
wiki = [json.loads(l) for l in open(sys.argv[2])]
seasons = {w['season'] for w in wiki}
used = set()
bad = 0
for w in wiki:
    best = None
    for i, r in enumerate(rows):
        if r['season'] != w['season'] or len(r['date']) < 4: continue
        if w['date'] and len(r['date']) == 10 and abs((d(r['date']) - d(w['date'])).days) > 2: continue
        if not w['date'] and i in used: continue
        if sim(r['home'], w['team1']) and sim(r['away'], w['team2']):
            best = (i, r['hg'], r['ag'], 0); break
        if w['date'] and sim(r['home'], w['team2']) and sim(r['away'], w['team1']):
            best = (i, r['ag'], r['hg'], 1)
    if best is None:
        print('NOMATCH', w['season'], w['date'], w['team1'], w['g1'], w['g2'], w['team2']); bad += 1; continue
    i, g1, g2, sw = best
    used.add(i)
    r = rows[i]
    msg = []
    if (g1, g2) != (w['g1'], w['g2']): msg.append('SCORE rsssf %d-%d wiki %d-%d' % (g1, g2, w['g1'], w['g2']))
    if w['date'] and r['date'] != w['date']: msg.append('DATE %s vs %s' % (r['date'], w['date']))
    if sw: msg.append('HOME-SWAP')
    if r['aet'] != w['aet'] and w['date']: msg.append('AET %s vs %s' % (r['aet'], w['aet']))
    if msg:
        print(' | '.join(msg), '::', w['season'], w['date'], w['team1'], '-', w['team2'], '| venue', w['stadium'][:40]); bad += 1
print('checked', len(wiki), 'problems', bad)
for i, r in enumerate(rows):
    if r['season'] in seasons and i not in used and r['home_cc'] != r['away_cc'] and r['comp'] == 'CCL':
        pass
