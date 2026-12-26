#!/usr/bin/env python3
"""대륙 클럽대회 맞대결로 나라별 클럽 실력의 시즌 변화 추정(몸값 자료 이전 시즌 보완용)

자료: elo/continental/*.csv (서로 다른 나라 클럽끼리 경기, 1985~2016; 리베르타도레스·남미 다른 대회·대륙 간 대회·
      북중미·아시아 대회. 열 comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src)
모형(골 차 선형, 최소제곱):
  min(골 차, 3) 제한한 홈 골 차 = 홈 이점 H(중립 아님) + 실력[홈 나라, 해] − 실력[원정 나라, 해] + 오차
  실력[c, y] = 연맹 수준[연맹, y] + 상대 실력[c, y]
  - 상대 실력: 해마다 연맹 주요 나라 평균 0(제약), 이웃한 해끼리 차이에 벌점(SMOOTH, 앞뒤 몇 시즌을 묶는 효과),
    약한 0 쪽 벌점(RIDGE, 경기가 적은 나라가 튀지 않게)
  - 연맹 수준: 남미 0 고정, 다른 연맹은 대륙 간 경기로 추정(해마다 변화에 큰 벌점) — 진단용, 적용에는 쓰지 않음
결과: elo/continental/strength.json {나라: {해: 상대 실력(골)}}, 경기 수, 연맹 수준
쓰임: tools/league_world_normalize.py가 몸값 자료가 시작되기 전 시즌의 리그 수준을
      (첫 몸값 시즌 수준) + 기울기 × (상대 실력[해] − 상대 실력[첫 몸값 시즌]) 으로 정한다. 기울기는 그 파일이 겹치는 시즌으로 맞춘다.

  python3 tools/league_cont_coef.py          # 표 출력 + strength.json 저장
"""
import csv, glob, json, os, sys, collections
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'elo', 'continental')
Y0, Y1 = int(os.environ.get('CONT_Y0', 1960)), 2016   # v1.358: 1960~84 옛 대회·아프리카·아랍·대륙 간 대회 추가
SMOOTH, RIDGE, CONF_SMOOTH, GDCAP = 100.0, 0.3, 60.0, 3
CONF = {
 'CONMEBOL': 'BRA ARG URU PAR CHI COL PER ECU VEN BOL'.split(),
 'CONCACAF': 'MEX USA USA0 CAN CRC HON GUA SLV PAN JAM TRI HAI SUR NCA BLZ PUR ATG BRB CUB DOM GUY GPE MTQ ANT SKN LCA VIN GRN ARU CUW BER CAY TCA'.split(),
 'AFC': 'JPN KOR CHN KSA QAT UAE IRN IRQ UZB KUW BHR OMA JOR SYR LIB THA VIE IDN MAS SIN HKG AUS IND PRK KAZ TKM TJK KGZ YEM PLE MDV BAN SRI NEP MYA LAO CAM PHI MAC TPE MGL GUM BRU AFG PAK ISR'.split(),   # 이스라엘은 1974년까지 AFC(옛 아시아 대회에만 나옴)
 'CAF': ('EGY ALG MAR TUN LBY SUD NGA GHA CMR CIV SEN MLI GUI COD CGO ZAM ZIM RSA ANG KEN TAN UGA ETH BFA BEN TOG NIG GAB EQG CTA CHA BDI RWA MAD MRI SEY COM DJI SOM ERI MOZ MWI LES SWZ BOT NAM GAM GNB SLE LBR CPV STP MTN SSD ZAN REU').split(),
}
MAIN = {'CONMEBOL': CONF['CONMEBOL'], 'CONCACAF': ['MEX', 'USA', 'CRC', 'HON', 'GUA', 'SLV'],
        'AFC': ['JPN', 'KOR', 'CHN', 'KSA', 'QAT', 'UAE', 'IRN', 'UZB', 'IRQ', 'KUW'],
        'CAF': ['EGY', 'ALG', 'MAR', 'TUN', 'NGA', 'GHA', 'CMR', 'CIV', 'RSA', 'COD']}
CONF_OF = {c: k for k, v in CONF.items() for c in v}
def conf_of(c): return CONF_OF.get(c, 'OTHER')   # 유럽·오세아니아 등은 연맹 하나로 묶음(OTHER)

