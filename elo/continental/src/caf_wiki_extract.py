#!/usr/bin/env python3
"""Extract played matches from English Wikipedia wikitext of CAF club cup editions (check source).

usage: python3 -I caf_wiki_extract.py <wikidir> <out.json>
Reads {{TwoLegResult|t1|c1|agg|t2|c2|leg1|leg2}} rows and {{football box}} / {{footballbox collapsible}}
single games.  Output rows: comp, season, page, kind (leg1/leg2/single), home, hcc, away, acc, hg, ag,
aet, date, final (bool, inside a '==Final==' section).  Duplicates across main page and sub-pages
(same link targets and score) are removed.
"""
import sys, os, re, json

PAGES = [(re.compile(r'^(\d{4})_African_Cup_of_Champions_Clubs'), 'CAFCL'), (re.compile(r'^(\d{4})_CAF_Champions_League'), 'CAFCL'),
         (re.compile(r"^(\d{4})_African_Cup_Winners_Cup"), 'CAFCW'), (re.compile(r'^(\d{4})_CAF_Cup'), 'CAFCUP'),
         (re.compile(r'^(\d{4})_CAF_Confederation_Cup'), 'CAFCC'), (re.compile(r'^(\d{4})_CAF_Super_Cup'), 'CAFSC')]
CNAME = {'upper volta': 'BFA', 'dahomey': 'BEN', 'zaire': 'COD', 'central african republic': 'CTA', 'congo': 'CGO',
         'congo-brazzaville': 'CGO', 'congo-kinshasa': 'COD', 'dr congo': 'COD', 'ivory coast': 'CIV',
         'zanzibar': 'ZAN', 'reunion': 'REU', 'réunion': 'REU', 'swaziland': 'SWZ', 'eswatini': 'SWZ',
         'south africa': 'RSA', 'cape verde': 'CPV', 'guinea-bissau': 'GNB', 'equatorial guinea': 'EQG',
         'rhodesia': 'ZIM', 'malagasy republic': 'MAD', 'south sudan': 'SSD', 'sao tome and principe': 'STP',
         'são tomé and príncipe': 'STP', 'mauritius': 'MRI', 'mauritania': 'MTN', 'niger': 'NIG', 'nigeria': 'NGA',
         'cameroon': 'CMR', 'egypt': 'EGY', 'morocco': 'MAR', 'algeria': 'ALG', 'tunisia': 'TUN', 'libya': 'LBY',
         'sudan': 'SUD', 'ghana': 'GHA', 'senegal': 'SEN', 'mali': 'MLI', 'guinea': 'GUI', 'kenya': 'KEN',
         'uganda': 'UGA', 'tanzania': 'TAN', 'zambia': 'ZAM', 'zimbabwe': 'ZIM', 'angola': 'ANG', 'gabon': 'GAB',
         'togo': 'TOG', 'benin': 'BEN', 'burkina faso': 'BFA', 'liberia': 'LBR', 'sierra leone': 'SLE',
         'gambia': 'GAM', 'ethiopia': 'ETH', 'somalia': 'SOM', 'madagascar': 'MAD', 'malawi': 'MWI',
         'mozambique': 'MOZ', 'botswana': 'BOT', 'lesotho': 'LES', 'namibia': 'NAM', 'rwanda': 'RWA',
         'burundi': 'BDI', 'united arab republic': 'EGY', 'côte divoire': 'CIV', 'cote divoire': 'CIV',
         'democratic republic of the congo': 'COD', 'republic of the congo': 'CGO', 'chad': 'CHA', 'seychelles': 'SEY', 'comoros': 'COM', 'djibouti': 'DJI', 'eritrea': 'ERI'}
FIX = {'ZAI': 'COD', 'RSA': 'RSA', 'SAF': 'RSA', 'CAR': 'CTA', 'BUR': 'BFA', 'UPV': 'BFA', 'DAH': 'BEN', 'SWA': 'SWZ',
       'MAU': 'MRI', 'MTN': 'MTN', 'NIR': 'NIG', 'TCH': 'CHA', 'CGO': 'CGO', 'DRC': 'COD', 'ZAN': 'ZAN', 'REU': 'REU',
       'NGR': 'NGA', 'SDN': 'SUD', 'COG': 'CGO', 'ZMB': 'ZAM', 'SYC': 'SEY', 'AGO': 'ANG', 'DZA': 'ALG', 'GEQ': 'EQG',
       'GNQ': 'EQG', 'MUS': 'MRI', 'TCD': 'CHA', 'MDG': 'MAD', 'ZWE': 'ZIM', 'BWA': 'BOT', 'ZAF': 'RSA', 'NER': 'NIG',
       'TZA': 'TAN', 'CAF': 'CTA', 'UAR': 'EGY', 'COM': 'COM', 'SSD': 'SSD', 'ERI': 'ERI'}


def cc_of(s):
    s = re.sub(r'\{\{[^}]*\}\}|<[^>]+>|\[\[|\]\]|\'', '', s).strip()
    if re.match(r'^[A-Z]{3}$', s): return FIX.get(s, s)
    return CNAME.get(s.lower(), s)


def link(s):
    m = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", s)
    if m: return m.group(1).strip(), (m.group(2) or m.group(1)).strip()
    t = re.sub(r"\{\{[^}]*\}\}|'''?|<[^>]+>", '', s).strip()
    return t, t


