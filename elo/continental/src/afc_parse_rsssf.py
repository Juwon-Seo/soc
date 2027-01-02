#!/usr/bin/env python3
"""Parse RSSSF 'Asian Club Competitions' text pages (ascupYY.txt, converted from html)
into raw match rows (JSON lines). Team countries are resolved later (afc_build.py).

usage: afc_parse_rsssf.py TXTDIR OUT.jsonl

Each row: file, line, comp, season, edition, round, date(list of y,m,d or partial),
t1, c1 (RSSSF code or ''), t2, c2, hg, ag, aet, pens, venue (place text or ''),
venue_cc (FIFA code or ''), flags (list), group_teams (standings names, for groups).
"""
import json, os, re, sys

RS2FIFA = {
    'Sau': 'KSA', 'SKo': 'KOR', 'Sko': 'KOR', 'Irn': 'IRN', 'Kuw': 'KUW', 'Qat': 'QAT', 'Jap': 'JPN',
    'Jpn': 'JPN', 'Tha': 'THA', 'Uzb': 'UZB', 'UAE': 'UAE', 'Uae': 'UAE', 'Chn': 'CHN', 'Chi': 'CHN',
    'Irq': 'IRQ', 'Ina': 'IDN', 'Jor': 'JOR', 'Syr': 'SYR', 'Leb': 'LIB', 'Ind': 'IND', 'Vie': 'VIE',
    'Hkg': 'HKG', 'HKg': 'HKG', 'Sin': 'SIN', 'Bah': 'BHR', 'Bhr': 'BHR', 'Mly': 'MAS', 'Mal': 'MAS',
    'Taj': 'TJK', 'Tjk': 'TJK', 'Mld': 'MDV', 'Mdv': 'MDV', 'Tkm': 'TKM', 'Kaz': 'KAZ', 'Kyr': 'KGZ',
    'Yem': 'YEM', 'NYm': 'YEM', 'SYm': 'YEM', 'Omn': 'OMA', 'Oma': 'OMA', 'Pak': 'PAK', 'SrL': 'SRI',
    'Aus': 'AUS', 'Ban': 'BAN', 'Pal': 'PLE', 'Nep': 'NEP', 'Mya': 'MYA', 'Mac': 'MAC', 'Phi': 'PHI',
    'Bru': 'BRU', 'NKo': 'PRK', 'Cam': 'CAM', 'Tai': 'TPE', 'Bhu': 'BHU', 'Mon': 'MNG', 'Gua': 'GUM',
    'Lao': 'LAO', 'Afg': 'AFG', 'Kgz': 'KGZ', 'Ind.': 'IND', 'Tpe': 'TPE', 'Tim': 'TLS',
}
CODES = '|'.join(sorted((re.escape(k) for k in RS2FIFA), key=len, reverse=True))

