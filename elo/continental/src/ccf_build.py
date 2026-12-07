"""Build concacaf.csv from parsed RSSSF rows (+ SuperLiga / Leagues Cup / extra rows).

usage: python3 -I ccf_build.py <parsed.json> <out.csv> [--report]

- team countries: tie lines carry country codes; round-robin lines use
  that map plus ccf_teams.json (manual).
- venues: header '(in X)', notes 'both legs in X', '1st leg in X', ... are mapped to
  countries with ccf_places.json; neutral=1 when venue country differs from the home
  club's country (if the venue is the away club's country, home/away are swapped).
- ccf_overrides.json: per 'file:line[:leg]' manual fixes (date, venue, neutral, drop, swap, forfeit).
"""
import sys, re, json, os, csv, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
    return s


US_LOCAL = [('washington', ['dc united', 'washington diplomats']), ('los angeles', ['galaxy', 'chivas usa']),
            ('fullerton', ['galaxy', 'chivas usa']), ('carson', ['galaxy', 'chivas usa']), ('monterey park', ['galaxy']),
            ('santa ana', ['galaxy']), ('las vegas', []), ('san jose', ['san jose', 'sj clash', 'blackhawks']),
            ('san francisco', ['blackhawks', 'san francisco', 'sf ']), ('seattle', ['seattle']), ('houston', ['houston']),
            ('dallas', ['dallas']), ('miami', ['miami']), ('tampa', ['petersburg', 'tampa']), ('sacramento', []),
            ('edinburg', []), ('california usa', ['galaxy'])]


def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else default


