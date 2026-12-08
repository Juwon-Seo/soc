#!/usr/bin/env python3
"""Build elo/continental/caf.csv (CAF club cups, cross-border games only) from caf_parse_rsssf.py output.

usage: python3 -I caf_build.py <parsed.json> <afsup.txt> <out.csv> [--wiki wikicheck.json] [--report]

- country: RSSSF nation column of the tie lines (RS -> FIFA codes below); group-stage lines take the
  country of the same club's tie lines (same page first), then caf_countries.json (manual).
- legs: two-leg lines 'T1 c1 T2 c2  L1  L2  AGG [pens]' (scores from T1's view, T1 at home in leg 1);
  a 4th score / '[a-b]' is a play-off.  Legs given as w/o, o/w, awd, abd, n/p or '-' are not games.
- footnotes that say a played leg was abandoned / awarded / forfeited: decided in caf_manual.json
  ('drop' a leg, or keep it); unreviewed flagged ties make the script stop (--report lists them).
- venue: 'in <place>' in footnotes / group lines, venue lines of single-match finals -> caf_places.json;
  venue in the away club's country -> home/away swapped; in a third country -> neutral=1.
"""
import sys, re, json, os, csv, collections, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
RS = {'Alg': 'ALG', 'Ang': 'ANG', 'BFa': 'BFA', 'BuF': 'BFA', 'Buf': 'BFA', 'UpV': 'BFA', 'Bdi': 'BDI', 'Bur': 'BDI',
      'Ben': 'BEN', 'Dah': 'BEN', 'Bot': 'BOT', 'CAf': 'CTA', 'Car': 'CTA', 'CVI': 'CPV', 'CVe': 'CPV',
      'Cam': 'CMR', 'Cmr': 'CMR', 'Cha': 'CHA', 'Chd': 'CHA', 'Tch': 'CHA', 'CoB': 'CGO', 'CoK': 'COD',
      'CoD': 'COD', 'Zai': 'COD', 'Com': 'COM', 'Dji': 'DJI', 'Egy': 'EGY', 'EqG': 'EQG', 'Eri': 'ERI',
      'Eth': 'ETH', 'GBi': 'GNB', 'Gab': 'GAB', 'Gam': 'GAM', 'Gha': 'GHA', 'Gui': 'GUI', 'IvC': 'CIV',
      'Ivc': 'CIV', 'Ken': 'KEN', 'Lbr': 'LBR', 'Lby': 'LBY', 'Les': 'LES', 'Mad': 'MAD', 'Mli': 'MLI',
      'Mlw': 'MWI', 'Mwi': 'MWI', 'Mor': 'MAR', 'Moz': 'MOZ', 'Mtn': 'MTN', 'Mts': 'MRI', 'Nam': 'NAM',
      'Nga': 'NGA', 'Ngr': 'NIG', 'Nig': 'NIG', 'Reu': 'REU', 'Rsa': 'RSA', 'SAf': 'RSA', 'Rua': 'RWA',
      'Rwa': 'RWA', 'SLe': 'SLE', 'SSu': 'SSD', 'STP': 'STP', 'Sen': 'SEN', 'Sey': 'SEY', 'Som': 'SOM',
      'Sud': 'SUD', 'Swa': 'SWZ', 'Swz': 'SWZ', 'Tan': 'TAN', 'Tgo': 'TOG', 'Tog': 'TOG', 'Tun': 'TUN',
      'Uga': 'UGA', 'Zam': 'ZAM', 'Zan': 'ZAN', 'Zim': 'ZIM'}
