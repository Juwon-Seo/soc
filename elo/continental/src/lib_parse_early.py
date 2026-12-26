#!/usr/bin/env python3
"""Copa Libertadores 1960-1984 RSSSF parser -> inter-country matches CSV (same columns as libertadores.csv).

usage: python3 -I lib_parse_early.py <rsssf_dir> <out_csv>
  rsssf_dir holds sacups_copaYY.html (www.rsssf.org/sacups/copaYY.html, 1960-1984).
  Debug dumps lib_early.raw.json / lib_early.log go to the parent of rsssf_dir.

Older pages differ from 1985+ (dates 'dd Mon:' and 'Mon dd:', knockout ties with
a bracketed playoff '[2-1]x', group semi-finals, playoff headers with a venue,
final detail blocks '1st leg. Stadium, City, d- m-yyyy'), so this is a separate
parser; lib_parse.py (1985-2016) is not touched. Country resolution reuses
lib_parse.resolve (standings city -> CITY, knockout country codes, COUNTRY).
Venue footnotes / awarded matches are applied from FIXES below (read by hand).
"""
import csv, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_parse import resolve, CC3, KLINE, MON
from lib_countries import CITY

CNAME = {'Argentina': 'ARG', 'Bolivia': 'BOL', 'Brazil': 'BRA', 'Chile': 'CHI', 'Colombia': 'COL', 'Ecuador': 'ECU',
         'Paraguay': 'PAR', 'Peru': 'PER', 'Uruguay': 'URU', 'Venezuela': 'VEN'}
D = r'(?:[A-Z][a-z]{2} +\d{1,2}|\d{1,2} [A-Z][a-z]{2})'
GL = re.compile(r'^\s*(?:(?P<date>' + D + r'):)?\s*(?P<home>[^\[\s].*?) - (?P<away>\S.*?)'
                r'(?:\s+(?P<sc>\d+-\d+)|\s{2,}(?P<sc2>awd|n/p|abd|w/o|[a-z]))(?P<suf>[a-z]*)(?P<tail>(?:\s.*)?)$')
STAND = re.compile(r'^\s*\d*[.,]?\s*([^\d\s].*?)\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+-\s*\d+\s+\d+\s*$')
FOOT = re.compile(r'^ ?([a-z]|\[\*\])\s+(\S.*)$')
DETAIL = re.compile(r'^(1st leg|2nd leg|Play-off)[.,]\s*(.*),\s*(\d{1,2})-\s*(\d{1,2})-(\d{4})\s*$')


def page(d, y):
    b = open(os.path.join(d, f'sacups_copa{y % 100:02d}.html'), 'rb').read()
    try: t = b.decode('utf-8')
    except UnicodeDecodeError: t = b.decode('cp1252', errors='replace')
    t = t.replace('–', '-').replace('—', '-').replace('\x96', '-')
    t = re.sub(r'<[^>]*>', '', t)
    t = html.unescape(t).replace('\r', '').expandtabs(8)
    return t.split('\n')


def pd(s, y):
    s = s.strip()
    m = re.match(r'([A-Z][a-z]{2}) +(\d{1,2})$', s) or re.match(r'(\d{1,2}) ([A-Z][a-z]{2})$', s)
    if not m: return None
    a, b = m.groups()
    mon, day = (a, b) if a[0].isalpha() else (b, a)
    return f'{y}-{MON[mon]:02d}-{int(day):02d}'


def date_list(s, y):
    """'Apr 20 & May 3' / 'May 18, 24 & 29' / 'May 26 & Jun  2' -> list of dates (month carried forward)"""
    out = []; mon = None
    for m in re.finditer(r'(?:([A-Z][a-z]{2})\s+)?(\d{1,2})\b', s):
        if m.group(1):
            if m.group(1) not in MON: return []
            mon = m.group(1)
        if not mon: return []
        out.append(f'{y}-{MON[mon]:02d}-{int(m.group(2)):02d}')
    return out


def venue_of(s):
    m = re.search(r'\((?:in )?([^)]*)\)\s*$', s)
    if m and not re.search(r'\d', m.group(1)): return m.group(1).strip()
    return None


