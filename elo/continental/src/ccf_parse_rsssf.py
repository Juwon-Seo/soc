"""Parse RSSSF CONCACAF club cup pages (text produced by ccf_totext.py) into match rows.

usage: python3 -I ccf_parse_rsssf.py <txtdir> <out.json> [--debug]

Each output match: comp, season, file, zone, round, date, home, away, hcc, acc,
hg, ag, aet, venue, flags.  Neutral/venue resolution and country mapping for
round-robin lines are finished in ccf_build.py.
"""
import sys, re, json, os

CC = {'Mex': 'MEX', 'CRi': 'CRC', 'CRI': 'CRC', 'Hon': 'HON', 'USA': 'USA', 'Tri': 'TRI', 'Gua': 'GUA',
      'ElS': 'SLV', 'Els': 'SLV', 'Pan': 'PAN', 'Sur': 'SUR', 'Mtq': 'MTQ', 'DAn': 'ANT', 'Jam': 'JAM',
      'Gdl': 'GLP', 'Nic': 'NCA', 'Hai': 'HAI', 'Blz': 'BLZ', 'Bel': 'BLZ', 'PRi': 'PUR', 'FrG': 'GUF',
      'FGu': 'GUF', 'Can': 'CAN', 'Guy': 'GUY', 'Cub': 'CUB', 'Bar': 'BRB', 'Cay': 'CAY', 'Aru': 'ARU',
      'USV': 'VIR', 'StL': 'LCA', 'SLu': 'LCA', 'StK': 'SKN', 'SKi': 'SKN', 'Dom': 'DMA', 'Dca': 'DMA',
      'DoR': 'DOM', 'Ber': 'BER', 'Bmd': 'BER', 'StV': 'VIN', 'Atg': 'ATG', 'AnB': 'ATG', 'Ant': 'ATG',
      'Gre': 'GRN', 'Grn': 'GRN', 'TCa': 'TCA', 'SMt': 'SXM', 'Mon': 'MSR', 'BrV': 'VGB', 'Bon': 'BOE',
      'Cur': 'CUW', 'Mex.': 'MEX'}
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MONRE = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?'

TIE = re.compile(r'^(\S.*?)\s+(' + '|'.join(sorted(CC, key=len, reverse=True)).replace('.', r'\.') +
                 r')\s{1,}(\S.*?)\s+(' + '|'.join(sorted(CC, key=len, reverse=True)).replace('.', r'\.') +
                 r')(?:\s+(.*))?$')
RR = re.compile(r'^(?:(' + MONRE + r')\s*(\d{1,2})(?:,\s*(\d{4}))?\s*:|\s*)\s*(\S[^\[\]]*?\S)\s+(\d{1,2})-(\d{1,2})(?!\d)(.*)$')
HDR_OK = r'^(\(|Round|First|Second|Third|Fourth|Fifth|Final|Semi|Quarter|Group|Geoup|Prelim|1/8|Play|Qualif|Northern|North |North/|Central|Caribbean|Tournament|Repechage|Elim|Zone|Knock|Match)'
SC = re.compile(r'^(\*?)(\d{1,2})-(\d{1,2})([a-z*]?)$')


def parse_dates(s, base):
    """Return list of [month, day, year|None] from e.g. 'Apr 9 & 23', 'Dec 6, 1993 & Jan 11', 'unknown & May 28'."""
    out = []
    cur = None
    for tok in re.finditer(r'(' + MONRE + r')|\b(19[89]\d|20[0-2]\d)\b|(?<![\d-])(\d{1,2})(?![\d-])|\b(unknown)\b', s):
        if tok.group(1):
            cur = MON[tok.group(1)[:3].lower()]
        elif tok.group(2):
            if out and out[-1]: out[-1][2] = int(tok.group(2))
        elif tok.group(4):
            out.append(None)
        elif cur and tok.group(3):
            d = int(tok.group(3))
            if 1 <= d <= 31:
                out.append([cur, d, None])
    real = [x for x in out if x]
    # propagate explicit years forwards and backwards
    for i in range(1, len(real)):
        if real[i][2] is None and real[i - 1][2]:
            real[i][2] = real[i - 1][2] + (1 if real[i][0] < real[i - 1][0] else 0)
    for i in range(len(real) - 2, -1, -1):
        if real[i][2] is None and real[i + 1][2]:
            real[i][2] = real[i + 1][2] - (1 if real[i][0] > real[i + 1][0] else 0)
    return out if real else []


