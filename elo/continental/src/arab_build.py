#!/usr/bin/env python3
"""Build elo/continental/arab.csv from arab_parse.py output.

Usage: python3 -I arab_build.py <arab_raw.json> <arab_manual.json> <out_csv> [<review_txt>]
- Team country: two-leg lines carry RSSSF country codes; otherwise the page's
  group tables ("[Saudi Arabia]") and names seen with codes on the same page,
  matched by name tokens; leftovers from arab_manual.json 'teams'
  ("page|name" or "page:line|name" or plain "name" -> FIFA code).
- Venue: "(in City)" note, two-leg footnotes ("1st leg in X", "both legs in X"),
  a city in the stage headers above the match, else home ground for two-legged
  ties / dated home-and-away group matches. arab_manual.json 'venue' overrides
  by "page" or "page:line" (FIFA code, or "home"). Team playing in its own
  country becomes the home side (neutral=0); otherwise neutral=1.
- Only matches between clubs of different countries are written.
- arab_manual.json 'skip' ("page:line") drops rows (annulled, abandoned, awarded,
  duplicates); 'fix' ("page:line" -> {field: value}) edits a parsed row.
"""
import csv, json, re, sys, unicodedata
from collections import Counter

COUNTRY = {'saudi arabia': 'KSA', 'iraq': 'IRQ', 'lebanon': 'LIB', 'algeria': 'ALG', 'bahrain': 'BHR',
           'morocco': 'MAR', 'kuwait': 'KUW', 'syria': 'SYR', 'tunisia': 'TUN', 'egypt': 'EGY',
           'palestine': 'PLE', 'qatar': 'QAT', 'oman': 'OMA', 'sudan': 'SDN', 'uae': 'UAE', 'jordan': 'JOR',
           'somalia': 'SOM', 'yemen': 'YEM', 'libya': 'LBY', 'mauritania': 'MTN', 'djibouti': 'DJI',
           'comoros': 'COM', 'united arab emirates': 'UAE'}
CODE3 = {'Syr': 'SYR', 'Sau': 'KSA', 'Irq': 'IRQ', 'Kuw': 'KUW', 'Leb': 'LIB', 'Jor': 'JOR', 'Bah': 'BHR',
         'Oma': 'OMA', 'Omn': 'OMA', 'Yem': 'YEM', 'Tun': 'TUN', 'Lby': 'LBY', 'Mtn': 'MTN', 'Mau': 'MTN',
         'Egy': 'EGY', 'Sud': 'SDN', 'Mor': 'MAR', 'Alg': 'ALG', 'Pal': 'PLE', 'Qat': 'QAT', 'UAE': 'UAE',
         'Com': 'COM', 'Dji': 'DJI', 'Som': 'SOM'}
PCODE = {'KSA': 'KSA', 'SUD': 'SDN', 'EGY': 'EGY', 'QAT': 'QAT', 'KUW': 'KUW', 'UAE': 'UAE', 'BAH': 'BHR',
         'LIB': 'LBY', 'LEB': 'LIB', 'JOR': 'JOR', 'PAL': 'PLE', 'SYR': 'SYR', 'ALG': 'ALG', 'MOR': 'MAR',
         'TUN': 'TUN', 'IRQ': 'IRQ', 'YEM': 'YEM', 'OMA': 'OMA', 'MTN': 'MTN', 'MAU': 'MTN', 'SOM': 'SOM'}
