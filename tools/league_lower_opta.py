#!/usr/bin/env python3
"""유럽 주요 7개 나라 3·4부 기준점을 Opta 리그 실력 간격에 맞춘다(v1.359, 사용자 결정 'B 방식').

- 기준: 그 나라 2부의 2025-26 기준값(league_second_tier 목표값) − 27.01 × (Opta 2부 − Opta 해당 리그).
  27.01 Elo/Opta 점은 2부 도구와 같은 기울기(OPTA_SLOPE). Opta 값은 elo/opta_league_2026-11-19.json.
- 구조가 지금과 같은 시대: 그 단계 Opta 리그 값을 그대로.
- 구조가 다른 옛 시대(스페인 2021년 이전 세군다 B, 이탈리아 2014년 이전 C1·C2, 독일 2008년 이전,
  네덜란드 2016년 이전, 포르투갈 2021년 이전): 피라미드 위치 맞춤. 3부 맨 위부터 센 팀 순위 구간이
  지금 피라미드의 같은 구간에 놓인 팀들의 평균 수준과 같다고 본다(지금 리그 안 팀 흩어짐 = 하부 리그 흩어짐 51.24,
  정규 분위). 팀 수는 그 시대 리그 구성(조 수 × 팀 수)의 대표값.
- Opta가 없는 더 아래 리그(포르투갈 지역 리그)는 바로 위 두 단계 간격을 한 번 더 뺀 값(추정).
- 5부 이하는 지금처럼 바로 위 단계와의 간격을 유지(위 단계의 바뀐 양만큼 같이 이동, 시대별).
- 결과는 elo/league_lower_base.json의 '기준점'(지금 시대)과 '시대별'([시작 해, 끝 해, 값], 시즌 끝 해 기준)에 쓴다.
  처음 값은 'Opta 전 기준점'에 보관해 다시 돌려도 같은 결과가 나온다.
사용: python3 tools/league_lower_opta.py [--apply]
"""
import sys, os, json, io, contextlib
from statistics import NormalDist
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
APPLY = '--apply' in sys.argv
_argv = sys.argv; sys.argv = [sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    import league_rank_apply as R
sys.argv = _argv

OPTA = json.load(open(os.path.join(ROOT, 'elo', 'opta_league_2026-11-19.json')))['리그']
SLOPE, SD = 27.01, 51.24
def op(name):
    m = [v for k, v in OPTA.items() if k == name]
    assert len(m) == 1, name
    return m[0]

# 지금(2025-26) 피라미드: 2부 Opta 이름, 3부 아래 [Opta 이름 또는 None(위 두 단계 간격으로 추정), 팀 수]
NOW = {
    'England': ('English Football League - Championship|England', [('English Football League - League One|England', 24), ('English Football League - League Two|England', 24)]),
    'France': ('French Ligue 2|France', [('French Ligue 3|France', 18), ('National 1|France', 64)]),
    'Germany': ('German Bundesliga Zwei|Germany', [('German 3rd Liga|Germany', 20), ('German Regionalliga|Germany', 90), ('Oberliga|Germany', 238)]),
    'Italy': ('Italian Serie B|Italy', [('Italian Serie C|Italy', 60), ('Serie D|Italy', 162)]),
    'Spain': ('Spanish Segunda Division|Spain', [('Spanish Primera Division RFEF|Spain', 40), ('Spanish Segunda Division RFEF|Spain', 90), ('Spanish Tercera Division RFEF|Spain', 324)]),
    'Netherlands': ('Dutch Eerste Divisie|Netherlands', [('Dutch Tweede Divisie|Netherlands', 18), ('Derde Divisie|Netherlands', 36), ('Vierde Divisie|Netherlands', 64), ('Eerste Klasse|Netherlands', 168)]),
    'Portugal': ('Portuguese Segunda Liga|Portugal', [('Liga 3|Portugal', 20), ('Campeonato de Portugal Prio|Portugal', 56), (None, 300)]),
}
# 옛 시대: 나라|단계 → [(시작 해, 끝 해, 3부 맨 위부터 센 구간 [a, b])], 해 = 시즌 끝 해. 나머지 해는 지금 구조(단계 = 같은 번호 리그).
OLD = {
    'Germany|3': [(1900, 1994, (1, 180)), (1995, 2000, (1, 72)), (2001, 2008, (1, 36))],       # 오버리가 10개 조 / 레기오날리가 4개 조 / 2개 조
    'Germany|4': [(1900, 2000, (73, 242)), (2001, 2008, (37, 206)), (2009, 2012, (21, 74))],   # 오버리가 / 오버리가 / 레기오날리가 3개 조
    'Italy|3': [(1900, 2014, (1, 36))],                                                       # 세리에 C1 2개 조
    'Italy|4': [(1900, 2014, (37, 90))],                                                      # 세리에 C2 3개 조
    'Spain|3': [(1900, 2021, (1, 80))],                                                       # 세군다 B 4개 조
    'Spain|4': [(1900, 2021, (81, 440))],                                                     # 테르세라 18개 조
    'Netherlands|3': [(1900, 2010, (1, 84)), (2011, 2016, (1, 32))],                          # 아마추어 호프트클라서 6개 조 / 톱클라서 2개 조
    'Netherlands|4': [(1900, 2010, (85, 252)), (2011, 2016, (33, 88))],                       # 아마추어 에이르스터 클라서 12개 조 / 호프트클라서 4개 조                                                # 호프트클라서 4개 조
    'Portugal|3': [(1900, 2005, (1, 58)), (2006, 2013, (1, 48)), (2014, 2021, (1, 72))],     # 세군다 디비장 B / 세군다 디비장 / 캄페오나투 드 포르투갈
    'Portugal|4': [(1900, 2005, (59, 166)), (2006, 2013, (49, 156)), (2014, 2021, (73, 300))],  # 테르세이라 디비장 / 같음 / 지역 리그
}
SHIFT_FROM = 4   # 이 단계 아래는 간격 유지

def pyramid(c):
    """3부 맨 위부터 팀별 Elo 목록과 단계별 평균."""
    n2, rows = NOW[c]
    o2 = op(n2); ref2 = R.base(c, 2, R.REF)
    lv, teams = [], []
    for i, (nm, n) in enumerate(rows):
        if nm: o = op(nm)
        else: o = lv[-1] - (lv[-2] - lv[-1]) if len(lv) >= 2 else lv[-1] - (o2 - lv[-1])
        lv.append(o)
        e = ref2 - SLOPE * (o2 - o)
        nd = NormalDist()
        teams += [e + SD * nd.inv_cdf(1 - (j + 0.5) / n) for j in range(n)]
    mean = [ref2 - SLOPE * (o2 - o) for o in lv]
    return teams, mean

def main():
    P = os.path.join(ROOT, 'elo', 'league_lower_base.json')
    J = json.load(open(P))
    orig = J.get('Opta 전 기준점') or {}
    A = dict(J['기준점'])
    base0 = {k: v for k, v in A.items()}
    for k, v in orig.items():                         # 처음 값에서 다시 계산(None = 처음에 없던 키)
        if v is None: base0.pop(k, None)
        else: base0[k] = v
    newA, era = {}, {}
    def old_anchor(c, t):
        k = f'{c}|{t}'
        if k in base0: return base0[k]
        if t <= 1: return R.T1(c, R.REF)
        return old_anchor(c, t - 1) - (277.0 if t == 2 else 120.0)
    for c in NOW:
        teams, mean = pyramid(c)
        nows = {3 + i: m for i, m in enumerate(mean[:2])}   # 3·4부 지금 구조
        for t, m in nows.items(): newA[f'{c}|{t}'] = round(m, 1)
        for t in (3, 4):
            for y0, y1, (a, b) in OLD.get(f'{c}|{t}', []):
                seg = teams[a - 1:b]
                era.setdefault(f'{c}|{t}', []).append([y0, y1, round(sum(seg) / len(seg), 1)])
        # 5부 이하: 4부의 바뀐 양만큼(시대별)
        d_now = newA[f'{c}|4'] - old_anchor(c, 4)
        lower = sorted(int(k.split('|')[1]) for k in base0 if k.split('|')[0] == c and int(k.split('|')[1]) > SHIFT_FROM)
        for t in lower:
            newA[f'{c}|{t}'] = round(base0[f'{c}|{t}'] + d_now, 1)
            for y0, y1, v4 in era.get(f'{c}|4', []):
                era.setdefault(f'{c}|{t}', []).append([y0, y1, round(base0[f'{c}|{t}'] + v4 - old_anchor(c, 4), 1)])
    # v1.361: 그리스 2부·미국 3부도 Opta 간격(바로 위 모형 단계 2025-26 값 기준), 그 아래 단계는 같은 양만큼
    EXTRA = {'Greece': (1, 'Greek Super League|Greece', 2, 'Super League 2|Greece'),
             'USA': (2, 'USL Championship|USA', 3, 'USL League One|USA')}
    for c, (ut, un, t, nm) in EXTRA.items():
        v = R.base(c, ut, R.REF) - SLOPE * (op(un) - op(nm))
        d = v - old_anchor(c, t); newA[f'{c}|{t}'] = round(v, 1)
        for k in base0:
            kc, kt = k.split('|')
            if kc == c and int(kt) > t: newA[k] = round(base0[k] + d, 1)
    # 출력
    print(f"{'키':16} {'이전':>6} {'지금 구조':>8}  옛 시대")
    for k in sorted(newA, key=lambda k: (k.split('|')[0], int(k.split('|')[1]))):
        c, t = k.split('|')
        o = old_anchor(c, int(t))
        eras = ', '.join(f'{a}-{b}: {v:.0f}({v - o:+.0f})' for a, b, v in era.get(k, []))
        print(f'{k:16} {o:6.0f} {newA[k]:8.0f} ({newA[k] - o:+.0f})  {eras}')
    if APPLY:
        keep = {k: base0.get(k) for k in newA}
        J['Opta 전 기준점'] = keep
        A.update(newA); J['기준점'] = A
        J['시대별'] = era
        J['설명 Opta'] = ('v1.359: 잉글랜드·프랑스·독일·이탈리아·스페인·네덜란드·포르투갈 3·4부는 tools/league_lower_opta.py가 '
                        'Opta 간격(2부 기준 × 27.01)으로 정함. 시대별 = [시작 해, 끝 해, 값](시즌 끝 해), 구조가 다른 옛 시대는 피라미드 위치 맞춤. '
                        '5부 이하는 위 단계와 간격 유지. Opta 전 기준점 = 바꾸기 전 값.')
        json.dump(J, open(P, 'w'), ensure_ascii=False, indent=0)
        print('적용 완료')

if __name__ == '__main__':
    main()
