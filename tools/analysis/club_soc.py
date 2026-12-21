# 클럽 SOC 계산기(all.json, extract.js 결과)에서 선수×클럽 누적 SOC 행을 만든다(분석 페이지 '클럽별 누적 SOC 순위').
# 사용: python3 tools/analysis/club_soc.py <all.json> <출력 폴더>  → <출력 폴더>/clubsoc.json
# 클럽 이름은 계산기의 클럽 표시 이름(CLN)을 쓰되, 같은 클럽의 다른 표기는 ALIAS로 묶고,
# 같은 표기가 다른 클럽을 가리키면 BY_PLAYER(선수 이름, 표기)로 나눈다.
import json, collections, sys

SRC, OUT = sys.argv[1], sys.argv[2]
VER = 'v1.413'
ALIAS = {
    '레알': '레알 마드리드', 'AC 밀란': '밀란', '소시에다드': '레알 소시에다드', '빌라': '애스턴 빌라', '팰리스': '크리스털 팰리스',
    '마이애미': '인터 마이애미', '트라브존': '트라브존스포르', '페네르바체': '페네르바흐체', '리버': '리버 플레이트',
    '고베': '비셀 고베', '갤럭시': 'LA 갤럭시', '노팅엄': '노팅엄 포리스트', '포리스트': '노팅엄 포리스트',
    '디나모': '디나모 자그레브', '크로아티아 자그레브': '디나모 자그레브', '글라트바흐': '묀헨글라트바흐', '라스 팔마스': '라스팔마스',
    '베스터를로': '베스테를로', '베식타스': '베식타시', '비테세': '비테서', '아틀레치쿠 PR': '아틀레치쿠-PR', '안더레흐트': '안데를레흐트',
    '울버햄튼': '울버햄프턴', '웨스트 브로미치': '웨스트 브롬', '웨스트브롬': '웨스트 브롬', 'WBA': '웨스트 브롬', '헐': '헐 시티',
    '카이세리': '카이세리스포르', '안탈리아': '안탈리아스포르', '멜버른 V': '멜버른 빅토리', '뉴욕 RB': '뉴욕 레드불스',
    '뉴욕': '뉴욕 레드불스', '메트로스타스': '뉴욕 레드불스', '상하이': '상하이 SIPG', '시드니': '시드니 FC', '비토리아': '비토리아 SC',
    '알리안사': '알리안사 리마',
}
BY_PLAYER = {
    ('루이스 수아레스', '나시오날'): '나시오날 (우루과이)', ('디에고 고딘', '나시오날'): '나시오날 (우루과이)',
    ('로케 산타크루스', '나시오날'): '나시오날 (파라과이)', ('하메스 로드리게스', '나시오날'): '아틀레티코 나시오날',
    ('두반 사파타', '아메리카'): '아메리카 데 칼리',
    ('리야드 마레즈', '알아흘리'): '알아흘리 (사우디)', ('호베르투 피르미누', '알아흘리'): '알아흘리 (사우디)',
    ('마르코 마린', '알아흘리'): '알아흘리 (사우디)', ('율리안 드락슬러', '알아흘리'): '알아흘리 (카타르)',
    ('그라피치', '알아흘리'): '샤바브 알아흘리', ('파비오 칸나바로', '알아흘리'): '샤바브 알아흘리',
    ('히카르두 콰레스마', '알아흘리'): '샤바브 알아흘리',
}
BIG5 = {'잉글랜드': ('프리미어리그', '챔피언십', '잉글랜드 '), '스페인': ('라리가', '세군다', '스페인 '),
        '이탈리아': ('세리에A', '세리에B', '이탈리아 '), '독일': ('분데스리가', '2. 분데스리가', '독일 '), '프랑스': ('리그1', '리그2', '프랑스 ')}


def country(lg):
    for k, pre in BIG5.items():
        if lg in pre[:2] or lg.startswith(pre[2]):
            return k
    return '그 외'


MIN_N = 5  # 목록(선택 상자)에 올리는 최소 수록 선수 수


def club(player, name):
    return BY_PLAYER.get((player, name)) or ALIAS.get(name, name)


D = json.load(open(SRC))
acc = {}
for p in D:
    for r in p['recs']:
        k = (club(p['n'], r['club']), p['n'])
        a = acc.setdefault(k, {'soc': 0.0, 'goals': 0, 'pk': 0, 'assists': 0, 'games': 0, 'minutes': 0, 'seasons': set(), 'id': p['id']})
        a['soc'] += r['v']
        if r['t'] == 'goal':
            a['goals'] += 1; a['pk'] += 1 if r['pk'] else 0
        else:
            a['assists'] += 1
    for m in p['ms']:
        k = (club(p['n'], m['club']), p['n'])
        a = acc.setdefault(k, {'soc': 0.0, 'goals': 0, 'pk': 0, 'assists': 0, 'games': 0, 'minutes': 0, 'seasons': set(), 'id': p['id']})
        a['games'] += 1; a['minutes'] += m['min']; a['seasons'].add(m['season'])
    for r in p['recs']:
        acc[(club(p['n'], r['club']), p['n'])]['seasons'].add(r['season'])

n_by = collections.Counter(c for c, _ in acc)
lgc = collections.defaultdict(collections.Counter)  # 클럽 → 리그 경기 라벨의 나라(5대 리그 나라·그 외) 빈도
for p in D:
    for r in p['recs']:
        if r.get('lg'):
            lgc[club(p['n'], r['club'])][country(r['lg'])] += 1
ctry = {c: (lgc[c].most_common(1)[0][0] if lgc[c] else '그 외') for c in n_by}
skey = lambda s: (int(str(s)[:4]), 1 if '-' in str(s) else 0)
rows = []
for (c, pl), a in acc.items():
    ss = sorted(a['seasons'], key=skey)
    rows.append({'club': c, 'country': ctry[c], 'player': pl, 'id': a['id'], 'soc': round(a['soc'], 2), 'goals': a['goals'], 'pk_goals': a['pk'],
                 'assists': a['assists'], 'games': a['games'], 'minutes': a['minutes'],
                 'first': ss[0] if ss else '', 'last': ss[-1] if ss else '', 'n_club': n_by[c], 'listed': n_by[c] >= MIN_N})
rows.sort(key=lambda r: (r['club'], -r['soc']))
rank = collections.Counter()
for r in rows:
    rank[r['club']] += 1; r['rank'] = rank[r['club']]
code = open(__file__).read()
json.dump({'rows': rows, 'meta': [{'label': 'club_soc.py', 'value': code, 'type': 'code', 'lang': 'python'},
                                   {'label': 'Input', 'value': f'클럽 SOC 계산기 {VER} 선수 {len(D)}명의 골·도움별 SOC와 경기별 출전(소속 클럽은 계산기 기준, 표기 통일)'}]},
          open(OUT + '/clubsoc.json', 'w'), ensure_ascii=False)
listed = sorted(((n, c) for c, n in n_by.items() if n >= MIN_N), reverse=True)
print('행', len(rows), '클럽', len(n_by), f'{MIN_N}명 이상', len(listed))
print(' · '.join(f'{c} {n}' for n, c in listed[:30]))