# place name -> FIFA code (venue detection)
PLACES = {
    'Saudi Arabia': 'KSA', 'Riyadh': 'KSA', 'Jeddah': 'KSA', 'Dammam': 'KSA', 'Taif': 'KSA', 'Beraida': 'KSA', 'Buraidah': 'KSA', 'Mecca': 'KSA',
    'Qatar': 'QAT', 'Doha': 'QAT',
    'UAE': 'UAE', 'United Arab Emirates': 'UAE', 'Dubai': 'UAE', 'Sharjah': 'UAE', 'Sjarjah': 'UAE', 'Abu Dhabi': 'UAE', 'Al Ain': 'UAE', 'Al-Ain': 'UAE',
    'Kuwait': 'KUW', 'Kuwait City': 'KUW',
    'Bahrain': 'BHR', 'Manama': 'BHR',
    'Oman': 'OMA', 'Muscat': 'OMA', 'Seeb': 'OMA', 'Salalah': 'OMA', 'Salala': 'OMA',
    'Iraq': 'IRQ', 'Baghdad': 'IRQ', 'Bagdad': 'IRQ', 'Arbil': 'IRQ', 'Erbil': 'IRQ',
    'Iran': 'IRN', 'Tehran': 'IRN', 'Teheran': 'IRN', 'Isfahan': 'IRN', 'Fuladshahr': 'IRN', 'Tabriz': 'IRN', 'Mashhad': 'IRN',
    'Jordan': 'JOR', 'Amman': 'JOR', 'Zarqa': 'JOR', 'Irbid': 'JOR',
    'Syria': 'SYR', 'Damascus': 'SYR', 'Aleppo': 'SYR', 'Homs': 'SYR', 'Latakia': 'SYR',
    'Lebanon': 'LIB', 'Beirut': 'LIB', 'Saida': 'LIB', 'Sidon': 'LIB',
    'Yemen': 'YEM', "Sana'a": 'YEM', 'Sanaa': 'YEM', 'Sana': 'YEM', 'Aden': 'YEM',
    'Palestine': 'PLE', 'Hudayda': 'YEM', 'Hodeidah': 'YEM', 'Ibb': 'YEM', 'Taizz': 'YEM', 'Mukalla': 'YEM', 'Zabid': 'YEM',
    'Najaf': 'IRQ', 'Basra': 'IRQ', 'Duhok': 'IRQ', 'Karbala': 'IRQ', 'Kirkuk': 'IRQ',
    'Ahvaz': 'IRN', 'Qom': 'IRN', 'Shiraz': 'IRN', 'Karadj': 'IRN', 'Karaj': 'IRN', 'Kerman': 'IRN', 'Bandar-Anzali': 'IRN',
    'Nizwa': 'OMA', 'Sur': 'OMA', 'Batna': 'OMA', 'Kaifan': 'KUW', 'Ras Al-Khaima': 'UAE', 'Ras Al-Khaimah': 'UAE', 'Fujairah': 'UAE',
    'Deir-ez-Zor': 'SYR', 'Ihsa\'a': 'KSA', 'Al-Ahsa': 'KSA', 'Hofuf': 'KSA', 'Khobar': 'KSA', 'Buraida': 'KSA',
    'Bukit Jalil': 'MAS', 'Kota Bahru': 'MAS', 'Kota Bharu': 'MAS', 'Ipoh': 'MAS', 'Kangar': 'MAS', 'Paroi': 'MAS', 'Alor Star': 'MAS', 'Pasir Gudang': 'MAS', 'Malacca': 'MAS',
    'Malang': 'IDN', 'Makassar': 'IDN', 'Ujungpandang': 'IDN', 'Jayapura': 'IDN', 'Medan': 'IDN', 'Semarang': 'IDN', 'Kediri': 'IDN', 'Bojonegoro': 'IDN', 'Wamena': 'IDN', 'Tangerang': 'IDN', 'Bontang': 'IDN', 'Bogor': 'IDN',
    'Mumbai': 'IND', 'Bombay': 'IND', 'Pune': 'IND', 'Faisalabad': 'PAK', 'Peshawar': 'PAK', 'Mandalay': 'MYA',
    'Gwangyang': 'KOR', 'Kawasaki': 'JPN', 'Shizuoka': 'JPN', 'Thu Dau Mot': 'VIE', 'Qui Nhon': 'VIE', 'Plei Ku': 'VIE', 'Tan An': 'VIE', 'Vinh': 'VIE', 'Hà Noi': 'VIE', 'Ha Noi': 'VIE', 'Danang': 'VIE', 'Da Nang': 'VIE',
    'Zhengzhou': 'CHN', 'Nanjing': 'CHN', 'Mary': 'TKM', 'Balkanabat': 'TKM', 'Bacolod': 'PHI', 'Osh': 'KGZ', 'Kyzyl-Kiya': 'KGZ', 'Pavlodar': 'KAZ', 'Kulob': 'TJK', 'Kulyab': 'TJK', 'Khujand': 'TJK', 'Qarshi': 'UZB',
    'India': 'IND', 'Calcutta': 'IND', 'Kolkata': 'IND', 'Goa': 'IND', 'Margao': 'IND', 'New Delhi': 'IND', 'Delhi': 'IND', 'Bangalore': 'IND',
    'Pakistan': 'PAK', 'Karachi': 'PAK', 'Quetta': 'PAK', 'Lahore': 'PAK', 'Islamabad': 'PAK',
    'Bangladesh': 'BAN', 'Dhaka': 'BAN', 'Dacca': 'BAN',
    'Sri Lanka': 'SRI', 'Colombo': 'SRI',
    'Maldives': 'MDV', 'Malé': 'MDV', 'Male': 'MDV',
    'Nepal': 'NEP', 'Kathmandu': 'NEP',
    'Thailand': 'THA', 'Bangkok': 'THA', 'Suphan Buri': 'THA', 'Chiang Mai': 'THA',
    'Malaysia': 'MAS', 'Kuala Lumpur': 'MAS', 'Kuantan': 'MAS', 'Penang': 'MAS', 'Shah Alam': 'MAS', 'Johor Bahru': 'MAS',
    'Singapore': 'SIN',
    'Indonesia': 'IDN', 'Jakarta': 'IDN', 'Bandung': 'IDN', 'Surabaya': 'IDN', 'Solo': 'IDN', 'Palembang': 'IDN',
    'Brunei': 'BRU', 'Bandar Seri Begawan': 'BRU',
    'Philippines': 'PHI', 'Manila': 'PHI',
    'Vietnam': 'VIE', 'Hanoi': 'VIE', 'Ho Chi Minh': 'VIE', 'Saigon': 'VIE',
    'China': 'CHN', 'Guangzhou': 'CHN', 'Beijing': 'CHN', 'Shanghai': 'CHN', 'Dalian': 'CHN', 'Tianjin': 'CHN', 'Shenyang': 'CHN',
    'Jinan': 'CHN', "Ji'nan": 'CHN', 'Chongqing': 'CHN', 'Shenzhen': 'CHN',
    'Hongkong': 'HKG', 'Hong Kong': 'HKG',
    'Macao': 'MAC', 'Macau': 'MAC',
    'Japan': 'JPN', 'Tokyo': 'JPN', 'Yokohama': 'JPN', 'Osaka': 'JPN', 'Kashima': 'JPN', 'Nagoya': 'JPN', 'Saitama': 'JPN', 'Iwata': 'JPN',
    'North Korea': 'PRK', 'Pyongyang': 'PRK',
    'South Korea': 'KOR', 'Korea': 'KOR', 'Seoul': 'KOR', 'Changwon': 'KOR', 'Pusan': 'KOR', 'Busan': 'KOR', 'Taeju': 'KOR', 'Daegu': 'KOR',
    'Taegu': 'KOR', 'Jeju': 'KOR', 'Ulsan': 'KOR', 'Pohang': 'KOR', 'Suwon': 'KOR', 'Jeonju': 'KOR',
    'Uzbekistan': 'UZB', 'Tashkent': 'UZB', 'Toshkent': 'UZB', 'Fergana': 'UZB', "Farg'ona": 'UZB', 'Margelan': 'UZB', 'Margilan': 'UZB', 'Namangan': 'UZB',
    'Kazakhstan': 'KAZ', 'Almaty': 'KAZ', 'Alma-Ata': 'KAZ', 'Dzhambul': 'KAZ', 'Taraz': 'KAZ',
    'Turkmenistan': 'TKM', 'Ashgabat': 'TKM', 'Ashkhabad': 'TKM',
    'Kyrgyzstan': 'KGZ', 'Bishkek': 'KGZ', 'Tajikistan': 'TJK', 'Dushanbe': 'TJK',
    'Australia': 'AUS', 'Sydney': 'AUS', 'Melbourne': 'AUS', 'Adelaide': 'AUS', 'Brisbane': 'AUS',
    'Taiwan': 'TPE', 'Taipei': 'TPE', 'Myanmar': 'MYA', 'Yangon': 'MYA', 'Rangoon': 'MYA',
    'Cambodia': 'CAM', 'Phnom Penh': 'CAM', 'Mongolia': 'MNG', 'Ulaanbaatar': 'MNG', 'Laos': 'LAO', 'Vientiane': 'LAO',
    'Bhutan': 'BHU', 'Thimphu': 'BHU',
}
PLACE_RE = re.compile(r'(?<![\w\'-])(' + '|'.join(sorted((re.escape(k) for k in PLACES), key=len, reverse=True)) + r')(?![\w\'])')

