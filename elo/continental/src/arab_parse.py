#!/usr/bin/env python3
"""Parse RSSSF Arab club competition pages (tablesa/arabchampYY, arabcwcYY,
arabsupYY) into raw match rows.

Usage: python3 -I arab_parse.py <txt_dir> <out_json>
Line formats handled:
  S  "[date] Team   2-1 Team   [note]"          (date: 27- 7-89, 21-10, Sep 23)
  C  "Team  Cod  Team  Cod   1-2  0-1  1-3x"     (two legs, then aggregate)
  D  "Dec 10: Team-Team        1-1 (in Riyadh)"  (teams split later)
Each row keeps: comp, page, line, sec (latest header), stage (latest stage
header), hdr_dates (date given in a header like "Round 1 [Sep 23]"), date,
home, away, hg, ag, note, raw, fmt, leg, codes, foot (footnote letter).
Per page also: tables {name: country text}, foot {letter: text}.
Countries / venues / years are resolved in arab_build.py.
"""
import json, os, re, sys

PAGES = [('ARCL', 'arabchamp%s' % s) for s in
         '82 84 85 86 87 88 89 90 92 93 94 95 96 97 98 99 00 01 02 03 04 05 06 07 08 09 2013'.split()]
PAGES += [('ARCW', 'arabcwc%s' % s) for s in '89 91 92 93 94 95 96 97 98 99 00 01'.split()]
PAGES += [('ARSC', 'arabsup%s' % s) for s in '92 95 96 97 98 99 00 01'.split()]

MONS = 'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec'
DATE = (r'(?:(?P<d>\d{1,2}-\s?\d{1,2}(?:-\d{2,4})?|\d{1,2}[./]\d{1,2}(?:[./]\d{2,4})?|(?:' + MONS +
        r')[a-z]*\.?\s+\d{1,2}|\d{1,2}\s+(?:' + MONS + r')[a-z]*)\s*:?\s+)?')
SCORE = re.compile(r'^\s*' + DATE + r'(?P<h>[^\d\s\[(][^\[\]\d]*?)\s+(?P<hg>\d{1,2})\s*-\s*(?P<ag>\d{1,2})(?:\s+|(?=[a-z]))(?P<a>[^\d\s\[][^\[\]]*?)\s*(?P<note>(?:\[|\((?=[a-z\d?])).*)?$')
CODES = 'Syr|Sau|Irq|Kuw|Leb|Jor|Bah|Oma|Omn|Yem|Tun|Lby|Lib|Mtn|Mau|Egy|Sud|Mor|Alg|Pal|Qat|UAE|Com|Dji|Som'
TWO = re.compile(r'^\s*(?P<h>\S.*?)(?:\s+|(?<=\)))(?P<hc>' + CODES + r')\s+(?P<a>\S.*?)(?:\s+|(?<=\)))(?P<ac>' + CODES + r')\s+(?P<rest>(?:awd|o/w|w/o|[\*\s]*\d+-\d+).*)$')
S2 = re.compile(r'^\s*(?P<h>[^\d\s\[(][^\[\]\d]*?)\s+(?P<g1>\d+)-(?P<g2>\d+)\s+(?P<g3>\d+)-(?P<g4>\d+)\s+(?P<a>[^\d\s\[][^\[\]\d]*?)\s*(?P<note>\[.*)?$')
DASH = re.compile(r'^\s*(?P<d>(?:' + MONS + r')\s+\d{1,2})\s*:\s*(?P<teams>.+?)\s+(?P<hg>\d+)-(?P<ag>\d+)\s*(?P<note>.*)$')
TABLE = re.compile(r'^\s*[\d\-]+\.\s*(?P<n>.*?)\s{2,}\d+\s+\d+\s+\d+\s+\d+\s+\d+\s*-\s*\d+\s+-?\d+\s*(?:\[(?P<c>[^\]]+)\])?')
STAGE = re.compile(r'^\s*(zone|preliminary|qualif(?:ying|ication)|final (stage|tournament|round)|first round|second round|third round|'
                   r'round of|quarter-?final group|group stage|'
                   r'first stage|second stage|eastern|western|asian|african|gulf|.*section)', re.I)
HDRDATE = re.compile(r'[\[(]\s*((?:' + MONS + r')[a-z]*\.?\s+\d{1,2})\s*(?:[\])]|,\s*(?:19|20)\d\d)')


