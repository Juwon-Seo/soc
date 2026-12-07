#!/usr/bin/env python3
"""Build afc.csv from parsed RSSSF rows + Wikipedia extraction + manual overrides.

usage: afc_build.py RAW_ROWS.jsonl WIKI.json MANUAL.json OUT.csv [--diag DIR]

Steps: split 'A-B' pair strings using the group's standings names, resolve team countries
(RSSSF code > city in parentheses > same-edition KO code > Wikipedia flag of same edition >
global KO code > manual), complete dates from Wikipedia boxes, decide neutral venue,
keep only matches between clubs of different countries.
"""
import csv, difflib, json, os, re, sys, unicodedata, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afc_parse_rsssf import PLACES, PLACE_RE, RS2FIFA, find_place  # noqa

COMP_KEEP = {'ACC', 'ACW', 'ASC', 'ACL', 'A3', 'PPC', 'AFCC'}


def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def base(name):
    return re.sub(r'\s*\(.*?\)\s*', ' ', name).strip()


STOP = {'fc', 'sc', 'club', 'cf', 'fk', 'sporting', 'sports', 'football', 'sk', 'the', 'ac', 'f.c.', 'csc'}


def norm(name, keep_paren=False):
    s = strip_acc(name).lower()
    if not keep_paren:
        s = re.sub(r'\(.*?\)', ' ', s)
    s = s.replace('&', ' and ')
    s = re.sub(r"\bal[- ]", '', s)
    s = re.sub(r"\bel[- ]", '', s)
    s = re.sub(r"[^a-z0-9' .]", ' ', s)
    toks = [t for t in s.replace('.', '. ').split() if t.strip(".'") not in STOP]
    return ' '.join(toks).strip()


def flat(s):
    return re.sub(r"[^a-z0-9]", '', s)


def abbrev_re(short):
    """'S'pore Armed Forces' -> regex that matches 'singapore armed forces'"""
    n = norm(short)
    parts = re.split(r"(['.])", n)
    rx = ''
    for p in parts:
        if p in ("'", '.'):
            rx += '[a-z]*'
        else:
            rx += re.escape(p.replace(' ', ''))
    return re.compile('^' + rx + '[a-z0-9]*$') if rx else None


def match_score(short, full):
    a, b = flat(norm(short)), flat(norm(full))
    if not a or not b:
        return 0
    if a == b:
        return 3.0
    if flat(norm(short, True)) == flat(norm(full, True)):
        return 3.0
    rx = abbrev_re(short)
    if rx and rx.match(b):
        return 2.6
    if b.startswith(a) or a.startswith(b):
        return 2.2 if min(len(a), len(b)) >= 4 else 1.0
    if a in b and len(a) >= 5:
        return 1.8
    r = difflib.SequenceMatcher(None, a, b).ratio()
    return r * 2 if r >= 0.75 else 0


def best(short, cands):
    sc = [(match_score(short, c), c) for c in cands]
    sc.sort(key=lambda x: -x[0])
    if not sc or sc[0][0] == 0:
        return 0, None
    tiedk = {flat(norm(c, True)) for v, c in sc if v == sc[0][0]}
    if len(tiedk) > 1:
        # tie: try parenthetical (city) to disambiguate, e.g. 'Al-Ittihad (A.)' vs 'Al-Ittihad (Aleppo)'
        ps = re.findall(r'\(([^)]*)\)', short)
        if ps:
            rx = abbrev_re(ps[0])
            tied = [c for v, c in sc if v == sc[0][0]]
            hits = [c for c in tied if any(rx and rx.match(flat(norm(x))) or flat(norm(x)).startswith(flat(norm(ps[0])))
                                           for x in re.findall(r'\(([^)]*)\)', c))]
            if len(hits) == 1:
                return sc[0][0], hits[0]
        return sc[0][0] * 0.5, sc[0][1]  # ambiguous
    return sc[0]


def split_pair(pair, cands):
    pair = pair.strip()
    if ' - ' in pair and pair.count(' - ') == 1:
        a, b = pair.split(' - ')
        return a.strip(), b.strip(), 9
    pos = [i for i, ch in enumerate(pair) if ch == '-']
    bestv = (-1, None, None)
    for p in pos:
        a, b = pair[:p].strip(), pair[p + 1:].strip()
        if not a or not b:
            continue
        sa = best(a, cands)[0] if cands else 0
        sb = best(b, cands)[0] if cands else 0
        v = min(sa, sb) + 0.01 * (sa + sb)
        if v > bestv[0]:
            bestv = (v, a, b)
    if bestv[1] is None:
        return None, None, 0
    return bestv[1], bestv[2], bestv[0]


