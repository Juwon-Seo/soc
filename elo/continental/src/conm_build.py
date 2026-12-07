#!/usr/bin/env python3
"""Build elo/continental/conmebol_other.csv.

Usage: python3 -I conm_build.py <txt_dir> <rows.json> <out.csv>

rows.json comes from conm_parse_rsssf.py (SUD, CON, SUP, MER, MNO).
REC, ICC, CWC and INT (Copa Interamericana) rows are typed in from the RSSSF
pages in conm_manual.py (few matches, many page formats).
Only matches between clubs of different countries are written.
"""
import csv, json, os, re, sys, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conm_manual  # noqa: E402

MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
CODEMAP = {'ARG': 'ARG', 'BRA': 'BRA', 'URU': 'URU', 'PAR': 'PAR', 'CHI': 'CHI', 'COL': 'COL',
           'PER': 'PER', 'ECU': 'ECU', 'VEN': 'VEN', 'BOL': 'BOL', 'MEX': 'MEX', 'USA': 'USA',
           'HON': 'HON', 'CRI': 'CRC', 'CRC': 'CRC', 'GUA': 'GUA', 'SLV': 'SLV'}

# names in group pages (no country code on the page) -> country, by competition
COMP_NAMES = {
    'MER': {'Nacional': 'URU', 'River Plate': 'ARG', 'San Lorenzo': 'ARG', 'Racing': 'ARG',
            'Universidad Católica': 'CHI', 'Univ. Católica': 'CHI', 'Univ. de Chile': 'CHI',
            'Vasco de Gama': 'BRA', 'Olimpia': 'PAR', 'Estudiantes': 'ARG'},
    'MNO': {'Alianza': 'PER', 'Indep. Santa Fe': 'COL', 'Estudiantes de Mérida': 'VEN',
            'LD Alajuelense': 'CRC', 'Necaxa': 'MEX', 'CD Guadalajara': 'MEX', 'Guadalajara': 'MEX',
            'Dep. Italchacao': 'VEN', 'Kansas City Wizards': 'USA', 'NY/NJ MetroStars': 'USA',
            'Santos Laguna': 'MEX', 'América': 'COL', 'Universidad Católica': 'ECU',
            'Olimpia': 'HON'},
    'SUP': {'Atl. Nacional': 'COL', 'Atl. Nacional Medellin': 'COL', 'Olimpia Asunción': 'PAR',
            'Rácing Club': 'ARG', 'Vasco': 'BRA', 'Nacional': 'URU', 'River Plate': 'ARG',
            'Olimpia': 'PAR', 'Estudiantes': 'ARG'},
    'SUD': {'Nacional': 'URU', 'River Plate': 'ARG', 'Universidad Católica': 'CHI'},
    'CON': {},
}

# spelling variants of the same club inside these pages -> one name
ALIAS = {'Vasco': 'Vasco da Gama', 'Vasco de Gama': 'Vasco da Gama', 'Rácing Club': 'Racing Club',
         'Racing': 'Racing Club', 'Atl. Nacional': 'Atlético Nacional',
         'Atl. Nacional Medellin': 'Atlético Nacional', 'Olimpia Asunción': 'Olimpia',
         'Univ. Católica': 'Universidad Católica', 'Univ. de Chile': 'Universidad de Chile',
         'São Paulo FC': 'São Paulo', 'Estudiantes-LP': 'Estudiantes (La Plata)',
         'Indep. Santa Fe': 'Independiente Santa Fe', 'Dep. Italchacao': 'Deportivo Italchacao',
         'CD Guadalajara': 'Guadalajara', ('MNO', 'Alianza'): 'Alianza Lima',
         ('MNO', 'América'): 'América de Cali', ('MNO', 'Nacional'): 'El Nacional',
         'Goiás EC': 'Goiás', 'EC Goiás': 'Goiás', 'LDU Quito': 'LDU de Quito',
         'Botafogo (RJ)': 'Botafogo (Rio de Janeiro)'}

