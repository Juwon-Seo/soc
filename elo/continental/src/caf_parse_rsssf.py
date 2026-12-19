#!/usr/bin/env python3
"""Parse RSSSF 'African Club Competitions' pages (tablesa/afcupYY.html -> text via caf_totext.py)
into raw match rows.  Countries of group-stage teams and neutral venues are finished in caf_build.py.

usage: python3 -I caf_parse_rsssf.py <txtdir> <out.json> [--debug]

Output: {"matches": [...], "ties": [...], "unparsed": [...], "flagged": [...]}
match: file, line, comp, season, round, leg (1/2/po/single/group), date [y,m,d] (m/d may be None),
       home, hcc, away, acc (RSSSF codes, '' for group lines), hg, ag, aet, places (venue texts),
       notes (footnote texts attached), flags.
"""
import sys, re, json, os

COMP = {'cc': 'CAFCL', 'cwc': 'CAFCW', 'caf': 'CAFCUP', 'confed': 'CAFCC', 'sc': 'CAFSC'}
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MONRE = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?'

ROUND_KW = [
    (r'^(bronze|third place|3rd place)', '3rd'), (r'^final play-?off', 'final-playoff'),
    (r'^semi-?finals?', 'sf'), (r'^quarter-?final group', 'group'), (r'^quarter-?finals?', 'qf'),
    (r'^1/16', 'r32'), (r'^1/8 finals? play-?off', 'playoff'), (r'^1/8', 'r16'),
    (r'^finals?\b', 'final'), (r'^group stage', 'group'), (r'^group\s+\S+\s*$', 'group'),
    (r"^(champions' league|confederation cup|caf cup)\s*$", 'group'),
    (r'^(first round|round 1)', 'r1'), (r'^(second round|round 2)', 'r2'), (r'^(third round|round 3)', 'r3'),
    (r'^preliminary', 'prelim'), (r'losers play-?off|play-?off match', 'playoff'), (r'^(intermediate|play-?off|additional)', 'playoff'),
]
TIE_CODE = re.compile(r'^[A-Z][A-Za-z]{2}$')
TOK = re.compile(r'(\[\d{1,2}-\d{1,2}\][a-z]*)|(\*?\d{1,2}-\d{1,2}[a-z*]*)|(w/o|o/w|O/w|abd|awd|n/p|aet|pen)|\b([a-z]{1,2})\b|(-)')
GROUP_LINE = re.compile(r'^\s*(?:(' + MONRE + r')\s*(\d{1,2})(?:,\s*(\d{4}))?\s*:)?\s*(\S.*?\S)\s+(\d{1,2})-(\d{1,2})([a-z*]*)\s*(.*)$', re.I)
STAND = re.compile(r'^\s*\d{1,2}\.\s*(\S.*?)\s{2,}\d+\s+\d+\s+\d+\s+\d+\s+\d+\s*-\s*\d+')
FOOT = re.compile(r'^([a-z*])\s+(\S.*)$')


def classify_header(s):
    low = s.strip().lower()
    if len(low) > 70: return None
    for pat, code in ROUND_KW:
        if re.search(pat, low): return code
    return None


def one_date(txt):
    """'Feb 14' / 'Apr 5, 1964' / 'Jan 10, 1993' -> (m, d, y|None) or None"""
    m = re.search(r'(' + MONRE + r')\s*(\d{1,2})(?!\d)(?:\s*,\s*(\d{4}))?', txt)
    if not m: return None
    return (MON[m.group(1)[:3].lower()], int(m.group(2)), int(m.group(3)) if m.group(3) else None)


def header_dates(h):
    """'Final (Dec 7 and 20)' -> [(12,7,None),(12,20,None)]; ranges -> None entries."""
    m = re.search(r'\(([^)]*)\)', h)
    if not m: return [], ''
    inner = m.group(1)
    parts = re.split(r'\s+(?:and|&)\s+', inner)
    out = []
    cur = None
    for p in parts:
        if re.search(r'\d\s*-\s*\d|\d,\s*\d{1,2}\b(?!\d)|\bto\b', p) and not re.search(r'\d{4}', p):
            out.append(None)
            mm = re.search(MONRE, p)
            if mm: cur = MON[mm.group(0)[:3].lower()]
            continue
        d = one_date(p)
        if d:
            cur = d[0]; out.append(d); continue
        md = re.match(r'^\s*(\d{1,2})\s*$', p)
        if md and cur:
            out.append((cur, int(md.group(1)), None)); continue
        out.append(None)
    # remaining text (place names) for single matches e.g. 'Final (Cairo, Feb 24, 2006)'
    return out, inner