def main():
    td, out = sys.argv[1], sys.argv[2]
    res, pages = [], {}
    for comp, page in PAGES:
        txt = open(os.path.join(td, 'tablesa_' + page + '.txt'), encoding='utf-8').read()
        lines = txt.replace('\t', '    ').replace(' ', ' ').split('\n')
        sec, stage, tables, foot, inbr, hdate, lastdate, ctx, stabs = '', '', {}, {}, 0, '', '', [], {}
        for ln, s in enumerate(lines, 1):
            st = s.strip()
            if st == 'overview file' or st.startswith('About this document'):
                break
            if not st:
                continue
            m = re.match(r'^\[\s*((?:' + MONS + r')[a-z]*\.?\s+\d{1,2})(?:\s*(?:and|,)\s*\d{1,2})?\s*(?:,[^\]]*)?\]$', st)
            if inbr == 0 and m:  # "[Jul 7]" date line before the matches
                hdate = m.group(1)
                lastdate = ''
                ctx.append(st)
                continue
            if inbr > 0 or st.startswith('['):
                inbr = max(inbr + s.count('[') - s.count(']'), 0)
                continue
            m = re.match(r'^([a-z])\s+((?:1st|2nd|both|played|match|1st leg|2nd leg).*)$', st)
            if m:
                foot.setdefault(m.group(1), []).append((ln, m.group(2)))
                continue
            m = TABLE.match(s)
            if m:
                tables[m.group('n').strip()] = (m.group('c') or '').strip()
                stabs.setdefault(' | '.join(ctx), []).append((m.group('n').strip(), (m.group('c') or '').strip()))
                continue
            base = dict(comp=comp, page=page, line=ln, sec=sec, stage=stage, ctx=' | '.join(ctx), raw=st)
            m = TWO.match(s)
            if m:
                rest = m.group('rest')
                scs = re.findall(r'(\*?)(\d+)-(\d+)([a-zA-Z\.]*)|awd|o/w|w/o', rest)
                awd = [i for i, x in enumerate(scs) if not x[1]]
                legs = [x for x in scs if x[1] and not x[3].lower().startswith('p')]
                if awd and awd[0] < 2:
                    print('awarded leg in', page, ln, rest.strip())
                if not legs:
                    continue
                if re.match(r'(awd|o/w|w/o)', rest.strip()):  # first leg awarded: keep the played second leg only
                    x = legs[0]
                    res.append(dict(base, fmt='C', codes=(m.group('ac'), m.group('hc')), foot='', note=rest.strip(), date='',
                                    home=m.group('a').strip(), away=m.group('h').strip(), hg=int(x[2]), ag=int(x[1]), leg=2))
                    continue
                if awd and awd[0] == 1:  # second leg awarded: keep the first leg only
                    legs = legs[:1]
                fl = (re.findall(r'\d+-\d+([a-z])\b', rest) or [''])[-1]
                b = dict(base, fmt='C', codes=(m.group('hc'), m.group('ac')), foot=fl, note=rest.strip(), date='')
                h, a = m.group('h').strip(), m.group('a').strip()
                if len(legs) >= 2:
                    res.append(dict(b, home=h, away=a, hg=int(legs[0][1]), ag=int(legs[0][2]), leg=1))
                    res.append(dict(b, home=a, away=h, hg=int(legs[1][2]), ag=int(legs[1][1]), leg=2,
                                    codes=(m.group('ac'), m.group('hc'))))
                    if len(legs) >= 3:  # aggregate check
                        ah, aa = int(legs[0][1]) + int(legs[1][1]), int(legs[0][2]) + int(legs[1][2])
                        if (ah, aa) != (int(legs[2][1]), int(legs[2][2])):
                            res[-1]['aggwarn'] = rest.strip()
                elif legs:
                    res.append(dict(b, home=h, away=a, hg=int(legs[0][1]), ag=int(legs[0][2]), leg=0))
                continue
            m = S2.match(s)
            if m:  # two legs on one line: "Team (QAT)  3-2 1-2 Team (KUW)"
                b = dict(base, fmt='S', date='', hdate='', note=(m.group('note') or '').strip())
                h, a = m.group('h').strip(), m.group('a').strip()
                res.append(dict(b, home=h, away=a, hg=int(m.group('g1')), ag=int(m.group('g2')), leg=1))
                res.append(dict(b, home=a, away=h, hg=int(m.group('g4')), ag=int(m.group('g3')), leg=2))
                print('two-leg S line', page, ln, st)
                continue
            m = DASH.match(s)
            if m:
                res.append(dict(base, fmt='D', date=m.group('d'), teams=m.group('teams').strip(),
                                hg=int(m.group('hg')), ag=int(m.group('ag')), note=m.group('note').strip(), leg=0))
                continue
            m = SCORE.match(s)
            if m and re.match(r'(?i)(NB|zone|note|final|group|round|semi|quarter|played|held)\b', st) or re.search(r'(?i)awarded|withdrew|forfeit', st):
                m = None
            if m and re.search('[A-Za-z]{2}', m.group('a')):
                note = m.group('note') or ''
                inbr = max(note.count('[') - note.count(']'), 0)
                d = (m.group('d') or '').strip()
                if d:
                    lastdate = d
                elif s.startswith('   '):
                    d = lastdate  # indented continuation line shares the date above
                res.append(dict(base, fmt='S', date=d, hdate=hdate, home=m.group('h').strip(), away=m.group('a').strip(),
                                hg=int(m.group('hg')), ag=int(m.group('ag')), note=note.strip(), leg=0))
                continue
            if re.search(r'\d+-\d+', s) and re.search('[A-Za-z]{3}', s) and not st.startswith('NB') and 'n/p' not in s \
                    and (s.startswith(' ') or re.search(r'\b(?:' + CODES + r')\b', s)):
                res.append(dict(base, fmt='UNPARSED'))
                continue
            if not s.startswith(' ') and len(st) < 140:
                sec = st
                lastdate = ''
                m = HDRDATE.search(st)
                hdate = m.group(1) if m else ('' if not re.match(r'(?i)round \d', st) else '')
                if STAGE.match(st):
                    stage = st
                    ctx = [st]
                else:
                    ctx.append(st)
        pages[page] = dict(tables=tables, foot=foot, stabs=stabs)
    json.dump(dict(rows=res, pages=pages), open(out, 'w'), ensure_ascii=False, indent=0)
    print(len([r for r in res if r['fmt'] != 'UNPARSED']), 'rows,',
          len([r for r in res if r['fmt'] == 'UNPARSED']), 'unparsed')


if __name__ == '__main__':
    main()
