"""Parse RSSSF CONCACAF Champions' Cup pages 1962-1984 (cacups62..84 + the 1964/65 part of ca1.html)
into concacaf_early.csv rows (cross-border games only).

usage: python3 -I ccf_early_parse.py <txtdir> <out.csv> [--debug <debug.txt>]

<txtdir> holds the text made by ccf_totext.py from the RSSSF html (outside git).
Manual decisions live in ccf_early_manual.json (venues, round-robin team countries,
dropped/forfeit legs, dates); every tie line with a note is listed in the debug file so
the venue decisions can be checked.

Rules (same as concacaf.csv):
- tie line 'Team1 Cc1  Team2 Cc2  l1 l2 agg': leg 1 at team1, leg 2 at team2 unless
  ccf_early_manual.json 'venue' says otherwise; venue = away club's country -> home/away swapped,
  venue in a third country -> neutral=1.  Playoffs ('[a-b]') need a manual venue.
- 'awd'/'abd' legs: score = aggregate - other leg, round gets '-forfeit'; w/o ties without a
  score, 'o/w', 'n/p' and unknown legs are left out.
- hg/ag include extra time, penalty shoot-outs are ignored.
"""
import sys, re, json, os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
CC = {'Mex': 'MEX', 'CRi': 'CRC', 'CrC': 'CRC', 'Hon': 'HON', 'USA': 'USA', 'Tri': 'TRI', 'Tri?': 'TRI', 'Gua': 'GUA',
      'ElS': 'SLV', 'Pan': 'PAN', 'Sur': 'SUR', 'Mtq': 'MTQ', 'DAn': 'ANT', 'Jam': 'JAM', 'Gdl': 'GLP', 'Nic': 'NCA',
      'Hai': 'HAI', 'PRi': 'PUR', 'Can': 'CAN', 'Guy': 'GUY', 'Cub': 'CUB', 'Ber': 'BER', 'DoR': 'DOM'}
CODES = '|'.join(re.escape(c) for c in sorted(CC, key=len, reverse=True))
TIE = re.compile(r'^(\S.*?)\s+(' + CODES + r')\s+(\S.*?)\s+(' + CODES + r')(?:\s+(.*))?$')
BYE = re.compile(r'^(\S.*?)\s+(' + CODES + r')\s+(?:bye\b.*)?$')
RRL = re.compile(r'^(\S.*?\S)\s+(\d{1,2})-(\d{1,2})\s+(\S.*?)\s*(?:\[((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\]]*)\])?\s*$')
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MONRE = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|ONov)[a-z]*\.?'
ZONE = re.compile(r'^(Northern/Central Section|Northern and Central Section|Northern Section|Central Section|Central Zone|'
                  r'Caribbean Section|Caribbean Zone)\b')
RND = re.compile(r'^(First Round Playoff|Semifinal Playoff|Final Central Section|Caribbean Final|Preliminary Rounds?|'
                 r'First Round|Second Round|Round \d|Group [AB12]|Semifinals?|Final Tournament|Final(?! Ranking)|Playoff)\b')


def parse_dates(s, year):
    """'Mar 25 & Apr 1' / 'Jan 18 & 20, 1976' / 'Jul 7 & 14 (& 17)' -> ['YYYY-MM-DD', ...]."""
    out, cur = [], None
    for t in re.finditer(r'(' + MONRE + r')|\b(19[5-8]\d)\b|(?<![\d-])(\d{1,2})(?![\d-])|(\?)', s):
        if t.group(1):
            cur = MON[re.sub(r'^ONov', 'Nov', t.group(1))[:3].lower()]
        elif t.group(2):
            y = int(t.group(2))
            # explicit year applies to every date in this header
            out = [[m, d, y] for m, d, _ in out]
            year = y
        elif t.group(4):
            out.append([cur, None, year])
        elif cur and t.group(3):
            out.append([cur, int(t.group(3)), year])
    res = []
    for m, d, y in out:
        res.append('%04d-%02d-%02d' % (y, m, d) if d else '%04d-%02d' % (y, m))
    return res


