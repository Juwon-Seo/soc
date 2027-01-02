"""RSSSF html -> plain text (pre blocks), latin-1, html unescaped, tags stripped."""
import sys, re, html, os
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for fn in sorted(os.listdir(src)):
    if not fn.endswith('.html'): continue
    raw = open(os.path.join(src, fn), 'rb').read().decode('latin-1')
    # keep section anchors as markers
    raw = re.sub(r'<h[23]><a name="([a-z]+)">([^<]*)', lambda m: '\n@@SECTION %s %s\n<pre>' % (m.group(1), m.group(2)), raw)
    out = []
    for m in re.finditer(r'(@@SECTION[^\n]*)|<pre>(.*?)</pre>', raw, re.S):
        if m.group(1): out.append(m.group(1)); continue
        t = m.group(2)
        t = re.sub(r'<[^>]+>', '', t)
        out.append(html.unescape(t))
    open(os.path.join(dst, fn.replace('.html', '.txt')), 'w').write('\n'.join(out))