def score(s):
    s = s.replace('&ndash;', '–').replace('&nbsp;', ' ')
    m = re.search(r'(\d+)\s*[–\-−]\s*(\d+)', re.sub(r'\{\{pen\|[^}]*\}\}|\([^)]*pen[^)]*\)|<sup>.*?</sup>', '', s))
    if not m: return None
    aet = bool(re.search(r'a\.e\.t|\{\{aet\}\}|\baet\b|extra time', s, re.I))
    return int(m.group(1)), int(m.group(2)), aet


def split_params(body):
    out, depth, cur = [], 0, ''
    i = 0
    while i < len(body):
        c2 = body[i:i + 2]
        if c2 in ('{{', '[['): depth += 1; cur += c2; i += 2; continue
        if c2 in ('}}', ']]'): depth -= 1; cur += c2; i += 2; continue
        if body[i] == '|' and depth == 0: out.append(cur); cur = ''; i += 1; continue
        cur += body[i]; i += 1
    out.append(cur)
    return out


def templates(txt, name_re):
    for m in re.finditer(r'\{\{\s*(' + name_re + r')\b', txt, re.I):
        i, depth = m.start(), 0
        j = i
        while j < len(txt):
            if txt[j:j + 2] == '{{': depth += 1; j += 2; continue
            if txt[j:j + 2] == '}}':
                depth -= 1; j += 2
                if depth == 0: break
                continue
            j += 1
        yield m.start(), txt[m.end():j - 2]


def main():
    src, dst = sys.argv[1], sys.argv[2]
    rows, seen = [], set()
    for fn in sorted(os.listdir(src)):
        if not fn.endswith('.txt'): continue
        comp = season = None
        for pat, c in PAGES:
            m = pat.match(fn)
            if m: comp, season = c, int(m.group(1)); break
        if not comp: continue
        txt = open(os.path.join(src, fn)).read()
        txt = re.sub(r'<!--.*?-->', '', txt, flags=re.S)
        heads = [(m.start(), m.group(1).strip().lower()) for m in re.finditer(r'^==+\s*(.*?)\s*==+\s*$', txt, re.M)]

        def sect(pos):
            h = [x for p, x in heads if p < pos]
            return h[-1] if h else ''

        def add(r):
            ks = [(r['comp'], r['season'], 'N', r['home'], r['away'], r['hg'], r['ag'])]
            if r['hcc'] and r['acc'] and r['hcc'] != r['acc']:
                ks.append((r['comp'], r['season'], 'C', r['hcc'], r['acc'], r['hg'], r['ag']))
            if any(k in seen for k in ks): return
            seen.update(ks); rows.append(r)
        for pos, body in templates(txt, r'TwoLegResult'):
            p = split_params(body)[1:]
            pos_p = [x for x in p if '=' not in x.split('[[')[0] or re.match(r'^\s*\d', x)]
            if len(pos_p) < 7: continue
            t1, c1, agg, t2, c2, l1, l2 = pos_p[:7]
            (k1, n1), (k2, n2) = link(t1), link(t2)
            for kind, s, h, hc, a, ac in (('leg1', l1, k1, c1, k2, c2), ('leg2', l2, k2, c2, k1, c1)):
                sc = score(s)
                if not sc: continue
                g1, g2, aet = sc
                hg, ag = (g1, g2) if kind == 'leg1' else (g2, g1)
                add({'comp': comp, 'season': season, 'page': fn, 'kind': kind, 'home': h, 'hcc': cc_of(hc), 'away': a,
                     'acc': cc_of(ac), 'hg': hg, 'ag': ag, 'aet': aet, 'date': None, 'final': 'final' == sect(pos),
                     'sect': sect(pos)})
        for pos, body in templates(txt, r'football ?box(?: collapsible)?'):
            d = {}
            for x in split_params(body)[1:]:
                if '=' in x:
                    k, v = x.split('=', 1); d[k.strip().lower()] = v.strip()
            if 'score' not in d or 'team1' not in d: continue
            sc = score(d['score'])
            if not sc: continue
            if re.search(r'awarded|w/o|walkover|forfeit|\{\{awd', d['score'], re.I): continue
            (k1, n1), (k2, n2) = link(d.get('team1', '')), link(d.get('team2', ''))
            f1 = re.search(r'\{\{(?:flagicon|fbaicon|flag)\|([A-Za-z ]+)', d.get('team1', ''))
            f2 = re.search(r'\{\{(?:flagicon|fbaicon|flag)\|([A-Za-z ]+)', d.get('team2', ''))
            sc_aet = sc[2] or bool(re.search(r'yes|y', d.get('aet', '')))
            add({'comp': comp, 'season': season, 'page': fn, 'kind': 'single', 'home': k1, 'hcc': cc_of(f1.group(1)) if f1 else None,
                 'away': k2, 'acc': cc_of(f2.group(1)) if f2 else None, 'hg': sc[0], 'ag': sc[1], 'aet': sc_aet,
                 'date': re.sub(r'\{\{[^|]*\|', '', d.get('date', '')).strip('} '), 'stadium': d.get('stadium', ''),
                 'final': sect(pos).startswith('final'), 'sect': sect(pos)})
    json.dump(rows, open(dst, 'w'), ensure_ascii=False, indent=0)
    print('wiki matches', len(rows))


if __name__ == '__main__':
    main()
