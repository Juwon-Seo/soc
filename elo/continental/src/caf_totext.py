"""RSSSF African club cup html (tablesa/afcupYY.html) -> plain text with section markers.
usage: python3 -I caf_totext.py <htmldir> <txtdir>
Sections: '@@SECTION <anchor> <title>' lines (cc / cwc / caf / confed / sc)."""
import sys, re, html, os
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for fn in sorted(os.listdir(src)):
    if not fn.endswith('.html'): continue
    raw = open(os.path.join(src, fn), 'rb').read().decode('latin-1')
    raw = re.sub(r'<h[23]>\s*<a name="([a-z]+)">([^<]*)</a>\s*</h[23]>',
                 lambda m: '\n@@SECTION %s %s\n' % (m.group(1), m.group(2).strip()), raw, flags=re.I)
    raw = re.sub(r'<a name="about">', '\n@@SECTION about About\n', raw, flags=re.I)
    out = []
    for m in re.finditer(r'(@@SECTION[^\n]*)|<pre>(.*?)</pre>', raw, re.S | re.I):
        if m.group(1): out.append(m.group(1)); continue
        t = re.sub(r'<[^>]+>', '', m.group(2))
        out.append(html.unescape(t).replace('\r', ''))
    open(os.path.join(dst, fn.replace('.html', '.txt')), 'w').write('\n'.join(out))