MONTHS = {m: i + 1 for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])}
MON_RE = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?'

COMP_HDR = [
    (re.compile(r"^Champions' Cup (\d{4})(?:/(\d{2,4}))?\s*$"), 'ACC'),
    (re.compile(r"^Cup Winners' Cup (\d{4})(?:/(\d{2,4}))?\s*$"), 'ACW'),
    (re.compile(r"^Super Cup (\d{4})(?:/(\d{2,4}))?\s*$"), 'ASC'),
    (re.compile(r"^(?:Asian )?Champions'? League (\d{4})(?:/(\d{2,4}))?\s*$"), 'ACL'),
    (re.compile(r"^AFC Cup (\d{4})(?:/(\d{2,4}))?\s*$"), 'AFCC'),
    (re.compile(r"^Presidents'? Cup (\d{4})(?:/(\d{2,4}))?\s*$"), 'PC'),
]

ROUND_KW = [
    (r'^third place|^3rd place|^match for third', '3rd'), (r'^semi-?finals?', 'sf'), (r'^quarter-?finals?', 'qf'),
    (r'^1/8|^round of 16|^eighth-?finals?|^second stage', 'r16'), (r'^final tournament|^final round|^final stage', 'final-tournament'),
    (r'^finals?\b', 'final'), (r'^group stage', 'group'), (r'^first round', 'r1'), (r'^second round', 'r2'),
    (r'^third round', 'r3'), (r'^fourth round', 'r4'), (r'^first qualifying', 'q1'), (r'^second qualifying', 'q2'),
    (r'^third qualifying', 'q3'), (r'^(qualifying|preliminary|play-?off round|playoff round|play-?offs?\b(?! for))', 'qual'),
    (r'^knockout|^knock-out', 'ko'), (r'^intermediate', 'r2'),
]
SUB_RE = re.compile(r'^(Group\s+\S+|West(ern)?\s+(Asia|Zone)|East(ern)?\s+(Asia|Zone)|Central\s+(Asia|Zone)|South(ern)?\s+Asia|South[- ]East\s+Asia|ASEAN|Gulf|Middle East|Far East|Zone\b|Asean)', re.I)


