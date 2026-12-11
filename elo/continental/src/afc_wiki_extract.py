#!/usr/bin/env python3
"""Extract (team name -> flag code) pairs and football boxes from Wikipedia raw wikitext pages.
usage: afc_wiki_extract.py WPDIR OUT.json
Output: {edition_key: {"flags": [[name, code], ...], "boxes": [{date, t1, c1, t2, c2, score, aet, stadium}]}}
edition_key = COMP|season (season = end year, matched to RSSSF labels)."""
import json, os, re, sys

ACC_WIKI = ["1985_86", "1986", "1987", "1988_89", "1989_90", "1990_91", "1991", "1992_93", "1993_94",
            "1994_95", "1995", "1996_97", "1997_98", "1998_99", "1999_2000", "2000_01", "2001_02"]
ACC_SEASON = dict(zip(ACC_WIKI, range(1986, 2003)))
ACW_WIKI = ["1990_91", "1991_92", "1992_93", "1993_94", "1994_95", "1995", "1996_97", "1997_98",
            "1998_99", "1999_2000", "2000_01", "2001_02"]
ACW_SEASON = dict(zip(ACW_WIKI, range(1991, 2003)))
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july',
                                          'august', 'september', 'october', 'november', 'december'])}
FLAGFIX = {'KOR': 'KOR', 'PRK': 'PRK', 'MAL': 'MAS', 'MYS': 'MAS', 'INA': 'IDN', 'SRI': 'SRI', 'LKA': 'SRI',
           'TAI': 'TPE', 'TWN': 'TPE', 'MDV': 'MDV', 'MAC': 'MAC', 'HKG': 'HKG', 'YMD': 'YEM', 'YAR': 'YEM',
           'BRN': 'BHR', 'BAH': 'BHR', 'OMN': 'OMA', 'LBN': 'LIB', 'LEB': 'LIB', 'SAU': 'KSA', 'ARE': 'UAE',
           'VNM': 'VIE', 'PSE': 'PLE', 'KYR': 'KGZ', 'TJK': 'TJK', 'MNG': 'MNG', 'MON': 'MNG', 'BGD': 'BAN',
           'NPL': 'NEP', 'IRI': 'IRN', 'GUM': 'GUM', 'Saudi Arabia': 'KSA', 'South Korea': 'KOR', 'Japan': 'JPN',
           'China': 'CHN', 'Qatar': 'QAT', 'Iran': 'IRN', 'United Arab Emirates': 'UAE', 'Iraq': 'IRQ',
           'Kuwait': 'KUW', 'Uzbekistan': 'UZB', 'Australia': 'AUS', 'Thailand': 'THA', 'Indonesia': 'IDN',
           'USA': 'USA', 'MEX': 'MEX', 'North Yemen': 'YEM', 'South Yemen': 'YEM', 'Bahrain': 'BHR', 'Sri Lanka': 'SRI',
           'Maldives': 'MDV', 'Afghanistan': 'AFG', 'Singapore': 'SIN', 'Malaysia': 'MAS', 'Brunei': 'BRU', 'Burma': 'MYA',
           'Philippines': 'PHI', 'North Korea': 'PRK', 'Lebanon': 'LIB', 'Bangladesh': 'BAN', 'HK': 'HKG', 'Syria': 'SYR',
           "Ba'athist Syria": 'SYR', 'Vietnam': 'VIE', 'Korea Republic': 'KOR', 'Myanmar': 'MYA', 'Jordan': 'JOR',
           'Oman': 'OMA', 'Pakistan': 'PAK', 'Palestine': 'PLE', 'Tajikistan': 'TJK', 'Yemen': 'YEM', 'India': 'IND',
           'PRC': 'CHN', 'Hong Kong': 'HKG', 'Macau': 'MAC', 'SGP': 'SIN', 'Turkmenistan': 'TKM'}


def edition_of(fn):
    b = fn[:-4]
    m = re.match(r'^(\d{4}(?:_\d{2,4})?)_Asian_Club_Championship$', b)
    if m:
        return 'ACC|%d' % ACC_SEASON[m.group(1)]
    m = re.match(r"^(\d{4}(?:_\d{2,4})?)_Asian_Cup_Winners_Cup$", b)
    if m:
        return 'ACW|%d' % ACW_SEASON[m.group(1)]
    m = re.match(r'^(\d{4})_Asian_Super_Cup$', b)
    if m:
        return 'ASC|%s' % m.group(1)
    m = re.match(r'^(\d{4})(?:_(\d{2}))?_AFC_Champions_League', b)
    if m:
        return 'ACL|%d' % (2003 if m.group(2) else int(m.group(1)))
    m = re.match(r'^(\d{4})_A3_Champions_Cup$', b)
    if m:
        return 'A3|' + m.group(1)
    m = re.match(r'^(\d{4})_Pan-Pacific_Championship$', b)
    if m:
        return 'PPC|' + m.group(1)
    m = re.match(r'^(\d{4})_AFC_Cup', b)
    if m:
        return 'AFCC|' + m.group(1)
    return None