def parse_year(lines, y):
    out = []; ko_cc = {}; stand = {}; hdr_cc = {}
    base = None; rnd = None; grp = None; venue = None; dates = []; last_date = None
    foot = {}; pend = []
    def flush():
        for r in pend:
            for L in r.get('_letters', []):
                if L in foot: r.setdefault('notes', []).append(foot[L])
        pend.clear(); foot.clear()
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip(); st = ln.strip(); i += 1
        if DETAIL.match(st) or (st.startswith('About this document') and i > 30): break
        if not st: continue
        top = not ln.startswith(' ')
        if top and re.match(r'^(Preliminary Round|First Round|Second Round|Quarter-Finals|Semi-Finals|Final\b|Playoff \(|'
                            r'(First|Second) Place Playoff|Playoff Tournament)', st):
            flush(); last_date = None; venue = venue_of(st) if 'Playoff' in st else None
            m = re.search(r'\(([A-Z][a-z]{2} +\d[^)]*)\)', st); dates = date_list(m.group(1), y) if m else []
            if st.startswith('Preliminary'): base = rnd = 'prelim'
            elif st.startswith('First Round'): base = rnd = 'R1'
            elif st.startswith('Second Round') or st.startswith('Quarter'): base = rnd = 'qf'
            elif st.startswith('Semi'): base = rnd = 'sf'
            elif st.startswith('Final'): base = rnd = 'final'
            elif st.startswith('Playoff ('): rnd = 'final-playoff'
            elif st.startswith('Playoff Tournament'): rnd = 'group-playoff'; grp = f'{y}:{st}'
            else: rnd = (grp_round(base) + '-playoff')
            if not ('Place Playoff' in st): grp = f'{y}:{st}'
            continue
        if top and re.match(r'^Group\s+\w+', st):
            flush(); last_date = None; venue = None; dates = []
            rnd = grp_round(base); grp = f'{y}:{base}:{st}'
            m = re.search(r'\[([^\]]+)\]', st)
            if m: hdr_cc[grp] = [CNAME[c.strip()] for c in m.group(1).split(',')]
            continue
        if top and re.match(r'^\(([A-Z][a-z]{2} +\d[^)]*)\)$', st):
            dates = date_list(st, y); continue
        m = FOOT.match(ln)
        if m and not GL.match(ln):
            L = m.group(1); txt = m.group(2)
            while i < len(lines) and re.match(r'^   ?\S', lines[i]) and not lines[i].strip().startswith('[') \
                    and not GL.match(lines[i]) and not STAND.match(lines[i]):
                txt += ' ' + lines[i].strip(); i += 1
            foot[L] = txt; continue
        k = KLINE.match(st) if top else None
        if k:
            t1, c1, t2, c2 = k.group('t1'), CC3[k.group('c1')], k.group('t2'), CC3[k.group('c2')]
            ko_cc.setdefault(t1, c1); ko_cc.setdefault(t2, c2)
            rest = k.group('rest')
            legs = []; letters = []; play = None
            for t in rest.split():
                mm = re.match(r'^\[(\d+)-(\d+)(aet)?\]([a-z]*)$', t)
                if mm: play = (int(mm.group(1)), int(mm.group(2)), bool(mm.group(3))); letters += list(mm.group(4)); continue
                mm = re.match(r'^(\d+)-(\d+)([a-z]*)$', t)
                if mm:
                    legs.append((int(mm.group(1)), int(mm.group(2))))
                    letters += [c for c in mm.group(3) if c != 'p']
            aet = ' aet' in ' ' + rest
            pens = re.search(r'\d+-\d+p\b| pen', rest)
            if pens: legs = legs[:-1] if re.search(r'\d+-\d+p\b', rest) else legs
            r0 = rnd if rnd != 'R1' else ('qf' if y == 1960 else 'prelim')
            rows = []
            if rnd == 'final-playoff':
                rows.append(dict(date=dates[0] if dates else str(y), home=t1, hcc=c1, away=t2, acc=c2,
                                 hg=legs[0][0], ag=legs[0][1], aet=int(aet), venue=venue))
            else:
                for n in range(min(2, len(legs))):
                    g1, g2 = legs[n]
                    d = dates[n] if n < len(dates) else str(y)
                    if n == 0: rows.append(dict(date=d, home=t1, hcc=c1, away=t2, acc=c2, hg=g1, ag=g2, aet=0))
                    else: rows.append(dict(date=d, home=t2, hcc=c2, away=t1, acc=c1, hg=g2, ag=g1,
                                           aet=int(aet and play is None)))
                if play:
                    d = dates[2] if len(dates) > 2 else str(y)
                    rows.append(dict(date=d, home=t1, hcc=c1, away=t2, acc=c2, hg=play[0], ag=play[1], aet=int(play[2]),
                                     playoff=1))
            for r in rows:
                r.update(round=r0 + ('-playoff' if r.get('playoff') and not r0.endswith('playoff') else ''),
                         ko=1, line=st, grp=grp, _letters=letters)
            out.extend(rows); pend.extend(rows); continue
        g = GL.match(ln)
        if g and rnd and not st.startswith('['):
            home, away = g.group('home').strip(), g.group('away').strip()
            if g.group('date'): d = pd(g.group('date'), y)
            elif last_date and ln.startswith('    '): d = last_date
            else: d = dates[0] if len(dates) == 1 else None
            last_date = d
            sc = g.group('sc') or g.group('sc2'); tail = (g.group('suf') + g.group('tail')).strip()
            r = dict(date=d or str(y), home=home, away=away, aet=int('aet' in tail), round=rnd, ko=0, line=st, grp=grp,
                     venue=venue, _letters=list(g.group('suf')))
            mm = re.match(r'(\d+)-(\d+)', sc)
            if mm: r['hg'], r['ag'] = int(mm.group(1)), int(mm.group(2))
            else:
                r['hg'] = r['ag'] = None; r['flag'] = sc
                if len(sc) == 1: r['_letters'] = [sc]
            mm = re.search(r'\[in ([^\]]+)\]', tail)
            if mm: r['venue'] = mm.group(1)
            out.append(r); pend.append(r); continue
        sm = STAND.match(ln)
        if sm and grp:
            stand.setdefault(grp, []).append(sm.group(1).strip()); continue
    flush()
    det = parse_details(lines[i - 1:], y)
    for r in out:
        r['stand'] = stand.get(r.get('grp'), []); r['hdr'] = hdr_cc.get(r.get('grp'))
    return out, ko_cc, det