def classify_header(l):
    s = l.strip()
    low = s.lower()
    for pat, code in ROUND_KW:
        if re.search(pat, low):
            # avoid treating long notes as headers
            if len(s) > 90:
                return None
            return code
    return None


def parse_dates(txt):
    """'Sep 30 and Oct 23' / 'Sep 23 & 30' / 'Jan 27' / 'Jul 29 & Aug 2, 1995' -> [(m,d),...], year or None"""
    out = []
    cur = None
    yr = None
    # day ranges ('Aug 20-24', 'Aug 25-Sep 14') -> month only
    if re.search(r'(' + MON_RE + r')\s*\d{1,2}\s*-\s*(' + MON_RE + r')\s*\d{1,2}', txt):
        return [], None  # cross-month windows: leg dates unknown
    txt = re.sub(r'(' + MON_RE + r')\s*\d{1,2}\s*-\s*\d{1,2}\b', r'\1 ~', txt)
    my = re.search(r'\b(19[89]\d|20[01]\d)\b', txt)
    if my:
        yr = int(my.group(1))
    for tok in re.finditer(r'(' + MON_RE + r')\s*(\d{1,2})?|(?<![\d-])(\d{1,2})(?![\d-])', txt):
        if tok.group(1):
            cur = MONTHS[tok.group(1)[:3]]
            if tok.group(2):
                out.append((cur, int(tok.group(2))))
            else:
                out.append((cur, None))
        elif cur is not None and tok.group(3):
            d = int(tok.group(3))
            if 1 <= d <= 31:
                out.append((cur, d))
    # drop month-only entries if a day-entry with same month follows
    clean = []
    for i, (m, d) in enumerate(out):
        if d is None and i + 1 < len(out) and out[i + 1][0] == m:
            continue
        clean.append((m, d))
    return clean, yr


def find_place(txt):
    m = PLACE_RE.search(txt)
    if not m:
        return '', ''
    # prefer the last country name in text if several (e.g. 'Doha, Qatar')
    allm = PLACE_RE.findall(txt)
    cc = PLACES[allm[-1]]
    return allm[-1], cc


def venue_from_header(l):
    s = l.strip()
    # 'in <place>' or '(<stadium>, <city>, <country>)'
    m = re.search(r'\b[Ii]n\s+([A-Z][^;)\]]*)', s)
    if m:
        p, cc = find_place(m.group(1))
        if cc:
            return p, cc
    for par in re.findall(r'\(([^)]*)\)', s):
        if re.search(r'also|withdrew|abbreviat', par):
            continue
        p, cc = find_place(par)
        if cc:
            return p, cc
    return '', ''


