#!/usr/bin/env python3
"""상대 Elo 통합표 페이지 데이터 만들기.
elo/opponent_elo_by_team_season.csv(npm run elo 결과) → <출력 폴더>/elo_rows.json
python3 tools/elo_page/make_data.py dist/elo-page   (index.html도 같이 복사)
"""
import csv, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist', 'elo-page')
os.makedirs(out, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(ROOT, 'elo/opponent_elo_by_team_season.csv'), encoding='utf-8-sig')))
leagues, players, data = [], [], []
li, pi = {}, {}
for r in rows:
    lv = r['수준 라벨(lv)']
    m = re.search(r'\s(\d{4}(?:-\d{2})?)(?=\s|$)', lv)
    lg = lv[:m.start()].strip() if m else '기타'
    if lg not in li: li[lg] = len(leagues); leagues.append(lg)
    head = lv.split(' (')[0]
    rk = re.search(r'(\d+)위(?:/(\d+)팀)?', head)
    note = lv[len(head):].strip()
    if note.startswith('(') and note.endswith(')'): note = note[1:-1]
    ps = []
    for p in r['선수'].split('·'):
        p = p.strip()
        if not p: continue
        if p not in pi: pi[p] = len(players); players.append(p)
        ps.append(pi[p])
    al = [a.strip() for a in r['이름 표기'].split(' / ') if a.strip() and a.strip() != r['팀']]
    data.append([r['팀'], r['시즌'], int(r['Elo']), li[lg],
                 int(rk.group(1)) if rk else 0, int(rk.group(2)) if rk and rk.group(2) else 0,
                 int(r['사용 기록 수'] or 0), ps, al, note])
json.dump({'built': os.environ.get('ELO_BUILT', ''), 'leagues': leagues, 'players': players, 'rows': data},
          open(os.path.join(out, 'elo_rows.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html'), os.path.join(out, 'index.html'))
print('팀-시즌', len(data), '리그', len(leagues), '선수', len(players), '→', out)