def grp_round(base):
    return {'R1': 'group', 'prelim': 'group', 'qf': 'qf-group', 'sf': 'sf-group'}.get(base, 'group')


def parse_details(lines, y):
    """final detail blocks: [(kind, city, date, home, away, hg, ag, aet)]"""
    out = []
    for n, ln in enumerate(lines):
        m = DETAIL.match(ln.strip())
        if not m: continue
        city = m.group(2).split(',')[-1].strip()
        date = f'{m.group(5)}-{int(m.group(4)):02d}-{int(m.group(3)):02d}'
        for ln2 in lines[n + 1:n + 6]:
            mm = re.match(r'^(\S.*?) - (\S.*?) (\d+)-(\d+)(.*)$', ln2.strip())
            if mm:
                out.append(dict(kind=m.group(1), city=city, date=date, home=mm.group(1), away=mm.group(2),
                                hg=int(mm.group(3)), ag=int(mm.group(4)), aet=int('aet' in mm.group(5))))
                break
    return out


# (season, round, home as in RSSSF, away) -> fields; hand-read from RSSSF footnotes, checked with Wikipedia
FIXES = {
    # venue footnotes: match played in the nominal away team's city -> that team is the real home side
    (1964, 'prelim', 'EC Bahia', 'Deportivo Italia'): dict(swap=1),          # both legs in Caracas
    (1964, 'group', 'Alianza', 'Independiente'): dict(swap=1),                # played in Avellaneda
    (1964, 'group', 'Alianza', 'Millonarios'): dict(swap=1),                  # played in Bogota
    (1967, 'group', 'Deportivo Galicia', 'Sport Boys'): dict(swap=1),         # played in Lima
    (1967, 'group', 'Deportivo Italia', 'Universitario'): dict(swap=1),
    (1967, 'group', 'Deportivo Italia', 'Sport Boys'): dict(swap=1),
    (1967, 'group', 'Deportivo Galicia', 'Universitario'): dict(swap=1),
    (1967, 'group', 'Cerro Porteño', 'Nacional'): dict(swap=1),               # played in Montevideo
    (1967, 'group', 'Guaraní', 'Nacional'): dict(swap=1),
    # knockout playoffs: venue from footnotes
    (1960, 'sf-playoff', 'Peñarol', 'San Lorenzo'): dict(venue='Montevideo'),
    (1965, 'sf-playoff', 'Santos', 'Peñarol'): dict(venue='Buenos Aires', date='1965-03-31'),
    (1965, 'sf-playoff', 'Independiente', 'Boca Juniors'): dict(date='1965-04-05'),
    (1962, 'sf-playoff', 'Nacional', 'Peñarol'): dict(date='1962-07-22'),
    (1968, 'sf-playoff', 'Racing Club', 'Estudiantes'): dict(date='1968-04-27'),
    (1969, 'sf-playoff', 'Nacional', 'Peñarol'): dict(date='1969-05-04'),
    (1970, 'sf-playoff', 'Universidad de Chile', 'Peñarol'): dict(venue='Avellaneda', date='1970-05-14'),
    # leg dates from footnotes
    (1962, 'sf', 'Peñarol', 'Nacional'): dict(date='1962-07-18'),
    (1964, 'sf', 'Nacional', 'Colo Colo'): dict(date='1964-08-01'),
    (1965, 'sf', 'Independiente', 'Boca Juniors'): dict(date='1965-03-24'),
    (1968, 'sf', 'Estudiantes', 'Racing Club'): dict(date='1968-04-24'),
    (1969, 'sf', 'Nacional', 'Peñarol'): dict(date='1969-04-26'),
    (1969, 'sf', 'Peñarol', 'Nacional'): dict(date='1969-04-30'),
    (1970, 'sf', 'Universidad de Chile', 'Peñarol'): dict(date='1970-05-08'),
    (1970, 'sf', 'Peñarol', 'Universidad de Chile'): dict(date='1970-05-12'),
    # awarded / abandoned (points awarded) -> forfeit; score = score on the field
    (1965, 'group', 'Deportivo Galicia', 'Peñarol'): dict(forfeit=1),
    (1966, 'group', 'Alianza Lima', 'Universitario'): dict(forfeit=1, hg=1, ag=1),
    (1968, 'group', 'Always Ready', 'Jorge Wilstermann'): dict(forfeit=1, hg=1, ag=1),
    (1968, 'group', 'Náutico', 'Deportivo Portugués'): dict(forfeit=1),
    (1971, 'group', 'Boca Juniors', 'Sporting Cristal'): dict(forfeit=1),
    (1972, 'group', 'Olimpia', 'Atlético Mineiro'): dict(forfeit=1, hg=2, ag=2),
    (1972, 'sf-group', 'Independiente', 'Barcelona'): dict(hg=1, ag=0),        # abandoned, result stood
    (1976, 'group', 'Guabirá', 'LDU Quito'): dict(forfeit=1, hg=0, ag=1),
    (1982, 'group', 'The Strongest', 'River Plate'): dict(forfeit=1, hg=1, ag=0),
}