CITY = {'Abha': 'KSA', 'Aden': 'YEM', 'Amman': 'JOR', 'Bagdad': 'IRQ', 'Baghdad': 'IRQ', 'Beirut': 'LIB',
        'Cairo': 'EGY', 'Casablanca': 'MAR', 'Damascus': 'SYR', 'Dammam': 'KSA', 'Doha': 'QAT', 'Dubai': 'UAE',
        'Ibb': 'YEM', 'Ismailia': 'EGY', 'Jeddah': 'KSA', 'Jiddah': 'KSA', 'Jerusalem': 'PLE', 'Kairouan': 'TUN',
        'Kuwait': 'KUW', 'Kuwait City': 'KUW', 'Latakia': 'SYR', 'Marrakesh': 'MAR', 'Marrakech': 'MAR',
        'Mehalla': 'EGY', 'Moroni': 'COM', 'Omdurman': 'SDN', 'Port Said': 'EGY', 'Rass': 'KSA', 'Riyadh': 'KSA',
        'Sfax': 'TUN', 'Sharjah': 'UAE', 'Sousse': 'TUN', 'Tunis': 'TUN', 'Sana': 'YEM', "Sana'a": 'YEM',
        'Khartoum': 'SDN', 'Nouakchott': 'MTN', 'Benghazi': 'LBY', 'Aleppo': 'SYR', 'Manama': 'BHR',
        'Tripoli': 'LBY', 'Algiers': 'ALG', 'Alger': 'ALG', 'Taif': 'KSA', 'Alexandria': 'EGY', 'Rabat': 'MAR',
        'Fes': 'MAR', 'Fès': 'MAR', 'Muscat': 'OMA', 'Abu Dhabi': 'UAE', 'Al Ain': 'UAE', 'Sousse': 'TUN',
        'Mecca': 'KSA', 'Medina': 'KSA', 'Ajman': 'UAE', 'Irbid': 'JOR', 'Zarqa': 'JOR', 'Homs': 'SYR'}
for k, v in COUNTRY.items():
    CITY[k.title() if k != 'uae' else 'UAE'] = v
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}


def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def toks(name):
    s = strip_acc(name).lower().replace("'", '').replace('.', ' ')
    s = re.sub(r'[\(\)\[\],/\-\u2010]', ' ', s)
    return [t for t in s.split() if t not in ('al', 'el', 'club', 'sc', 'fc', 'de', 'du', 'ac', 'the')]


def match(short, full):
    st, ft = toks(short), toks(full)
    if not st:
        return False
    used = set()
    for t in st:
        ok = False
        for i, f in enumerate(ft):
            if i not in used and f.startswith(t):
                used.add(i)
                ok = True
                break
        if not ok:
            return False
    return True


CITIES_ONLY = None


def city_in(text):
    """venue city in the stage headers above a match (latest header first).
    Returns (pos, FIFA code, city) or None."""
    global CITIES_ONLY
    if CITIES_ONLY is None:
        CITIES_ONLY = {k for k in CITY if k.lower() not in COUNTRY and k != 'UAE'}
    segs = text.split(' | ')
    for i in range(len(segs) - 1, -1, -1):
        sg = re.sub(r'(?i)ref(?:eree)?s?:[^;\]|]*', '', segs[i])
        weak_ok = not re.search(r'(?i)qualified|withdrew|representatives|hosts|holders|participants|enter', sg)
        found = []
        hdr = re.match(r'(?i)(zone|final|semi|third|group|round|first|second|stage|preliminary|quarter)', sg)
        pats = [(r'(?i:\bin|\bat) ([A-Z][\w\'\-]+(?: [A-Z]\w+)?)', False),
                (r'(?i:both (?:legs|matches))(?: (?:in|at))? ([A-Z][\w\'\-]+)', False),
                (r'^([A-Z][\w\'\-]+(?: [A-Z]\w+)?), ', False),
                (r'\(([A-Z][\w\'\-]+(?: [A-Z]\w+)?)(?:,|\))', True),
                (r'at [^,|]*, ([A-Z]\w+)', True), (r', ([A-Z][\w\'\-]+)[\])]', True)]
        for p, weak in pats:
            if weak and not weak_ok:
                continue
            for m in re.finditer(p, sg):
                c = m.group(1)
                for cand in (c, c.split()[0]):
                    if cand in CITY and (not weak or cand in CITIES_ONLY or (p.startswith(r'\(') and hdr)):
                        found.append((m.start(), CITY[cand], cand))
                        break
        if found:
            return (i,) + min(found)[1:]
    return None