def load():
    M = []
    for f in sorted(glob.glob(os.path.join(DIR, '*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            try:
                y = int(r['season']); hg = int(r['hg']); ag = int(r['ag'])
            except (ValueError, KeyError):
                continue
            if 'forfeit' in r.get('round', '') or 'annulled' in r.get('round', ''): continue
            h, a = r['home_cc'].strip().upper(), r['away_cc'].strip().upper()
            if h == a or not (Y0 <= y <= Y1): continue
            # MLS(1996~) 이전 미국 클럽(아마추어·지역 리그)은 다른 리그로 따로 둔다
            if y < 1996: h, a = ('USA0' if h == 'USA' else h), ('USA0' if a == 'USA' else a)
            M.append((y, h, a, max(-GDCAP, min(GDCAP, hg - ag)), r.get('neutral', '0').strip() == '1', os.path.basename(f)))
    return M

def fit(M):
    cnt = collections.Counter()
    for y, h, a, *_ in M: cnt[h] += 1; cnt[a] += 1
    # 연맹 밖 나라(유럽 등)는 연맹 수준 하나로만 표현(OTHER 상대 실력 0)
    nations = sorted(c for c in cnt if conf_of(c) != 'OTHER')
    years = list(range(Y0, Y1 + 1)); ny = len(years)
    idx = {(c, y): i for i, (c, y) in enumerate((c, y) for c in nations for y in years)}
    confs = sorted({conf_of(c) for c in cnt})
    cidx = {(k, y): len(idx) + i for i, (k, y) in enumerate((k, y) for k in confs for y in years)}
    P = len(idx) + len(cidx) + 1; HI = P - 1
    rows, rhs, w = [], [], []
    def add(coef, b, wt):
        rows.append(coef); rhs.append(b); w.append(wt)
    for y, h, a, gd, neu, _ in M:
        co = {}
        for c, sg in ((h, 1), (a, -1)):
            k = conf_of(c)
            if (c, y) in idx: co[idx[(c, y)]] = co.get(idx[(c, y)], 0) + sg
            co[cidx[(k, y)]] = co.get(cidx[(k, y)], 0) + sg
        if not neu: co[HI] = 1
        add(co, gd, 1.0)
    for c in nations:
        for i in range(ny - 1): add({idx[(c, years[i])]: 1, idx[(c, years[i + 1])]: -1}, 0, SMOOTH)
        for y in years: add({idx[(c, y)]: 1}, 0, RIDGE)
    for k in confs:
        for i in range(ny - 1): add({cidx[(k, years[i])]: 1, cidx[(k, years[i + 1])]: -1}, 0, CONF_SMOOTH)
        for y in years: add({cidx[(k, y)]: 1}, 0, 0.05)
    for y in years:
        add({cidx[('CONMEBOL', y)]: 1}, 0, 1000.0)   # 기준: 남미 = 0
        for k, ms in MAIN.items():
            ms = [c for c in ms if c in nations]
            if ms: add({idx[(c, y)]: 1.0 / len(ms) for c in ms}, 0, 1000.0)
    # 정규방정식 (AᵀWA)x = AᵀWb — 행마다 계수가 몇 개뿐이라 바로 쌓는다(큰 밀집 행렬을 만들지 않음)
    N = np.zeros((P, P)); r = np.zeros(P)
    for co, bb, wt in zip(rows, rhs, w):
        ks = list(co.items())
        for j, vj in ks:
            r[j] += wt * vj * bb
            for k, vk in ks: N[j, k] += wt * vj * vk
    x = np.linalg.solve(N, r)
    S = {c: {y: float(x[idx[(c, y)]]) for y in years} for c in nations}
    CL = {k: {y: float(x[cidx[(k, y)]]) for y in years} for k in confs}
    NY = collections.defaultdict(collections.Counter)
    for y, h, a, *_ in M: NY[h][y] += 1; NY[a][y] += 1
    return S, CL, float(x[HI]), NY

def main():
    M = load()
    if not M: print('자료 없음'); return
    S, CL, H, NY = fit(M)
    print(f'경기 {len(M)}개, 홈 이점 {H:.2f}골')
    src = collections.Counter(m[5] for m in M); print(dict(src))
    show = ['BRA', 'ARG', 'URU', 'PAR', 'CHI', 'COL', 'ECU', 'PER', 'MEX', 'USA', 'JPN', 'KOR', 'CHN', 'KSA', 'QAT', 'UAE', 'IRN']
    ys = list(range(Y0, Y1 + 1, 3))
    print('나라 ' + ' '.join(f'{y:>6}' for y in ys))
    for c in show:
        if c in S: print(f'{c:4} ' + ' '.join(f'{S[c][y]:+6.2f}' for y in ys), ' 경기', sum(NY[c].values()))
    for k, v in CL.items(): print(f'{k:9}', ' '.join(f'{v[y]:+6.2f}' for y in ys))
    out = {'설명': '대륙 클럽대회 맞대결로 추정한 나라별 상대 실력(골 차 단위, 연맹 주요 나라 평균 0). tools/league_cont_coef.py',
           '홈이점': round(H, 3), '설정': {'SMOOTH': SMOOTH, 'RIDGE': RIDGE, 'GDCAP': GDCAP, '해': [Y0, Y1]},
           '상대실력': {c: {str(y): round(v, 4) for y, v in s.items()} for c, s in S.items()},
           '연맹수준': {k: {str(y): round(v, 4) for y, v in s.items()} for k, s in CL.items()},
           '경기수': {c: {str(y): n for y, n in sorted(v.items())} for c, v in NY.items()}}
    json.dump(out, open(os.path.join(DIR, 'strength.json'), 'w'), ensure_ascii=False, indent=0)

if __name__ == '__main__':
    main()
