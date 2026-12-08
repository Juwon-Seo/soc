#!/usr/bin/env python3
"""Compare RSSSF-derived CAF games (caf.csv.debug.json, all games incl. same-country) with Wikipedia
(caf_wiki_extract.py output).  Per competition-season counts, unmatched games both ways, finals.

usage: python3 -I caf_check_wiki.py <caf.csv.debug.json> <wiki.json> <out_matched.json> [--list]
out_matched.json: {"file:line:leg": true} for RSSSF games found in Wikipedia (-> src rsssf+wikipedia).
"""
import sys, json, re, collections, unicodedata

STOP = {'al', 'fc', 'ac', 'as', 'sc', 'de', 'du', 'club', 'cs', 'es', 'us', 'el', 'the', 'f', 'c', 'sporting',
        'football', 'sports', 'sport', 'athletic', 'united', 'city', 'real', 'stade', 'union', 'jeunesse', 'olympique'}


def toks(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return {t for t in re.split(r'[^a-z0-9]+', s) if len(t) >= 3 and t not in STOP}


def name_ok(a, b):
    ta, tb = toks(a), toks(b)
    if ta & tb: return True
    # prefix overlap (Ahly/Ahli, Merreikh/Merrikh)
    for x in ta:
        for y in tb:
            if len(x) >= 4 and len(y) >= 4 and (x[:4] == y[:4]): return True
    return False


def main():
    rs = json.load(open(sys.argv[1])); wk = json.load(open(sys.argv[2])); outp = sys.argv[3]
    lst = '--list' in sys.argv
    W = collections.defaultdict(list)
    for w in wk: W[(w['comp'], w['season'])].append(w)
    R = collections.defaultdict(list)
    for r in rs: R[(r['comp'], r['season'])].append(r)
    matched = {}
    report = []
    for key in sorted(set(R) | set(W), key=lambda k: (k[0], k[1])):
        rr, ww = R.get(key, []), list(W.get(key, []))
        used = set()
        unm_r = []
        for r in rr:
            hit = None
            for i, w in enumerate(ww):
                if i in used: continue
                for sw in (False, True):
                    wh, wa, wg1, wg2, whc, wac = (w['home'], w['away'], w['hg'], w['ag'], w['hcc'], w['acc'])
                    if sw: wh, wa, wg1, wg2, whc, wac = wa, wh, wg2, wg1, wac, whc
                    if (wg1, wg2) != (r['hg'], r['ag']): continue
                    okh = (whc == r['home_cc']) if whc and r['home_cc'] and whc == whc.upper() and len(whc) == 3 else name_ok(wh, r['home'])
                    oka = (wac == r['away_cc']) if wac and r['away_cc'] and wac == wac.upper() and len(wac) == 3 else name_ok(wa, r['away'])
                    if okh and oka and (whc or wac or name_ok(wh, r['home']) or name_ok(wa, r['away'])):
                        hit = (i, sw); break
                if hit: break
            if hit:
                used.add(hit[0])
                w = ww[hit[0]]
                matched['%s:%d:%s' % (r['_file'], r['_line'], r['_leg'])] = {'aet': bool(w['aet'])}
                if bool(w['aet']) != bool(r['aet']) and not hit[1]:
                    report.append(('AET', key, r['home'], r['away'], r['hg'], r['ag'], 'rsssf', r['aet'], 'wiki', w['aet']))
            else:
                unm_r.append(r)
        unm_w = [w for i, w in enumerate(ww) if i not in used]
        cross_r = sum(1 for r in rr if r['home_cc'] != r['away_cc'])
        print('SEASON %s %d rsssf_games %d (cross %d) wiki_games %d matched %d rsssf_only %d wiki_only %d' % (
            key[0], key[1], len(rr), cross_r, len(ww), len(rr) - len(unm_r), len(unm_r), len(unm_w)))
        if lst:
            for r in unm_r: print('   RS-only', r['round'], r['date'], r['home'], r['home_cc'], r['hg'], '-', r['ag'], r['away'], r['away_cc'], r['_file'], r['_line'])
            for w in unm_w: print('   WK-only', w['sect'][:25], w['kind'], w['home'], w['hcc'], w['hg'], '-', w['ag'], w['away'], w['acc'], w['page'][:45])
        # finals
        fr = [r for r in rr if r['round'] == 'final']
        fw = [w for w in ww if w['final']]
        if fw and fr:
            sr = sorted((r['hg'] + r['ag'], abs(r['hg'] - r['ag'])) for r in fr)
            sw_ = sorted((w['hg'] + w['ag'], abs(w['hg'] - w['ag'])) for w in fw)
            if sr != sw_:
                report.append(('FINAL', key, [(r['home'], r['hg'], r['ag'], r['away']) for r in fr], [(w['home'], w['hg'], w['ag'], w['away']) for w in fw]))
    for x in report: print(*x)
    json.dump(matched, open(outp, 'w'))
    print('matched', len(matched), 'of', len(rs))


if __name__ == '__main__':
    main()
