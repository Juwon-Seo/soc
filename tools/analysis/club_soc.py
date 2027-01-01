# 클럽 SOC 계산기(all.json, extract.js 결과)에서 선수×클럽 누적 SOC 행을 만든다(분석 페이지 '클럽별 누적 SOC 순위').
# 사용: python3 tools/analysis/club_soc.py <all.json> <출력 폴더>  → <출력 폴더>/clubsoc.json
# 클럽 이름은 계산기의 클럽 표시 이름(CLN)을 쓰되, 같은 클럽의 다른 표기는 ALIAS로 묶고,
# 같은 표기가 다른 클럽을 가리키면 BY_PLAYER(선수 이름, 표기)로 나눈다.
import json, collections, sys

SRC, OUT = sys.argv[1], sys.argv[2]
VER = 'v1.468'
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
    ('알바로 레코바', '나시오날'): '나시오날 (우루과이)', ('덴젤 둠프리스', '스파르타'): '스파르타 로테르담',
    ('루이스 수아레스', '나시오날'): '나시오날 (우루과이)', ('디에고 고딘', '나시오날'): '나시오날 (우루과이)',
    ('로케 산타크루스', '나시오날'): '나시오날 (파라과이)', ('오스카르 카르도소', '나시오날'): '나시오날 (파라과이)', ('디에고 루가노', '나시오날'): '나시오날 (우루과이)',
    ('파비우 코엔트랑', '나시오날'): '나시오날 (포르투갈)', ('다빈손 산체스', '나시오날'): '아틀레티코 나시오날',
    ('지오바니 도스산토스', '라싱'): '라싱 산탄데르', ('펠리피 멜루', '라싱'): '라싱 산탄데르', ('하메스 로드리게스', '나시오날'): '아틀레티코 나시오날',
    ('두반 사파타', '아메리카'): '아메리카 데 칼리',
    ('리야드 마레즈', '알아흘리'): '알아흘리 (사우디)', ('호베르투 피르미누', '알아흘리'): '알아흘리 (사우디)',
    ('마르코 마린', '알아흘리'): '알아흘리 (사우디)', ('율리안 드락슬러', '알아흘리'): '알아흘리 (카타르)',
    ('그라피치', '알아흘리'): '샤바브 알아흘리', ('파비오 칸나바로', '알아흘리'): '샤바브 알아흘리',
    ('히카르두 콰레스마', '알아흘리'): '샤바브 알아흘리', ('아사모아 기안', '알아흘리'): '샤바브 알아흘리',
    ('윌슨 팔라시오스', '올림피아'): '올림피아 (온두라스)',
}
BIG5 = {'잉글랜드': ('프리미어리그', '챔피언십', '잉글랜드 '), '스페인': ('라리가', '세군다', '스페인 '),
        '이탈리아': ('세리에A', '세리에B', '이탈리아 '), '독일': ('분데스리가', '2. 분데스리가', '독일 '), '프랑스': ('리그1', '리그2', '프랑스 ')}


def country(lg):
    for k, pre in BIG5.items():
        if lg in pre[:2] or lg.startswith(pre[2]):
            return k
    return '그 외'


LG_NAT = {'2. 분데스리가': '독일', '분데스리가': '독일', 'J1 백년구상 리그': '일본', 'J1리그': '일본', 'J2리그': '일본', 'K리그1': '한국',
          'MLS': '미국', 'NASL(미국 2부)': '미국', 'USL 서부': '미국', '라리가': '스페인', '세군다': '스페인', '리가MX': '멕시코', '리그1': '프랑스',
          '리그2': '프랑스', '세리에A': '이탈리아', '세리에B': '이탈리아', '쉬페르리그': '튀르키예', '세르비아·몬테네그로': '세르비아',
          '에레디비시': '네덜란드', '에이르스터 디비시(네덜란드 2부)': '네덜란드', '엑스트라클라사': '폴란드', '오스트리아 분데스리가': '오스트리아',
          '이집트 프리미어리그': '이집트', '챔피언십': '잉글랜드', '프리미어리그': '잉글랜드', '호주 A리그': '호주', '홍콩 프리미어리그': '홍콩',
          '사우디 프로리그': '사우디', '중국 슈퍼리그': '중국', '인도 슈퍼리그': '인도', 'UAE 프로리그': 'UAE', 'UAE 2부': 'UAE', '아르헨티나 리가 컵': '아르헨티나'}
