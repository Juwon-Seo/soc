#!/usr/bin/env python3
"""Download the RSSSF pages (and Wikipedia raw pages used for checks) and convert
RSSSF HTML to plain text.

Usage: python3 -I conm_fetch.py <work_dir>
  <work_dir>/rs/*.html   RSSSF originals      <work_dir>/txt/*.txt  plain text
  <work_dir>/wiki/*.txt  Wikipedia action=raw (finals / TwoLegResult checks)
Existing files are not downloaded again. 1.2 s pause between requests,
generic User-Agent; stops on 403/429.

Then:  python3 -I conm_parse_rsssf.py <work_dir>/txt <work_dir>/rows.json
       python3 -I conm_build.py <work_dir>/txt <work_dir>/rows.json elo/continental/conmebol_other.csv
       (CONM_ALL=<file> also writes all rows incl. same-country ones)
       python3 -I conm_check_wiki.py <all.csv> <work_dir>/wiki
"""
import html, os, re, sys, time, urllib.request, urllib.error

UA = 'soc-research/1.0'
RS = 'https://www.rsssf.org/'


def rs_pages():
    p = []
    for s in ['02', '03', '04', '05', '06', '07', '08', '09'] + [str(y) for y in range(2010, 2017)]:
        p.append('sacups/sudamcup%s' % s)
    p += ['sacups/conmebol%02d' % (y % 100) for y in range(1992, 2000)]
    p += ['sacups/supcopa%02d' % (y % 100) for y in range(1988, 1998)]
    for y in (98, 99, 0, 1):
        p += ['sacups/mercosur%02d' % y, 'sacups/merconorte%02d' % y]
    p += ['sacups/recopa', 'sacups/recopa88']
    p += ['sacups/recopa%s' % s for s in ['89', '91', '92', '93', '94', '95', '96', '02', '03', '04', '05', '06',
                                           '07', '08', '09'] + [str(y) for y in range(2010, 2017)]]
    p += ['tablest/toyota%02d' % (y % 100) for y in range(1985, 2005)]
    p += ['tablesf/fifa-wcc%s' % s for s in ['00', '05', '06', '07', '08', '09'] + [str(y) for y in range(2010, 2017)]]
    p += ['tablesi/intam%s' % s for s in ['85', '86', '88', '89', '90', '91', '93', '94', '95', '98']]
    return p


def wiki_titles():
    t = ['%d_Copa_Sudamericana' % y for y in range(2002, 2017)]
    t += ['%d_Copa_Sudamericana_finals' % y for y in range(2002, 2016)]
    t += ['%d_Copa_CONMEBOL' % y for y in range(1992, 2000)]
    t += ['%d_Supercopa_Libertadores' % y for y in range(1988, 1998)]
    for y in range(1998, 2002):
        t += ['%d_Copa_Mercosur' % y, '%d_Copa_Merconorte' % y]
    t += ['%d_Intercontinental_Cup' % y for y in range(1985, 2005)]
    t += ['2000_FIFA_Club_World_Championship', '2005_FIFA_Club_World_Championship']
    t += ['%d_FIFA_Club_World_Cup' % y for y in range(2006, 2017)]
    t += ['1992_Recopa_Sudamericana', '2004_Recopa_Sudamericana', '2007_Recopa_Sudamericana',
          '2014_Recopa_Sudamericana']
    return t


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        data = urllib.request.urlopen(req, timeout=60).read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            sys.exit('stopped: HTTP %d for %s' % (e.code, url))
        print('HTTP', e.code, url)
        return
    open(path, 'wb').write(data)
    time.sleep(1.2)


def to_text(b):
    try:
        t = b.decode('utf-8')
    except UnicodeDecodeError:
        t = b.decode('latin-1')
    t = re.sub(r'<[^>]+>', '', t)
    return html.unescape(t).replace('\r', '')


def main():
    w = sys.argv[1]
    for d in ('rs', 'txt', 'wiki'):
        os.makedirs(os.path.join(w, d), exist_ok=True)
    for p in rs_pages():
        f = os.path.join(w, 'rs', os.path.basename(p) + '.html')
        get(RS + p + '.html', f)
        if os.path.exists(f):
            open(os.path.join(w, 'txt', os.path.basename(p) + '.txt'), 'w', encoding='utf-8').write(
                to_text(open(f, 'rb').read()))
    for t in wiki_titles():
        get('https://en.wikipedia.org/w/index.php?title=%s&action=raw' % t, os.path.join(w, 'wiki', t + '.txt'))


if __name__ == '__main__':
    main()
