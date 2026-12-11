#!/usr/bin/env python3
"""Intercontinental Cup 1960-1984 (ICC), Copa Interamericana 1968-1980 (INT)
and Afro-Asian Club Championship 1986-1998 (AFA) from the RSSSF overview pages
(tablest/toyota, tablesi/intam, tablesa/afras), cross-checked against the
per-year RSSSF pages for extra time.

Usage: python3 -I xcont_build.py <txt_dir> <out_csv>
Hand decisions (venue country -> home/neutral, aet) are in the tables below.
"""
import csv, re, sys, os

TEAM = {  # RSSSF overview name -> (name used in csv, FIFA code)
    'Peñarol': ('Peñarol', 'URU'), 'Real Madrid': ('Real Madrid', 'ESP'), 'Benfica': ('Benfica', 'POR'),
    'Santos': ('Santos', 'BRA'), 'Milan': ('Milan', 'ITA'), 'Independiente': ('Independiente', 'ARG'),
    'Internazionale': ('Internazionale', 'ITA'), 'Celtic': ('Celtic', 'SCO'), 'Racing Club': ('Racing Club', 'ARG'),
    'Estudiantes': ('Estudiantes', 'ARG'), 'Manchester United': ('Manchester United', 'ENG'),
    'Feijenoord': ('Feyenoord', 'NED'), 'Panathinaikos': ('Panathinaikos', 'GRE'), 'Nacional': ('Nacional', 'URU'),
    'Ajax': ('Ajax', 'NED'), 'Juventus': ('Juventus', 'ITA'), 'Atlético Madrid': ('Atlético Madrid', 'ESP'),
    'Bayern München': ('Bayern München', 'GER'), 'Cruzeiro': ('Cruzeiro', 'BRA'), 'Boca Juniors': ('Boca Juniors', 'ARG'),
    'Borussia Mönchengladbach': ('Borussia Mönchengladbach', 'GER'),
    "Borussia M'gladbach": ('Borussia Mönchengladbach', 'GER'), 'Malmö FF': ('Malmö FF', 'SWE'),
    'Olimpia': ('Olimpia', 'PAR'), 'Nottingham Forest': ('Nottingham Forest', 'ENG'), 'Flamengo': ('Flamengo', 'BRA'),
    'Liverpool': ('Liverpool', 'ENG'), 'Aston Villa': ('Aston Villa', 'ENG'), 'Grêmio': ('Grêmio', 'BRA'),
    'Hamburger SV': ('Hamburger SV', 'GER'),
    # Interamericana
    'Toluca': ('Toluca', 'MEX'), 'Cruz Azul': ('Cruz Azul', 'MEX'), 'Olimpia (Hond)': ('Olimpia', 'HON'),
    'Municipal': ('Municipal', 'GUA'), 'Atl. Español': ('Atlético Español', 'MEX'), 'América': ('América', 'MEX'),
    'Deportivo FAS': ('FAS', 'SLV'), 'UNAM': ('Pumas UNAM', 'MEX'),
    # Afro-Asian
    'Daewoo Royals': ('Daewoo Royals', 'KOR'), 'FAR Rabat': ('FAR Rabat', 'MAR'), 'Zamalek': ('Zamalek', 'EGY'),
    'Furukawa': ('Furukawa Electric', 'JPN'), 'Yomiuri Club': ('Yomiuri', 'JPN'), 'Al-Ahly (Cairo)': ('Al-Ahly', 'EGY'),
    'EP Sétif': ('ES Sétif', 'ALG'), 'Al-Sadd': ('Al-Sadd', 'QAT'), 'Club Africain': ('Club Africain', 'TUN'),
    'Al-Hilal (Riyadh)': ('Al-Hilal', 'KSA'), 'Paas': ('PAS Tehran', 'IRN'), 'WA Casablanca': ('Wydad Casablanca', 'MAR'),
    'Thai Farmers Bank': ('Thai Farmers Bank', 'THA'), 'Espérance (Tunis)': ('Espérance Tunis', 'TUN'),
    'Orlando Pirates': ('Orlando Pirates', 'RSA'), 'Ilhwa Chunma': ('Ilhwa Chunma', 'KOR'),
    'Pohang Steelers': ('Pohang Steelers', 'KOR'), 'Raja Casablanca': ('Raja Casablanca', 'MAR'),
}
CITY = {'Montevideo': 'URU', 'Madrid': 'ESP', 'Lisboa': 'POR', 'Rio de Janeiro': 'BRA', 'Milano': 'ITA',
        'Avellaneda': 'ARG', 'Glasgow': 'SCO', 'Buenos Aires': 'ARG', 'Manchester': 'ENG', 'Rotterdam': 'NED',
        'Athinai': 'GRE', 'Amsterdam': 'NED', 'Roma': 'ITA', 'München': 'GER', 'Belo Horizonte': 'BRA',
        'Karlsruhe': 'GER', 'Malmö': 'SWE', 'Asunción': 'PAR', 'Tokyo': 'JPN',
        'Toluca': 'MEX', 'La Plata': 'ARG', 'Cd. de México': 'MEX', 'San Pedro Sula': 'HON', 'Tegucigalpa': 'HON',
        'Cd. Guatemala': 'GUA', 'Caracas, Venez.': 'VEN', 'San Salvador': 'SLV', 'Los Angeles': 'USA',
        'Riyadh': 'KSA', 'Cairo': 'EGY', 'Sétif': 'ALG', 'Doha': 'QAT', 'Tunis': 'TUN', 'Tehran': 'IRN',
        'Casablanca': 'MAR', 'Mehalla (?)': 'EGY', 'Bangkok': 'THA', 'Suphan Buri': 'THA', 'Johannesburg': 'RSA',
        'Seoul': 'KOR', 'Pohang': 'KOR'}