# 리그 나라와 다른 클럽(다른 나라 리그에서 뛰는 클럽)
CLUB_NAT = {'토론토': '캐나다', '토론토 FC': '캐나다', '밴쿠버': '캐나다', '밴쿠버 화이트캡스': '캐나다', '몬트리올': '캐나다', 'CF 몬트리올': '캐나다',
            '몬트리올 임팩트': '캐나다', '스완지': '웨일스', '카디프': '웨일스', '카디프 시티': '웨일스', '모나코': '모나코', '바두츠': '리히텐슈타인',
            # 골·도움 리그 기록이 없어 리그로 나라를 못 정하는 클럽
            'ASEC': '코트디부아르', '코펜하겐': '덴마크', '스파르타 로테르담': '네덜란드', 'LASK': '오스트리아', '가마': '브라질', '레곤': '가나', '과라': '브라질', '나시오날': '우루과이', '나시오날 (포르투갈)': '포르투갈', '애틀랜타': '미국', '라싱 산탄데르': '스페인', '노샘프턴': '잉글랜드',
            '뉴올리언스': '미국', '데펜사': '아르헨티나', '레코': '이탈리아', '로센보리': '노르웨이', '루메차네': '이탈리아', '메데인': '콜롬비아',
            '멜버른 나이츠': '호주', '바니야스': 'UAE', '바레세': '이탈리아', '베이징': '중국', '볼로스': '그리스', '불로뉴': '프랑스',
            '브뤼네': '노르웨이', '빌라 노바': '브라질', '상카에타누': '브라질', '샹블리': '프랑스', '섐록 로버스': '아일랜드', '서바일': '아제르바이잔',
            '소렌토': '이탈리아', '아메리카 MG': '브라질', '아우다스': '네덜란드', '안양 LG': '한국', '알비다': '스페인', '알코르': '카타르',
            '앙카라귀쥐': '튀르키예', '에스비에르': '덴마크', '엘 나시오날': '에콰도르', '엘체': '스페인', '이로도토스': '그리스', '이투아누': '브라질',
            '젤레즈니차르': '보스니아', '주롱': '싱가포르', '첸나이인': '인도', '카베세': '이탈리아', '켐니처': '독일', '콜로라도': '미국',
            '쿠웨이트': '쿠웨이트', '크리시우마': '브라질', '키아소': '스위스', '텔스타': '네덜란드', '트레 펜네': '산마리노', '포르탈레자': '브라질',
            '할름스타드': '스웨덴', '헤켄': '스웨덴', '안코나': '이탈리아', '제츠': '호주', '마이애미 FC': '미국',
            '레알 소시에다드(온두라스)': '온두라스', '아르타': '지부티', '레자나': '이탈리아', '아를': '프랑스', '베이징 엔터프라이즈': '중국',
            '류큐': '일본', '오미야': '일본', '허더즈필드': '잉글랜드', 'MK 돈스': '잉글랜드', '올웨이스 레디': '볼리비아', '카라귐뤼크': '튀르키예',
            '산 로렌소': '아르헨티나', '벨그라노': '아르헨티나', '뒤셀도르프': '독일', '쿠네오': '이탈리아', '무르시아': '스페인', '루가노': '스위스',
            '올레순': '노르웨이', '모라브체': '슬로바키아', '제네라시옹': '세네갈'}


def lg_nat(lg):
    if lg in LG_NAT:
        return LG_NAT[lg]
    for k, v in LG_NAT.items():
        if lg.startswith(k + ' '):
            return v
    return lg.split(' ')[0]


def player_nat():
    import re
    h = open(__file__.rsplit('/tools/', 1)[0] + '/src/index.html', encoding='utf-8').read()
    of = dict(re.findall(r'(\w+):"([A-Z]+)"', re.search(r'FLAG_OF=\{(.*?)\}', h, re.S).group(1)))
    nm = json.loads('{' + re.search(r'FLAG_NAME=\{(.*?)\}', h, re.S).group(1) + '}')
    nm.setdefault('AM', '아르메니아')
    return {k: nm.get(v, '') for k, v in of.items()}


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
nat_l = collections.defaultdict(collections.Counter)
for p in D:
    for r in p['recs']:
        if r.get('lg'):
            nat_l[club(p['n'], r['club'])][lg_nat(r['lg'])] += 1
cnat = {c: CLUB_NAT.get(c) or (nat_l[c].most_common(1)[0][0] if nat_l[c] else '') for c in n_by}
pnat = player_nat()
ctry = {c: (lgc[c].most_common(1)[0][0] if lgc[c] else '그 외') for c in n_by}
skey = lambda s: (int(str(s)[:4]), 1 if '-' in str(s) else 0)
rows = []
for (c, pl), a in acc.items():
    ss = sorted(a['seasons'], key=skey)
    rows.append({'club': c, 'country': ctry[c], 'club_nat': cnat[c], 'player': pl, 'nat': pnat.get(a['id'], ''), 'id': a['id'], 'soc': round(a['soc'], 2), 'goals': a['goals'], 'pk_goals': a['pk'],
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
