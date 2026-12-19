#!/usr/bin/env python3
"""Cross-check two-legged ties against English Wikipedia {{TwoLegResult}} rows.
Usage: python3 -I conm_check_wiki.py <all.csv> <wiki_dir>
Wikipedia page files: <wiki_dir>/<YYYY>_Copa_Sudamericana.txt etc. (action=raw)."""
import csv, re, sys, glob, unicodedata, collections

CM = {'Copa_Sudamericana': 'SUD', 'Copa_CONMEBOL': 'CON', 'Supercopa_Libertadores': 'SUP',
      'Copa_Mercosur': 'MER', 'Copa_Merconorte': 'MNO'}
STOP = {'club', 'de', 'cd', 'ca', 'fc', 'sc', 'ec', 'cr', 'se', 'the', 'atletico', 'deportivo', 'dep', 'sport',
        'universidad', 'univ', 'la', 'del', 'el', 'real', 'independiente', 'ldu', 'u', 'cs', 'ad', 'sd', 'ac', 'asuncion', 'quito'}


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\([^)]*\)', ' ', s)
    return [w for w in re.findall(r'[a-z]+', s) if w not in STOP] or re.findall(r'[a-z]+', s)


def same(a, b):
    A, B = norm(a), norm(b)
    return bool(set(A) & set(B))


def clean(t):
    t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", '', t)
    t = re.sub(r"\{\{[^{}]*\}\}", '', t)
    t = re.sub(r"\[\[([^|\]]*\|)?([^\]]*)\]\]", r'\2', t)
    return t.replace("'''", '').replace('&ndash;', '–').strip()


def main():
    rows = list(csv.DictReader(open(sys.argv[1])))
    by = collections.defaultdict(list)
    for r in rows:
        by[(r['comp'], int(r['season']))].append(r)
    n = bad = miss = 0
    for f in sorted(glob.glob(sys.argv[2] + '/*.txt')):
        m = re.search(r'/(\d{4})_(.*)\.txt$', f)
        if not m or m.group(2) not in CM:
            continue
        key = (CM[m.group(2)], int(m.group(1)))
        t = open(f).read()
        for b in re.finditer(r'\{\{\s*TwoLegResult\s*\|(.*?)\}\}\s*$', t, re.M):
            raw = b.group(1)
            parts = [p for p in raw.split('|')]
            # anchors give home side: [[... #Home v Away|score]]
            anc = re.findall(r'#([^|\]]+?) v ([^|\]]+?)\|\s*(\d+)\s*[–-]\s*(\d+)', raw)
            if len(anc) != 2:
                continue
            c = clean(raw).split('|')
            t1 = c[0]
            for (h, a, s1, s2) in anc:
                # score is from team1's perspective
                s1, s2 = int(s1), int(s2)
                if same(h, t1):
                    hg, ag = s1, s2
                else:
                    hg, ag = s2, s1
                cand = [r for r in by[key] if same(r['home'], h) and same(r['away'], a)]
                n += 1
                if not cand:
                    rev = [r for r in by[key] if same(r['home'], a) and same(r['away'], h)]
                    miss += 1
                    print('MISSING', key, h, 'v', a, hg, ag, '| reversed in csv:' if rev else '',
                          ['%s %s-%s %s' % (r['home'], r['hg'], r['ag'], r['away']) for r in rev])
                    continue
                if not any(int(r['hg']) == hg and int(r['ag']) == ag for r in cand):
                    bad += 1
                    print('SCORE', key, h, 'v', a, hg, ag, '| csv:', ['%s-%s' % (r['hg'], r['ag']) for r in cand])
    print('checked', n, 'score mismatches', bad, 'missing', miss)


if __name__ == '__main__':
    main()