def main():
    parsed = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    report = '--report' in sys.argv
    teams_manual = load('ccf_teams.json', {})
    places = load('ccf_places.json', [])
    ovr = load('ccf_overrides.json', {})
    tmap, fmap = {}, {}
    for m in parsed['matches']:
        if m.get('rr'): continue
        for t, c in ((m['home'], m['hcc']), (m['away'], m['acc'])):
            tmap.setdefault(norm(t), set()).add(c)
            fmap.setdefault((m['file'], norm(t)), set()).add(c)
    man = {}
    for k, v in teams_manual.items():
        if '|' in k:
            f, t = k.split('|', 1); man[(f, norm(t))] = v
        else:
            man[norm(t := k)] = v
    rr_assign = {}
    def cc_of(t, f=None):
        n = norm(t)
        if (f, n) in man: return man[(f, n)]
        s = fmap.get((f, n))
        if s and len(s) == 1: return next(iter(s))
        if n in man: return man[n]
        s = tmap.get(n)
        if s and len(s) == 1: return next(iter(s))
        return None
    problems = []
    rows = []
    for m in parsed['matches']:
        key = '%s:%d' % (m['file'], m['line'])
        if m.get('rr'):
            pair = m['pair']
            cands = []
            for i, ch in enumerate(pair):
                if ch == '-':
                    a, b = pair[:i].strip(), pair[i + 1:].strip()
                    if cc_of(a, m['file']) and cc_of(b, m['file']): cands.append((a, b))
            if len(cands) != 1:
                # try manual pair override
                o = ovr.get(key, {})
                if o.get('drop'):
                    continue
                if 'pair' in o:
                    cands = [tuple(o['pair'])]
                else:
                    problems.append(('RRSPLIT', key, pair, m['raw'])); continue
            m['home'], m['away'] = cands[0]
            m['hcc'], m['acc'] = cc_of(m['home'], m['file']), cc_of(m['away'], m['file'])
            rr_assign.setdefault((m['home'], m['hcc']), set()).add(m['file']); rr_assign.setdefault((m['away'], m['acc']), set()).add(m['file'])
        if m.get('wo') and m.get('hg') is None:
            continue
        k2 = key + ':%d' % m['leg']
        o = dict(ovr.get(key, {}))
        o.update(ovr.get(k2, {}))
        if o.get('drop'): continue
        # venue from notes
        venue = m.get('venue') or ''
        for n in m.get('notes', []):
            t = n[1:].strip() if re.match(r'^[a-z*]\s', n) else n
            leg = m['leg']
            v = None
            PL = r'([^;,.()]+(?:, [A-Z][^;,.()]+)?)'
            mm = re.search(r'both (?:legs|elgs|matches|games) (?:were )?(?:played )?(?:in|at|on) ' + PL, t, re.I)
            if mm: v = mm.group(1)
            for lg, word in ((1, '(?:1st|first)'), (2, '(?:2nd|second)')):
                mm = re.search(word + r' (?:leg|match|one)?(?: [^;,]*?)? ?(?:in|at|on) ' + PL, t, re.I)
                if mm and leg == lg: v = mm.group(1)
                md = re.search(word + r' leg (?:on |played on |was played on )?((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2})', t)
                if md and leg == lg and 'date' not in o:
                    o['date_md'] = md.group(1)
            mm = re.search(r'(?:played )?(?:in|over) (?:one|1) leg (?:[^;,]*? )?(?:in|at) ' + PL, t, re.I)
            if mm and leg == 0: v = mm.group(1)
            mm = re.match(r'^(?:in|at) ' + PL + '$', t)
            if mm and leg == 0: v = mm.group(1)
            md = re.match(r'^((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}) (?:and|&) ((?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* )?\d{1,2})$', t)
            if md and leg in (1, 2) and 'date' not in o:
                a, b = md.group(1), md.group(2)
                if not re.match(r'[A-Z]', b): b = a.split()[0] + ' ' + b
                o['date_md'] = a if leg == 1 else b
            if re.search(r'awarded|forfeit', t, re.I):
                m.setdefault('flags', []).append('AWARD-NOTE')
            if v: venue = v.strip()
        if 'venue' in o: venue = o['venue']
        vcc = None
        if venue:
            vk = ' ' + norm(venue) + ' '
            for sub, c in places:
                if ' ' + sub + ' ' in vk:
                    vcc = c; break
            if vcc is None:
                problems.append(('VENUE', key, venue, m['raw']))
        home, away, hcc, acc, hg, ag = m['home'], m['away'], m['hcc'], m['acc'], m['hg'], m['ag']
        neutral = 0
        if vcc and vcc != 'SKIP':
            if vcc == hcc: neutral = 0
            elif vcc == acc:
                home, away, hcc, acc, hg, ag = away, home, acc, hcc, ag, hg
            else:
                neutral = 1
        # central-venue tournaments in the USA: a US club away from its own metro area counts as neutral
        mb = re.search(r'\[([A-Z][^\]]+)\]', m['round'])
        vtxt = norm((mb.group(1) + ' ' if mb else '') + venue)
        if vcc == 'USA' and hcc == 'USA' and neutral == 0 and m.get('central', True):
            for city, locals_ in US_LOCAL:
                if city in vtxt:
                    if not any(l in norm(home) for l in locals_):
                        neutral = 1
                    break
        if 'neutral' in o: neutral = o['neutral']
        if o.get('swap'):
            home, away, hcc, acc, hg, ag = away, home, acc, hcc, ag, hg
        for rk, rv in ovr.items():
            if '@' in rk:
                f, rng = rk.split('@'); a, b = map(int, rng.split('-'))
                if f == m['file'] and a <= m['line'] <= b:
                    if 'year' in rv and m['date']: m['date'] = str(rv['year']) + m['date'][4:]
        date = o.get('date', m['date']) or str(m['season'])
        if 'date_md' in o and m['date']:
            mon = {k: i + 1 for i, k in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
            mn, dd = o['date_md'].split()
            date = '%s-%02d-%02d' % (m['date'][:4], mon[mn[:3].lower()], int(dd))
        rnd = (m['zone'] + ' ' if m['zone'] and m['zone'] != 'Final' and m['zone'] not in m['round'] else '') + m['round']
        rnd = o.get('round', rnd)
        rnd = re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', rnd)).strip().replace('Geoup', 'Group')
        if m.get('leg'): rnd = rnd + ' L%d' % m['leg']
        forfeit = o.get('forfeit', m.get('awd', False))
        if forfeit and not rnd.endswith('-forfeit'): rnd += '-forfeit'
        if hcc is None or acc is None:
            problems.append(('CC', key, home, away)); continue
        rows.append(dict(comp=m['comp'], season=m['season'], date=date, round=rnd, home=home, home_cc=hcc,
                         away=away, away_cc=acc, hg=o.get('hg', hg), ag=o.get('ag', ag), aet=o.get('aet', m['aet']),
                         neutral=neutral, src='rsssf', _key=k2, _flags=m.get('flags', []), _notes=m.get('notes', []),
                         _venue=venue))
    for e in load('ccf_extra.json', []):
        rows.append(dict(e, _key='extra', _flags=[], _notes=[], _venue=''))
    # Wikipedia football boxes (SuperLiga, Leagues Cup, Campeones Cup): all cross-border games hosted by the US/CAN club
    if '--wiki' in sys.argv:
        wl = [json.loads(l) for l in open(sys.argv[sys.argv.index('--wiki') + 1])]
        wcc = {'Atlante': 'MEX'}
        for w in wl:
            for t, c in ((w['team1'], w['cc1']), (w['team2'], w['cc2'])):
                if c: wcc[t] = c
        for w in wl:
            c1, c2 = w['cc1'] or wcc.get(w['team1']), w['cc2'] or wcc.get(w['team2'])
            rnd = {'Semi-finals': 'Semifinals', 'Quarterfinal': 'Quarterfinals', 'Details': 'Final'}.get(w['round'], w['round'])
            rows.append(dict(comp=w['comp'], season=w['season'], date=w['date'], round=rnd, home=w['team1'], home_cc=c1,
                             away=w['team2'], away_cc=c2, hg=w['g1'], ag=w['g2'], aet=w['aet'], neutral=0,
                             src='wikipedia', _key='wiki', _flags=[], _notes=[], _venue=w['stadium']))
    FIX = {'Settle Sounders': 'Seattle Sounders', 'Coloraro Rapids': 'Colorado Rapids', 'xelajú MC': 'Xelajú MC'}
    for r in rows:
        r['home'] = FIX.get(r['home'], r['home']); r['away'] = FIX.get(r['away'], r['away'])
    allrows = rows
    rows = [r for r in rows if r['home_cc'] != r['away_cc']]
    rows.sort(key=lambda r: (r['comp'] != 'CCC' and r['comp'] != 'CCL', r['comp'], r['season'], r['date'] or '9999'))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    json.dump(allrows, open(outp + '.debug.json', 'w'), ensure_ascii=False, indent=0)
    print(len(rows), 'rows written;', len(problems), 'problems')
    if report:
        for p in problems: print(*p)
        for (t, c), fs in sorted(rr_assign.items()): print('RRTEAM', c, t, ','.join(sorted(fs)))


if __name__ == '__main__':
    main()