def main():
    raw, man = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    rows, pages = raw['rows'], raw['pages']
    mteams, mven, skip, fix, pmeta = man['teams'], man.get('venue', {}), set(man.get('skip', [])), man.get('fix', {}), man['pages']
    # candidates per page
    cands = {}
    for p, v in pages.items():
        c = []
        for n, ct in v['tables'].items():
            cc = COUNTRY.get(re.sub(r'\s*\(.*', '', ct).split(',')[-1].strip().lower())
            if cc:
                c.append((n, cc))
                mc = re.search(r'\(([^)]+)\)', ct)
                if mc:
                    c.append((n + ' (' + mc.group(1) + ')', cc))
        cands[p] = c
    for r in rows:
        if r['fmt'] == 'C':
            cands[r['page']].append((r['home'], CODE3[r['codes'][0]]))
        for n in (r.get('home'), r.get('away')):
            m = re.search(r'^(.*?)\s*\(([A-Z]{3})\)\s*$', n or '')
            if m and m.group(2) in PCODE:
                cands[r['page']].append((m.group(1), PCODE[m.group(2)]))
    for k, v in mteams.items():
        if '|' in k and ':' not in k.split('|')[0]:
            p, n = k.split('|', 1)
            cands.setdefault(p, []).append((n, v))

    def resolve(page, line, name, ctx=None):
        m = re.search(r'\(([A-Z]{3})\)\s*$', name)
        if m and m.group(1) in PCODE:
            return PCODE[m.group(1)]
        for k in ('%s:%d|%s' % (page, line, name), '%s|%s' % (page, name), name):
            if k in mteams:
                return mteams[k]
        if ctx is not None:  # names in the nearest group table of the same section first
            keys = sorted((k for k in pages[page]['stabs'] if k.startswith(ctx)), key=len)
            if keys:
                st = [(n, ct) for n, ct in pages[page]['stabs'][keys[0]] if match(name, n) or match(n, name)]
                if len(st) == 1:
                    cc = COUNTRY.get(re.sub(r'\s*\(.*', '', st[0][1]).split(',')[-1].strip().lower())
                    if cc:
                        return cc
                    if st[0][0] != name:
                        c = resolve(page, line, st[0][0])
                        if c:
                            return c
        exact = {cc for n, cc in cands.get(page, []) if strip_acc(n).lower() == strip_acc(name).lower()}
        if len(exact) == 1:
            return exact.pop()
        hit = {cc for n, cc in cands.get(page, []) if match(name, n)}
        if len(hit) == 1:
            return hit.pop()
        return None

    out, review, unres = [], [], Counter()
    for r in rows:
        key = '%s:%d' % (r['page'], r['line'])
        if r['fmt'] == 'UNPARSED':
            continue
        if re.search(r'(?i)annulled|abandoned|awarded|not played|n/p', r.get('note', '')) and key not in man.get('keep', []):
            review.append('SKIPPED %s %s' % (key, r['raw'][:100]))
            continue
        if key in skip or '%s:%d:%d' % (r['page'], r['line'], r['leg']) in skip:
            continue
        r = dict(r, **fix.get(key, {}), **fix.get('%s:%d:%d' % (r['page'], r['line'], r['leg']), {}))
        if r['fmt'] == 'D' and 'home' not in r:
            t = r['teams']
            for hy in ('Hussein-Dey', 'Tizi-Ouzou', 'Bou-'):
                t = t.replace(hy, hy.replace('-', '\u2010'))
            splits = []
            for i, ch in enumerate(t):
                if ch == '-':
                    a, b = t[:i].strip(), t[i + 1:].strip()
                    if re.search(r'(^|[\s-])(Al|El|Ghazl)$', a) or not b[:1].isupper():
                        continue
                    ca, cb = resolve(r['page'], r['line'], a, r['ctx']), resolve(r['page'], r['line'], b, r['ctx'])
                    if ca and cb:
                        splits.append((a, b))
            if len(splits) != 1:
                unres['%s|%s' % (r['page'], t)] += 1
                review.append('SPLIT? %s %s %s' % (key, t, splits))
                continue
            r['home'], r['away'] = (x.replace('\u2010', '-') for x in splits[0])
        if r['fmt'] == 'C':
            hc, ac = CODE3[r['codes'][0]], CODE3[r['codes'][1]]
        else:
            hc, ac = resolve(r['page'], r['line'], r['home'], r['ctx']), resolve(r['page'], r['line'], r['away'], r['ctx'])
        if not hc or not ac:
            for n, c in ((r['home'], hc), (r['away'], ac)):
                if not c:
                    unres['%s|%s' % (r['page'], n)] += 1
            review.append('TEAM? %s %s - %s' % (key, r['home'], r['away']))
            continue
        meta = pmeta[r['page']]
        # venue
        vsrc, vc = '', None
        note = r.get('note', '')
        m = re.search(r'\(in ([^)]+)\)|\[in ([^\]]+)\]', note)
        if m:
            c = city_in('in ' + (m.group(1) or m.group(2)))
            if c:
                vc, vsrc = c[1], 'note:' + c[2]
        if not vc and r['fmt'] == 'C' and r.get('foot'):
            ft = [t for ln, t in pages[r['page']]['foot'].get(r['foot'], []) if ln > r['line']]
            if ft:
                ft = ft[0]
                legw = '1st leg' if r['leg'] == 1 else '2nd leg'
                m = re.search(legw + r'[^,]*? in ([A-Z][\w\'\- ]+?)(?:\s*\(|,|$)', ft) or re.search(r'both legs in ([A-Z]\w+)', ft)
                if m:
                    c = city_in('in ' + m.group(1))
                    if c:
                        vc, vsrc = c[1], 'foot:' + c[2]
                md = re.search(legw + r' ((?:' + '|'.join(x.title() for x in MON) + r')\w* \d{1,2})', ft)
                if md and not r.get('date'):
                    r['date'] = md.group(1)
        if r['fmt'] == 'C' and not r.get('date'):  # leg dates from the round header
            mons = '|'.join(x.title() for x in MON)
            m = re.search(r'\b((?:' + mons + r')\w*)\.? (\d{1,2})(?: and|,| &|-) ?(?:((?:' + mons + r')\w*)\.? )?(\d{1,2})\b(?!,? \d{4})', r['sec'])
            if m and r['leg'] in (1, 2):
                r['date'] = '%s %s' % (m.group(1)[:3], m.group(2)) if r['leg'] == 1 else \
                    '%s %s' % ((m.group(3) or m.group(1))[:3], m.group(4))
            else:
                m = re.search(r'\b((?:' + mons + r')\w*)\.? (\d{1,2})\b', r['sec'])
                if m and r['leg'] == 0:
                    r['date'] = '%s %s' % (m.group(1)[:3], m.group(2))
        if not vc:
            c = city_in(r['sec'] if r['fmt'] == 'C' else r['ctx'])
            m = re.search(r'(?i)all matches (?:in|at) ([A-Z][\w\']+)', r['ctx'])
            if not c and m and m.group(1) in CITY:
                c = (0, CITY[m.group(1)], m.group(1))
            if c:
                vc, vsrc = c[1], 'ctx:' + c[2]
        src = 'rsssf'
        zone = (r['ctx'].split(' | ') + [''])[0]
        for k in (key + ':%d' % r['leg'], key, r['page'] + '|' + r['sec'], r['page'] + '|' + zone, r['page']):
            if k in mven:
                vc, vsrc = mven[k], 'manual'
                if vc.endswith('@wiki'):
                    vc, src = vc[:-5], 'rsssf+wikipedia'
                break
        if vc == 'home' or (not vc and (r['fmt'] in ('C', 'D') or r['leg'] in (1, 2))):
            vc, vsrc = hc, vsrc or 'home'
        if not vc:
            review.append('VENUE? %s %s' % (key, r['ctx'][:150]))
        if not vc or vc == 'neutral':
            vc, vsrc = 'UNK', vsrc or 'unknown'
        h, a, hg, ag = r['home'], r['away'], r['hg'], r['ag']
        neutral = 0
        if vc == ac and vc != hc:
            h, a, hc, ac, hg, ag = a, h, ac, hc, ag, hg
        elif vc != hc:
            neutral = 1
        # date
        y1, y2 = meta['years'] if isinstance(meta['years'], list) else (meta['years'], meta['years'])
        d = (r.get('date') or r.get('hdate') or '').strip()
        date = None
        m = re.match(r'^(\d{1,2})-\s?(\d{1,2})(?:-(\d{2,4}))?$', d) or re.match(r'^(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?$', d)
        if m:
            dd, mm, yy = int(m.group(1)), int(m.group(2)), m.group(3)
        else:
            m = re.match(r'^([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})$', d) or re.match(r'^(\d{1,2})\s+([A-Z][a-z]{2})', d)
            if m:
                a1, a2 = m.group(1), m.group(2)
                mm, dd = (MON[a1.lower()], int(a2)) if a1.isalpha() else (MON[a2.lower()], int(a1))
                yy = None
            else:
                mm = None
        if mm:
            if yy:
                yr = int(yy) + (1900 if len(yy) == 2 and int(yy) > 50 else 2000 if len(yy) == 2 else 0)
            else:
                yr = y1 if mm >= meta.get('split', 7) else y2
            date = '%d-%02d-%02d' % (yr, mm, dd)
        else:
            yrs = re.findall(r'\b(19[89]\d|20[01]\d)\b', ' | '.join(
                sg for sg in r['ctx'].split(' | ') if not re.search(r'(?i)winners|runners|holders|qualified|champions', sg)))
            date = yrs[-1] if yrs else str(meta.get('year', y2))
        for k in (key + ':%d' % r['leg'], key):
            if k in man.get('dates', {}):
                date = man['dates'][k]
        aet = 1 if re.search(r'(?i)\baet\b|a\.e\.t|extra time|asdet|golden goal|sudden death', note) else 0
        if r['fmt'] == 'C' and r['leg'] == 1:
            aet = 0  # an "aet" on a two-leg line belongs to the second leg
        rnd = r.get('round') or rlabel(r)
        if hc == ac:
            continue
        h, a = clean(h), clean(a)
        out.append(dict(comp=r['comp'], season=meta['season'], date=date, round=rnd, home=h, home_cc=hc, away=a,
                        away_cc=ac, hg=hg, ag=ag, aet=aet, neutral=neutral, src=src,
                        _k=key, _v=vsrc, _raw=r['raw'][:90]))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(sys.argv[3], 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(sorted(out, key=lambda x: (x['comp'], x['season'], x['date'][:10], x['_k'])))
    if len(sys.argv) > 4:
        with open(sys.argv[4], 'w', encoding='utf-8') as f:
            for x in review:
                f.write(x + '\n')
            f.write('\n# unresolved names\n')
            for k, v in sorted(unres.items()):
                f.write('%s\t%d\n' % (k, v))
            f.write('\n# rows\n')
            for x in out:
                f.write('%s %s %s %s|%s %s %d-%d %s|%s n%d aet%d v=%s  <<%s>>\n' % (
                    x['_k'], x['comp'], x['date'], x['round'], x['home'], x['home_cc'], x['hg'], x['ag'], x['away'],
                    x['away_cc'], x['neutral'], x['aet'], x['_v'], x['_raw']))
    print(len(out), 'rows;', len(review), 'review items;', len(unres), 'unresolved names')
    print(Counter((x['comp'], x['season']) for x in out))


def clean(n):
    n = re.sub(r'\s*\([A-Z]{3}\)\s*$', '', n).strip().strip('"').strip()
    return re.sub(r'\s+', ' ', n)


def rlabel(r):
    if re.match(r'(?i)(zone|prelim|qualif|.*section)', r['ctx']):
        return 'Q'
    segs = [r['sec']] + list(reversed(r['ctx'].split(' | ')))
    for sg in segs:
        sg = sg.lower().strip()
        for lab, pat in (('3P', r'^(third|3rd) place'), ('F', r'^finals?\b(?! (stage|tournament|round|group))'),
                         ('SF', r'^semi'), ('QF', r'^quarter-?finals?\b(?! group)')):
            if re.search(pat, sg):
                return lab
        if re.search(r'^(zone|prelim|qualif|first round|.*section|gcc|qualification round)', sg):
            return 'Q'
        if re.search(r'^(group|round \d|final (stage|tournament)|second round|quarter-?final group|first stage)', sg):
            return 'GS'
    return 'GS'


if __name__ == '__main__':
    main()