def parse_tie_rest(line):
    """Return dict with legs, playoff, pens, letters, special (w/o etc.), aet."""
    rest = line[58:] if len(line) > 58 else ''
    toks = []
    for m in TOK.finditer(rest):
        col = 58 + m.start()
        if m.group(1):
            s = m.group(1)
            a, b = re.match(r'\[(\d+)-(\d+)\]', s).groups()
            toks.append(('po', col, int(a), int(b), re.sub(r'^\[\d+-\d+\]', '', s)))
        elif m.group(2):
            s = m.group(2)
            if s.startswith('*'): s = s[1:]; col += 1
            mm = re.match(r'(\d+)-(\d+)([a-z*]*)', s)
            toks.append(('sc', col, int(mm.group(1)), int(mm.group(2)), mm.group(3).replace('*', '')))
        elif m.group(3):
            toks.append(('w', col, m.group(3).lower()))
        elif m.group(4):
            toks.append(('l', col, m.group(4)))
        elif m.group(5):
            toks.append(('dash', col))
    res = {'L1': None, 'L2': None, 'AGG': None, 'PO': None, 'pens': None, 'letters': '', 'special': [], 'aet': False}
    letters = []
    scs = [t for t in toks if t[0] in ('sc', 'po')]
    # pens: last numeric token with 'p' suffix (or followed by 'p'/'pen' token) after a draw
    for i, t in enumerate(toks):
        if t[0] == 'w':
            if t[2] == 'aet': res['aet'] = True
            elif t[2] == 'pen': pass
            else:
                slot = 'L1' if t[1] <= 63 else 'L2' if t[1] <= 68 else 'AGG'
                res['special'].append((slot, t[2]))
        elif t[0] == 'l':
            if t[2] == 'p' and i > 0 and toks[i - 1][0] == 'sc':
                continue
            letters.append(t[2])
        elif t[0] == 'dash':
            res['special'].append(('L2' if t[1] <= 68 else 'AGG', '-'))
    for i, t in enumerate(toks):
        if t[0] not in ('sc', 'po'): continue
        suf = t[4]
        is_pen = False
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if t[0] == 'sc' and (suf.startswith('p') or (nxt and ((nxt[0] == 'w' and nxt[2] == 'pen') or (nxt[0] == 'l' and nxt[2] == 'p')))):
            prev = [x for x in scs if x[1] < t[1]]
            if prev and prev[-1][2] + 0 >= 0:
                is_pen = True
        if is_pen:
            res['pens'] = (t[2], t[3]); suf = suf[1:] if suf.startswith('p') else suf
            if suf.startswith('en'): suf = suf[2:]
            letters.extend(suf); continue
        letters.extend(suf)
        if t[0] == 'po':
            res['PO'] = (t[2], t[3]); continue
        c = t[1]
        slot = 'L1' if c <= 63 else 'L2' if c <= 68 else 'AGG' if c <= 73 else 'PO'
        if res[slot] is not None and slot != 'PO':
            res.setdefault('overflow', []).append((t[2], t[3])); continue
        res[slot] = (t[2], t[3])
    res['letters'] = ''.join(letters)
    return res


def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def split_pair(txt, names):
    """'Al-Ahly (Cairo)-Ismaily' -> (A, B) using group standings names."""
    best = None
    for m in re.finditer(r'\s*-\s*', txt):
        a, b = txt[:m.start()].strip(), txt[m.end():].strip()
        if not a or not b: continue
        ra, rb = match_name(a, names), match_name(b, names)
        sc = (ra is not None) + (rb is not None)
        if best is None or sc > best[0]:
            best = (sc, a, b, ra, rb)
    return best


def match_name(short, names):
    ns = norm(short)
    if not ns: return None
    cands = []
    for full in names:
        nf = norm(full)
        nf0 = norm(re.sub(r'\([^)]*\)', '', full))
        if ns == nf or ns == nf0: return full
        if nf.startswith(ns + ' ') or nf0.startswith(ns) or ns.startswith(nf0) or (' ' + ns + ' ') in (' ' + nf + ' '):
            cands.append(full)
    if len(cands) == 1: return cands[0]
    # token overlap
    st = set(ns.split()) - {'al', 'fc', 'ac', 'as', 'sc', 'de', 'du', 'club', 'cs', 'es', 'us', 'el'}
    best = []
    for full in names:
        ft = set(norm(full).split())
        if st and st <= ft: best.append(full)
    if len(best) == 1: return best[0]
    return None


def season_of(fn):
    y = re.match(r'afcup(\d+)\.txt$', fn).group(1)
    y = int(y)
    if y < 100: y += 1900 if y >= 50 else 2000
    return y