def apply_fixes(rows, log):
    used = set()
    for r in rows:
        k = (r['season'], r['round'], r['home'], r['away'])
        if k not in FIXES: continue
        used.add(k); f = dict(FIXES[k])
        if f.pop('swap', 0):
            r['home'], r['away'], r['hcc'], r['acc'], r['hg'], r['ag'] = r['away'], r['home'], r['acc'], r['hcc'], r['ag'], r['hg']
        r.update(f); r['fixed'] = 1
    for k in FIXES:
        if k not in used: log.append(f'UNUSED FIX {k}')


def apply_details(rows, det, y, log):
    """final legs/playoff from the detail blocks: date, home side, score, aet"""
    fin = [r for r in rows if r['round'] in ('final', 'final-playoff')]
    for dd in det:
        want = 'final-playoff' if dd['kind'] == 'Play-off' else 'final'
        cand = [r for r in fin if r['round'] == want and {r['home'], r['away']} == {dd['home'], dd['away']}
                and (want == 'final-playoff' or r['date'] == dd['date'] or r.get('_dmatch') is None)]
        cand = [r for r in cand if not r.get('_dmatch')]
        if want == 'final':
            cand = [r for r in cand if r['home'] == dd['home']] or cand
        if not cand: log.append(f'{y} DETAIL unmatched {dd}'); continue
        r = cand[0]; r['_dmatch'] = 1
        if r['home'] != dd['home']:
            r['home'], r['away'], r['hcc'], r['acc'] = r['away'], r['home'], r['acc'], r['hcc']
            r['hg'], r['ag'] = r['ag'], r['hg']
            if want == 'final': log.append(f'{y} DETAIL home flipped {dd}')
        if (r['hg'], r['ag']) != (dd['hg'], dd['ag']): log.append(f'{y} DETAIL score differs {dd} row {r["hg"]}-{r["ag"]}')
        if r['date'] != dd['date']: log.append(f'{y} DETAIL date {r["date"]} -> {dd["date"]}'); r['date'] = dd['date']
        r['aet'] = max(r.get('aet', 0), dd['aet'])
        if want == 'final-playoff': r['venue'] = dd['city']


