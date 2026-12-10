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
# 화면 표시 이름: '나라 n부 (리그 이름)'(tools/elo_page/league_names.json, 계산기 라벨은 그대로). 같은 표시 이름(아페르투라·클라우수라 등 단계)은 한 리그로 묶음(v1.372)
NM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'league_names.json'), encoding='utf-8'))
miss = set()
for r in rows:
    lv = r['수준 라벨(lv)']
    m = re.search(r'\s(\d{4}(?:-\d{2})?)(?=\s|$)', lv)
    lg = lv[:m.start()].strip() if m else '기타'
    if lg not in NM: miss.add(lg)
    lg = NM.get(lg, lg)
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
# 리그·시즌 전체 평균 Elo(모든 팀의 평균 = 기준 평균 + 흩어짐 × 순위 곡선 평균, league_rank_apply와 같은 식)
import importlib.util, glob, statistics as st
spec = importlib.util.spec_from_file_location('lra', os.path.join(ROOT, 'tools', 'league_rank_apply.py'))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
dates = {}
DP = re.compile(r'^\d{4}-\d{2}-\d{2}$')
for f in glob.glob(os.path.join(ROOT, 'src', 'data', '*.js')):
    for m in re.finditer(r'const \w+_[EM]=(\[.*?\]\]);', open(f, encoding='utf-8').read(), re.S):
        for r in json.loads(m.group(1)):
            d = next((x for x in r if isinstance(x, str) and DP.match(x)), None)
            if d:
                for x in r:
                    if isinstance(x, str) and ' ' in x: dates.setdefault(x, d)
bases = {}
for r, row in zip(rows, data):
    k = f'{row[3]}|{row[1]}'
    if k in bases and bases[k]: continue
    lv = r['수준 라벨(lv)']
    try: p = L.parse(lv, dates.get(lv, ''))
    except Exception: p = None
    b = L.base(p[0], p[1], p[2], p[3]) if p else None
    if b is None: bases.setdefault(k, None); continue
    sdv = L.sd(p[0], p[1]); n = p[5]
    bases[k] = [int(round(b + sdv * st.mean(L.cv(i, n) for i in range(1, n + 1)))), round(sdv, 1), n]
bases = {k: v for k, v in bases.items() if v}
if miss: print('표시 이름 없음(원래 이름 사용):', sorted(miss))
json.dump({'built': os.environ.get('ELO_BUILT', ''), 'leagues': leagues, 'players': players, 'rows': data, 'bases': bases},
          open(os.path.join(out, 'elo_rows.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html'), os.path.join(out, 'index.html'))
print('팀-시즌', len(data), '리그 평균', len(bases), '리그', len(leagues), '선수', len(players), '→', out)