def score_tokens(rest):
    """-> dict(items=[('s',h,a)|('awd',)|('none',)], playoffs=[(h,a,aet)], pens, aet_last, marks)"""
    r = {'items': [], 'playoffs': [], 'aet': False, 'marks': '', 'raw': rest}
    if not rest: return r
    for b in re.findall(r'\[([^\]]*)\]', rest):
        m = re.match(r'^\s*(\d+)-(\d+)\s*(aet)?\s*$', b)
        if m: r['playoffs'].append((int(m.group(1)), int(m.group(2)), 1 if m.group(3) else 0))
    rest = re.sub(r'\[[^\]]*\]', ' ', rest)
    for t in rest.split():
        if re.match(r'^\d+-\d+p$', t): r['pens'] = True; continue
        m = re.match(r'^(\d+)-(\d+)([a-z]*)$', t)
        if m:
            r['items'].append(('s', int(m.group(1)), int(m.group(2)))); r['marks'] += m.group(3); continue
        if t in ('awd', 'abd'): r['items'].append(('awd',)); continue
        if t in ('o/w', 'n/p', 'unk', '-'): r['items'].append(('none',)); continue
        if t == 'w/o': r['wo'] = True; continue
        if t in ('aet', 'asdet'): r['aet'] = True; continue
        if re.match(r'^[a-z]$', t): r['marks'] += t; continue
        r.setdefault('junk', []).append(t)
    return r


def legs_of(sc):
    """-> list of (leg_no, hg, ag, forfeit) from team1's perspective (leg 2 still team1-first), agg."""
    it = sc['items']
    S = [x for x in it if x[0] == 's']
    if not it: return []
    if len(it) == 1:
        return [(0, it[0][1], it[0][2], False)] if it[0][0] == 's' else []
    if len(it) == 3:
        l1, l2, agg = it
        out = []
        if l1[0] == 's': out.append((1, l1[1], l1[2], False))
        if l2[0] == 's': out.append((2, l2[1], l2[2], False))
        elif l2[0] == 'awd' and agg[0] == 's' and l1[0] == 's':
            out.append((2, agg[1] - l1[1], agg[2] - l1[2], True))
        return out
    if len(it) == 2:
        a, b = it
        if a[0] == 's' and b[0] == 's' and a[1:] == b[1:]:
            return [(1, a[1], a[2], False)]  # leg 1 + aggregate, leg 2 not played
        out = []
        if a[0] == 's': out.append((1, a[1], a[2], False))
        if b[0] == 's': out.append((2, b[1], b[2], False))
        return out
    raise ValueError('scores %r' % (it,))