def year_for(m, explicit, fy):
    if explicit: return explicit
    if fy.get('override'): return fy['override']
    if fy['span']:
        return fy['y0'] if m >= fy['split'] else fy['y1']
    return fy['y1']


def fmt(dt, fy):
    if not dt: return ''
    m, d, y = dt
    return '%04d-%02d-%02d' % (year_for(m, y, fy), m, d)


def parse_scores(rest):
    """Return dict: legs list of (hg,ag) or None, agg, aet flag, marker letters, wo flag."""
    r = {'legs': [], 'aet': False, 'gg': False, 'marks': '', 'wo': False, 'raw': rest}
    if rest is None: return r
    toks = rest.split()
    scores = []
    for t in toks:
        tl = t.lower()
        m2 = re.match(r'^(\d{1,2})-(\d{1,2})p([a-z]?)$', t)
        if m2:
            r['pens'] = True
            if m2.group(3): r['marks'] += m2.group(3)
            continue
        m3 = re.match(r'^(\d{1,2})-(\d{1,2})aet([a-z]?)$', t)
        if m3:
            scores.append((int(m3.group(1)), int(m3.group(2)))); r['aet'] = True
            continue
        m = SC.match(t)
        if m:
            scores.append((int(m.group(2)), int(m.group(3))))
            if m.group(4): r['marks'] += m.group(4)
            continue
        m2 = re.match(r'^(\d{1,2})-(\d{1,2})p([a-z]?)$', t)
        if m2:
            r['pens'] = True
            if m2.group(3): r['marks'] += m2.group(3)
            continue
        if tl in ('n/p', 'np'):
            scores.append(None); continue
        if tl in ('w/o', 'o/w', 'awd', 'wo', 'w/o.', 'awarded'):
            r['wo'] = True
            if scores: scores.append('AWD')
            continue
        if tl.startswith('aet'):
            r['aet'] = True; continue
        if tl.startswith('asdet') or tl.startswith('gg'):
            r['aet'] = True; r['gg'] = True; continue
        if re.match(r'^\(?\d-\d\)?$', t):
            continue
        if re.match(r'^[a-z*]$', t):
            r['marks'] += t; continue
        r.setdefault('junk', []).append(t)
    r['scores'] = scores
    return r


