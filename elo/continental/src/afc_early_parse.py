"""Parse RSSSF Asian Champion Club Tournament pages 1967-1971 (ascup67/68/70/71.html as text from
ccf_totext.py) into afc_early.csv rows (cross-border games only).

usage: python3 -I afc_early_parse.py <txtdir> <out.csv> [--wiki <boxes.jsonl>]

- season = year the tournament ended (ascup68 = the 1969 tournament, Bangkok, January 1969).
- 1967: two-legged ties at the clubs' homes; final in Bangkok (neutral).
- 1969, 1971 (Bangkok) and 1970 (Tehran): one-venue tournaments -> the host country's club is at home,
  all other games neutral=1.
- w/o games, the 1972 cancelled tournament and the 1971 exhibition (Combined Bangkok) are left out.
- dates missing in RSSSF are taken from Wikipedia football boxes (same pair of countries and score;
  src = rsssf+wikipedia).
"""
import sys, re, json, os, csv

CC = {'Hkg': 'HKG', 'Tha': 'THA', 'Mly': 'MAS', 'SVi': 'VIE', 'Isr': 'ISR', 'SKo': 'KOR', 'Ind': 'IND', 'Phi': 'PHI',
      'Jap': 'JPN', 'Irn': 'IRN', 'Leb': 'LIB', 'Ina': 'IDN', 'Irq': 'IRQ', 'Kuw': 'KUW'}
CODES = '|'.join(CC)
LINE = re.compile(r'^(?:\s?(\d{1,2})-\s?(\d{1,2})\s+)?(\S.*?)\s+(' + CODES + r')\s+(\S.*?)\s+(' + CODES + r')\s+(.*)$')
PAGES = {'ascup67.txt': dict(season=1967, year=1967, host=None, final_neutral=True),
         'ascup68.txt': dict(season=1969, year=1969, host='THA'),
         'ascup70.txt': dict(season=1970, year=1970, host='IRN'),
         'ascup71.txt': dict(season=1971, year=1971, host='THA')}
WCC = {'INA': 'IDN', 'VSO': 'VIE'}  # Wikipedia flag codes -> ours
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
RND = [(r'^First Round', 'r1'), (r'^Second Round', 'r2'), (r'^Semifinals', 'sf'), (r'^Third Place', '3rd'),
       (r'^Final', 'final'), (r'^Group', 'group'), (r'^Preliminary Round', 'prelim'), (r'^NB: instead of the final', None)]


def dates_of(s, year):
    out, cur = [], None
    for t in re.finditer(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b|(?<![\d-])(\d{1,2})(?![\d-])', s):
        if t.group(1): cur = MON[t.group(1).lower()]
        elif cur: out.append('%d-%02d-%02d' % (year, cur, int(t.group(2))))
    return out


def main():
    txtdir, outp = sys.argv[1], sys.argv[2]
    wiki = []
    if '--wiki' in sys.argv:
        wiki = [json.loads(l) for l in open(sys.argv[sys.argv.index('--wiki') + 1])]
    rows = []
    for fn, sp in PAGES.items():
        rnd, dates = None, []
        for ln, s in enumerate(open(os.path.join(txtdir, fn), encoding='utf-8').read().split('\n'), 1):
            st = s.strip()
            if not st or s.startswith('  '): continue
            hit = False
            for pat, r in RND:
                if re.match(pat, st):
                    rnd = r; dates = dates_of(st, sp['year']); hit = True; break
            if hit: continue
            if st.startswith('('):
                dates = dates_of(st, sp['year']); continue
            m = LINE.match(s)
            if not m or rnd is None: continue
            d, mo, t1, c1, t2, c2, rest = m.groups()
            sc = re.findall(r'(?<![\d(])(\d{1,2})-(\d{1,2})(?!\d)', rest.split('(')[0])
            if not sc: continue  # w/o
            mdate = dates_of(rest[rest.find('('):], sp['year']) if '(' in rest else []
            legs = [tuple(map(int, x)) for x in sc]
            if len(legs) == 3: legs = legs[:2]
            for i, (g1, g2) in enumerate(legs):
                if d: date = '%d-%02d-%02d' % (sp['year'], int(mo), int(d))
                elif mdate: date = mdate[0]
                elif dates and len(legs) == 2: date = dates[i]
                elif dates and len(legs) == 1 and len(dates) == 1: date = dates[0]
                else: date = ''
                if i == 0: h, hc, a, ac, hg, ag = t1, CC[c1], t2, CC[c2], g1, g2
                else: h, hc, a, ac, hg, ag = t2, CC[c2], t1, CC[c1], g2, g1
                neutral = 0
                if sp['host']:
                    if ac == sp['host']: h, hc, a, ac, hg, ag = a, ac, h, hc, ag, hg
                    elif hc != sp['host']: neutral = 1
                elif rnd == 'final' and sp.get('final_neutral'): neutral = 1
                r = rnd + ('-L%d' % (i + 1) if len(legs) == 2 else '')
                rows.append(dict(comp='ACC', season=sp['season'], date=date, round=r, home=h.strip(), home_cc=hc,
                                 away=a.strip(), away_cc=ac, hg=hg, ag=ag, aet=0, neutral=neutral, src='rsssf',
                                 _key='%s:%d' % (fn, ln)))
    # fill missing dates from Wikipedia boxes
    used = set()
    for r in rows:
        if r['date']: continue
        for i, w in enumerate(wiki):
            if i in used or w['season'] != r['season'] or not w['date']: continue
            k1 = sorted([(WCC.get(w['cc1'], w['cc1']), w['g1']), (WCC.get(w['cc2'], w['cc2']), w['g2'])])
            k2 = sorted([(r['home_cc'], r['hg']), (r['away_cc'], r['ag'])])
            if k1 == k2:
                r['date'] = w['date']; r['src'] = 'rsssf+wikipedia'; used.add(i); break
        if not r['date']: r['date'] = str(r['season'])
    rows = [r for r in rows if r['home_cc'] != r['away_cc']]
    rows.sort(key=lambda r: (r['season'], r['date']))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(cols)
        for r in rows: w.writerow([r[c] for c in cols])
    print(len(rows), 'rows')


if __name__ == '__main__':
    main()
