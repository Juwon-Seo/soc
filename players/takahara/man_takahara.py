# 다카하라 나오히로 — 손으로 정한 값. build_takahara.py가 exec로 읽음. 근거는 judgments.md
DATE_FIX = {}
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("L1", "L2", "L3"): return "lg"
    if c == "CS": return "mlpf"                                             # J리그 챔피언십(리그 우승 결정전, 나카무라 2000년과 같음)
    if c == "SC": return "df"                                               # 제록스 슈퍼컵(오노 신지와 같음)
    if c == "LC": return "dk" if "準々決勝" in r else "dsf" if "準決勝" in r else "df" if "決勝" in r else "dc"
    if c == "LPO": return {"Vorrunde": "dk", "Halbfinale": "dsf", "Finale": "df"}[r]   # 리가포칼(마흐다비키아 2003년과 같음)
    if c == "DFB": return "dk" if r == "Viertelfinale" else "dc"
    if c == "EC": return "dsf" if "준결승" in r else "dk" if "8강" in r else "dc"
    if c == "UIC": return "elq"
    if c == "UEFA": return "elq" if r.startswith("1. Runde") else "elg" if r.startswith("Gruppe") else "elk"
    if c == "ACL": return "aclsf" if "준결승" in r else "aclf" if "결승" in r else "aclk"
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    r = g["round"]
    return 0 if comp in ("lg", "elg") or g["date"] in TIE or (g["comp"] == "LC" and "節" in r) else 1
# 두 경기 합산(골이 있는 경기만): [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2001-04-04": [1, 1, 0, 0, 1, 1], "2008-10-22": [2, 1, 1, 1, 1, 1]}
OPP_NAME = {"Consadole Sapporo": "Hokkaido Consadole Sapporo", "FC Bayern München": "FC Bayern Munich", "1. FC Nürnberg": "1.FC Nuremberg", "Energie Cottbus": "FC Energie Cottbus", "Fenerbahçe": "Fenerbahce", "Club Atlético Colón": "CA Colón", "Club Atlético Lanús": "CA Lanús", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "TSV 1860 München": "TSV 1860 Munich",
            "Dnipro Dnipropetrowsk": "Dnipro Dnipropetrovsk", "1. FSV Mainz 05": "1.FSV Mainz 05", "SK Slavia Praha": "SK Slavia Prague", "Rapid Bucureşti": "Rapid Bucharest", "Brøndby IF": "Bröndby IF", "RC Celta de Vigo": "Celta de Vigo",
            "1. FC Union Berlin": "1.FC Union Berlin", "1. FC Köln": "1.FC Köln", "FC København": "FC Copenhagen", "Gwangju Sangmu Phoenix": "Gwangju Sangmu", "FC Gifu Second": "FC Gifu Second (Reserves)", "Thespakusatsu Gunma": "Thespa Gunma",
            "Grulla Morioka": "Iwate Grulla Morioka"}
# 원자료에 없는 경기(날짜, 대회, 라운드, 홈/원정, 우리, 상대, 득, 실, 분)
_I, _B, _H, _S, _Z = "Júbilo Iwata", "Boca Juniors", "Hamburger SV", "Suwon Samsung Bluewings", "Shimizu S-Pulse"
ADD_GAMES = [
    ("1999-12-15", "EC", "3회전", "H", _I, "Juntendo University", 2, 0, 90), ("1999-12-23", "EC", "8강", "A", _I, "Nagoya Grampus", 0, 1, 90),
    ("2000-03-04", "SC", "단판", "N", _I, "Nagoya Grampus", 1, 1, 90),
    ("2001-08-19", "L1", "아페르투라", "H", _B, "Club Atlético Belgrano", 1, 3, 20), ("2001-08-29", "L1", "아페르투라", "H", _B, "Club Atlético Colón", 0, 0, 90),
    ("2001-09-09", "L1", "아페르투라", "H", _B, "CA Chacarita Juniors", 3, 1, 90), ("2001-12-02", "L1", "아페르투라", "H", _B, "CA Banfield", 0, 1, 90),
    ("2002-12-15", "EC", "3회전", "H", _I, "Kunimi High School", 2, 0, 90), ("2002-12-22", "EC", "4회전", "N", _I, "Oita Trinita", 2, 0, 90), ("2002-12-25", "EC", "8강", "H", _I, "JEF United Chiba", 0, 1, 90),
    ("2004-08-04", "UIC", "준결승 2차전", "H", _H, "Villarreal CF", 0, 1, 17),
    ("2005-07-02", "UIC", "2라운드 1차전", "H", _H, "Pobeda Prilep", 4, 1, 57), ("2005-07-16", "UIC", "3라운드 1차전", "A", _H, "UD Leiria", 1, 0, 25), ("2005-08-03", "UIC", "준결승 2차전", "H", _H, "SK Sigma Olomouc", 3, 0, 75),
    ("2010-07-31", "L1", "K리그", "H", _S, "Gwangju Sangmu Phoenix", 2, 0, 6), ("2010-09-04", "L1", "K리그", "A", _S, "Gangwon FC", 2, 1, 90),
    ("2010-09-22", "ACL", "8강 2차전", "H", _S, "Seongnam Ilhwa Chunma", 2, 0, 20), ("2010-09-26", "L1", "K리그", "A", _S, "Gwangju Sangmu Phoenix", 1, 1, 90),
    ("2010-09-29", "EC", "FA컵 준결승", "H", _S, "Jeju United", 0, 0, 30), ("2010-10-09", "L1", "K리그", "H", _S, "Jeonnam Dragons", 1, 0, 82),
    ("2011-10-08", "EC", "2회전", "H", _Z, "FC Gifu Second", 2, 0, 18), ("2011-12-17", "EC", "4회전", "H", _Z, "JEF United Chiba", 2, 0, 90), ("2011-12-24", "EC", "8강", "A", _Z, "Cerezo Osaka", 2, 2, 120)]
