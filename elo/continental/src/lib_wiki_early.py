#!/usr/bin/env python3
"""Extract matches from en.wikipedia '<year> Copa Libertadores' raw wikitext (1960-1984) for cross-checking.

usage: python3 -I lib_wiki_early.py <wiki_dir> > wiki_early.json
Sources inside a page: {{football box}}, {{#invoke:sports table}} (match_X_Y, home X; win/draw/loss),
{{TwoLegResult}} (team1 home in leg 1). Output per match: season, kind, home, hcc, away, acc, hg, ag, date, section.
Per sports table also: games = (W+D+L summed)/2.
"""
import json, os, re, sys

CN = {'Argentina': 'ARG', 'Bolivia': 'BOL', 'Brazil': 'BRA', 'Chile': 'CHI', 'Colombia': 'COL', 'Ecuador': 'ECU',
      'Paraguay': 'PAR', 'Peru': 'PER', 'Uruguay': 'URU', 'Venezuela': 'VEN', 'Mexico': 'MEX', 'CHL': 'CHI'}
MON = {m: i + 1 for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                         'September', 'October', 'November', 'December'])}


def cc_of(s):
    m = re.search(r'\{\{\s*(?:flagicon|flag|fb|flagteam)\s*\|\s*([A-Za-z ]+)', s, re.I)
    if not m: m = re.search(r'Flag of ([A-Za-z ]+)\.svg', s)
    if not m: return None
    c = m.group(1).strip()
    return CN.get(c, c.upper() if len(c) == 3 else None)


def clean(s):
    s = re.sub(r'\[\[File:[^\]]*\]\]', '', s)
    s = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    return re.sub(r"<[^>]*>|'''|''", '', s).strip()


def score(s):
    s = clean(s.replace('&ndash;', '-').replace('–', '-').replace('—', '-').replace('−', '-'))
    m = re.search(r'(\d+)\s*-\s*(\d+)', s)
    return (int(m.group(1)), int(m.group(2))) if m else None


def section_at(t, pos):
    hs = [m for m in re.finditer(r'^(=+)\s*(.*?)\s*\1\s*$', t[:pos], re.M)]
    return ' / '.join(h.group(2) for h in hs[-2:]) if hs else ''


def year_matches(t, y):
    out = []; tables = []
    for m in re.finditer(r'\{\{\s*[Ff]ootball ?box', t):
        b = t[m.end():m.end() + 3000]
        f = {}
        b = b[:b.find('{{football box', 1) if '{{football box' in b[1:] else len(b)]
        for mm in re.finditer(r'^\s*\|?\s*(\w+)\s*=(.*?)\|?\s*$', b, re.M):
            f.setdefault(mm.group(1), mm.group(2))
        sc = score(f.get('score', ''))
        dm = re.search(r'(\d{1,2}) (\w+) (\d{4})', f.get('date', ''))
        date = f'{dm.group(3)}-{MON.get(dm.group(2), 0):02d}-{int(dm.group(1)):02d}' if dm and dm.group(2) in MON else None
        dm = re.search(r'([A-Z][a-z]+) (\d{1,2}), (\d{4})', f.get('date', ''))
        if dm and dm.group(1) in MON: date = f'{dm.group(3)}-{MON[dm.group(1)]:02d}-{int(dm.group(2)):02d}'
        out.append(dict(season=y, kind='box', home=clean(f.get('team1', '')), hcc=cc_of(f.get('team1', '')),
                        away=clean(f.get('team2', '')), acc=cc_of(f.get('team2', '')),
                        hg=sc[0] if sc else None, ag=sc[1] if sc else None, date=date,
                        aet=int(bool(re.search(r'a\.?e\.?t|\{\{aet', f.get('score', ''), re.I))),
                        stadium=clean(f.get('stadium', '')), section=section_at(t, m.start())))
    for m in re.finditer(r'\{\{\s*#invoke:\s*sports table', t, re.I):
        # table body up to the matching closing braces
        depth = 0; j = m.start()
        while j < len(t):
            if t.startswith('{{', j): depth += 1; j += 2; continue
            if t.startswith('}}', j):
                depth -= 1; j += 2
                if depth == 0: break
                continue
            j += 1
        b = t[m.start():j]
        names = {}
        for mm in re.finditer(r'name_(\w+)\s*=(.*?)(?=\n|\|\s*(?:team\d|name_|pos_|status_)\w*\s*=)', b):
            names[mm.group(1)] = mm.group(2)
        g = 0
        for k in names:
            for x in ('win', 'draw', 'loss'):
                mm = re.search(r'\|\s*%s_%s\s*=\s*(\d+)' % (x, k), b)
                if mm: g += int(mm.group(1))
        sec = section_at(t, m.start())
        tables.append(dict(season=y, section=sec, games=g / 2, teams={k: (clean(v), cc_of(v)) for k, v in names.items()}))
        for mm in re.finditer(r'\|\s*match_(\w+?)_(\w+)\s*=\s*([^\n|]*)', b):
            h, a, s = mm.groups()
            if a.endswith('_note') or h not in names or a not in names: continue
            sc = score(s)
            if not sc: continue
            out.append(dict(season=y, kind='table', home=clean(names.get(h, h)), hcc=cc_of(names.get(h, '')),
                            away=clean(names.get(a, a)), acc=cc_of(names.get(a, '')), hg=sc[0], ag=sc[1],
                            raw=s.strip(), section=sec))
    for m in re.finditer(r'\{\{\s*TwoLegResult\s*\|(.*?)\}\}\s*$', t, re.M):
        # flagicon templates and wikilinks contain '|': neutralise them before splitting
        s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', m.group(1))
        s = re.sub(r'\{\{flagicon\|([^}|]*)(?:\|[^}]*)?\}\}', r'@\1@', s)
        f = [x.strip() for x in re.split(r'\|\|?', s)]
        if len(f) >= 7 and (re.fullmatch(r'[A-Z]{3}', f[1]) or f[1] in CN):   # |team1|CC|agg|team2|CC|leg1|leg2
            t1, c1, agg, t2, c2, l1, l2 = f[:7]
            c1, c2 = CN.get(c1, c1), CN.get(c2, c2)
        elif len(f) >= 5:
            t1, agg, t2, l1, l2 = f[:5]
            c1 = re.search(r'@([^@]*)@', t1); c2 = re.search(r'@([^@]*)@', t2)
            c1 = CN.get(c1.group(1).strip(), c1.group(1).strip()) if c1 else None
            c2 = CN.get(c2.group(1).strip(), c2.group(1).strip()) if c2 else None
        else: continue
        n1, n2 = clean(re.sub(r'@[^@]*@', '', t1)), clean(re.sub(r'@[^@]*@', '', t2))
        sec = section_at(t, m.start())
        s1, s2 = score(l1), score(l2)
        if s1: out.append(dict(season=y, kind='twoleg', home=n1, hcc=c1, away=n2, acc=c2, hg=s1[0], ag=s1[1], section=sec))
        if s2: out.append(dict(season=y, kind='twoleg', home=n2, hcc=c2, away=n1, acc=c1, hg=s2[1], ag=s2[0], section=sec))
    return out, tables


def main():
    d = sys.argv[1]; res = {'matches': [], 'tables': []}
    for y in range(1960, 1985):
        t = open(os.path.join(d, f'{y}_Copa_Libertadores.txt'), encoding='utf-8').read()
        o, tb = year_matches(t, y)
        res['matches'] += o; res['tables'] += tb
    print(json.dumps(res, ensure_ascii=False, indent=0))


if __name__ == '__main__':
    main()
