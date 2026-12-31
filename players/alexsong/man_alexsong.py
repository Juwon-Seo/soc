# 알렉스 송 — 손으로 정한 값. build_alexsong.py가 exec로 읽음. 근거는 judgments.md
A_NO = {  # (날짜, 분): 까닭 — all_events.csv의 assist 가운데 넣지 않는 것
    ("2008-12-06", 16): "파브레가스가 찔러 준 공이 송과 브램블 사이를 지나 아데바요르에게 감(구단 경기 보고·Irish Examiner). StatMuse 이 시즌 리그 도움 0",
    ("2010-10-19", 43): "송의 크로스가 상대에 맞고 굴절된 뒤 나스리에게 감(구단 경기 보고 'sent a deflected cross into the middle', gunnerblog.com 'His cross for Samir Nasri was deflected')",
}
ADD_ASSISTS = []
SKIP_GAMES = set()
_g = lambda d, comp, rnd, ha, opp, gf, ga: {"date": d, "season": "", "comp": comp, "round": rnd, "ha": ha, "team": "AS Arta/Solar7", "opp": opp, "gf": gf, "ga": ga, "min": "90", "goals": "0", "assists": "0", "score_real_club_opp": f"{gf}-{ga}"}
ADD_GAMES = [_g("2020-11-28", "CAFCC", "예선 1차전", "H", "El Mokawloon SC", "0", "1"), _g("2021-09-18", "CAFCL", "1차 예선 2차전", "A", "Tusker FC", "0", "3")]   # 출전만 확인
MIN_EST = {"2020-11-28", "2021-09-18"}
# ── 대회 ──
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("FR1", "GB1", "ES1", "RU1", "C1"): return "lg"
    if c in ("FAC", "EFLC", "FRL", "CDR", "RUP", "SCHP"):
        if r.startswith("Semi"): return "dsf"
        if r == "Final": return "df"
        return "dk" if r.startswith(("8강", "Quarter")) else "dc"
    if c == "SUC": return "df"
    if c == "CL":
        if r.startswith(("3rd round", "4th round", "Qualifying")): return "clq"
        for k, v in (("Group", "clg"), ("Last 16", "cl16"), ("Quarter", "clk"), ("Semi", "clsf")):
            if k in r: return v
    return {"ARCL": "arab", "CAFCC": "cfc", "CAFCL": "caf"}[c]
def ko_of(g, comp): return int(comp in ("dc", "dk", "dsf", "df") and g["date"] not in TIE)
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2013-01-10": [2, 1, 2, 0, 1, 1], "2014-01-08": [1, 1, 0, 0, 1, 1]}
FIN_FIX = {"2014-01-08": [4, 0, 0, 2, 0, 0]}
OPP_NAME = {"FK Ufa": "FC Ufa", "FK Spartak Moskva": "Spartak Moscow", 'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg",
 "PFK Krylya Sovetov Samara": "Krylya Sovetov Samara", "FK Rostov": "FC Rostov", "Anzhi Makhachkala ( -2022)": "Anzhi Makhachkala", "PFK CSKA Moskva": "CSKA Moscow", "RFK Akhmat Grozny": "Akhmat Grozny|Terek Grozny", "FK Krasnodar": "FC Krasnodar",
 "Istres": "FC Istres Ouest Provence"}
MINUTE_FIX = {("2014-01-08", "90+2"): "90+3"}   # 메시 자료와 스포츠몰 문자 중계(90+3)에 맞춤
SCORER = {}
LAB_D = {"2019-08-17": "스위스 5부 2019-20 순위 없음 (FC Allschwil, 2. Liga interregional, 리그 수준 추정)"}
NAME_D = {}
MAN_ELO = {"2019-08-17": 843}   # 순위 도구의 스위스 5부 2019-20 기준점