def main():
    txtdir, outp = sys.argv[1], sys.argv[2]
    debug = '--debug' in sys.argv
    spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ccf_pages.json')))
    matches, unparsed, headers = [], [], []
    for fname, fs in spec['pages'].items():
        lines = open(os.path.join(txtdir, fname)).read().split('\n')
        fy = {'y0': fs['y0'], 'y1': fs['y1'], 'span': fs['y0'] != fs['y1'], 'split': fs.get('split', 7)}
        comp = None; season = None
        zone = ''; rnd = ''; dates = []; venue = ''; group_venue = ''
        skipping = False
        pending = []  # ties in current block awaiting notes
        cur_rr_date = None
        last_note = None
        for ln_no, line in enumerate(lines, 1):
            s = line.rstrip()
            if s.startswith('@@SECTION'):
                parts = s.split(' ', 2)
                sec = parts[1]
                comp = fs['sections'].get(sec)
                season = fs.get('season')
                zone = rnd = venue = group_venue = ''; dates = []; pending = []; skipping = False; fy['override'] = None
                continue
            if comp is None:
                continue
            # skip ranges (line numbers in the text file, inclusive)
            if ln_no < fs.get('start', 0) or any(a <= ln_no <= b for a, b in fs.get('skip', [])):
                continue
            if ln_no in fs.get('final_lines', []):
                zone = ''
            if not s.strip():
                continue
            st = s.strip()
            if st.startswith('[') or (s.startswith('   ') and st.endswith(']')) or st.startswith('NB') or s.startswith('    ') and not RR.match(s):
                continue
            # note lines: "x text"
            mn = re.match(r'^([a-z*])(?:\s+|-)(\S.*)$', s)
            if mn and not TIE.match(s):
                mk = mn.group(1)
                last_note = []
                for m in pending:
                    if mk in m['_marks'] or (mk == 'x' and s[1] == '-' and m.get('rr') and 'x' in m.get('tail', '')):
                        m['notes'].append(st); last_note.append(m)
                continue
            if last_note and re.match(r'^  \S', s) and not RR.match(s):
                for m in last_note:
                    m['notes'][-1] += ' ' + st
                continue
            last_note = None
            mt = TIE.match(s)
            if mt and not re.search(r'\bbye\b', s) and mt.group(5) is not None:
                t1, c1, t2, c2, rest = mt.groups()
                sc = parse_scores(rest)
                dts = dates
                base = dict(comp=comp, season=season, file=fname, line=ln_no, zone=zone, round=rnd,
                            venue=venue, notes=[], _marks=sc['marks'], raw=st)
                scores = sc.get('scores', [])
                if sc['wo'] and not scores:
                    m = dict(base, home=t1.strip(), away=t2.strip(), hcc=CC[c1], acc=CC[c2], hg=None, ag=None,
                             aet=0, leg=0, date=fmt(dts[0], fy) if dts else '', wo=True)
                    matches.append(m); pending.append(m); continue
                if not scores:
                    unparsed.append([fname, ln_no, s, 'noscore']); continue
                # legs: 1 score = single match; 2 = leg1 + agg?? ambiguous; 3 = two legs + agg
                legs = []
                if len(scores) == 1:
                    legs = [scores[0]]
                elif len(scores) == 3:
                    legs = [scores[0], scores[1]]
                    if legs[1] == 'AWD':
                        legs[1] = ('AWD', scores[2][0] - scores[0][0], scores[2][1] - scores[0][1])
                    if legs[0] == 'AWD':
                        legs[0] = ('AWD', scores[2][0] - scores[1][0], scores[2][1] - scores[1][1])
                elif len(scores) == 2 and scores[1] == 'AWD':
                    legs = [scores[0], None]
                elif len(scores) == 2 and scores[0] == scores[1]:
                    legs = [scores[0]]
                else:
                    unparsed.append([fname, ln_no, s, 'nscores%d' % len(scores)]); continue
                for i, lg in enumerate(legs):
                    if lg is None: continue
                    awd = False
                    if lg[0] == 'AWD':
                        awd = True; lg = (lg[1], lg[2])
                    if len(legs) == 1:
                        h, a, hc, ac, g1, g2 = t1, t2, c1, c2, lg[0], lg[1]
                    elif i == 0:
                        h, a, hc, ac, g1, g2 = t1, t2, c1, c2, lg[0], lg[1]
                    else:
                        # 2nd leg: score given from t1 perspective
                        h, a, hc, ac, g1, g2 = t2, t1, c2, c1, lg[1], lg[0]
                    d = ''
                    if dts:
                        d = fmt(dts[min(i, len(dts) - 1)], fy) if (len(dts) > i or len(legs) == 1) else ''
                    aet = 1 if (sc['aet'] and i == len(legs) - 1) else 0
                    m = dict(base, home=h.strip(), away=a.strip(), hcc=CC[hc], acc=CC[ac], hg=g1, ag=g2,
                             aet=aet, leg=(i + 1 if len(legs) > 1 else 0), date=d, wo=sc['wo'], pens=sc.get('pens', False),
                             junk=sc.get('junk'), awd=awd)
                    m['notes'] = base['notes'] = base['notes']  # shared list
                    matches.append(m); pending.append(m)
                continue
            if re.match(r'^\s*[-\d]+\.', s):
                continue
            mr = RR.match(s)
            if mr and '-' in mr.group(4):
                mon, day, yr, pair, g1, g2, tail = mr.groups()
                if mon:
                    cur_rr_date = [MON[mon[:3].lower()], int(day), int(yr) if yr else None]
                elif cur_rr_date is None and dates:
                    cur_rr_date = dates[0]
                m = dict(comp=comp, season=season, file=fname, line=ln_no, zone=zone, round=rnd,
                         venue=venue or group_venue, notes=[], _marks=re.sub(r'[^a-z*]', '', tail.split('(')[0])[:2],
                         raw=st, pair=pair, hg=int(g1), ag=int(g2), aet=1 if re.search(r'aet|asdet|gg', tail) else 0,
                         leg=0, date=fmt(cur_rr_date, fy), rr=True, tail=tail.strip())
                matches.append(m); pending.append(m)
                continue
            # standings lines
            if re.match(r'^\s*[-\d]+\.', s):
                continue
            # header-ish lines: round / zone / dates
            if re.search(r'\d+-\d+', s) and not re.search(r'\(', s):
                unparsed.append([fname, ln_no, s, 'unknown-score-line']); continue
            if re.search(r'\bbye\b|withdrew|w/o|n/p|disqualif|Qualification|qualif|champions|runners-up|winners|Participants|played|replaced|abandon|cancel', s) and not re.match(r'^\(', st):
                if not re.match(r'^(Round|First|Second|Third|Final|Semi|Quarter|Group|Prelim|1/8|Play)', st):
                    continue
            # bare date line, e.g. 'Aug 11'
            mdl = re.match(r'^(' + MONRE + r')\s*(\d{1,2})$', st)
            if mdl:
                dates = parse_dates(st, fy); cur_rr_date = None; last_note = None
                continue
            if fs.get('venue_lines', {}).get(str(ln_no)):
                venue = fs['venue_lines'][str(ln_no)]; continue
            if not re.match(HDR_OK, st):
                continue
            if st.startswith('(') and not re.match(r'^\((?:in |at |unknown)|^\(' + MONRE, st):
                continue
            # date/venue header
            hdr = st
            headers.append([fname, ln_no, st])
            paren = re.findall(r'\(([^()]*)\)', hdr)
            pre = re.sub(r'\(.*', '', hdr).strip()
            newdates = []
            newvenue = None
            for p in paren:
                pd = parse_dates(p, fy)
                if pd: newdates = pd
                elif re.search(r'\b(19[89]\d|20[0-2]\d)\b', p):
                    fy['override'] = int(re.search(r'\b(19[89]\d|20[0-2]\d)\b', p).group(1))
                rest = re.sub(MONRE + r'\s*\d{1,2}(?:\s*(?:&|and|-)\s*\d{1,2})?', ' ', p)
                rest = re.sub(r'\b(19[89]\d|20[0-2]\d)\b|\d+|&|\band\b|\bin\b|\bat\b|one leg|unknown|att:.*', ' ', rest)
                rest = re.sub(r'[\s,;:]+', ' ', rest).strip()
                if re.search(r'[A-Za-z]{3}', rest) and len(rest) < 80:
                    newvenue = rest
            if pre and not re.match(r'^\(', hdr):
                if re.search(r'Zone|Section|Qualifying Rounds|Final Tournament|Tournament Proper', pre):
                    fy['override'] = None
                    for p in paren:
                        if not parse_dates(p, fy) and re.search(r'\b(19[89]\d|20[0-2]\d)\b', p):
                            fy['override'] = int(re.search(r'\b(19[89]\d|20[0-2]\d)\b', p).group(1))
                if re.search(r'Zone|Section|Qualifying Rounds|Final Round$|Tournament Proper|Final Tournament|Group Phase|Group Stage', pre) and not re.match(r'^(Group [A-Z0-9]|Quarter|Semi|Final$)', pre):
                    zone = pre if not re.search(r'Final Tournament|Tournament Proper|Final Round|Group Phase|Group Stage', pre) else 'Final'
                    rnd = pre if zone == 'Final' else ''
                else:
                    rnd = pre
                dates = newdates
                venue = newvenue or ''
                group_venue = venue if pre.startswith('Group') else ''
                if pre.startswith('Group') and not venue:
                    group_venue = ''
                pending = [m for m in pending if m.get('_keep')]
                cur_rr_date = None
                # "Final Tournament (in X)" -> venue for all rounds below
                if zone == 'Final' and newvenue and re.search(r'Final Tournament|Final Round', pre):
                    fs.setdefault('_ftvenue', {})[comp] = newvenue
            else:
                if newdates: dates = newdates; cur_rr_date = None
                if newvenue is not None: venue = newvenue
                elif newdates: venue = fs.get('_ftvenue', {}).get(comp, '') if zone == 'Final' else ''
            if zone == 'Final' and not venue and fs.get('_ftvenue', {}).get(comp):
                venue = fs['_ftvenue'][comp]
    for m in matches:
        m.pop('_marks', None)
    json.dump({'matches': matches, 'unparsed': unparsed, 'headers': headers}, open(outp, 'w'), ensure_ascii=False, indent=0)
    print(len(matches), 'match rows;', len(unparsed), 'unparsed')
    if debug:
        for u in unparsed: print('UNPARSED', *u)


if __name__ == '__main__':
    main()