# 날짜, 상대, 분, 골 전 우리, 상대, PK
ADD_GOALS = [("2010-09-04", "Gangwon FC", "74", 1, 0, "0"), ("2010-09-26", "Gwangju Sangmu Phoenix", "42", 0, 0, "1")]
ADD_ASSISTS = [("2000-03-04", "Nagoya Grampus", "73", 0, 1, "Takashi Fukunishi"), ("2008-04-29", "Consadole Sapporo", "86", 3, 2, "Edmilson"), ("2009-07-11", "Sanfrecce Hiroshima", "68", 0, 1, "Edmilson"),
               ("2013-06-01", "Ehime FC", "60", 1, 0, "Satoshi Tokiwa"), ("2014-07-27", "Fujieda MYFC", "16", 0, 0, "Yuki Matsumoto"), ("2015-09-27", "Kataller Toyama", "23", 1, 0, "Taira Inoue")]
PK_FIX = {("2014-04-06", "86")}   # 원자료에 PK로 적히지 않은 PK 골
# 출전은 확인되지만 분을 모르는 경기
MIN_EST = {"1999-12-15", "1999-12-19", "1999-12-23", "2000-04-20", "2000-04-22", "2001-08-19", "2001-08-29", "2001-09-23", "2002-12-15", "2002-12-22", "2002-12-25", "2001-09-09", "2001-12-02",
           "2010-08-18", "2010-09-04", "2010-09-11", "2010-09-22", "2010-09-26", "2010-09-29", "2011-11-16"}
MIN_FIX = {"2000-04-22": 102, "2001-09-23": 80}   # 골든골 102분까지 / 70분 골 뒤 교체
MINUTE_FIX = {("2003-02-09", "90"): "90+2", ("2006-04-09", "90"): "90+3", ("2013-08-04", "90"): "90+4"}
FIN_FIX = {"2000-03-04": [1, 1, 1], "2001-04-04": [2, 2, 0, 2, 1, 0]}
A_NO = {("2004-05-22", 56): "다카하라 슛의 리바운드", ("2005-08-20", 79): "PK 유도", ("2006-09-14", 71): "PK 유도", ("2006-09-23", 88): "다카하라 헤더를 막은 뒤의 리바운드",
        ("2011-07-16", 57): "PK 유도", ("2011-08-13", 48): "다카하라 슛 뒤 골", ("2015-06-14", 55): "football-lab 한 곳(2014년 8월 이후는 두 번째 출처 필요)"}
SCORER = {}
RANK_ADD = {"2000-04-20": {"league_season": "이란 1부 1999-00", "rank": "1/14", "penalty_season": ""}, "2003-09-01": {"league_season": "독일 3부 2003-04", "rank": "2/18", "penalty_season": ""},
            "2010-09-04": {"league_season": "K리그1 2010", "rank": "12/15", "penalty_season": ""}, "2010-09-26": {"league_season": "K리그1 2010", "rank": "14/15", "penalty_season": ""},
            "2000-03-04": {"league_season": "J1리그 2000 연간", "rank": "9/16", "penalty_season": ""}}
def LS_LAB(ls, rk, tot):
    if ls.startswith("일본 3부"): return f"{ls} {rk}위/{tot}팀 (J3 League, 리그 수준 추정)"
    if ls.startswith("일본 2부 1998"): return f"{ls} {rk}위/{tot}팀 (Japan Football League, 브루멜 센다이, 리그 수준 추정)"
    if ls.startswith("독일 3부"): return f"{ls} {rk}위/{tot}팀 (Regionalliga {'Nord' if ls.endswith('2003-04') else 'Süd'}, 리그 수준 추정)"
    return None
LAB_D = {}
MAN_ELO = {"1998-06-03": 1238, "1998-07-15": 1600, "1998-08-01": 1554, "1999-05-08": 1426, "1999-09-15": 1474, "1999-11-23": 1467, "1999-11-27": 1410, "1999-12-19": 1287, "2000-04-01": 1552, "2000-04-08": 1488, "2000-04-20": 1451, "2000-04-22": 1505, "2000-07-26": 1452, "2000-08-12": 1580, "2001-04-04": 1413, "2001-04-07": 1700, "2001-04-14": 1413, "2001-05-19": 1477, "2001-07-07": 1455, "2002-03-10": 1506, "2002-03-31": 1559, "2002-07-24": 1509, "2002-07-27": 1503, "2002-08-17": 1452, "2002-10-26": 1623, "2002-11-10": 1452, "2002-11-16": 1559, "2003-09-01": 1338, "2006-09-09": 1249, "2006-12-19": 1490, "2007-02-27": 1450, "2008-04-26": 1466, "2008-07-21": 1586, "2008-08-23": 1451, "2008-09-21": 1475, "2008-10-01": 1466, "2011-11-16": 1201, "2013-03-17": 1242, "2013-03-20": 1228, "2013-03-31": 1196, "2013-04-14": 1186, "2013-05-12": 1344, "2013-06-01": 1221, "2013-06-15": 1286, "2013-06-22": 1264, "2013-07-20": 1248, "2013-08-04": 1234, "2013-08-11": 1286, "2013-11-03": 1213, "2014-04-06": 1132, "2014-04-20": 1099, "2014-05-11": 1222, "2014-06-08": 1194, "2014-07-27": 1099, "2014-08-03": 1141, "2014-08-30": 1086, "2015-04-19": 1226, "2015-05-03": 1145, "2015-05-24": 1086, "2015-09-13": 1123, "2015-09-20": 1099, "2015-09-27": 1173, "2015-11-15": 1197}   # 순위 도구가 정한 값