SCORE = r'\d{1,2}-\d{1,2}'
KO_RE = re.compile(r'^(?P<t1>\S.*?)\s+(?P<c1>' + CODES + r')\s+(?P<t2>\S.*?)\s+(?P<c2>' + CODES + r')(?:\s+(?P<res>.*))?$')
KO_BYE = re.compile(r'^(?P<t1>\S.*?)\s+(?P<c1>' + CODES + r')\s+bye\b')
STAND_RE = re.compile(r'^\s*(?:\d+\.|-\.|\s)\s*(?P<name>\S.*?)\s{2,}\d+\s+\d+\s+\d+\s+\d+\s+\d+-\s*\d+\s+\d+')
STAND_RE2 = re.compile(r'^\s*(?:\d+\.|-\.)\s*(?P<name>\S.*?)\s{2,}(withdrew|disqualified|excluded)')
DATE_DMY = re.compile(r'^\s*(?P<d>\d{1,2})-\s?(?P<m>\d{1,2})-(?P<y>\d{2,4})\s+(?P<rest>.*)$')
DATE_DMONY = re.compile(r'^\s*(?P<d>\d{1,2})-(?P<mon>[A-Z][a-z]{2})-(?P<y>\d{2,4})\s+(?P<rest>.*)$')
DATE_MD = re.compile(r'^(?P<mon>' + MON_RE + r')\s+(?P<d>\d{1,2})\s*:\s*(?P<rest>.*)$')
CONT_RE = re.compile(r'^\s{6,}(?P<rest>\S.*)$')
MIDSCORE = re.compile(r'^(?P<t1>\S.*?)\s+(?P<s>\d{1,2}-\d{1,2})\s+(?P<t2>[A-Za-z].*?)\s*$')
PAIR_END = re.compile(r'^(?P<pair>\S.*?\S)\s+(?P<res>(?:\d{1,2}-\d{1,2}|w/o|n/p|unk|awd|o/w)(?:[a-z*]{0,3})(?:\s.*)?)$')
DATE_DM = re.compile(r'^\s*(?P<d>\d{1,2})-\s?(?P<m>\d{1,2})\s+(?P<rest>[A-Z].*)$')


def parse_result_tokens(res):
    """Return dict with legs [list of (score or None)], agg, aet flag, pens, markers, forfeit flags."""
    r = res.strip()
    info = {'legs': [], 'aet': False, 'pens': None, 'marker': '', 'awd': [], 'raw': r, 'annulled': False,
            'inplace': '', 'bracket': ''}
    if '(annulled)' in r:
        info['annulled'] = True
    m = re.search(r'\(in ([^)]*)\)', r)
    if m:
        info['inplace'] = m.group(1)
    m = re.search(r'\[([^\]]*)\]?', r)
    if m:
        info['bracket'] = m.group(1)
    r2 = re.sub(r'\(.*?\)|\[.*', '', r)
    toks = re.findall(r'\*?\d{1,2}-\d{1,2}[a-z]{0,3}\*?|w/o|n/p|unk|awd|o/w|asdet,?|aet|a\.e\.t\.|pen|\b[a-z]\b', r2)
    scores = []
    for t in toks:
        t0 = t.strip('*,')
        if t0 in ('aet', 'asdet', 'a.e.t.'):
            info['aet'] = True
            continue
        if t0 == 'pen':
            if scores:
                info['pens'] = scores.pop()
            continue
        mm = re.match(r'^(\d{1,2})-(\d{1,2})([a-z]{0,3})$', t0)
        if mm:
            suf = mm.group(3)
            if suf in ('p', 'pen'):
                info['pens'] = (int(mm.group(1)), int(mm.group(2)))
                continue
            if suf == 'w':
                info['marker'] = info['marker'] or 'w'
            elif suf:
                info['marker'] = suf
            scores.append((int(mm.group(1)), int(mm.group(2))))
        elif t0 in ('w/o', 'n/p', 'unk', 'awd', 'o/w'):
            scores.append(t0)
        elif re.fullmatch(r'[a-z]', t0):
            info['marker'] = t0
    info['legs'] = scores
    return info


class _M:
    def __init__(self, d):
        self.d = d

    def group(self, k):
        return self.d[k]


def ko_match(l):
    if len(l) >= 58 and l[24] == ' ' and l[25:28] in RS2FIFA and l[28:30] == '  ' and l[54] == ' ' \
            and l[55:58] in RS2FIFA and l[:24].strip() and l[30:54].strip():
        return _M(dict(t1=l[:24].strip(), c1=l[25:28], t2=l[30:54].strip(), c2=l[55:58], res=l[58:]))
    return KO_RE.match(l)