def main():
    txtdir, outp = sys.argv[1], sys.argv[2]
    dbg = open(sys.argv[sys.argv.index('--debug') + 1], 'w') if '--debug' in sys.argv else None
    man = json.load(open(os.path.join(HERE, 'ccf_early_manual.json')))
    rows, problems = [], []
    for fname, spec in man['pages'].items():
        lines = open(os.path.join(txtdir, fname), encoding='utf-8').read().split('\n')
        season = spec['season']
        zone = rnd = ''
        dates = []
        rr_date = None
        in_cc = spec.get('no_section', False)
        last_ties = []
        sec_venue = None
        for ln, line in enumerate(lines, 1):
            s = line.rstrip()
            if s.startswith('@@SECTION'):
                in_cc = s.split()[1] == 'cc'; zone = rnd = ''; dates = []; continue
            if not in_cc: continue
            if 'lines' in spec and not (spec['lines'][0] <= ln <= spec['lines'][1]): continue
            if 'season_at' in spec:
                for a, b, y in spec['season_at']:
                    if a <= ln <= b and season != y:
                        season = y; spec = dict(spec, year=y)
            st = s.strip()
            if not st or st.startswith('[') or s.startswith('  ') or st.startswith('NB') or re.match(r'^\s*-?\d*\.\S', s) \
                    or re.match(r'^\d+\.', st):
                continue
            mnote = re.match(r'^([xyz])\s+(\S.*)$', s)
            if mnote:
                for t in last_ties:
                    if mnote.group(1) in t['marks']: t['notes'].append(st)
                continue
            key = '%s:%d' % (fname, ln)
            o = man['fix'].get(key, {})
            if 'zone_venue' in o: sec_venue = o['zone_venue']
            mz = ZONE.match(st)
            mr = RND.match(st)
            if mz or (mr and not TIE.match(s)):
                if mz:
                    zone = mz.group(1).replace('Zone', 'Section').replace('Northern and Central', 'Northern/Central')
                    rnd = ''; sec_venue = o.get('zone_venue')
                    tail = st[mz.end():]
                else:
                    rnd = mr.group(1); tail = st[mr.end():]
                    if rnd.startswith('Final') and rnd != 'Final Central Section' and rnd != 'Final Tournament': zone = ''
                    if rnd == 'Caribbean Final': zone = 'Caribbean Section'; rnd = 'Final'
                    if rnd == 'Final Central Section': zone = 'Central Section'; rnd = 'Final'
                    if rnd == 'Final Tournament': zone = ''
                    sec_venue = o.get('zone_venue')
                    if rnd.startswith('Semifinal') and 'Playoff' not in rnd and not spec.get('no_section'): zone = ''
                dates = parse_dates(tail, spec['year']); rr_date = dates[0] if dates else None
                last_ties = []
                continue
            if re.match(r'^\(', st):
                dates = parse_dates(st, spec['year']); rr_date = dates[0] if dates else None
                continue
            mt = TIE.match(s)
            if mt and not re.search(r'\bbye\b', s):
                t1, c1, t2, c2, rest = mt.groups()
                sc = score_tokens(rest or '')
                tie = dict(key=key, t1=o.get('t1', t1.strip()), c1=o.get('c1', CC[c1]), t2=o.get('t2', t2.strip()),
                           c2=o.get('c2', CC[c2]), sc=sc, dates=list(dates),
                           zone=zone, rnd=rnd, marks=sc['marks'], notes=[], raw=st, o=o, venue=sec_venue)
                last_ties.append(tie)
                rows.append(('tie', tie))
                continue
            if BYE.match(s) or 'bye' in s:
                continue
            mrr = RRL.match(st)
            if mrr:
                a, g1, g2, b, d = mrr.groups()
                if d: rr_date = parse_dates(d, spec['year'])[0]
                rows.append(('rr', dict(key=key, t1=a.strip(), t2=b.strip(), g1=int(g1), g2=int(g2), date=rr_date,
                                        zone=zone, rnd=rnd, raw=st, o=o, venue=sec_venue, notes=[], marks='')))
                continue
            if re.search(r'\d+-\d+', st):
                problems.append(('UNPARSED', key, st))
    out = []
    rrteams = man['rr_teams']
    for kind, t in rows:
        o = t['o']
        fname = t['key'].split(':')[0]
        season = None
        for f, spec in man['pages'].items():
            if f == fname:
                season = spec['season']
                for a, b, y in spec.get('season_at', []):
                    if a <= int(t['key'].split(':')[1]) <= b: season = y
        rbase = ' '.join(x for x in (t['zone'], t['rnd']) if x)
        rbase = o.get('round', rbase)
        if kind == 'rr':
            c1 = rrteams.get(fname + '|' + t['t1']); c2 = rrteams.get(fname + '|' + t['t2'])
            if not c1 or not c2:
                problems.append(('RRTEAM', t['key'], t['raw'])); continue
            legs = [(0, t['g1'], t['g2'], False, t['date'])]
            t.update(c1=c1, c2=c2)
        else:
            if o.get('drop'):
                continue
            try:
                lg = legs_of(t['sc'])
            except ValueError as e:
                problems.append(('SCORES', t['key'], t['raw'])); continue
            legs = []
            for i, (n, h, a, ff) in enumerate(lg):
                di = 0 if n == 0 else n - 1
                d = t['dates'][di] if di < len(t['dates']) else (t['dates'][0] if n == 0 and t['dates'] else None)
                legs.append((n, h, a, ff, d))
            for j, (h, a, aet) in enumerate(t['sc']['playoffs']):
                d = t['dates'][2] if len(t['dates']) > 2 else None
                legs.append(('P', h, a, False, d))
            if not legs and not t['sc'].get('wo'):
                problems.append(('NOSCORE', t['key'], t['raw']))
        for n, h, a, ff, d in legs:
            lk = str(n)
            lo = dict(o.get('legs', {}).get(lk, {}))
            if lo.get('drop'): continue
            # venue country
            if 'venue' in lo: v = lo['venue']
            elif 'venue' in o: v = o['venue']
            elif t.get('venue'): v = t['venue']
            elif n == 2: v = t['c2']
            elif n == 'P':
                v = None; problems.append(('PLAYOFF-VENUE', t['key'], t['raw']))
            else: v = t['c1']
            if n == 2:
                home, hcc, away, acc, hg, ag = t['t2'], t['c2'], t['t1'], t['c1'], a, h
            else:
                home, hcc, away, acc, hg, ag = t['t1'], t['c1'], t['t2'], t['c2'], h, a
            neutral = 0
            if v is None or v == 'NEUTRAL': neutral = 1 if v else 0
            elif v == acc and v != hcc:
                home, hcc, away, acc, hg, ag = away, acc, home, hcc, ag, hg
            elif v != hcc: neutral = 1
            if lo.get('swap'): home, hcc, away, acc, hg, ag = away, acc, home, hcc, ag, hg
            aet = 0
            if kind == 'tie':
                last = legs[-1][0] if legs[-1][0] != 'P' else None
                if t['sc']['aet'] and n == last and not t['sc']['playoffs']: aet = 1
                if n == 'P' and t['sc']['playoffs'][0][2]: aet = 1
            aet = lo.get('aet', o.get('aet', aet) if n in (0, 'P') else aet)
            rnd = rbase + (' L%d' % n if n in (1, 2) else ' Playoff' if n == 'P' else '')
            if ff or lo.get('forfeit'): rnd += '-forfeit'
            date = lo.get('date', d) or str(season)
            out.append(dict(comp='CCC', season=season, date=date, round=rnd, home=home, home_cc=hcc, away=away,
                            away_cc=acc, hg=lo.get('hg', hg), ag=lo.get('ag', ag), aet=aet, neutral=lo.get('neutral', neutral),
                            src=o.get('src', 'rsssf'), _key=t['key'] + ':' + lk, _notes=t['notes']))
        if dbg and kind == 'tie' and (t['notes'] or t['sc'].get('junk') or t['sc']['playoffs'] or t['o']):
            dbg.write('%s | %s\n    notes=%s junk=%s o=%s\n' % (t['key'], t['raw'], t['notes'], t['sc'].get('junk'), t['o']))
    allrows = out
    out = [r for r in out if r['home_cc'] != r['away_cc']]
    out.sort(key=lambda r: (r['season'], r['date'][:10] if r['date'] else '9999'))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(cols)
        for r in out: w.writerow([r[c] for c in cols])
    if dbg:
        for r in allrows:
            dbg.write('ROW %s %s\n' % (r['_key'], ','.join(str(r[c]) for c in cols)))
    print(len(out), 'cross-border rows;', len(allrows), 'all rows;', len(problems), 'problems')
    for p in problems: print(*p)


if __name__ == '__main__':
    main()
