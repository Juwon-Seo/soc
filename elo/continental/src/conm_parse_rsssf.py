#!/usr/bin/env python3
"""Parse RSSSF text pages (Copa Sudamericana, Copa CONMEBOL, Supercopa,
Mercosur, Merconorte) into match rows.

Usage: python3 -I conm_parse_rsssf.py <txt_dir> <out_json>
txt_dir holds the RSSSF pages converted to plain text (conm_fetch.py does it).
Output: list of dict rows (one per match, both legs separate) incl. raw team
names, 3-letter RSSSF codes when the page gives them, footnote marks, line no.
Country resolution and filtering happen in conm_build.py.
"""
import json, re, sys, os

MON = {m: i + 1 for i, m in enumerate(
    'jan feb mar apr may jun jul aug sep oct nov dec'.split())}

PAGES = []
for y, s in [(2002, '02'), (2003, '03'), (2004, '04'), (2005, '05'), (2006, '06'),
             (2007, '07'), (2008, '08'), (2009, '09')] + [(y, str(y)) for y in range(2010, 2017)]:
    PAGES.append(('SUD', y, 'sudamcup' + s))
for y in range(1992, 2000):
    PAGES.append(('CON', y, 'conmebol%02d' % (y % 100)))
for y in range(1988, 1998):
    PAGES.append(('SUP', y, 'supcopa%02d' % (y % 100)))
for y in range(1998, 2002):
    PAGES.append(('MER', y, 'mercosur%02d' % (y % 100)))
    PAGES.append(('MNO', y, 'merconorte%02d' % (y % 100)))

CODES = 'Arg Bra Uru Par Chi Col Per Ecu Ven Bol Mex USA Hon CRi Crc CRC Gua Slv'.split()
CODE_RE = '(?:' + '|'.join(CODES) + ')'
SC = r'(\d+)-(\d+)'

# F1: "Team  Cc  Team  Cc  1-0  0-2  1-2x  4-3p"
F1 = re.compile(r'^\s*(?P<h>\S.*?)(?:\s+|(?<=\)))(?P<hc>' + CODE_RE + r')\s+(?P<a>\S.*?)(?:\s+|(?<=\)))(?P<ac>' + CODE_RE +
                r')\s+(?P<rest>[\*\s]*\d+-\d+.*)$')
# F2: "Team (ARG) - Team (BRA)   1-2  0-1"
F2 = re.compile(r'^\s*(?P<h>\S.*?)\s*\((?P<hc>[A-Z]{3})\)\s*-\s*(?P<a>\S.*?)\s*\((?P<ac>[A-Z]{3})\)\s+(?P<rest>\d+-\d+.*)$')
# F3: "29 Jul: Team - Team   2-1" (date optional)
F3 = re.compile(r'^\s*(?:(?P<d>\d{1,2})\s+(?P<m>[A-Za-z]{3})(?:uary|ruary|ch|il|e|y|ust|tember|t|ober|ember)?\s*:)?\s*(?P<teams>[^\[\]:]+?)\s+(?P<hg>\d+)-(?P<ag>\d+)(?P<rest>.*)$')
# F4: "Team   2-1 Team   [Aug 27]"
F4 = re.compile(r'^\s*(?P<h>[^\d\[\s][^\[\]]*?)\s+(?P<hg>\d+)-(?P<ag>\d+)\s+(?P<a>[^\d\[\s][^\[\]]*[^\s\[\]])\s*(?:\[(?P<m>[A-Za-z]{3})(?:uary|ruary|ch|il|e|y|ust|tember|t|ober|ember)?\.?\s+(?P<d>\d{1,2})[\],;])?(?P<rest>.*)$')
# date headers
DH = re.compile(r'[\(\[]\s*(?P<m1>[A-Za-z]{3})(?:uary|ruary|ch|il|e|y|ust|tember|t|ober|ember)?\.?\s+(?P<d1>\d{1,2})\s*(?:and|-|&|,)\s*(?:(?P<m2>[A-Za-z]{3})(?:uary|ruary|ch|il|e|y|ust|tember|t|ober|ember)?\.?\s+)?(?P<d2>\d{1,2})\s*(?:,\s*(?P<yr>\d{4}))?\s*[\)\]]')
DH1 = re.compile(r'^\s*[\(\[]\s*(?P<m1>[A-Za-z]{3})(?:uary|ruary|ch|il|e|y|ust|tember|t|ober|ember)?\.?\s+(?P<d1>\d{1,2})\s*[\)\]]\s*$')


def mon(s):
    return MON.get((s or '').lower()[:3])