def parse_file(path, fn, out, debug):
    season = season_of(fn)
    lines = [l.rstrip('\n').expandtabs(8).rstrip() for l in open(path, encoding='utf-8', errors='replace')]
    comp = None
    block = None  # current round block

    def new_block(rnd, header, ln):
        return {'round': rnd, 'header': header, 'hdates': header_dates(header)[0], 'hinner': header_dates(header)[1],
                'ties': [], 'gm': [], 'stand': [], 'foot': {}, 'venue': [], 'line': ln, 'lastfoot': None,
                'comp': comp, 'zone': None}

    def flush(b):
        if b is None: return
        out['blocks'].append({k: v for k, v in b.items() if k != 'lastfoot'} | {'file': fn, 'season': season})

    for i, l in enumerate(lines):
        ln = i + 1
        if l.startswith('@@SECTION'):
            flush(block); block = None
            key = l.split()[1]
            comp = COMP.get(key)
            continue
        if comp is None: continue
        s = l.strip()
        if not s:
            if block: block['lastfoot'] = None
            continue
        # tie line
        if len(l) > 57 and TIE_CODE.match(l[25:28]) and l[28:30] == '  ' and l[:25].strip():
            if block is None: block = new_block('?', '', ln)
            t1, c1, t2, c2 = l[:25].strip(), l[25:28], l[30:55].strip(), l[55:58].strip()
            r = parse_tie_rest(l)
            block['ties'].append({'line': ln, 't1': t1, 'c1': c1, 't2': t2, 'c2': c2, 'r': r, 'raw': l,
                                  'venue': block.pop('pending', None), 'hd': block.get('cur_hd')})
            block['lastfoot'] = None
            continue
        if l.startswith(' ') and s.startswith('['):
            continue
        # footnote
        fm = FOOT.match(l)
        if fm and block is not None and (block['ties'] or block['gm']):
            block['foot'][fm.group(1)] = fm.group(2)
            block['lastfoot'] = fm.group(1)
            continue
        if l.startswith('  ') and block is not None and block['lastfoot'] and not s.startswith('['):
            block['foot'][block['lastfoot']] += ' ' + s
            continue
        # standings
        sm = STAND.match(l)
        if sm and block is not None:
            block['stand'].append(sm.group(1).strip())
            continue
        # group match line
        gm = GROUP_LINE.match(l)
        if gm and block is not None and block['round'] in ('group', 'sf', 'final', '3rd', '?') and '-' in gm.group(4) \
                and not re.search(r'\d-\s?\d', gm.group(4)) and (gm.group(1) or l.startswith('    ')):
            block['gm'].append({'line': ln, 'mon': gm.group(1), 'day': gm.group(2), 'yr': gm.group(3),
                                'pair': gm.group(4), 'hg': int(gm.group(5)), 'ag': int(gm.group(6)),
                                'suf': gm.group(7), 'tail': gm.group(8), 'raw': l})
            continue
        if l.startswith(' '):
            continue
        h = classify_header(s)
        if h:
            flush(block)
            block = new_block(h, s, ln)
            continue
        # date sub-header '(Feb 15 and Mar 3)' applying to the following ties
        if block is not None and re.match(r'^\(.*\)$', s) and any(header_dates(s)[0]):
            block['cur_hd'] = header_dates(s)[0]
            continue
        # venue line (after header, or before a single match)
        if block is not None and len(s) < 120 and not s.startswith('NB') and not re.match(r'^[a-z] ', s):
            if not block['ties'] and not block['gm']: block['venue'].append(s)
            block['pending'] = s
            continue
        if block is not None and block['round'] == 'final-playoff' and 'abandon' in s.lower():
            block['foot']['@'] = s
            continue
        if debug and re.search(r'\d-\d', s):
            out['unparsed'].append([fn, ln, l])
    flush(block)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    debug = '--debug' in sys.argv
    out = {'blocks': [], 'unparsed': []}
    for fn in sorted(os.listdir(src)):
        if not re.match(r'afcup\d+\.txt$', fn): continue
        parse_file(os.path.join(src, fn), fn, out, debug)
    json.dump(out, open(dst, 'w'), ensure_ascii=False, indent=0)
    nt = sum(len(b['ties']) for b in out['blocks']); ng = sum(len(b['gm']) for b in out['blocks'])
    print('blocks', len(out['blocks']), 'ties', nt, 'group lines', ng, 'unparsed', len(out['unparsed']))
    if debug:
        for u in out['unparsed']: print('UNPARSED', *u)


if __name__ == '__main__':
    main()
