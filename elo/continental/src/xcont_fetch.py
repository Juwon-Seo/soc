#!/usr/bin/env python3
"""Fetch RSSSF pages (and Wikipedia action=raw pages) for the inter-continental
and Arab club competitions, with a cache and polite pauses.

Usage: python3 -I xcont_fetch.py <work_dir> rs <path> [<path> ...]   (path relative to rsssf.org, no .html)
       python3 -I xcont_fetch.py <work_dir> wiki <Title> [...]
Files: <work_dir>/rs/<path with / -> _>.html and .txt, <work_dir>/wiki/<Title>.txt
2.5 s pause between real requests; stops on 403/429.
"""
import html, os, re, sys, time, urllib.request, urllib.error, urllib.parse

UA = 'soc-research/1.0'


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return False
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        data = urllib.request.urlopen(req, timeout=60).read()
    except urllib.error.HTTPError as e:
        time.sleep(2.5)
        if e.code in (403, 429):
            sys.exit('stopped: HTTP %d for %s' % (e.code, url))
        print('HTTP', e.code, url)
        return False
    open(path, 'wb').write(data)
    time.sleep(2.5)
    return True


def to_text(b):
    try:
        t = b.decode('utf-8')
    except UnicodeDecodeError:
        t = b.decode('latin-1')
    t = re.sub(r'<[^>]+>', '', t)
    return html.unescape(t).replace('\r', '')


def main():
    w, kind = sys.argv[1], sys.argv[2]
    for d in ('rs', 'txt', 'wiki'):
        os.makedirs(os.path.join(w, d), exist_ok=True)
    for p in sys.argv[3:]:
        if kind == 'rs':
            name = p.replace('/', '_')
            f = os.path.join(w, 'rs', name + '.html')
            if get('https://www.rsssf.org/' + p + '.html', f):
                print('got', p)
            if os.path.exists(f):
                open(os.path.join(w, 'txt', name + '.txt'), 'w', encoding='utf-8').write(to_text(open(f, 'rb').read()))
        else:
            f = os.path.join(w, 'wiki', p + '.txt')
            if get('https://en.wikipedia.org/w/index.php?title=%s&action=raw' % urllib.parse.quote(p, safe="()_'"), f):
                print('got', p)


if __name__ == '__main__':
    main()
