#!/usr/bin/env python3
"""Extract {{Football box}} matches from en.wikipedia '<year> Copa Libertadores finals' raw wikitext.
usage: python3 -I lib_wiki_finals.py <wiki_dir>  -> prints JSON list"""
import re, sys, os, json
MON = {m: i+1 for i, m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
def clean(s):
    s = re.sub(r'\{\{flagicon\|[^}]*\}\}', '', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    return re.sub(r'<[^>]*>.*?</[^>]*>|<[^>]*/>', '', s).strip()
out = []
d = sys.argv[1]
for y in range(1985, 2017):
    t = open(os.path.join(d, f'fin{y}.txt'), encoding='utf-8').read()
    for b in re.split(r'\{\{\s*[Ff]ootball ?box', t)[1:]:
        f = {}
        for m in re.finditer(r'^\s*\|\s*(\w+)\s*=(.*)$', b[:3000], re.M):
            f.setdefault(m.group(1), m.group(2))
        dm = re.search(r'(\d{1,2}) (\w+) (\d{4})', f.get('date', ''))
        date = f'{dm.group(3)}-{MON[[k for k in MON if k.startswith(dm.group(2)[:3])][0]]:02d}-{int(dm.group(1)):02d}' if dm else f.get('date')
        sc = f.get('score', '')
        m = re.search(r'(\d+)\s*[–-]\s*(\d+)', clean(sc) or sc)
        aet = int(bool(re.search(r'a\.?e\.?t|\{\{aet', sc + f.get('aet', ''), re.I)) or f.get('aet', '').strip() not in ('', 'no'))
        out.append(dict(season=y, date=date, home=clean(f.get('team1', '')), away=clean(f.get('team2', '')),
                        hg=int(m.group(1)) if m else None, ag=int(m.group(2)) if m else None, aet=aet,
                        stadium=clean(f.get('stadium', ''))))
print(json.dumps(out, ensure_ascii=False, indent=0))