# extra time, taken from the per-year RSSSF pages (key: comp, date)
AET = {('ICC', '1964-09-26'), ('ICC', '1983-12-11'), ('INT', '1974-11-26'), ('INT', '1976-08-29'),
       ('INT', '1978-04-14')}


def row(comp, season, date, h, a, hg, ag, city, rnd):
    (hn, hc), (an, ac) = TEAM[h], TEAM[a]
    vc = CITY[city]
    neutral = 0
    if vc == ac and vc != hc:  # played in the listed away team's country -> it is the home side
        hn, hc, an, ac, hg, ag = an, ac, hn, hc, ag, hg
    elif vc not in (hc, ac):
        neutral = 1
    return dict(comp=comp, season=season, date=date, round=rnd, home=hn, home_cc=hc, away=an, away_cc=ac,
                hg=hg, ag=ag, aet=1 if (comp, date) in AET else 0, neutral=neutral, src='rsssf')


def icc(txt):
    lines = txt[txt.index('\nFinals\n'):].split('\n')
    out, season, date, city = [], None, None, None
    for s in lines:
        m = re.match(r'^(\d{4})?\s+(\d{1,2})/\s?(\d{1,2})/(\d\d) (.+?)\s*$', s)
        if m:
            if m.group(1):
                season = int(m.group(1))
            date = '19%s-%02d-%02d' % (m.group(4), int(m.group(3)), int(m.group(2)))
            city = m.group(5)
            continue
        m = re.match(r'^\s{8}(\S.*?)\s+(\d+)-(\d+) (\S.*?)\s*(\[.*\])?$', s)
        if m and season and season <= 1984 and date:
            out.append(row('ICC', season, date, m.group(1), m.group(4), int(m.group(2)), int(m.group(3)), city, 'F'))
            date = None
        if s.startswith('1985'):
            break
    return out


INT_SEASON = {1969: 1968, 1972: 1971, 1973: 1972, 1974: 1974, 1976: 1975, 1978: 1977, 1980: 1979, 1981: 1980}


def intam(txt):
    out = []
    sec = txt[txt.index('\nFinals\n'):txt.index('Meetings at FIFA')]
    for s in sec.split('\n'):
        m = re.match(r'^\s?(\d{1,2})/\s?(\d{1,2})/(\d\d) (.{16}) (.+?) - (.+?)\s+(\d+)-(\d+)', s)
        if not m:
            continue
        yr = 1900 + int(m.group(3))
        if yr > 1984:
            break
        h, a = m.group(5).strip(), m.group(6).strip()
        if yr == 1973:  # 1972 edition: both legs in Honduras against Olimpia (Tegucigalpa)
            h = 'Olimpia (Hond)' if h == 'Olimpia' else h
        out.append(row('INT', INT_SEASON[yr], '%d-%02d-%02d' % (yr, int(m.group(2)), int(m.group(1))),
                       h, a, int(m.group(7)), int(m.group(8)), m.group(4).strip(), 'F'))
    return out


AFA_SEASON = {'1987-01': 1986, '1988-02': 1987, '1989-09': 1988, '1990-01': 1989, '1992-12': 1992,
              '1993-01': 1992, '1993-12': 1993, '1994-01': 1993, '1994-09': 1994, '1995-08': 1995,
              '1995-10': 1995, '1996-05': 1996, '1997-11': 1997, '1997-12': 1997, '1999-04': 1998}


def afras(txt):
    out = []
    sec = txt[txt.index('\nFinals\n'):txt.index('Meetings at FIFA')]
    for s in sec.split('\n'):
        m = re.match(r'^\s?(\d{1,2})-\s?(\d{1,2})-(\d\d) (.{12}) (.+?)\s+(\d+)-(\d+) (.+?)\s*$', s)
        if not m:
            continue
        yr = (1900 if int(m.group(3)) > 50 else 2000) + int(m.group(3))
        d = '%d-%02d-%02d' % (yr, int(m.group(2)), int(m.group(1)))
        out.append(row('AFA', AFA_SEASON[d[:7]], d, m.group(5).strip(), m.group(8).strip(),
                       int(m.group(6)), int(m.group(7)), m.group(4).strip(), 'F'))
    return out


def main():
    td, out = sys.argv[1], sys.argv[2]
    rd = lambda n: open(os.path.join(td, n + '.txt'), encoding='utf-8').read()
    rows = icc(rd('tablest_toyota')) + intam(rd('tablesi_intam')) + afras(rd('tablesa_afras'))
    cols = 'comp,season,date,round,home,home_cc,away,away_cc,hg,ag,aet,neutral,src'.split(',')
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter((r['comp'], r['season']) for r in rows))


if __name__ == '__main__':
    main()
