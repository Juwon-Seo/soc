"""Parse {{football box}} templates from English Wikipedia raw wikitext.

usage: python3 -I ccf_wiki_boxes.py <comp> <season> <wikitext> [<wikitext> ...]  -> JSON lines on stdout
Fields: comp, season, date, round(section heading), team1, cc1, team2, cc2, g1, g2, aet, stadium
"""
import sys, re, json, html
from datetime import datetime

MON = {m: i + 1 for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                       'September', 'October', 'November', 'December'])}
FLAG = {'USA': 'USA', 'MEX': 'MEX', 'CAN': 'CAN', 'CRC': 'CRC', 'HON': 'HON', 'GUA': 'GUA', 'SLV': 'SLV', 'PAN': 'PAN',
        'United States': 'USA', 'Mexico': 'MEX', 'Canada': 'CAN'}


def clean_team(s):
    s = re.sub(r'\{\{(?:flagicon|fbaicon|flagdeco)\|[^}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'<[^>]+>|\{\{[^}]*\}\}', '', s)
    return s.strip()


def cc(s):
    m = re.search(r'\{\{(?:flagicon|fbaicon|flagdeco)\|([^}|]+)', s)
    return FLAG.get(m.group(1).strip(), m.group(1).strip()) if m else None


def parse_date(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    m = re.search(r'\{\{[Ss]tart date\|(\d{4})\|(\d{1,2})\|(\d{1,2})', s)
    if m: return '%s-%02d-%02d' % (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.search(r'(' + '|'.join(MON) + r') (\d{1,2}), (\d{4})', s)
    if m: return '%s-%02d-%02d' % (m.group(3), MON[m.group(1)], int(m.group(2)))
    m = re.search(r'(\d{1,2}) (' + '|'.join(MON) + r') (\d{4})', s)
    if m: return '%s-%02d-%02d' % (m.group(3), MON[m.group(2)], int(m.group(1)))
    return ''


def main():
    comp, season = sys.argv[1], int(sys.argv[2])
    for path in sys.argv[3:]:
        t = open(path).read()
        heading = ''
        pos = 0
        for m in re.finditer(r'^(={2,5})\s*([^=]+?)\s*\1\s*$|\{\{\s*[Ff]ootball ?box(?:\s+collapsible)?\s*\n', t, re.M):
            if m.group(2):
                heading = m.group(2); continue
            # read template body (balanced braces)
            i = m.end(); depth = 1; j = i
            while depth and j < len(t):
                if t.startswith('{{', j): depth += 1; j += 2
                elif t.startswith('}}', j): depth -= 1; j += 2
                else: j += 1
            body = t[i:j - 2]
            f = {}
            for line in re.split(r'\n\s*\|', '\n' + body):
                if '=' in line:
                    k, v = line.split('=', 1); f[k.strip()] = v.strip()
            f['score'] = html.unescape(f.get('score', ''))
            score = re.sub(r'<[^>]+>|\[\[[^]|]*\||\]\]|\[\S+\s|\]', '', f.get('score', ''))
            ms = re.search(r'(\d+)\s*[–-]\s*(\d+)', score)
            if not ms: continue
            aet = 1 if re.search(r'a\.e\.t|aet|extra time', f.get('score', '') + f.get('result', ''), re.I) else 0
            rec = dict(comp=comp, season=season, date=parse_date(f.get('date', '')), round=heading,
                       team1=clean_team(f.get('team1', '')), cc1=cc(f.get('team1', '')),
                       team2=clean_team(f.get('team2', '')), cc2=cc(f.get('team2', '')),
                       g1=int(ms.group(1)), g2=int(ms.group(2)), aet=aet,
                       pen=clean_team(f.get('penaltyscore', '')),
                       stadium=clean_team(f.get('stadium', '')))
            print(json.dumps(rec, ensure_ascii=False))
        # {{TwoLegResult|t1|cc1|agg|t2|cc2|leg1|leg2}} (scores from t1's view)
        for m in re.finditer(r'\{\{\s*TwoLegResult\s*\|(.*?)\}\}\s*$', t, re.M):
            parts = []
            depth = 0; cur = ''
            for ch in m.group(1):
                if ch in '[{': depth += 1
                if ch in ']}': depth -= 1
                if ch == '|' and depth == 0: parts.append(cur); cur = ''
                else: cur += ch
            parts.append(cur)
            if len(parts) < 7: continue
            def sc(x):
                x = html.unescape(re.sub(r'\[\[[^|\]]*\||\]\]', '', x))
                mm = re.search(r'(\d+)\s*[–-]\s*(\d+)', x)
                return (int(mm.group(1)), int(mm.group(2))) if mm else None
            t1, c1, t2, c2 = clean_team(parts[0].replace("'''", '')), parts[1].strip(), clean_team(parts[3].replace("'''", '')), parts[4].strip()
            l1, l2 = sc(parts[5]), sc(parts[6])
            aet = 1 if re.search(r'a\.e\.t|aet', parts[6]) else 0
            if l1: print(json.dumps(dict(comp=comp, season=season, date='', round='TLR', team1=t1, cc1=c1, team2=t2, cc2=c2, g1=l1[0], g2=l1[1], aet=0, pen='', stadium='', leg=1), ensure_ascii=False))
            if l2: print(json.dumps(dict(comp=comp, season=season, date='', round='TLR', team1=t2, cc1=c2, team2=t1, cc2=c1, g1=l2[1], g2=l2[0], aet=aet, pen='', stadium='', leg=2), ensure_ascii=False))


if __name__ == '__main__':
    main()
