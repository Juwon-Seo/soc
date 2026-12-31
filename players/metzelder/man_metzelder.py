# 크리스토프 메첼더 — 손으로 정한 값. build_metzelder.py가 exec로 읽음. 근거는 judgments.md
# ── 도움: 재조사 결과가 나오면 이 두 목록만 고치고 다시 빌드 ──
A_NO = {  # (날짜, 분): 까닭 — all_events.csv의 assist 가운데 넣지 않는 것
    ("2007-05-12", 85): "메첼더의 슛이 수비에 맞고 굴절된 공을 스몰라렉이 넣음(schwatzgelb.de 독일어 글 Abpraller, 영어 글 'His shot was deflected', bvbnorge.no 'Skuddet blokkeres')",
}
ADD_ASSISTS = []  # (날짜, 표시 분, 골 전 우리·상대 득점, 득점자)
SKIP_GAMES = set()
# ── 프로이센 뮌스터 1999-2000: preussenjournal.de 경기 기록에 명단이 있는 4경기(모두 풀타임) ──
def _g(d, ha, opp, sc, goals, label):
    return {"date": d, "season": "1999", "comp": "RL", "round": "Spieltag", "ha": ha, "team": "Preußen Münster", "opp": opp, "min": "90", "goals": str(goals), "score_real_club_opp": sc, "label": label}
_R = "독일 3부 1999-00 {}위/19팀 (Regionalliga West/Südwest, 리그 수준 추정)"
ADD_GAMES = [
    _g("1999-11-07", "H", "Fortuna Düsseldorf", "1-2", 0, _R.format(6)),
    _g("1999-12-19", "A", "Bayer 04 Leverkusen II", "1-0", 1, _R.format(16)),
    _g("2000-05-07", "A", "Fortuna Düsseldorf", "3-2", 1, _R.format(6)),
    _g("2000-05-21", "A", "FSV Salmrohr", "1-2", 0, _R.format(19)),
]
ADD_GOALS = [{"date": d, "opp": o, "type": "goal", "minute": m, "minute_fixed": m, "gf_before": gf, "ga_before": ga, "scorer": "Christoph Metzelder"}
             for d, o, m, gf, ga in (("1999-12-19", "Bayer 04 Leverkusen II", "77", 0, 0), ("2000-05-07", "Fortuna Düsseldorf", "57", 2, 2))]
EST_MIN = {"2007-12-19", "2008-10-30", "2008-11-11"}   # 출전은 확인, 교체 여부를 몰라 90분 추정
# ── 대회 ──
def comp_of(g):
    c, rn = g["comp"], g["round"]
    if c in ("L1", "ES1", "RL"): return "lg"
    if c == "LPO": return "dsf" if rn == "Halbfinale" else "dk"
    if c == "SUC": return "df"
    if c in ("DFB", "CDR"): return "df" if rn == "Finale" else "dk" if rn == "Viertelfinale" else "dsf" if rn == "Halbfinale" else "dc"
    if c == "CLQ": return "clq"
    if c == "CL": return "cl16" if rn == "Achtelfinale" else "clk" if rn == "Viertelfinale" else "clsf" if rn == "Halbfinale" else "clg"
    if c == "UIC": return "elq"
    if c == "UEFA": return "elsf" if rn == "Halbfinale" else "elk"
    if c == "EL": return "elg" if "Gruppe" in rn else "elk"
def ko_of(g, comp): return int(g["comp"] in ("DFB", "LPO", "SUC"))
TIE = {}   # 골·도움이 있는 두 경기 합산 경기는 없음
OPP_NAME = {"1. FC Köln": "1.FC Köln", "1. FC Kaiserslautern": "1.FC Kaiserslautern", "1. FC Nürnberg": "1.FC Nuremberg", "1. FSV Mainz 05": "1.FSV Mainz 05", "1899 Hoffenheim": "TSG 1899 Hoffenheim",
 "Bayern München": "FC Bayern Munich", "Energie Cottbus": "FC Energie Cottbus", "Hansa Rostock": "FC Hansa Rostock|Hansa Rostock", "TSV 1860 München": "TSV 1860 Munich", "Werder Bremen": "SV Werder Bremen", "Benfica Lissabon": "SL Benfica",
 "FC Viktoria Pilsen": "FC Viktoria Plzen", "HSC Montpellier": "Montpellier HSC",
 "Boavista Porto": "Boavista FC", "Dynamo Kiew": "Dynamo Kyiv", "FC Liverpool": "Liverpool FC", "FC Kopenhagen": "FC Copenhagen", "OSC Lille": "LOSC Lille", "Slovan Liberec": "FC Slovan Liberec", "AC Mailand": "AC Milan", "FC Arsenal": "Arsenal FC",
 "Lokomotive Moskau": "Lokomotiv Moscow|Lokomotiv Moskau", "Sigma Olomouc": "SK Sigma Olomouc", "Alicante": "Alicante CF", "Numancia": "CD Numancia", "Real Unión": "Real Unión Club", "Alcorcón": "AD Alcorcón", "FC Valencia": "Valencia CF",
 "Inter Mailand": "Inter Milan", "SV Wehen Taunusstein": "SV Wehen Wiesbaden", "Sevilla": "Sevilla FC", "Atlético Madrid": "Atlético de Madrid", "Villarreal": "Villarreal CF", "Almería": "UD Almería", "Barcelona": "FC Barcelona", "Valencia": "Valencia CF",
 "Espanyol": "RCD Espanyol Barcelona", "Olympiacos": "Olympiacos Piraeus", "Deportivo La Coruña": "Deportivo de La Coruña", "Real Zaragoza": "Real Zaragoza", "Levante": "Levante UD", "Osasuna": "CA Osasuna", "Málaga": "Málaga CF", "Racing Santander": "Racing Santander"}
MINUTE_FIX = {}
SCORER = {"Tomas Rosicky": "Tomas Rosicky", "Ewerthon": "Ewerthon"}
LAB_D = {}
NAME_D = {}
MAN_ELO = {"1999-12-19": 1192, "2000-05-07": 1254}   # 순위표 승점·득실 모형으로 계산한 값(league_points_add.json의 표를 넣고 순위 도구로 계산)
