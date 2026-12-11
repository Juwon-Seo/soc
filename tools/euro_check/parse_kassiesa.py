# kassiesa 시즌별 match 페이지 → 경기 CSV
import re, sys, csv, html, glob, os
src, out = sys.argv[1], sys.argv[2]
CUP = {'CHAMPIONS CUP':'EC','CHAMPIONS LEAGUE':'CL','CUP WINNERS CUP':'CWC','UEFA CUP':'UC','EUROPA LEAGUE':'EL',
       'INTER-CITIES FAIRS CUP':'FC','CONFERENCE LEAGUE':'ECL','INTERTOTO CUP':'IT'}
rows = []; unk = set()
for f in sorted(glob.glob(os.path.join(src, 'match*.html'))):
    y = int(re.search(r'match(\d{4})', f).group(1))
    h = open(f, encoding='utf-8', errors='replace').read()
    cup = rnd = None
    for tr in re.findall(r'<tr>(.*?)</tr>', h, re.S):
        mc = re.search(r'cupheader">\s*(.*?)\s*<', tr, re.S); mr = re.search(r'roundheader">\s*(.*?)\s*<', tr, re.S)
        c = mc.group(1) if mc else None; r = mr.group(1) if mr else None
        if c: cup = CUP.get(html.unescape(c).strip()); unk.add(c) if cup is None else None; continue
        if r: rnd = html.unescape(r).strip(); continue
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        clean = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
        if 'class="pstext"' in tr:
            t = clean(tds[0]); sc = clean(tds[1]) if len(tds) > 1 else ''
            m = re.match(r'Playoff:\s*(.*?)\s+-\s+(.*)$', t)
            if m and re.match(r'^\d+-\d+$', sc):
                hg, ag = map(int, sc.split('-'))
                rows.append(dict(comp=cup, season=y, round=rnd + ' playoff', home=m.group(1), home_cc='', away=m.group(2), away_cc='', hg=hg, ag=ag, neutral=1))
            continue
        if len(tds) != 6 or cup is None: continue
        t1, c1, t2, c2, r1, r2 = map(clean, tds)
        single = (r2 == '')
        for k, res in enumerate([r1, r2]):
            m = re.match(r'^(\d+)-(\d+)$', res)
            if not m: continue
            g1, g2 = int(m.group(1)), int(m.group(2))
            if k == 0: hm, hc, aw, ac, hg, ag = t1, c1, t2, c2, g1, g2
            else: hm, hc, aw, ac, hg, ag = t2, c2, t1, c1, g2, g1
            neutral = 1 if (single and rnd == 'Final') else 0
            rows.append(dict(comp=cup, season=y, round=rnd, home=hm, home_cc=hc, away=aw, away_cc=ac, hg=hg, ag=ag, neutral=neutral))
w = csv.DictWriter(open(out, 'w', encoding='utf-8', newline=''), fieldnames=list(rows[0]))
w.writeheader(); w.writerows(rows)
import collections
print('경기', len(rows), '모르는 대회', unk)
print(collections.Counter(r['comp'] for r in rows))
print('시즌별', sorted(collections.Counter(r['season'] for r in rows).items())[::7])