# per-page name overrides
PAGE_NAMES = {
    'merconorte99': {'Nacional': 'ECU'},   # El Nacional (Quito), group A table
}

# lines RSSSF writes without a score (awarded / abandoned): (page, line) -> rows
EXTRA = {
    ('sudamcup09', 34): [  # Blooming v River Plate (Montevideo), (Aug 11 and 27): 1st leg awarded 0-3
        dict(round='R1-forfeit', date='2009-08-11', home='Blooming', home_cc='BOL',
             away='River Plate (Montevideo)', away_cc='URU', hg=0, ag=3),
        dict(round='R1', date='2009-08-27', home='River Plate (Montevideo)', home_cc='URU',
             away='Blooming', away_cc='BOL', hg=2, ag=1)],
    ('supcopa97', 132): [  # abandoned at 0-2 in 70' (stone thrown at linesman); kept at 0-2
        dict(round='GS', date='1997-10-30', home='Vasco', home_cc='BRA',
             away='River Plate', away_cc='ARG', hg=0, ag=2)],
    ('mercosur01', 63): [  # awarded 2-0
        dict(round='GS-forfeit', date='2001-08-21', home='Flamengo', home_cc='BRA',
             away='Olimpia', away_cc='PAR', hg=2, ag=0)],
}

# matches played outside the home club's country (from RSSSF footnotes / notes)
NEUTRAL = {
    ('sudamcup05', 'América (Cd. de México)', 'Atlético Nacional'),   # 1st leg in Los Angeles
    ('merconorte98', 'Atlético Nacional', 'Alianza'),                  # in Machala (Ecuador)
}

# per-match fixes keyed by (page, home, away): dict of fields to set
FIX = {
    # 1st leg abandoned at 0-1 (65'), awarded 0-3 (RSSSF footnote)
    ('sudamcup09', 'Blooming', 'River Plate (Montevideo)'): {'hg': 0, 'ag': 3, 'forfeit': 1},
    # 2nd leg abandoned at half-time, Tigre refused to play on; São Paulo declared champions
    ('sudamcup2012', 'São Paulo', 'Tigre'): {'forfeit': 1},
    # finals: 2nd leg went to extra time (Wikipedia finals articles; RSSSF gives no aet)
    ('sudamcup08', 'Internacional', 'Estudiantes (La Plata)'): {'aet': 1},
    ('sudamcup2010', 'Independiente', 'Goiás EC'): {'aet': 1},
    ('sudamcup2015', 'Independiente Santa Fe', 'Huracán'): {'aet': 1},
    # Merconorte 2001 final dates: RSSSF match details and Wikipedia say Dec 13 / Dec 20
    ('merconorte01', 'Millonarios', 'Emelec'): {'date': '2001-12-13'},
    ('merconorte01', 'Emelec', 'Millonarios'): {'date': '2001-12-20'},
    # awarded 2-0 (Olimpia fielded ineligible player) - RSSSF "awd [awarded 2-0]"
    ('mercosur01', 'Flamengo', 'Olimpia'): {'hg': 2, 'ag': 0, 'forfeit': 1},
    # Guadalajara did not show up (awarded)
    ('merconorte01', 'NY/NJ MetroStars', 'CD Guadalajara'): {'hg': 2, 'ag': 0, 'forfeit': 1},
    ('merconorte01', 'Guadalajara', 'Deportivo Italchacao'): {'hg': 0, 'ag': 2, 'forfeit': 1},
    ('merconorte01', 'Millonarios', 'CD Guadalajara'): {'hg': 2, 'ag': 0, 'forfeit': 1},
    ('merconorte01', 'Guadalajara', 'NY/NJ MetroStars'): {'hg': 0, 'ag': 2, 'forfeit': 1},
}


