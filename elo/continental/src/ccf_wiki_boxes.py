"""Parse {{football box}} templates from English Wikipedia raw wikitext.

usage: python3 -I ccf_wiki_boxes.py <comp> <season> <wikitext> [<wikitext> ...]  -> JSON lines on stdout
Fields: comp, season, date, round(section heading), team1, cc1, team2, cc2, g1, g2, aet, stadium
"""
import sys, re, json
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


if __name__ == '__main__':
    main()