def fmt_date(d):
    if not d:
        return ''
    y, m, dd = (list(d) + [None, None, None])[:3]
    if y and m and dd:
        return '%04d-%02d-%02d' % (y, m, dd)
    if y and m:
        return '%04d-%02d' % (y, m)
    return '%04d' % y if y else ''


ROUND_OUT = {'r1': 'r1', 'r2': 'r2', 'r3': 'r3', 'r4': 'r4', 'q1': 'q1', 'q2': 'q2', 'q3': 'q3', 'qual': 'qual',
             'group': 'group', 'r16': 'r16', 'qf': 'qf', 'sf': 'sf', '3rd': '3rd', 'final': 'final',
             'final-tournament': 'final-tournament', 'ko': 'ko', '': ''}


def main():
    rawp, wikip, manp, outp = sys.argv[1:5]
    diag = sys.argv[sys.argv.index('--diag') + 1] if '--diag' in sys.argv else None
    rows = [json.loads(l) for l in open(rawp)]
    wiki = json.load(open(wikip))
    man = json.load(open(manp)) if os.path.exists(manp) else {}
    team_cc_manual = man.get('team_cc', {})          # "name" -> code  (global)
    team_cc_ed = man.get('team_cc_edition', {})       # "COMP|season|name" -> code
    row_fix = man.get('row_fix', {})                  # "file:line[:leg]" -> dict of overrides / {"drop":1}
    season_fix = man.get('season', {})                # "COMP|labelseason" -> season
    cut_fix = man.get('year_cut', {})                 # "file|COMP" -> month cut (>= cut -> y1)
    pair_fix = man.get('pair_split', {})              # "pair string" -> [t1, t2]
    extra = man.get('extra_rows', [])                 # rows to add (A3, PPC, missing)

    # ---------------- global KO name -> codes
    ko_codes = collections.defaultdict(collections.Counter)
    ko_codes_ed = collections.defaultdict(collections.Counter)
    for r in rows:
        if r['kind'] == 'ko':
            for t, c in ((r['t1'], r['c1']), (r['t2'], r['c2'])):
                cc = RS2FIFA[c]
                ko_codes[flat(norm(t))][cc] += 1
                ko_codes_ed[(r['comp'], r['season'], flat(norm(t)))][cc] += 1
                ko_codes[flat(norm(base(t)))][cc] += 1

    # wiki flags per edition
    wflags = {}
    for ek, e in wiki.items():
        d = collections.defaultdict(collections.Counter)
        for nm, c in e['flags']:
            if len(c) == 3 and c.isupper():
                d[nm][c] += 1
        wflags[ek] = d

    unresolved = collections.Counter()
    conflicts = []
    log = []

    def resolve(name, comp, season, given=None, ctx=''):
        """return (code, how)"""
        key_ed = '%s|%s|%s' % (comp, season, name)
        if key_ed in team_cc_ed:
            return team_cc_ed[key_ed], 'manual-ed'
        if given:
            return RS2FIFA[given], 'code'
        if name in team_cc_manual:
            return team_cc_manual[name], 'manual'
        # parenthetical city / country
        for par in re.findall(r'\(([^)]*)\)', name):
            p, cc = find_place(par.replace('Sgp.', 'Singapore').replace('Mal.', 'Malaysia'))
            if cc:
                return cc, 'paren'
        fk = flat(norm(name))
        c = ko_codes_ed.get((comp, season, fk))
        if c and len(c) == 1:
            return next(iter(c)), 'ko-ed'
        # wikipedia same edition
        ek = '%s|%s' % (comp, season)
        cands = {}
        for ek2 in (ek,):
            for nm, cnt in wflags.get(ek2, {}).items():
                cands.setdefault(nm, cnt)
        if cands:
            sc, nm = best(base(name), list(cands))
            if nm and sc >= 2.2:
                cnt = cands[nm]
                if len(cnt) == 1:
                    return next(iter(cnt)), 'wiki'
        c = ko_codes.get(fk) or ko_codes.get(flat(norm(base(name))))
        if c and len(c) == 1:
            return next(iter(c)), 'ko-global'
        # last: name contains a place
        p, cc = find_place(base(name))
        if cc and len(p) > 4:
            return cc, 'name-place'
        unresolved[(comp, season, name)] += 1
        return '', 'none'

    out = []
    for r in rows:
        if r['comp'] not in COMP_KEEP:
            continue
        rid = '%s:%d' % (r['file'], r['line'])
        if r.get('leg'):
            rid_leg = rid + ':%d' % r['leg']
        else:
            rid_leg = rid
        fx = dict(row_fix.get(rid, {}))
        fx.update(row_fix.get(rid_leg, {}))
        if fx.get('drop'):
            continue
        for a_, b_, rr in man.get('round_range', {}).get(r['file'], []):
            if a_ <= r['line'] <= b_:
                fx.setdefault('round_fix', rr)
        comp, season = r['comp'], r['season']
        if r['kind'] == 'pair':
            pair = r.get('pair')
            cands = r.get('group_teams') or []
            if pair is not None:
                if pair in pair_fix:
                    a, b = pair_fix[pair]
                    sp = 9
                else:
                    allc = cands if cands else []
                    a, b, sp = split_pair(pair, allc or list({x['t1'] for x in rows if x['kind'] == 'ko' and x['comp'] == comp and x['season'] == season} | {x['t2'] for x in rows if x['kind'] == 'ko' and x['comp'] == comp and x['season'] == season}))
                if a is None:
                    log.append(('nosplit', rid, pair))
                    continue
                if sp < 1.5:
                    log.append(('weaksplit', rid, pair, a, b, round(sp, 2)))
                r['t1'], r['t2'] = a, b
            # map short names to standings names
            for k in ('t1', 't2'):
                if cands:
                    sc, nm = best(r[k], cands)
                    if nm and sc >= 1.5:
                        r[k + '_full'] = nm
        r.update({k: v for k, v in fx.items() if k not in ('drop',)})
        n1 = r.get('t1_full', r['t1'])
        n2 = r.get('t2_full', r['t2'])
        c1, h1 = (r['c1_fifa'], 'fix') if r.get('c1_fifa') else resolve(n1, comp, season, r['c1'] or None)
        c2, h2 = (r['c2_fifa'], 'fix') if r.get('c2_fifa') else resolve(n2, comp, season, r['c2'] or None)
        if not c1 and n1 != r['t1']:
            c1, h1 = resolve(r['t1'], comp, season)
        if not c2 and n2 != r['t2']:
            c2, h2 = resolve(r['t2'], comp, season)
        r['n1'], r['n2'], r['cc1'], r['cc2'], r['how'] = n1, n2, c1, c2, (h1, h2)
        out.append(r)

    # ---------------- wikipedia boxes for date completion / checks
    wboxes = collections.defaultdict(list)
    for ek, e in wiki.items():
        for b in e['boxes']:
            if b['score']:
                wboxes[ek].append(b)

    final = []
    for r in out:
        comp, season = r['comp'], r['season']
        if r['hg'] is None:
            # awarded match: keep only if it was actually played (original score known)
            txt = (r.get('fn', '') + ' ' + r.get('bracket', ''))
            ma = re.search(r'awarded (\d+)-(\d+)', txt)
            if 'awd' in r['flags'] and ma and 'not played' not in txt and re.search(r'original score|won \d+-\d+', txt):
                r['hg'], r['ag'] = int(ma.group(1)), int(ma.group(2))
                r['forfeit'] = True
            else:
                continue
        if not r['cc1'] or not r['cc2']:
            continue
        # venue / neutral
        hc, ac = r['cc1'], r['cc2']
        vcc = r.get('venue_cc', '')
        inplace = r.get('inplace', '')
        fn = r.get('fn', '')
        leg = r.get('leg', 0)
        # footnote venue for this leg
        mvf = None
        if fn:
            if re.search(r'both (legs|matches) (played )?in', fn) or re.search(r'played (in 1 leg )?in', fn):
                mvf = re.search(r'(?:both (?:legs|matches) (?:played )?in|played (?:in 1 leg )?in)\s+([A-Z][\w\' -]+)', fn)
            else:
                if leg == 1:
                    mvf = re.search(r'1st leg[^;,]*?\bin\s+([A-Z][\w\' -]+)', fn)
                elif leg == 2:
                    mvf = re.search(r'2nd leg[^;,]*?\bin\s+([A-Z][\w\' -]+)', fn)
                if not mvf and not re.search(r'\b(1st|2nd) leg\b', fn):
                    mvf = re.match(r'^in\s+([A-Z][\w\' -]+)', fn)
            # footnote dates
            if leg in (1, 2):
                md = re.search(r'%s leg (?:on )?([A-Z][a-z]{2}) (\d{1,2})' % ('1st' if leg == 1 else '2nd'), fn)
                if md:
                    from afc_parse_rsssf import MONTHS
                    m_ = MONTHS[md.group(1)]
                    r['date'] = [None, m_, int(md.group(2))]
                    r['date_from_fn'] = True
        if mvf:
            p, cc = find_place(mvf.group(1))
            if cc:
                vcc = cc
                r['venue'] = p
        if inplace:
            p, cc = find_place(inplace)
            if cc:
                vcc = cc
                r['venue'] = p
        if r.get('venue_cc_fix') is not None:
            vcc = r['venue_cc_fix']
        neutral = 0
        home, away, hcc, acc_, hg, ag = r['n1'], r['n2'], hc, ac, r['hg'], r['ag']
        if vcc:
            if vcc == hcc:
                neutral = 0
            elif vcc == acc_:
                home, away, hcc, acc_, hg, ag = away, home, acc_, hcc, ag, hg
                neutral = 0
            else:
                neutral = 1
        if r.get('neutral_fix') is not None:
            neutral = r['neutral_fix']
        # year inference
        d = r.get('date')
        y1, y2 = None, None
        mlab = re.search(r'(\d{4})(?:/(\d{2,4}))?', r['edition'])
        if mlab:
            y1 = int(mlab.group(1))
            y2 = r['season'] if mlab.group(2) else None
        if d and d[0] is None:
            cut = cut_fix.get('%s|%s' % (r['file'], comp), 7)
            yr_fix = [yy for a_, b_, yy in man.get('year_range', {}).get(r['file'], []) if a_ <= r['line'] <= b_]
            if yr_fix:
                d[0] = yr_fix[0]
            elif comp == 'ASC' and y2:
                d[0] = y2
            else:
                d[0] = y1 if (y2 is None or d[1] >= cut) else y2
        elif d and r.get('date_inferred') is None and d[1] and y2 and not r.get('explicit_year'):
            pass
        if r.get('pens') and r['kind'] == 'ko':
            r['aet'] = True
        rnd = ROUND_OUT.get(r['round'], r['round'])
        if not rnd and r.get('sub', '').startswith('Group'):
            rnd = 'group'
        if comp in ('ASC',):
            rnd = 'final'
        if r.get('round_fix'):
            rnd = r['round_fix']
        flags = r['flags']
        if 'annulled' in flags:
            rnd += '-annulled'
        if r.get('forfeit'):
            rnd += '-forfeit'
        final.append(dict(comp=comp, season=season, date=d, round=rnd, home=home, home_cc=hcc, away=away,
                          away_cc=acc_, hg=hg, ag=ag, aet=1 if r['aet'] else 0, neutral=neutral, src='rsssf',
                          _id=r['file'] + ':' + str(r['line']) + (':%d' % leg if leg else ''), _ed=r['season'], _how=r['how'],
                          _venue=r.get('venue', ''), _sub=r.get('sub', ''), _pens=r.get('pens')))
    # rows without any date: take the year of the nearest dated row of the same page/competition
    def _fl(f):
        m_ = re.match(r'^(ascup\w+\.txt):(\d+)', f['_id'])
        return (m_.group(1), int(m_.group(2))) if m_ else (None, None)
    dated = collections.defaultdict(list)
    for f in final:
        fl, ln = _fl(f)
        if fl and f['date'] and f['date'][0]:
            dated[(fl, f['comp'])].append((ln, f['date'][0]))
    for f in final:
        if f['date'] and f['date'][0]:
            continue
        fl, ln = _fl(f)
        cand = dated.get((fl, f['comp']), [])
        if cand:
            yr = min(cand, key=lambda x: (abs(x[0] - ln), -x[0]))[1]
            f['date'] = [yr, f['date'][1] if f['date'] else None, f['date'][2] if f['date'] else None]
            f['_datesrc'] = 'year-nearest'
    for e in extra:
        e = dict(e)
        e.setdefault('_id', 'extra')
        e.setdefault('_ed', e['season'])
        final.append(e)
    # A3 Champions Cup and Pan-Pacific Championship: Wikipedia boxes (A3 scores checked against RSSSF pages)
    A3_HOST = {'2003': 'JPN', '2004': 'CHN', '2005': 'KOR', '2006': 'JPN', '2007': 'CHN'}
    PPC_DATES = man.get('ppc_dates', {})
    for ek, e in sorted(wiki.items()):
        comp, yr = ek.split('|')
        if comp not in ('A3', 'PPC'):
            continue
        for i, b in enumerate(e['boxes']):
            if not b['score']:
                continue
            host = A3_HOST.get(yr) if comp == 'A3' else ('USA' if 'California' in b['stadium'] else '')
            home, hcc, away, acc_, hg, ag = b['t1'], b['c1'], b['t2'], b['c2'], b['score'][0], b['score'][1]
            neutral = 1
            if host and acc_ == host and hcc != host:
                home, hcc, away, acc_, hg, ag = away, acc_, home, hcc, ag, hg
            if host and hcc == host:
                neutral = 0
            d = b['date'] or PPC_DATES.get('%s|%s|%s' % (yr, b['t1'], b['t2']))
            rnd = 'group' if comp == 'A3' else PPC_DATES.get('%s|%s|%s|round' % (yr, b['t1'], b['t2']), '')
            final.append(dict(comp=comp, season=int(yr), date=d, round=rnd, home=home, home_cc=hcc, away=away,
                              away_cc=acc_, hg=hg, ag=ag, aet=1 if b['aet'] else 0, neutral=neutral,
                              src='rsssf' if comp == 'A3' else 'wikipedia', _id='wiki:%s:%d' % (ek, i), _ed=int(yr)))

    # date completion from wikipedia boxes (same edition, same countries & score)
    for f in final:
        d = f['date']
        if d and len(d) == 3 and all(d):
            continue
        ek = '%s|%s' % (f['comp'], f['season'])
        cands = [b for b in wboxes.get(ek, []) if b['date'] and all(b['date']) and
                 ({b['c1'], b['c2']} == {f['home_cc'], f['away_cc']}) and
                 ((b['c1'] == f['home_cc'] and b['score'] == [f['hg'], f['ag']]) or
                  (b['c2'] == f['home_cc'] and b['score'] == [f['ag'], f['hg']]))]
        if d and d[1]:
            cands = [b for b in cands if b['date'][1] == d[1]]
        if len(cands) == 1:
            f['date'] = cands[0]['date']
            f['_datesrc'] = 'wiki'

    # season = end year of the competition: latest match year in the edition (calendar editions: that year)
    ed_max = collections.defaultdict(int)
    for f in final:
        if f['date'] and f['date'][0]:
            ed_max[(f['comp'], f['season'])] = max(ed_max[(f['comp'], f['season'])], f['date'][0])
    for f in final:
        k = '%s|%s' % (f['comp'], f['season'])
        if k in season_fix:
            f['season'] = season_fix[k]
        elif f['comp'] in ('ACC', 'ACW', 'ASC') and ed_max.get((f['comp'], f['season'])):
            f['season'] = ed_max[(f['comp'], f['season'])]

    keep = [f for f in final if f['home_cc'] != f['away_cc']]
    keep.sort(key=lambda f: (f['comp'] != 'ACC', ['ACC', 'ACW', 'ASC', 'ACL', 'A3', 'PPC', 'AFCC'].index(f['comp']),
                             f['season'], fmt_date(f['date']) or '9999', f['_id']))
    cols = ['comp', 'season', 'date', 'round', 'home', 'home_cc', 'away', 'away_cc', 'hg', 'ag', 'aet', 'neutral', 'src']
    with open(outp, 'w', newline='', encoding='utf-8') as fo:
        w = csv.writer(fo)
        w.writerow(cols)
        for f in keep:
            w.writerow([f['comp'], f['season'], fmt_date(f['date']), f['round'], f['home'], f['home_cc'], f['away'],
                        f['away_cc'], f['hg'], f['ag'], f['aet'], f['neutral'], f['src']])
    print('rows', len(final), 'kept', len(keep))
    if diag:
        os.makedirs(diag, exist_ok=True)
        with open(os.path.join(diag, 'unresolved.txt'), 'w') as fo:
            for k, v in sorted(unresolved.items(), key=lambda x: (x[0][0], x[0][1])):
                fo.write('%s|%s|%s\t%d\n' % (k[0], k[1], k[2], v))
        with open(os.path.join(diag, 'log.txt'), 'w') as fo:
            for l in log:
                fo.write('\t'.join(map(str, l)) + '\n')
        with open(os.path.join(diag, 'all_rows.tsv'), 'w') as fo:
            for f in final:
                fo.write('\t'.join(str(f.get(k, '')) for k in ['_id'] + cols + ['_how', '_venue', '_sub', '_pens', '_datesrc', '_ed']) + '\n')
        # team -> code listing
        tc = collections.defaultdict(collections.Counter)
        for f in final:
            tc[f['home']][f['home_cc'] + ':' + str(f.get('_how', ['x', 'x'])[0])] += 1
            tc[f['away']][f['away_cc'] + ':' + str(f.get('_how', ['x', 'x'])[1])] += 1
        with open(os.path.join(diag, 'teams.tsv'), 'w') as fo:
            for t in sorted(tc):
                fo.write('%s\t%s\n' % (t, dict(tc[t])))


if __name__ == '__main__':
    main()