def clean(t):
    t = re.sub(r'<ref[^>]*/>', '', t)
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'\{\{(?:flagicon|fbaicon|flagdeco|fbicon)\|[^}]*\}\}', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?", '', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\{\{[^}]*\}\}', '', t)
    t = t.replace('&nbsp;', ' ').replace('&ndash;', '–')
    return re.sub(r'\s+', ' ', t).strip(' |,')


def code_of(tpl):
    m = re.match(r'\{\{(?:flagicon|fbaicon|flagdeco|fbicon)\|([^|}]*)', tpl)
    c = m.group(1).strip()
    return FLAGFIX.get(c, c)


def parse_date(s):
    s = clean(s)
    m = re.search(r'(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})', s)
    if m and m.group(2).lower() in MONTHS:
        return [int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))]
    m = re.search(r'([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})', s)
    if m and m.group(1).lower() in MONTHS:
        return [int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))]
    m = re.search(r'([A-Za-z]+)\s+(\d{4})', s)
    if m and m.group(1).lower() in MONTHS:
        return [int(m.group(2)), MONTHS[m.group(1).lower()], None]
    m = re.search(r'\b(\d{4})\b', s)
    if m:
        return [int(m.group(1)), None, None]
    return None


FLAG = r'\{\{(?:flagicon|fbaicon|flagdeco|fbicon)\|[^}]*\}\}'


def team_field(v):
    codes = [code_of(x) for x in re.findall(FLAG, v)]
    return clean(v), (codes[0] if codes else '')


def boxes(txt):
    out = []
    for m in re.finditer(r'\{\{\s*(?:football ?box(?: collapsible)?|footballbox(?:_collapsible)?)\s*\n?', txt, re.I):
        # find matching close braces
        i, depth = m.start(), 0
        j = i
        while j < len(txt):
            if txt.startswith('{{', j):
                depth += 1; j += 2; continue
            if txt.startswith('}}', j):
                depth -= 1; j += 2
                if depth == 0:
                    break
                continue
            j += 1
        body = txt[m.end():j - 2]
        # split top-level params
        params, depth, cur = {}, 0, ''
        k = 0
        parts = []
        while k < len(body):
            if body.startswith('{{', k) or body.startswith('[[', k):
                depth += 1; cur += body[k:k + 2]; k += 2; continue
            if body.startswith('}}', k) or body.startswith(']]', k):
                depth -= 1; cur += body[k:k + 2]; k += 2; continue
            if body[k] == '|' and depth == 0:
                parts.append(cur); cur = ''; k += 1; continue
            cur += body[k]; k += 1
        parts.append(cur)
        for p in parts:
            if '=' in p:
                a, b = p.split('=', 1)
                params[a.strip().lower()] = b.strip()
        t1, c1 = team_field(params.get('team1', ''))
        t2, c2 = team_field(params.get('team2', ''))
        sc = params.get('score', '')
        aet = bool(re.search(r'a\.?e\.?t|extra time|aet', sc, re.I)) or params.get('aet', '').lower() in ('yes', 'y', '1')
        scc = clean(re.sub(r'\{\{\s*score link\s*\|[^|}]*\|([^}]*)\}\}', r'\1', sc))
        ms = re.search(r'(\d+)\s*[–\-−]\s*(\d+)', scc)
        out.append(dict(date=parse_date(params.get('date', '')), t1=t1, c1=c1, t2=t2, c2=c2,
                        score=[int(ms.group(1)), int(ms.group(2))] if ms else None, aet=aet,
                        stadium=clean(params.get('stadium', '')), raw_score=scc[:40]))
    return out


def flags(txt):
    out = []
    txt2 = re.sub(r'<ref.*?(/>|</ref>)', '', txt, flags=re.S)
    for m in re.finditer(FLAG, txt2):
        c = code_of(m.group(0))
        # right side
        right = re.split(r'\n|\|\||\{\{|\|(?=\s*\w+\s*=)|\s\|\s|<br', txt2[m.end():m.end() + 120])[0]
        left = re.split(r'\n|\|\||\}\}|=|\|(?![^\[]*\]\])', txt2[max(0, m.start() - 120):m.start()])[-1]
        for side in (right, left):
            nm = clean(side)
            lk = re.search(r'\[\[([^\]|]*)', side)
            if nm and re.search('[A-Za-z]', nm) and len(nm) < 60:
                out.append([nm, c])
            if lk and lk.group(1) != nm:
                out.append([lk.group(1).strip(), c])
    return out


def main():
    d, outp = sys.argv[1], sys.argv[2]
    res = {}
    for fn in sorted(os.listdir(d)):
        ek = edition_of(fn)
        if not ek:
            continue
        txt = open(os.path.join(d, fn)).read()
        e = res.setdefault(ek, {'flags': [], 'boxes': [], 'pages': []})
        e['pages'].append(fn)
        e['flags'] += flags(txt)
        for b in boxes(txt):
            b['page'] = fn
            e['boxes'].append(b)
        mi = re.search(r'\|\s*dates\s*=\s*(.*)', txt)
        if mi:
            e['dates'] = clean(mi.group(1))
    json.dump(res, open(outp, 'w'), ensure_ascii=False, indent=0)
    for k in sorted(res):
        print(k, len(res[k]['flags']), len(res[k]['boxes']), res[k].get('dates', ''))


if __name__ == '__main__':
    main()
