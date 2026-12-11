#!/usr/bin/env python3
"""Copa Libertadores 1985-2016 RSSSF parser -> inter-country matches CSV.

usage: python3 -I lib_parse.py <rsssf_dir> <out_csv>   (debug dumps lib.raw.json / lib.log go to the parent of rsssf_dir)
RSSSF pages copaYY.html / copaYYYY.html (latin-1) are read from rsssf_dir.
Team->country: country codes on two-leg rows of the same year, then
lib_countries.py (manual dictionary), see that file.
"""
import html, re, sys, os, csv, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_countries import COUNTRY, ALIAS, OVERRIDES, EXTRA, DROP, CITY, AMBIG
import unicodedata

MON = {m: i+1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
CC3 = {'Arg':'ARG','Bra':'BRA','Bol':'BOL','Chi':'CHI','Col':'COL','Ecu':'ECU','Mex':'MEX',
       'Par':'PAR','Per':'PER','Uru':'URU','Ven':'VEN'}
CCRE = '|'.join(CC3)

def page(d, y):
    f = os.path.join(d, f'copa{y%100:02d}.html' if y < 2010 else f'copa{y}.html')
    b = open(f, 'rb').read()
    try: t = b.decode('utf-8')
    except UnicodeDecodeError: t = b.decode('cp1252', errors='replace')
    t = t.replace('\u2013', '-').replace('\u2014', '-').replace('\x96', '-')
    t = re.sub(r'<[^>]*>', '', t)
    t = html.unescape(t).replace('\r', '').replace('\t', '        ')
    return t.split('\n')

def round_of(h, cur, y):
    hl = h.lower()
    if 'prelim' in hl or 'qualifying' in hl: return 'prelim'
    if 'worst runners' in hl: return 'group-playoff'
    if 'place playoff' in hl or 'tie-break' in hl:
        return 'group-playoff' if cur in ('group', 'group-playoff') else cur + '-playoff'
    if 'first round' in hl or 'group stage' in hl or 'group phase' in hl: return 'group'
    if 'second round' in hl or 'round of 16' in hl or '1/8' in hl: return 'r16'
    if 'quarter' in hl: return 'qf'
    if 'semi' in hl: return 'sf'
    if hl.startswith('final'): return 'final'
    if hl.startswith('playoff'): return cur + '-playoff'
    return None

HDR = re.compile(r'^(Preliminary Round.*|Group Phase.*|Qualifying Section.*|First Round.*|Group Stage.*|Second Round.*|'
                 r'Round of 16.*|Quarter-?[Ff]inals?.*|QUARTERFINALS?.*|Semi-?[Ff]inals?.*|SEMIFINALS?.*|'
                 r'SECOND ROUND.*|FINAL.*|Final \(.*|Final\s*$|Playoff.*|(First|Second|Third) Place Playoff.*|'
                 r'Worst Runners-Up Playoffs.*)\s*$')
DATE = r'(?:[A-Z][a-z]{2} +\d{1,2}|\d{1,2} [A-Z][a-z]{2})'
GLINE = re.compile(r'^\s*(?:(?P<date>' + DATE + r'):)?\s*(?P<home>\S.*?)(?: -\s+|(?<=\S)-(?=[A-Z]))(?P<away>\S.*?)\s+'
                   r'(?P<hg>\d+)-(?P<ag>\d+)(?P<suf>\S*)(?P<tail>.*)$')
GLINE_SP = re.compile(GLINE.pattern.replace(r'(?: -\s+|(?<=\S)-(?=[A-Z]))', ' - '))
GNP = re.compile(r'^\s*(?:' + DATE + r':)?\s*\S.*? - \S.*?\s+(n/p|w/o|awd|canc|abd|-)\S*\s*$')
KLINE = re.compile(r'^(?P<t1>\S.*?)(?:\s+|(?<=\)))(?P<c1>' + CCRE + r')\s+(?P<t2>\S.*?)(?:\s+|(?<=\)))(?P<c2>' + CCRE + r')\s+(?P<rest>\S.*)$')

def pdate(s, y):
    s = s.strip()
    m = re.match(r'([A-Z][a-z]{2}) +(\d{1,2})$', s) or None
    if m: return f'{y}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}'
    m = re.match(r'(\d{1,2}) ([A-Z][a-z]{2})$', s)
    if m: return f'{y}-{MON[m.group(2)]:02d}-{int(m.group(1)):02d}'
    return None

def leg_dates(spec, y):
    """'(May 3 and 10)', '(Apr 27-May 4)', 'Oct 17 & 22', 'Jul 27 - Aug 3' -> (d1,d2)"""
    s = spec.strip().strip('()').strip()
    m = re.match(r'([A-Z][a-z]{2}) +\d{1,2}-\d{1,2}\s*(?:&|and)\s*([A-Z][a-z]{2}) +\d{1,2}-\d{1,2}', s)
    if m:  # 'Apr 28-30 & May 4-6': only the months are known
        return (f'{y}-{MON[m.group(1)]:02d}', f'{y}-{MON[m.group(2)]:02d}')
    m = re.match(r'([A-Z][a-z]{2}) +(\d{1,2})\s*(?:&|and|-)\s*(?:([A-Z][a-z]{2}) +)?(\d{1,2})\b', s)
    if not m: return None
    m1 = m.group(1); m2 = m.group(3) or m1
    return (f'{y}-{MON[m1]:02d}-{int(m.group(2)):02d}', f'{y}-{MON[m2]:02d}-{int(m.group(4)):02d}')

SC = re.compile(r'^\*?(\d+)-(\d+)([a-z*]*)\*?$')

def parse_year(lines, y):
    out = []; ko_cc = {}
    rnd = None; grp_dates = None; tie_dates = None
    grp = None; last_date = None; stand = {}; hdr_cc = {}
    pending = []  # knockout rows waiting for footnotes: (row dicts, letter)
    foot = {}
    i = 0
    def flush():
        # apply footnotes to pending ko rows
        for rows, letters in pending:
            for L in letters:
                fn = foot.get(L)
                if not fn: continue
                for leg, rx in ((0, r'1st [Ll]eg(?: replay)? (?:played )?([A-Z][a-z]{2} +\d{1,2})'),
                                (1, r'2nd [Ll]eg(?: replay)?(?: scheduled [A-Z][a-z]{2} \d+, postponed to)? (?:played )?([A-Z][a-z]{2} +\d{1,2})')):
                    mm = re.search(rx, fn)
                    if mm and leg < len(rows):
                        rows[leg]['date'] = pdate(mm.group(1), y)
                if not re.search(r'[12]st|[12]nd', fn):
                    ld = leg_dates(fn, y)
                    if ld and len(rows) >= 2:
                        rows[0]['date'], rows[1]['date'] = ld
                for r in rows:
                    r.setdefault('notes', []).append(fn)
                    mm = re.search(r'awarded (\d+)-(\d+)', fn)
                    if mm and r.get('flag') in ('awd', 'abd'):
                        r['hg'], r['ag'] = int(mm.group(1)), int(mm.group(2)); r['forfeit'] = 1
        pending.clear(); foot.clear()
    while i < len(lines):
        ln = lines[i].rstrip()
        st = ln.strip()
        if st.startswith('About this document') and i > 30: break
        h = HDR.match(st) if not ln.startswith(' ') or st.startswith('(') is False else None
        if h and not ln.startswith(' '):
            flush(); last_date = None
            if not st.startswith('Qualifying') and 'Playoff' not in st: grp = f'{y}:{st}'
            r = round_of(st, rnd or 'group', y)
            if r: rnd = r
            if st.lower().startswith('final') and rnd != 'final': rnd = 'final'
            tie_dates = None
            mm = re.search(r'\(([^)]*)\)', st)
            if mm and leg_dates(mm.group(1), y): tie_dates = leg_dates(mm.group(1), y)
            elif mm and pdate(mm.group(1).strip(), y) and rnd.endswith('playoff'):
                tie_dates = (pdate(mm.group(1).strip(), y),)
            i += 1; continue
        if (re.match(r'^Group\s+\w+', st) or st.startswith('Qualifying Section')) and not ln.startswith(' '):
            flush(); tie_dates = None; last_date = None
            grp = f'{y}:{rnd}:{st}'
            mm = re.search(r'\[([^\]]+)\]', st)
            if mm: hdr_cc[grp] = [c.strip() for c in mm.group(1).split(',')]
            if rnd and rnd.endswith('-playoff'): rnd = rnd[:-len('-playoff')]
            if rnd not in ('group', 'sf', 'prelim', 'qf'): rnd = 'group'
            i += 1; continue
        if re.match(r'^\(([A-Z][a-z]{2}[^)]*)\)\s*$', st) and not ln.startswith(' ' * 3):
            ld = leg_dates(st, y)
            if ld: tie_dates = ld
            elif pdate(st.strip('()'), y): tie_dates = (pdate(st.strip('()'), y),)
            i += 1; continue
        m = re.match(r'^([a-z])\s+(\S.*)$', st)
        if m and not ln.startswith(' '):
            foot[m.group(1)] = m.group(2)
            # continuation lines
            j = i + 1
            while j < len(lines) and re.match(r'^  +\S', lines[j]) and not KLINE.match(lines[j].strip()) and not GLINE.match(lines[j]):
                foot[m.group(1)] += ' ' + lines[j].strip(); j += 1
            # group-match venue footnotes
            for r in out:
                if r.get('_fl') == m.group(1) and r.get('_fy') == len(out_marks):
                    r.setdefault('notes', []).append(foot[m.group(1)])
            i += 1; continue
        k = KLINE.match(st) if not ln.startswith(' ') else None
        if k and rnd and rnd != 'group' or (k and rnd == 'group' and False):
            t1, c1, t2, c2 = k.group('t1'), CC3[k.group('c1')], k.group('t2'), CC3[k.group('c2')]
            ko_cc.setdefault(t1, c1); ko_cc.setdefault(t2, c2)
            toks = k.group('rest').split()
            if rnd == 'final' and len([t for t in toks if SC.match(t) or t in ('awd', 'abd')]) < 2:
                i += 1; continue  # one-score rows in the final's detail section repeat the legs
            aet = 'aet' in toks
            toks = [t for t in toks if t != 'aet']
            legs = []; letters = []
            for t in toks:
                mm = SC.match(t)
                if t in ('awd', 'w/o', 'n/p', 'abd'):
                    legs.append(t); continue
                if mm:
                    legs.append((int(mm.group(1)), int(mm.group(2)), mm.group(3)))
                    for ch in mm.group(3):
                        if ch.isalpha() and ch != 'p': letters.append(ch)
            single = rnd.endswith('playoff') or (len(legs) >= 1 and len(legs) <= 2 and isinstance(legs[-1], tuple) and legs[-1][2] == 'p' and len(legs) == 2 and rnd.endswith('playoff'))
            rows = []
            if rnd.endswith('playoff') and rnd != 'group-playoff' or (rnd == 'group-playoff' and len([l for l in legs if not (isinstance(l, tuple) and l[2].startswith('p'))]) == 1):
                L = legs[0]
                d = tie_dates[0] if tie_dates else None
                rows.append(dict(date=d, home=t1, hcc=c1, away=t2, acc=c2, hg=L[0], ag=L[1], aet=int(aet), leg=0))
            else:
                for n, (L, hh, aa, hc, ac) in enumerate(((legs[0] if legs else None, t1, t2, c1, c2),
                                                         (legs[1] if len(legs) > 1 else None, t2, t1, c2, c1))):
                    if L is None: continue
                    d = tie_dates[n] if tie_dates and n < len(tie_dates) else None
                    if L in ('awd', 'w/o', 'n/p', 'abd'):
                        rows.append(dict(date=d, home=hh, hcc=hc, away=aa, acc=ac, hg=None, ag=None, aet=0, leg=n+1, flag=L)); continue
                    # leg score is from team1 perspective in RSSSF two-leg rows
                    g1, g2 = L[0], L[1]
                    if n == 0: rows.append(dict(date=d, home=hh, hcc=hc, away=aa, acc=ac, hg=g1, ag=g2, aet=0, leg=1))
                    else: rows.append(dict(date=d, home=hh, hcc=hc, away=aa, acc=ac, hg=g2, ag=g1, aet=int(aet), leg=2))
            for r in rows: r['round'] = rnd; r['ko'] = 1; r['line'] = st; r['grp'] = grp
            out.extend(rows); pending.append((rows, letters))
            i += 1; continue
        g = (GLINE_SP.match(ln) if ' - ' in ln.split('[')[0] else None) or GLINE.match(ln)
        if g and rnd and not re.match(r'^\s*\[', ln) and not re.search(r'\d+\'', ln.split(' - ')[0]):
            home, away = g.group('home').strip().replace(', ', '. '), g.group('away').strip().replace(', ', '. ')
            if re.search(r'[\[\]:;]', home + away) or len(home) > 40 or (rnd.startswith('final') and not g.group('date')) or re.search(r'\b[Ll]eg\b', home):
                i += 1; continue
            if g.group('date'): d = pdate(g.group('date'), y)
            elif ln.startswith('    ') and last_date: d = last_date
            else: d = tie_dates[0] if tie_dates and len(tie_dates) == 1 else None
            last_date = d
            if d and rnd == 'prelim' and y >= 1999 and int(d[5:7]) >= 8: d = f'{y-1}' + d[4:]
            suf = g.group('suf') + g.group('tail')
            r = dict(date=d, home=home, away=away, hg=int(g.group('hg')), ag=int(g.group('ag')),
                     aet=int('aet' in suf), round=rnd, ko=0, line=st, suf=suf.strip(), grp=grp)
            out.append(r)
            i += 1; continue
        sm = re.match(r'^\s*\d*[.,]?\s*([^\d\s].*?)\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+-\s*\d+\s+\d+', ln)
        if sm and grp:
            stand.setdefault(grp, []).append(sm.group(1).strip())
            i += 1; continue
        if GNP.match(ln) and rnd:
            out.append(dict(skip='notplayed', line=st, round=rnd))
        i += 1
    flush()
    for r in out: r['stand'] = stand.get(r.get('grp'), []); r['hdr'] = hdr_cc.get(r.get('grp'))
    return out, ko_cc

out_marks = []

ABBR = {'univ': 'universidad', 'indep': 'independiente', 'ind': 'independiente', 'atl': 'atletico', 'dep': 'deportivo',
        'jrs': 'juniors', 'u': 'universidad', 'col': 'colegio', 'sp': 'sao paulo', 'm': 'montevideo', 's': 'santiago',
        'a': 'asuncion', 'lp': 'la plata'}

def norm_tokens(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    toks = re.findall(r'[a-z0-9]+', s)
    return [ABBR.get(t, t) for t in toks]

def stand_match(name, stand):
    """return list of (fullname, city) entries of the group's standings matching a match-line name"""
    nt = norm_tokens(name)
    hits = []
    for e in stand:
        m = re.match(r'^(.*?)\s*\(([^)]*)\)\s*$', e)
        full, city = (m.group(1), m.group(2)) if m else (e, None)
        ft = norm_tokens(full) + (norm_tokens(city) if city else [])
        # every token of the match name must be a prefix of some token of the entry, in order
        j = 0; ok = True
        for t in nt:
            while j < len(ft) and not ft[j].startswith(t): j += 1
            if j == len(ft): ok = False; break
            j += 1
        if ok: hits.append((full, city))
    if len(hits) > 1:
        exact = [h for h in hits if norm_tokens(h[0]) == nt]
        if exact: hits = exact
    return hits

def resolve(r, side, ko_cc, log):
    y = r['season']; nm = r[side]
    src = {}
    if (y, nm) in OVERRIDES: src['ovr'] = OVERRIDES[(y, nm)]
    if r.get('stand'):
        h = stand_match(nm, r['stand'])
        if len(h) == 1:
            full, city = h[0]
            if city and city in CITY: src['city'] = CITY[city]
            elif full in COUNTRY: src['stand'] = COUNTRY[full]
        elif len(h) > 1: log.append(f'{y} multi-stand {nm} {h}')
    if nm in ko_cc: src['ko'] = ko_cc[nm]
    if nm in COUNTRY: src['dict'] = COUNTRY[nm]
    vals = set(v for k, v in src.items() if not (k == 'ko' and nm in AMBIG and ('city' in src or 'stand' in src)))
    if 'ovr' in src: cc = src['ovr']
    else:
        for k in ('city', 'stand', 'ko', 'dict'):
            if k in src and not (k == 'ko' and nm in AMBIG and len(src) > 1): cc = src[k]; break
        else: cc = None
        if len(vals) > 1: log.append(f'{y} CONFLICT {nm} {src} grp={r.get("grp")}')
    if cc is None: log.append(f'{y} UNRESOLVED {nm} grp={r.get("grp")} stand={r.get("stand")}')
    return cc

def fix(rows):
    """manual corrections checked against Wikipedia / RSSSF footnotes (see lib_countries.FIXES)"""
    from lib_countries import FIXES
    for (y, rnd, d, home), upd in FIXES.items():
        hit = [r for r in rows if r['season'] == y and r['round'] == rnd and r['date'] == d and r['home'] == home]
        assert len(hit) == 1, (y, rnd, d, home, len(hit))
        hit[0].update(upd); hit[0]['fixed'] = 1

def main():
    d, outp = sys.argv[1], sys.argv[2]
    dbg = os.path.dirname(os.path.abspath(d))  # debug dumps next to the downloaded pages
    allrows = []; unresolved = {}; log = []
    for y in range(1985, 2017):
        rows, ko_cc = parse_year(page(d, y), y)
        for r in rows:
            if r.get('skip'): continue
            r['season'] = y
            for side in ('home', 'away'):
                c = side[0] + 'cc'
                if r.get(c): continue
                r[c] = resolve(r, side, ko_cc, log)
            allrows.append(r)
    fix(allrows)
    write_csv(allrows, outp)
    log = sorted(set(log)); open(os.path.join(dbg, 'lib.log'), 'w').write('\n'.join(log) + '\n')
    with open(os.path.join(dbg, 'lib.raw.json'), 'w') as f: json.dump(allrows, f, ensure_ascii=False, indent=0)
    print('rows', len(allrows), 'log', len(log))

ROUND_NAME = {'sf': 'sf'}

def write_csv(rows, outp):
    n = 0
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(','))
        for r in sorted(rows, key=lambda r: (r['season'], r['date'] or '', r['home'])):
            if r['hcc'] == r['acc'] or r.get('hg') is None: continue
            rnd = r['round']
            if rnd == 'sf' and not r['ko']: rnd = 'sf-group'
            if r.get('forfeit'): rnd += '-forfeit'
            w.writerow(['LIB', r['season'], r['date'], rnd, r['home'], r['hcc'], r['away'], r['acc'], r['hg'], r['ag'],
                        r.get('aet', 0), r.get('neutral', 0), r.get('src', 'rsssf')])
            n += 1
    print('csv rows', n)

if __name__ == '__main__':
    main()