def round_code(r, comp):
    s = r.lower()
    if 'playoff' in s and 'final' in s:
        return 'F-playoff'
    if re.search(r'semi', s):
        return 'SF'
    if re.search(r'quarter', s):
        return 'QF'
    if re.search(r'1/8|eighth|octav|round of 16|last 16', s):
        return 'R16'
    if re.match(r'^\s*final', s):
        return 'F'
    if re.search(r'group|zona|section', s):
        return 'GS' if comp in ('MER', 'MNO', 'SUP') else 'R1'
    if re.search(r'prelim', s):
        return 'PR'
    if re.search(r'third', s):
        return 'R3'
    if re.search(r'second', s):
        return 'R2'
    if re.search(r'first', s):
        return 'R1'
    return 'R1'


def clean_name(n):
    n = re.sub(r'\s*\(\d+-\d+ pen\)\s*$', '', n)
    n = re.sub(r'^(?:\d{1,2} )?[A-Z][a-z]{2} \d{0,2}:?\s+', '', n) if re.match(r'^(?:\d{1,2} )?[A-Z][a-z]{2} \d{0,2}:?\s', n) else n
    return n.strip()


def footnotes(lines, start, mark):
    """text of the footnote 'mark' following line index start (0-based)"""
    for j in range(start, min(len(lines), start + 120)):
        m = re.match(r'^\s*' + re.escape(mark) + r'\s+(\S.*)$', lines[j])
        if m and not re.search(r'\d+-\d+\s+\d+-\d+', lines[j]):
            t = m.group(1)
            k = j + 1
            while k < len(lines) and re.match(r'^\s{2,}\S', lines[k]) and not lines[k].strip().startswith('['):
                t += ' ' + lines[k].strip()
                k += 1
            return t
    return None