def set_neutral(r, log):
    v = r.get('venue')
    if not v: return
    vc = CITY.get(v) or CNAME.get(v)
    if not vc: log.append(f'{r["season"]} VENUE unknown {v}'); return
    if r['hcc'] == r['acc']: return
    if vc == r['hcc']: r['neutral'] = 0
    elif vc == r['acc']:
        r['home'], r['away'], r['hcc'], r['acc'], r['hg'], r['ag'] = r['away'], r['home'], r['acc'], r['hcc'], r['ag'], r['hg']
        r['neutral'] = 0
    else: r['neutral'] = 1


def main():
    d, outp = sys.argv[1], sys.argv[2]
    dbg = os.path.dirname(os.path.abspath(d))
    allrows = []; log = []
    for y in range(1960, 1985):
        rows, ko_cc, det = parse_year(page(d, y), y)
        keep = []
        for r in rows:
            r['season'] = y
            for side in ('home', 'away'):
                c = side[0] + 'cc'
                if r.get(c): continue
                r[c] = resolve(r, side, ko_cc, log)
                if r[c] and r.get('hdr') and r[c] not in r['hdr'] and r['round'] in ('group', 'group-playoff'):
                    log.append(f'{y} NOT-IN-HEADER {r[side]} {r[c]} {r["hdr"]}')
            if r.get('flag') and r['flag'] in ('n/p', 'w/o') or (r.get('flag') and len(r['flag']) == 1):
                log.append(f'{y} SKIP not played: {r["line"]}'); continue
            keep.append(r)
        apply_details(keep, det, y, log)
        allrows.extend(keep)
    apply_fixes(allrows, log)
    for r in allrows:
        if r['hcc'] and r['acc']: set_neutral(r, log)
        if r.get('flag') and r['hg'] is None: log.append(f'{r["season"]} NO SCORE {r["line"]}')
        for n in r.get('notes', []): log.append(f'{r["season"]} NOTE {r["home"]}-{r["away"]}: {n}')
    write_csv(allrows, outp)
    log = sorted(set(log)); open(os.path.join(dbg, 'lib_early.log'), 'w').write('\n'.join(log) + '\n')
    with open(os.path.join(dbg, 'lib_early.raw.json'), 'w') as f:
        json.dump([{k: v for k, v in r.items() if k != 'stand'} for r in allrows], f, ensure_ascii=False, indent=0)
    print('rows', len(allrows), 'log', len(log))


def write_csv(rows, outp):
    n = 0
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(','))
        for r in sorted(rows, key=lambda r: (r['season'], r['date'] or '', r['home'])):
            if not r['hcc'] or not r['acc'] or r['hcc'] == r['acc'] or r.get('hg') is None: continue
            rnd = r['round'] + ('-forfeit' if r.get('forfeit') else '')
            w.writerow(['LIB', r['season'], r['date'], rnd, r['home'], r['hcc'], r['away'], r['acc'], r['hg'], r['ag'],
                        r.get('aet', 0), r.get('neutral', 0), r.get('src', 'rsssf')])
            n += 1
    print('csv rows', n)


if __name__ == '__main__':
    main()
