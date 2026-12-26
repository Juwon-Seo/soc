# 마루앙 펠라이니 — 손으로 정한 값. build_fellaini.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"]
    if c in ("BE1", "GB1"): return "lg"
    if c == "CSL": return "mlp" if r.startswith("챔피언십 단계") else "lg"   # 2020년 8강 뒤 두 경기 합산(헐크·오스카 자료와 같게)
    if c in ("GBCS", "USC", "중국 슈퍼컵"): return "df"
    if c in ("BEC", "FAC", "EFLC", "CNFA"):
        if r.startswith(("준결승", "Semi-Finals")): return "dsf"
        if r.startswith(("결승", "Final")): return "df"
        if r.startswith(("8강", "Sixth", "6th")): return "dk"
        return "dc"
    if c in ("UEFAQ", "UEFA", "ELQ"): return "elq"   # UEFA컵 1라운드까지는 예선 비중(비첼 자료와 같게)
    if c == "CLQ": return "clq"
    if c == "CL":
        if "조" in r or r.startswith("Group"): return "clg"
        if r.lower().startswith(("last 16", "16강")): return "cl16"
        if r.startswith(("Quarter", "8강")): return "clk"
    if c == "EL":
        if "조" in r or r.startswith("Group"): return "elg"
        if r == "Final": return "elf"
        if r.startswith("Semi"): return "elsf"
        return "elk"
    if c == "ACL": return "acl"
    raise KeyError((c, r))
COMP_D = {}
OPP_NAME = {"KSK Beveren (-2010)": "KSK Beveren", "FC Shakhtar Donetsk": "Shakhtar Donetsk", "FK Rostov": "FC Rostov", "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "PFK CSKA Moskva": "CSKA Moscow"}
SCORER = {}
# 출전 분 추정(표시 1)
MIN = {"2006-08-04": 23, "2006-09-23": 23, "2007-02-10": 75, "2019-08-20": 90, "2019-12-06": 90, "2020-11-29": 90, "2020-12-02": 90, "2020-12-06": 90, "2020-12-13": 45, "2021-10-13": 90,
       "2022-01-09": 90, "2023-08-31": 120, "2023-09-26": 90, "2023-11-25": 90}
MIN_OK = {}; RANK_OK = set(); MINUTE_FIX = {}
# 뺀 도움 (날짜, 분) → 이유
A_NO = {("2009-09-17", 17): "막힌 펠라이니 슛의 리바운드를 디스탱이 넣음",
        ("2010-09-11", 92): "헤더로 떨군 선수가 케이힐이고 다른 기록은 베인스의 도움",
        ("2011-01-22", 77): "펠라이니의 헤더가 상대 피키온에게 맞고 방향이 바뀜",
        ("2012-04-22", 83): "상대 수비가 걷어낸 공",
        ("2019-05-17", 15): "한 곳뿐", ("2019-10-19", 48): "한 곳뿐", ("2022-10-05", 69): "한 곳뿐", ("2022-12-19", 18): "한 곳뿐", ("2023-07-07", 95): "한 곳뿐"}
KO1 = {"2017-05-24"}; KO0 = set()
# 두 경기 합산(골·도움이 있는 경기만): [차전, 홈, 1차전 우리, 1차전 상대, 원정 다득점, 연장]
TIE = {"2008-02-27": [2, 1, 1, 4, 1, 1], "2009-08-20": [1, 1, 0, 0, 1, 1], "2015-08-18": [1, 1, 0, 0, 1, 1], "2017-01-10": [1, 1, 0, 0, 1, 1], "2017-04-20": [2, 1, 1, 1, 1, 1], "2017-05-11": [2, 1, 1, 0, 1, 1],
       "2019-06-18": [1, 0, 0, 0, 1, 1], "2019-06-25": [2, 1, 1, 2, 1, 1], "2020-11-10": [2, 1, 3, 4, 0, 1], "2020-12-06": [1, 0, 0, 0, 0, 1], "2020-12-13": [2, 1, 5, 0, 0, 1]}
# 최종 스코어 덧붙임: 승부차기(1 이김·-1 짐), 1차전은 0과 2차전 결과
FIN_X = {"2009-08-20": [0, 1, 1, 0], "2015-08-18": [0, 4, 0, 0], "2017-01-10": [0, 1, 2, 0], "2019-06-18": [0, 3, 2, -1], "2019-06-25": [-1], "2020-12-06": [0, 1, 0, 0]}
LAB_NAME = {}
LAB_FMT = {"중국 슈퍼리그 2021": "두 조 1단계 뒤 챔피언십·강등 단계 최종 순위", "중국 슈퍼리그 2020": "두 조 1단계 뒤 챔피언십·강등 단계 최종 순위", "중국 2부": "China League One, 리그 수준 추정", "말레이시아 1부": "Malaysia Super League",
           "벨라루스 1부": "Belarusian Premier League"}
LAB_D = {"2020-11-29": "중국 2부 2020 2위/18팀 (China League One, 세 조 1단계 뒤 승격 단계 최종 순위, 리그 수준 추정)"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). Elo는 순위 도구가 정한 값
MAN_ELO = {
    "2006-10-22": (1280, "벨기에 2부 2006-07 7위/18팀"),   # KAS Eupen
    "2007-04-27": (1519, "벨기에 1부 2006-07 7위/18팀"),   # Germinal Beerschot Antwerpen
    "2009-08-20": (1463, "체코 1부 2009-10 6위/16팀"),   # SK Sigma Olomouc
    "2013-08-28": (1258, "잉글랜드 3부 2013-14 24위/24팀"),   # Stevenage FC
    "2019-04-09": (1228, "말레이시아 1부 2019 1위/12팀 (Malaysia Super League)"),   # Johor Darul Ta'zim
    "2019-08-20": (1448, "중국 슈퍼리그 2019 3위/16팀"),   # Shanghai Port
    "2020-11-29": (1261, "중국 2부 2020 2위/18팀 (China League One, 세 조 1단계 뒤 승격 단계 최종 순위, 리그 수준 추정)"),   # Zhejiang FC
    "2021-04-27": (1392, "중국 슈퍼리그 2021 3위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)"),   # Guangzhou FC
    "2021-07-21": (1258, "중국 슈퍼리그 2021 11위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)"),   # Cangzhou Mighty Lions
    "2021-07-30": (1292, "중국 슈퍼리그 2021 10위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)"),   # Henan FC
    "2021-08-02": (1160, "중국 슈퍼리그 2021 16위/16팀 (두 조 1단계 뒤 챔피언십·강등 단계 최종 순위)"),   # Qingdao FC
    "2021-10-13": (1182, "중국 2부 2021 5위/18팀 (China League One, 리그 수준 추정)"),   # Nantong Zhiyun
    "2022-06-12": (1155, "중국 슈퍼리그 2022 15위/18팀"),   # Guangzhou City
    "2022-06-21": (1238, "중국 슈퍼리그 2022 11위/18팀"),   # Dalian Professional
    "2022-07-10": (1238, "중국 슈퍼리그 2022 11위/18팀"),   # Dalian Professional
    "2022-12-19": (1162, "중국 슈퍼리그 2022 14위/18팀"),   # Shenzhen FC
    "2023-06-03": (1174, "중국 슈퍼리그 2023 15위/16팀"),   # Dalian Professional
    "2023-08-13": (1201, "중국 슈퍼리그 2023 12위/16팀"),   # Cangzhou Mighty Lions
    "2023-09-26": (1174, "중국 슈퍼리그 2023 15위/16팀"),   # Dalian Professional
}