def main():
    txtdir, rowsf, outf = sys.argv[1:4]
    rows = json.load(open(rowsf))
    pages = {}
    # global name -> code from coded rows
    gl = collections.defaultdict(collections.Counter)
    for x in rows:
        if x['fmt'] in ('F1', 'F2') and not x.get('legsec'):
            gl[clean_name(x['home'])][CODEMAP[x['hc'].upper()]] += 1
            gl[clean_name(x['away'])][CODEMAP[x['ac'].upper()]] += 1
    out = []
    problems = []
    for x in rows:
        if x['fmt'] == 'UNPARSED':
            for e in EXTRA.get((x['page'], x['line']), []):
                out.append(dict(e, comp=x['comp'], season=x['season'], aet=0, neutral=0, src='rsssf',
                                _page=x['page'], _line=x['line']))
            continue
        if x.get('legsec') and x['fmt'] in ('F2', 'F4'):
            continue  # duplicate of a final listed above (match details section)
        h, a = clean_name(x['home']), clean_name(x['away'])
        if re.match(r'^[a-z]\s', h) or 'GOALS' in h or 'awarded' in h or 'abandoned' in h:
            continue
        h = re.sub(r'\s+(awd|abd)\b.*$', '', h)
        a = re.sub(r'\s+(awd|abd)\b.*$', '', a)
        page = x['page']
        if page not in pages:
            pages[page] = open(os.path.join(txtdir, page + '.txt'), encoding='utf-8').read().split('\n')
        lines = pages[page]
        comp = x['comp']
        # countries
        def cc(name, code):
            if code:
                return CODEMAP[code.upper()]
            if name in PAGE_NAMES.get(page, {}):
                return PAGE_NAMES[page][name]
            if name in COMP_NAMES.get(comp, {}):
                return COMP_NAMES[comp][name]
            c = gl.get(name)
            if c and len(c) == 1:
                return list(c)[0]
            if c:
                return c.most_common(1)[0][0] + '?'
            return None
        hc, ac = cc(h, x.get('hc')), cc(a, x.get('ac'))
        hg, ag = x['hg'], x['ag']
        forfeit = 0
        # dates
        y = x['season']
        d = x.get('dates')
        date = str(y)
        mm = dd = None
        if d:
            if x['leg'] == 2 and d[2]:
                mm, dd = d[2], d[3]
            else:
                mm, dd = d[0], d[1]
        notes = []
        for mk in x.get('tiemarks') or []:
            t = footnotes(lines, x['line'], mk)
            if t:
                notes.append(t)
        for t in notes:
            for lg in (1, 2):
                if x['leg'] != lg:
                    continue
                m = re.search(r'%s leg (?:played )?(?:on )?([A-Z][a-z]{2})[a-z]* (\d{1,2})\b' % ('1st' if lg == 1 else '2nd'), t)
                if m:
                    mm, dd = MON[m.group(1).lower()], int(m.group(2))
                m = re.search(r'%s leg .*awarded (\d+)-(\d+)' % ('1st' if lg == 1 else '2nd'), t)
                if m:
                    # awarded score is given in the tie line orientation (first-named club first)
                    s1, s2 = int(m.group(1)), int(m.group(2))
                    hg, ag = (s1, s2) if lg == 1 else (s2, s1)
                    forfeit = 1
        if mm:
            yy = y
            rtxt = x['round']
            ym = re.search(r'\b(19\d\d|20\d\d)\b', rtxt)
            if ym and int(ym.group(1)) != y and mm <= 3:
                yy = int(ym.group(1))
            elif x['leg'] == 2 and d and d[0] and mm < d[0]:
                yy = y + 1
            date = '%d-%02d-%02d' % (yy, mm, dd)
        aet = 0
        f = FIX.get((page, h, a))
        if f:
            hg, ag = f.get('hg', hg), f.get('ag', ag)
            forfeit = f.get('forfeit', forfeit)
            aet = f.get('aet', 0)
            date = f.get('date', date)
        neutral = 1 if (page, h, a) in NEUTRAL else 0
        rc = round_code(x['round'], comp)
        if forfeit:
            rc += '-forfeit'
        if not hc or not ac or hc.endswith('?') or ac.endswith('?'):
            problems.append((page, x['line'], h, hc, a, ac))
        out.append(dict(comp=comp, season=y, date=date, round=rc, home=h, home_cc=hc, away=a, away_cc=ac,
                        hg=hg, ag=ag, aet=aet, neutral=neutral, src='rsssf', _page=page, _line=x['line']))
    for r in conm_manual.ROWS:
        out.append(dict(r))
    for r in out:
        r['home'] = ALIAS.get((r['comp'], r['home']), ALIAS.get(r['home'], r['home']))
        r['away'] = ALIAS.get((r['comp'], r['away']), ALIAS.get(r['away'], r['away']))
    for p in problems:
        print('COUNTRY?', p)
    keep = [r for r in out if r['home_cc'] != r['away_cc']]
    # sort
    order = {'SUP': 0, 'CON': 1, 'MER': 2, 'MNO': 3, 'SUD': 4, 'REC': 5, 'INT': 6, 'ICC': 7, 'CWC': 8}
    keep.sort(key=lambda r: (order[r['comp']], r['season'], r['date'], r.get('_line', 0)))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(outf, 'w', newline='', encoding='utf-8') as fo:
        w = csv.writer(fo)
        w.writerow(cols)
        for r in keep:
            w.writerow([r[c] for c in cols])
    if os.environ.get('CONM_ALL'):
        with open(os.environ['CONM_ALL'], 'w', newline='', encoding='utf-8') as fo:
            w = csv.writer(fo)
            w.writerow(cols)
            for r in sorted(out, key=lambda r: (order[r['comp']], r['season'], r['date'])):
                w.writerow([r[c] for c in cols])
    allc = collections.Counter((r['comp'], r['season']) for r in out)
    kc = collections.Counter((r['comp'], r['season']) for r in keep)
    for k in sorted(allc, key=lambda k: (order[k[0]], k[1])):
        print(k[0], k[1], 'all', allc[k], 'intl', kc[k])
    print('total intl', len(keep))


if __name__ == '__main__':
    main()