class Parser:
    def __init__(self, fname, text):
        self.f = fname
        self.lines = text.split('\n')
        self.rows = []
        self.comp = None
        self.edition = None
        self.y1 = self.y2 = None
        self.round = ''
        self.sub = ''
        self.venue1 = ('', '')  # from round-level header
        self.venue2 = ('', '')  # from sub-level header
        self.round_dates = []
        self.sub_dates = []
        self.hdr_year = None
        self.cur_date = None     # date carried for continuation lines
        self.in_header_block = True
        self.group_rows = []     # pending rows of current group (for name resolution)
        self.group_stand = []
        self.footnotes = {}      # marker -> rows waiting

    def emit_group(self):
        for r in self.group_rows:
            r['group_teams'] = list(self.group_stand)
        self.group_rows = []
        self.group_stand = []

    def season_year(self, m):
        if self.y2 is None:
            return self.y1
        return self.y1 if m >= 7 else self.y2

    def venue(self):
        return self.venue2 if self.venue2[1] else self.venue1

    def add(self, li, t1, c1, t2, c2, score, date, extra=None, kind='pair'):
        p, cc = self.venue()
        r = dict(file=self.f, line=li + 1, comp=self.comp, edition=self.edition, season=self.y2 or self.y1,
                 round=self.round, sub=self.sub, t1=t1.strip(), c1=c1, t2=t2.strip(), c2=c2,
                 hg=score[0], ag=score[1], aet=False, pens=None, date=date, venue=p, venue_cc=cc,
                 flags=[], kind=kind, group_teams=None)
        if extra:
            r.update(extra)
        self.rows.append(r)
        if kind == 'pair':
            self.group_rows.append(r)
        return r

    def mkdate(self, m, d, y=None):
        if m is None:
            return None
        if y is None:
            y = self.hdr_year  # None -> inferred later (afc_build.py)
        return [y, m, d]

    def run(self):
        L = self.lines
        i = 0
        while i < len(L):
            l = L[i].rstrip()
            s = l.strip()
            # competition headers
            hit = False
            for rx, code in COMP_HDR:
                m = rx.match(s)
                if m and not l.startswith(' '):
                    self.emit_group()
                    self.comp = code
                    y1 = int(m.group(1))
                    y2 = m.group(2)
                    if y2:
                        y2 = int(y2) if len(y2) == 4 else (y1 // 100 * 100 + int(y2) if int(y2) > y1 % 100 else (y1 // 100 + 1) * 100 + int(y2))
                    self.y1, self.y2 = y1, (y2 if y2 else None)
                    self.edition = s
                    self.round = ''
                    self.sub = ''
                    self.venue1 = self.venue2 = ('', '')
                    self.round_dates, self.sub_dates, self.hdr_year = [], [], None
                    hit = True
            if hit or self.comp is None or s.startswith('About this document') or s.startswith('Topscorers'):
                if s.startswith('About this document') or s.startswith('Topscorers'):
                    self.emit_group()
                    if s.startswith('About'):
                        self.comp = None
                i += 1
                continue
            if not s:
                i += 1
                continue
            # standings
            ms = STAND_RE.match(l) or STAND_RE2.match(l)
            if ms and not ko_match(l):
                self.group_stand.append(ms.group('name').strip())
                i += 1
                continue
            # footnote lines: 'x ...'
            mf = re.match(r'^([a-z])\s+(\S.*)$', l)
            if mf and not l.startswith(('in ', 'no ', 'as ')):
                self.footnote(mf.group(1), mf.group(2), i)
                i += 1
                continue
            if s.startswith('[') or l.startswith('   ') and not CONT_RE.match(l):
                i += 1
                continue
            # KO line with codes
            mk = ko_match(l)
            if mk and not l.startswith(' '):
                self.ko_line(i, mk)
                self.in_header_block = False
                i += 1
                continue
            if KO_BYE.match(l):
                i += 1
                continue
            # pair lines
            if self.pair_line(i, l):
                self.in_header_block = False
                i += 1
                continue
            # header-ish line
            if not l.startswith(' '):
                self.header(l)
            i += 1
        self.emit_group()
        return self.rows

    def header(self, l):
        s = l.strip()
        for r in self.rows:
            r['fn_pending'] = False
        if re.match(r'^(NB|N\.B\.|Note|Topscorer|Top scorer|Players|Coach|Sources?|Thanks)', s, re.I):
            return
        if re.match(r'^Play-?off for', s, re.I):
            return
        rc = classify_header(s)
        sub = SUB_RE.match(s)
        if rc == 'group' and re.search('stage', s, re.I):
            sub = None
        # date-only header line "(Sep 2 and 16)"
        if s.startswith('(') and re.search(MON_RE, s) and not rc:
            ds, yr = parse_dates(s)
            if ds:
                self.sub_dates, self.hdr_year = ds, yr or self.hdr_year
            p, cc = venue_from_header(s)
            if cc:
                self.venue2 = (p, cc)
            return
        if rc and (rc == 'final-tournament' or not sub):
            self.emit_group()
            self.round = rc
            self.sub = ''
            self.venue1 = venue_from_header(s)
            self.venue2 = ('', '')
            ds, yr = parse_dates(re.sub(r'^[^(\[]*', '', s) if ('(' in s or '[' in s) else '')
            self.round_dates, self.sub_dates, self.hdr_year = ds, [], yr
            self.cur_date = None
            self.in_header_block = True
            return
        if sub:
            self.emit_group()
            self.sub = s
            self.venue2 = venue_from_header(s)
            ds, yr = parse_dates(re.sub(r'^[^(]*', '', s) if '(' in s else '')
            self.sub_dates = ds
            if yr:
                self.hdr_year = yr
            self.cur_date = None
            return
        # other note lines: venue hints like 'Played as tournament in Dubai', 'Tournament (in Jakarta ...)'
        if re.match(r'^(Played|Tournament|All matches|Matches|Centralised|Centralized)', s):
            p, cc = venue_from_header(s)
            if cc:
                if self.sub:
                    self.venue2 = (p, cc)
                else:
                    self.venue1 = (p, cc)
        if re.match(r'^Round \d', s):
            self.emit_group()
            self.sub = s
            self.cur_date = None
            m = re.search(r'\[([^\]]*)\]', s) or re.search(r'\(([^)]*)\)', s)
            self.sub_dates = parse_dates(m.group(1))[0] if m else []

    def footnote(self, mk, text, li):
        rows = [r for r in self.rows if r.get('marker') == mk and r.get('fn_pending')]
        for r in rows:
            r['fn'] = (r.get('fn', '') + ' ' + text).strip()
            r['fn_pending'] = False

    def ko_line(self, li, mk):
        t1, c1, t2, c2 = mk.group('t1'), mk.group('c1'), mk.group('t2'), mk.group('c2')
        res = mk.group('res') or ''
        info = parse_result_tokens(res)
        legs = info['legs']
        if not legs:
            return
        dates = list(self.sub_dates or self.round_dates)
        rows = []
        nlegs = 1 if len(legs) == 1 else 2
        # pattern 'N-N       N-Nw' (one leg + agg)?  treat legs[0], legs[1] = leg1, leg2, rest=agg
        leg_list = legs[:2] if len(legs) >= 3 or (len(legs) == 2 and not info['pens']) else legs[:1]
        if len(legs) == 2 and isinstance(legs[1], tuple) and isinstance(legs[0], tuple):
            # two scores: either two legs w/o agg, or leg + agg ('4-1       4-1w') -> check raw spacing
            if re.search(r'\d-\d\s{4,}\*?\d', info['raw']):
                leg_list = legs[:1]
        for k, sc in enumerate(leg_list):
            home, away = ((t1, c1), (t2, c2)) if k == 0 else ((t2, c2), (t1, c1))
            if not isinstance(sc, tuple):
                if sc == 'awd':
                    rows.append(('awd', k, home, away))
                continue
            d = None
            if k < len(dates) and dates[k][1]:
                d = self.mkdate(dates[k][0], dates[k][1])
            elif len(leg_list) == 1 and dates:
                d = self.mkdate(dates[0][0], dates[0][1])
            elif k < len(dates):
                d = self.mkdate(dates[k][0], None)
            hs, as_ = sc
            r = self.add(li, home[0], home[1], away[0], away[1], (hs, as_), d, kind='ko')
            r['leg'] = (k + 1) if len(leg_list) > 1 else 0
            r['nlegs'] = len(leg_list)
            r['marker'] = info['marker']
            r['fn_pending'] = bool(info['marker'])
            if info['annulled']:
                r['flags'].append('annulled')
            rows.append(('ok', k, r))
        # aet applies to last played leg
        played = [x for x in rows if x[0] == 'ok']
        if info['aet'] and played:
            played[-1][2]['aet'] = True
        if info['pens'] and played:
            played[-1][2]['pens'] = info['pens']
        for x in rows:
            if x[0] == 'awd':
                # awarded leg: record placeholder (score in footnote)
                k, home, away = x[1], x[2], x[3]
                d = self.mkdate(dates[k][0], dates[k][1]) if k < len(dates) and dates[k][1] else None
                r = self.add(li, home[0], home[1], away[0], away[1], (None, None), d, kind='ko')
                r['leg'] = k + 1
                r['flags'].append('awd')
                r['marker'] = info['marker']
                r['fn_pending'] = True

    def pair_line(self, li, l):
        s = l.strip()
        date = None
        rest = None
        m = DATE_MD.match(s)
        if m:
            date = self.mkdate(MONTHS[m.group('mon')[:3]], int(m.group('d')))
            rest = m.group('rest')
            self.cur_date = date
        else:
            m = DATE_DMY.match(l)
            if m:
                y = int(m.group('y'))
                y = y + 1900 if y < 100 and y > 50 else (y + 2000 if y < 100 else y)
                date = [y, int(m.group('m')), int(m.group('d'))]
                rest = m.group('rest')
                self.cur_date = date
            elif DATE_DM.match(l):
                m = DATE_DM.match(l)
                date = self.mkdate(int(m.group('m')), int(m.group('d')))
                rest = m.group('rest')
                self.cur_date = date
            else:
                m = DATE_DMONY.match(l)
                if m and m.group('mon') in MONTHS:
                    y = int(m.group('y'))
                    y = y + 1900 if y < 100 and y > 50 else (y + 2000 if y < 100 else y)
                    date = [y, MONTHS[m.group('mon')], int(m.group('d'))]
                    rest = m.group('rest')
                    self.cur_date = date
        if rest is None:
            mc = CONT_RE.match(l)
            if mc and self.cur_date and not l.strip().startswith('['):
                rest = mc.group('rest')
                date = self.cur_date
            elif not l.startswith(' '):
                rest = s
                hd = self.sub_dates or self.round_dates
                if hd and len(hd) == 1 and hd[0][1]:
                    date = self.mkdate(*hd[0])
            else:
                return False
        rest = rest.rstrip()
        # strip trailing bracket notes, like '[Dec 7]'
        bracket_date = None
        mb = re.search(r'\[([A-Z][a-z]{2} \d{1,2})\]\s*$', rest)
        if mb:
            ds, _ = parse_dates(mb.group(1))
            if ds:
                bracket_date = self.mkdate(*ds[0])
        # A3-like: 'Team1   0-2 Team2'
        mm = MIDSCORE.match(rest)
        mp = PAIR_END.match(rest)
        if mp and '-' in mp.group('pair'):
            pair = mp.group('pair')
            info = parse_result_tokens(mp.group('res'))
            venue_col = ''
            # venue column: 'Margelan    Ansat Pavlodar - Kopet-Dag'
            mv = re.match(r'^(\S.*?)\s{3,}(\S.*)$', pair)
            if mv and ' - ' in mv.group(2) and ' - ' not in mv.group(1):
                venue_col, pair = mv.group(1), mv.group(2)
            legs = info['legs']
            if not legs:
                return True
            sc = legs[0]
            r = self.add(li, pair, '', '', '', sc if isinstance(sc, tuple) else (None, None), bracket_date or date)
            r['pair'] = pair
            r['aet'] = info['aet']
            r['pens'] = info['pens']
            if not isinstance(sc, tuple):
                r['flags'].append(sc)
            if info['annulled']:
                r['flags'].append('annulled')
            if info['inplace']:
                r['inplace'] = info['inplace']
            if venue_col:
                r['inplace'] = venue_col
            if info['bracket']:
                r['bracket'] = info['bracket']
            r['marker'] = info['marker']
            r['fn_pending'] = bool(info['marker'])
            return True
        if mm and not re.search(r'\d+\s+\d+\s+\d+\s+\d+', rest):
            r = self.add(li, mm.group('t1'), '', mm.group('t2'), '', tuple(int(x) for x in mm.group('s').split('-')), date)
            r['pair'] = None
            return True
        return False


def main():
    d, out = sys.argv[1], sys.argv[2]
    allrows = []
    files = sorted(f for f in os.listdir(d) if f.startswith('ascup') and f.endswith('.txt'))
    for f in files:
        p = Parser(f, open(os.path.join(d, f)).read())
        allrows += p.run()
    with open(out, 'w') as fo:
        for r in allrows:
            fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(len(allrows), 'rows')


if __name__ == '__main__':
    main()
