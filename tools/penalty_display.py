#!/usr/bin/env python3
"""감점 시즌 표시용 표(v1.384): elo/penalty_seasons.json → src/data/penrank.js
PEN_RANK = {"<라벨 앞부분(리그 시즌)>": {"<감점 전 순위>": <공식 순위>}}
계산기·통합표가 '감점 전 순위' 라벨을 공식 순위 + * 로 보이고, 툴팁에 감점 전 순위를 적는 데 씀(계산에는 안 씀).
--check: src/data 의 '감점 전 순위' 라벨 가운데 표에서 못 찾는 리그·시즌을 보여 줌."""
import json, re, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# penalty_seasons.json 의 옛 리그 표기 → 라벨 앞부분 표기
ALIAS = [(r'^그리스 슈퍼리그 ', '그리스 1부 '), (r'^그리스 (\d{4})', r'그리스 1부 \1'), (r'^멕시코 1부 ', '리가MX '),
         (r'^슬로베니아 (\d{4})', r'슬로베니아 1부 \1'), (r'^오스트리아 (\d{4})', r'오스트리아 분데스리가 \1'),
         (r'^체코 (\d{4})', r'체코 1부 \1'), (r'^헝가리 (\d{4})', r'헝가리 1부 \1')]
def key(line):
    k = re.sub(r'\s*\[\d+팀\]\s*$', '', line).strip()
    for a, b in ALIAS: k = re.sub(a, b, k)
    return k
def main():
    P = json.load(open(os.path.join(ROOT, 'elo', 'penalty_seasons.json'), encoding='utf-8'))
    M = {}
    for c in P['changes']:
        if c.get('onfield') is None or c.get('official') is None: continue
        M.setdefault(key(c['line']), {})[str(c['onfield'])] = c['official']
    if '--check' in sys.argv:
        miss = set()
        for f in glob.glob(os.path.join(ROOT, 'src', 'data', '*.js')):
            for l in re.findall(r'"([^"\n]{0,120}\(감점 전 순위[^"\n]{0,200})"', open(f, encoding='utf-8').read()):
                m = re.match(r'^(.*?) (\d+)위(?:/\d+팀)? \(감점 전 순위', l)
                if m and m.group(1) not in M: miss.add(m.group(1))
        print('표에 없는 리그·시즌:', sorted(miss) or '없음')
    out = os.path.join(ROOT, 'src', 'data', 'penrank.js')
    body = json.dumps(dict(sorted(M.items())), ensure_ascii=False, separators=(',', ':'))
    open(out, 'w', encoding='utf-8').write('/* 감점 시즌 순위 표(tools/penalty_display.py가 elo/penalty_seasons.json으로 만듦): 리그 시즌 → {감점 전 순위: 공식 순위}. 화면 표시에만 씀 */\nconst PEN_RANK=' + body + ';\n')
    print('리그·시즌', len(M), '→', out)
main()