# 'Lib' is used both for Liberia (1960s) and Libya (2011): decided per club in caf_countries.json
COMP_RANGE = {'CAFCL': (1964, 2016), 'CAFCW': (1975, 2003), 'CAFCUP': (1992, 2003), 'CAFCC': (2004, 2016),
              'CAFSC': (1993, 2016)}
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MONRE = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?'
BAD_KW = re.compile(r'abandon|\babd\b|walked off|refused to (continue|play)|left the (field|pitch)|left in the|'
                    r'withdrew (during|after \d+ min)|award|forfeit|annul|not played|did not show|disqualif|'
                    r'stopped|interrupted|replayed|also reported|originally|other sources', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def strip_par(s):
    return re.sub(r'\s*\([^)]*\)', '', s).strip()


def load(p):
    return json.load(open(os.path.join(HERE, p)))


PLACES = {k: v for k, v in load('caf_places.json').items() if not k.startswith('_')}
PLACE_RE = re.compile(r'(?<![\w\'-])(' + '|'.join(sorted((re.escape(k) for k in PLACES), key=len, reverse=True)) + r')(?![\w\'])')
MANUAL = load('caf_manual.json')
CTRY = load('caf_countries.json')


def places_in(txt, need_in=True):
    """country codes of places in text ('in X' only when need_in)."""
    out = []
    if need_in:
        for m in re.finditer(r'\b(?:in|at)\s+(?:the\s+)?([A-Z][^,;()]*)', txt):
            if re.search(r'(unrest|war|crisis|riots?|situation|suspension|violence|registered|player|club|match between \S+ and \S+)\s*$', txt[:m.start()], re.I):
                continue
            pm = PLACE_RE.match(m.group(1))
            if pm: out.append(PLACES[pm.group(1)])
    else:
        for pm in PLACE_RE.finditer(txt): out.append(PLACES[pm.group(1)])
    return out


def leg_info(foot):
    """footnote text -> {'1': {'date':(m,d,y), 'cc':code}, '2':..., 'po':..., 'both':..., 'any':...}"""
    info = collections.defaultdict(dict)
    parts = re.split(r'(?=\b(?:1st|2nd|first|second) leg\b)|(?=\bplay-?off\b)|(?=\bboth legs\b)|(?=\bplayed as one leg\b)', foot, flags=re.I)
    for p in parts:
        lp = p.lower()
        if re.match(r'(1st|first) leg', lp): k = '1'
        elif re.match(r'(2nd|second) leg', lp): k = '2'
        elif re.match(r'play-?off', lp): k = 'po'
        elif re.match(r'both legs', lp): k = 'both'
        elif re.match(r'played as one leg', lp): k = 'single'
        else: k = 'any'
        # date directly after 'Nth leg [on]'
        dm = re.match(r'(?:\S+\s+leg|play-?off(?:\s+in\s+[A-Z][\w\'\- ]*?)?)\s+(?:on\s+|was\s+)?(' + MONRE + r')\s*(\d{1,2})(?!\d)(?:\s*,\s*(\d{4}))?', p, re.I)
        if dm and not re.search(r'originally|postponed', p[:dm.end()], re.I):
            info[k]['date'] = (MON[dm.group(1)[:3].lower()], int(dm.group(2)), int(dm.group(3)) if dm.group(3) else None)
        cc = places_in(p)
        if cc: info[k]['cc'] = cc[0]
    return info


class YearCtx:
    def __init__(self, season):
        self.y = season; self.last = None

    def fix(self, m, explicit=None):
        if explicit:
            self.y = explicit; self.last = m; return explicit
        if self.last is not None and m < self.last - 4:
            self.y += 1
        if self.last is None or m >= self.last or m < self.last - 4:
            self.last = m
        return self.y


def fmt_date(y, m, d):
    if m and d: return '%04d-%02d-%02d' % (y, m, d)
    return '%04d' % y


def main():
    parsed, afsup, out_csv = sys.argv[1], sys.argv[2], sys.argv[3]
    report = '--report' in sys.argv
    wiki = None
    if '--wiki' in sys.argv:
        wiki = json.load(open(sys.argv[sys.argv.index('--wiki') + 1]))
    d = json.load(open(parsed))
    blocks = d['blocks']

    # club -> country from tie lines
    byfile = collections.defaultdict(dict)
    bystrip = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    glob = collections.defaultdict(collections.Counter)
    for b in blocks:
        for t in b['ties']:
            for nm, c in ((t['t1'], t['c1']), (t['t2'], t['c2'])):
                if not nm or (c not in RS and c != 'Lib'): continue
                cc = CTRY['tie_fix'].get('%s|%s' % (b['file'], nm)) or (CTRY['lib'].get(nm) if c == 'Lib' else RS[c])
                byfile[b['file']][norm(nm)] = cc
                bystrip[b['file']][norm(strip_par(nm))][cc] += 1
                glob[norm(nm)][cc] += 1

    def tie_cc(name, code, fn):
        if '%s|%s' % (fn, name) in CTRY['tie_fix']: return CTRY['tie_fix']['%s|%s' % (fn, name)]
        if code == 'Lib':
            return CTRY['lib'].get(name) or sys.exit('Lib code: ' + name)
        return RS.get(code)

    unknown = []

    def group_cc(name, fn):
        man = CTRY['clubs'].get(name)
        if man: return man
        if norm(name) in byfile[fn]: return byfile[fn][norm(name)]
        pm = re.search(r'\(([^)]*)\)', name)
        if pm and pm.group(1).strip() in PLACES: return PLACES[pm.group(1).strip()]
        st = bystrip[fn].get(norm(strip_par(name)))
        if st and len(st) == 1: return next(iter(st))
        if st and len(st) > 1:
            unknown.append((fn, 'AMBIG ' + name)); return None
        if norm(name) in glob and len(glob[norm(name)]) == 1: return next(iter(glob[norm(name)]))
        # same page: unique prefix match
        cands = {v for k, v in byfile[fn].items() if norm(strip_par(name)) and (k.startswith(norm(strip_par(name)) + ' ') or norm(strip_par(name)).startswith(k + ' '))}
        if len(cands) == 1: return cands.pop()
        unknown.append((fn, name)); return None

    # super cup aet from afsup page
    sup_aet = {}
    for l in open(afsup, encoding='utf-8', errors='replace'):
        m = re.match(r'^(\d{4})\s+.*\[(.*)\]', l)
        if m: sup_aet[int(m.group(1))] = 'aet' in m.group(2)

    rows = []
    flagged = []
    used_manual = set()
    ctx = {}
    sys.path.insert(0, HERE)
    from caf_parse_rsssf import split_pair  # noqa

    for b in blocks:
        comp, season, fn = b['comp'], b['season'], b['file']
        key = (fn, comp)
        if key not in ctx: ctx[key] = YearCtx(season)
        yc = ctx[key]
        rnd = b['round'] if b['round'] != '?' else 'r1'
        hd = b['hdates']
        blockplaces = []
        for v in b['venue'] + [b['hinner']]:
            blockplaces += places_in(v, need_in=False)
        hyear = None
        m = re.search(r'\b(19[6-9]\d|20[0-2]\d)\b', b['hinner'] + ' ' + ' '.join(b['venue']))
        if m: hyear = int(m.group(1))

        # ---------- knockout ties ----------
        for t in b['ties']:
            if not t['t2'] or t['t2'].lower().startswith(('bye', '[unknown')) or 'representatives' in t['t1'] + t['t2']:
                continue
            r = t['r']
            c1, c2 = tie_cc(t['t1'], t['c1'], fn), tie_cc(t['t2'], t['c2'], fn)
            letters = r['letters']
            foot = ' | '.join(b['foot'][x] for x in dict.fromkeys(letters) if x in b['foot'])
            mkey = '%s:%d' % (fn, t['line'])
            man = MANUAL.get(mkey)
            if man: used_manual.add(mkey)
            info = leg_info(foot)
            hd = t.get('hd') or b['hdates']
            if t.get('venue'):
                info['single'].setdefault('cc', (places_in(t['venue'], need_in=False) or [None])[0])
                vd = re.search(r'(\d{1,2})-\s?(\d{1,2})-(\d{4})', t['venue'])
                if vd: info['single']['date'] = (int(vd.group(2)), int(vd.group(1)), int(vd.group(3)))
            legs = []
            if r['L1'] and (r['L2'] or any(s[0] == 'L2' for s in r['special'])):
                legs.append(('1', r['L1']))
                if r['L2']: legs.append(('2', r['L2']))
            elif r['L1'] and r['L2'] is None:
                legs.append(('single', r['L1']))
            elif r['L1'] is None and r['L2'] and any(s[0] == 'L1' for s in r['special']):
                legs.append(('2', r['L2']))
            if r['PO']: legs.append(('po', r['PO']))
            if BAD_KW.search(foot) and not man and legs:
                flagged.append((mkey, t['raw'].strip(), foot))
            drop = set(man.get('drop', [])) if man and isinstance(man.get('drop'), list) else set()
            for leg, (a, bb) in legs:
                if leg in drop or 'all' in drop: continue
                if leg == '2':
                    home, hcc, away, acc, hg, ag = t['t2'], c2, t['t1'], c1, bb, a
                else:
                    home, hcc, away, acc, hg, ag = t['t1'], c1, t['t2'], c2, a, bb
                # date
                dt = None
                li = info.get(leg if leg != 'single' else 'single', {})
                if leg in ('1', '2', 'po') and 'date' in info.get(leg, {}): dt = info[leg]['date']
                elif leg == 'single' and 'date' in info.get('single', {}): dt = info['single']['date']
                elif leg == 'single' and 'date' in info.get('any', {}): dt = info['any']['date']
                if dt is None:
                    idx = {'1': 0, '2': 1, 'single': 0}.get(leg)
                    if idx is not None and idx < len(hd) and hd[idx]: dt = tuple(hd[idx])
                    elif leg == 'single' and len(hd) == 1 and hd[0]: dt = tuple(hd[0])
                if man and leg in man.get('date', {}):
                    dt = tuple(man['date'][leg]) + ((None,) if len(man['date'][leg]) == 2 else ())
                if dt:
                    y = yc.fix(dt[0], dt[2] or (hyear if leg == 'single' else None))
                    if comp == 'CAFSC' and not (dt[2] or hyear): y = season + 1
                    date = fmt_date(y, dt[0], dt[1])
                else:
                    y = (hyear or season + 1) if comp == 'CAFSC' else season
                    date = fmt_date(y, None, None)
                # venue
                vcc = None
                for k in ([leg, 'both'] if leg in ('1', '2') else [leg, 'any', 'single']):
                    if info.get(k, {}).get('cc'): vcc = info[k]['cc']; break
                if leg in ('single', 'po') and vcc is None and blockplaces:
                    vcc = blockplaces[0]
                if man and leg in man.get('venue', {}): vcc = man['venue'][leg]
                neutral = 0
                if vcc:
                    if vcc == hcc: pass
                    elif vcc == acc:
                        home, hcc, away, acc, hg, ag = away, acc, home, hcc, ag, hg
                    else: neutral = 1
                elif leg == 'po':
                    neutral = 1
                aet = 0
                if r['aet'] and leg == legs[-1][0]: aet = 1
                if comp == 'CAFSC' and sup_aet.get(season) and hg == ag: aet = 1
                if man and leg in man.get('aet', {}): aet = man['aet'][leg]
                rr = rnd + ('-playoff' if leg == 'po' else '')
                if man and man.get('round_suffix'): rr += man['round_suffix']
                rows.append({'comp': comp, 'season': season, 'date': date, 'round': rr, 'home': home, 'home_cc': hcc,
                             'away': away, 'away_cc': acc, 'hg': hg, 'ag': ag, 'aet': aet, 'neutral': neutral,
                             'src': 'rsssf', '_file': fn, '_line': t['line'], '_leg': leg})

        # ---------- group lines ----------
        names = b['stand']
        for g in b['gm']:
            mkey = '%s:%d' % (fn, g['line'])
            man = MANUAL.get(mkey)
            if man: used_manual.add(mkey)
            sp = split_pair(g['pair'], names)
            if man and 'teams' in man: ha, aa = man['teams']
            elif sp and sp[0] == 2: ha, aa = sp[3], sp[4]
            elif sp and sp[0] == 1:
                ha, aa = sp[3] or sp[1], sp[4] or sp[2]
            else:
                unknown.append((fn, 'PAIR ' + g['raw'])); continue
            hcc, acc = group_cc(ha, fn), group_cc(aa, fn)
            foot = ' | '.join(b['foot'][x] for x in g['suf'] if x in b['foot'])
            if BAD_KW.search(foot + ' ' + g['tail']) and not man:
                flagged.append((mkey, g['raw'].strip(), foot + ' ' + g['tail']))
            if man and man.get('drop'): continue
            hg, ag = g['hg'], g['ag']
            if g['mon']:
                mm = MON[g['mon'][:3].lower()]
                y = yc.fix(mm, int(g['yr']) if g['yr'] else None)
                date = fmt_date(y, mm, int(g['day']))
            else:
                date = fmt_date(yc.y, None, None)
            vc = places_in(g['tail'] + ' ' + ' | '.join(f for f in foot.split(' | ') if re.match(r'(in|at|play home matches in) ', f)))
            if man and 'venue' in man: vc = [man['venue']]
            neutral = 0
            home, away = ha, aa
            if vc and hcc and acc:
                if vc[0] == hcc: pass
                elif vc[0] == acc: home, away, hcc, acc, hg, ag = aa, ha, acc, hcc, ag, hg
                else: neutral = 1
            rr = rnd if rnd != 'group' or not b['header'].lower().startswith(('semi', 'final')) else rnd
            if man and man.get('round_suffix'): rr += man['round_suffix']
            rows.append({'comp': comp, 'season': season, 'date': date, 'round': rr, 'home': home, 'home_cc': hcc,
                         'away': away, 'away_cc': acc, 'hg': hg, 'ag': ag, 'aet': 0, 'neutral': neutral,
                         'src': 'rsssf', '_file': fn, '_line': g['line'], '_leg': 'group'})

    # super cup: season = year played (Wikipedia naming)
    for r in rows:
        if r['comp'] == 'CAFSC':
            r['season'] = int(r['date'][:4])

    if unknown:
        for u in sorted(set(unknown)): print('UNKNOWN', *u)
    if flagged:
        for f in flagged: print('FLAG', *f, sep='\n   ')
        print(len(flagged), 'flagged ties without a caf_manual.json decision')
        if not report: sys.exit(1)
    unused = set(k for k in MANUAL if not k.startswith('_')) - used_manual
    if unused: print('unused manual keys', sorted(unused))

    # extra matches only in Wikipedia / manual
    for e in MANUAL.get('_extra', []):
        rows.append(dict(e, _file='manual', _line=0, _leg='x'))

    allrows = rows
    out = [r for r in allrows if r['home_cc'] and r['away_cc'] and r['home_cc'] != r['away_cc']
           and COMP_RANGE[r['comp']][0] <= r['season'] <= COMP_RANGE[r['comp']][1]]
    aet_from_wiki = []
    if wiki:
        for r in out:
            k = '%s:%d:%s' % (r['_file'], r['_line'], r['_leg'])
            if wiki.get(k):
                r['src'] = 'rsssf+wikipedia'
                if isinstance(wiki[k], dict) and wiki[k].get('aet') and not r['aet'] and r['_leg'] in ('2', 'single', 'po'):
                    r['aet'] = 1; aet_from_wiki.append(k)
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    order = {'CAFCL': 0, 'CAFCW': 1, 'CAFCUP': 2, 'CAFCC': 3, 'CAFSC': 4}
    out.sort(key=lambda r: (order[r['comp']], r['season'], r['_file'], r['_line'], r['_leg']))
    with open(out_csv, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cols)
        for r in out: w.writerow([r[c] for c in cols])
    json.dump(allrows, open(out_csv + '.debug.json', 'w'), ensure_ascii=False)
    print('all games', len(allrows), 'cross-border written', len(out), 'aet taken from wikipedia', aet_from_wiki)
    if report:
        c = collections.Counter((r['comp'], r['season']) for r in out)
        for k in sorted(c, key=lambda k: (order[k[0]], k[1])): print('COUNT', k[0], k[1], c[k])


if __name__ == '__main__':
    main()
