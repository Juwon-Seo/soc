"""Compare concacaf_early.csv / afc_early.csv with English Wikipedia (football boxes + TwoLegResult rows).

usage: python3 -I early_check_wiki.py <our.csv> <wiki_boxes.jsonl>
wiki_boxes.jsonl comes from ccf_wiki_boxes.py run on the yearly '<year> CONCACAF Champions' Cup' /
'<year> Asian Champion Club Tournament' pages (action=raw).  Games are matched per season on the pair
(country, goals) of both sides, so a swapped home/away still matches; venue is not compared.
Prints per-season counts (ours / Wikipedia cross-border games) and the games found on one side only.
"""
import sys, json, csv, re, collections

N = {'INA': 'IDN', 'Hong Kong': 'HKG', 'India': 'IND', 'Iran': 'IRN', 'Iraq': 'IRQ', 'Israel': 'ISR', 'Kuwait': 'KUW',
     'Malaysia': 'MAS', 'South Korea': 'KOR', 'South Vietnam': 'VIE', 'VSO': 'VIE', 'Thailand': 'THA', 'Japan': 'JPN',
     'Philippines': 'PHI', 'Lebanon': 'LIB', 'Indonesia': 'IDN',
     'Mexico': 'MEX', 'United States': 'USA', 'Costa Rica': 'CRC', 'El Salvador': 'SLV', 'Guatemala': 'GUA',
     'Honduras': 'HON', 'Nicaragua': 'NCA', 'Panama': 'PAN', 'Haiti': 'HAI', 'Jamaica': 'JAM', 'Canada': 'CAN',
     'Trinidad and Tobago': 'TRI', 'TTO': 'TRI', 'Suriname': 'SUR', 'Netherlands Antilles': 'ANT', 'AHO': 'ANT',
     'CUW': 'ANT', 'Curaçao': 'ANT', 'ARU': 'ANT', 'Aruba': 'ANT', 'Bermuda': 'BER', 'BMU': 'BER', 'Guyana': 'GUY',
     'Cuba': 'CUB', 'Dominican Republic': 'DOM', 'Puerto Rico': 'PUR', 'Guadeloupe': 'GLP', 'Martinique': 'MTQ',
     'French Guiana': 'GUF', 'FGU': 'GUF', 'NIC': 'NCA', 'ESA': 'SLV', 'CRI': 'CRC', 'HTI': 'HAI', 'GTM': 'GUA',
     'HND': 'HON', 'Netherlands': 'ANT', 'Dutch Guiana': 'SUR', 'NGY': 'SUR'}


def n(c):
    if not c: return None
    c = re.sub(r"'''|\[\[[^|\]]*\||\]\]", '', c).strip()
    return N.get(c, c) if re.match(r'^[A-Z]{3}$', N.get(c, c)) else None


def key(c1, g1, c2, g2):
    return tuple(sorted([(c1, int(g1)), (c2, int(g2))]))


def main():
    ours = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
    wl = [json.loads(l) for l in open(sys.argv[2], encoding='utf-8')]
    wiki = collections.defaultdict(list)
    tlr = collections.defaultdict(list)
    unknown = 0
    for w in wl:
        c1, c2 = n(w['cc1']), n(w['cc2'])
        if not c1 or not c2:
            unknown += 1; continue
        if c1 == c2: continue
        rec = (key(c1, w['g1'], c2, w['g2']), '%s %s %s-%s %s %s [%s]' % (w['date'], w['team1'], w['g1'], w['g2'], w['team2'], w['round'], c1 + '-' + c2))
        (tlr if w['round'] == 'TLR' else wiki)[w['season']].append(rec)
    for s, lst in tlr.items():
        have = collections.Counter(k for k, _ in wiki[s])
        for k, d in lst:
            if have[k]: have[k] -= 1
            else: wiki[s].append((k, d + ' (TwoLegResult)'))
    mine = collections.defaultdict(list)
    for r in ours:
        mine[int(r['season'])].append((key(r['home_cc'], r['hg'], r['away_cc'], r['ag']),
                                       '%s %s %s-%s %s %s' % (r['date'], r['home'], r['hg'], r['ag'], r['away'], r['round'])))
    print('wiki games with unresolved country:', unknown)
    tot = [0, 0]
    for s in sorted(set(mine) | set(wiki)):
        a, b = mine[s], wiki[s]
        tot[0] += len(a); tot[1] += len(b)
        cb = collections.Counter(k for k, _ in b)
        ca = collections.Counter(k for k, _ in a)
        only_a = []
        for k, d in a:
            if cb[k]: cb[k] -= 1
            else: only_a.append(d)
        only_b = []
        for k, d in b:
            if ca[k]: ca[k] -= 1
            else: only_b.append(d)
        print('SEASON %d ours=%d wiki=%d%s' % (s, len(a), len(b), '' if not (only_a or only_b) else '  DIFF'))
        for d in only_a: print('   only ours:', d)
        for d in only_b: print('   only wiki:', d)
    print('TOTAL ours=%d wiki=%d' % tuple(tot))


if __name__ == '__main__':
    main()