def main():
    txtdir, out = sys.argv[1], sys.argv[2]
    rows = []
    for comp, year, page in PAGES:
        p = os.path.join(txtdir, page + '.txt')
        lines = open(p, encoding='utf-8').read().split('\n')
        rnd = ''
        legsec = False
        dates = None
        cur_date = None
        for ln, line in enumerate(lines, 1):
            s = line.rstrip()
            if not s.strip():
                continue
            low = s.strip().lower()
            # stop at lineups / details of finals
            if re.match(r'^(1st|2nd|first|second) leg', low) or low.startswith('topscorer') or low.startswith('about this document'):
                if low.startswith('topscorer') or low.startswith('about this'):
                    break
            # round headers
            if re.match(r'^\s*(preliminary|first|second|third|1st|2nd|3rd|round|quarter|semi|final|group|section|eighth|octav|round of|last 16|pre-|playoff|play-off|knock|zone|zona|stage|phase)', low) and not re.search(r'\d+-\d+', s):
                if re.match(r'^\s*(first|second|1st|2nd) leg', low):
                    legsec = True
                else:
                    rnd = s.strip()
                    legsec = False
                    dates = None
                    cur_date = None
            m = DH.search(s)
            if m and mon(m.group('m1')) and (not m.group('m2') or mon(m.group('m2'))) and \
                    int(m.group('d1')) <= 31 and int(m.group('d2')) <= 31 and len(s.strip()) < 60 and re.match(r'^[A-Za-z \-]*[\(\[][^\]\)]*[\)\]]\s*$', s.strip()):
                dates = (mon(m.group('m1')), int(m.group('d1')), mon(m.group('m2') or m.group('m1')), int(m.group('d2')))
                if re.match(r'^\s*(final|semi|quarter|first|second|round)', low):
                    rnd = s.strip()
                continue
            m = DH1.match(s)
            if m and mon(m.group('m1')) and int(m.group('d1')) <= 31:
                dates = (mon(m.group('m1')), int(m.group('d1')), None, None)
                continue
            if re.match(r'^\s*\d+\.\s*\S', s):  # table
                continue
            if s.strip().startswith('['):
                continue
            m = F1.match(s)
            fmt = None
            if m:
                fmt = 'F1'
            else:
                m = F2.match(s)
                if m:
                    fmt = 'F2'
            if fmt:
                rest = m.group('rest')
                scs = re.findall(r'(\*?)(\d+)-(\d+)((?:\s?(?:pk|pen|p\.?)(?![a-z]))|[a-zA-Z\.\*]*)', rest)
                scs = [(a, b, c, d.strip()) for a, b, c, d in scs]
                h, a = m.group('h').strip(), m.group('a').strip()
                base = dict(comp=comp, season=year, page=page, line=ln, round=rnd, fmt=fmt,
                            hc=m.group('hc'), ac=m.group('ac'), raw=s.strip(), dates=dates)
                legs = [x for x in scs if not x[3].lower().startswith('p')]
                tm = re.findall(r'(?<=\d)([a-z])(?=\s|$)', rest)
                base['tiemarks'] = [x for x in tm if x != 'p']
                # two legs given when >=2 non-penalty scores
                if len(legs) >= 2:
                    s1, s2 = legs[0], legs[1]
                    rows.append(dict(base, legsec=legsec, home=h, away=a, hg=int(s1[1]), ag=int(s1[2]), leg=1,
                                     mark=s1[3]))
                    rows.append(dict(base, legsec=legsec, home=a, away=h, hc=m.group('ac'), ac=m.group('hc'), hg=int(s2[2]), ag=int(s2[1]), leg=2,
                                     mark=(legs[2][3] if len(legs) > 2 else s2[3])))
                elif len(legs) == 1:
                    s1 = legs[0]
                    rows.append(dict(base, legsec=legsec, home=h, away=a, hg=int(s1[1]), ag=int(s1[2]), leg=0, mark=s1[3]))
                continue
            m = F3.match(s)
            if m and (' - ' in m.group('teams') or m.group('teams').count('-') == 1):
                t = m.group('teams').strip()
                parts = t.split(' - ') if ' - ' in t else t.split('-')
                if len(parts) == 2 and all(re.search('[A-Za-z]', x) for x in parts):
                    if m.group('d'):
                        cur_date = (mon(m.group('m')), int(m.group('d')))
                    rows.append(dict(legsec=legsec, comp=comp, season=year, page=page, line=ln, round=rnd, fmt='F3',
                                     home=parts[0].strip(), away=parts[1].strip(), hc=None, ac=None,
                                     hg=int(m.group('hg')), ag=int(m.group('ag')), leg=0,
                                     mark=m.group('rest').strip(), raw=s.strip(),
                                     dates=(cur_date[0], cur_date[1], None, None) if cur_date else dates))
                    continue
            m = F4.match(s)
            if m and re.search('[A-Za-z]{3}', m.group('a')) and not re.match(r'^\s*\d', s):
                dd = (mon(m.group('m')), int(m.group('d')), None, None) if m.group('d') else dates
                rows.append(dict(legsec=legsec, comp=comp, season=year, page=page, line=ln, round=rnd, fmt='F4',
                                 home=m.group('h').strip(), away=m.group('a').strip(), hc=None, ac=None,
                                 hg=int(m.group('hg')), ag=int(m.group('ag')), leg=0,
                                 mark=m.group('rest').strip(), raw=s.strip(), dates=dd))
                continue
            if re.search(r'\b\d+-\d+\b', s) and re.search('[A-Za-z]{3}', s):
                rows.append(dict(legsec=legsec, comp=comp, season=year, page=page, line=ln, round=rnd, fmt='UNPARSED', raw=s.strip()))
    json.dump(rows, open(out, 'w'), ensure_ascii=False, indent=0)
    print(len(rows), 'rows')


if __name__ == '__main__':
    main()
