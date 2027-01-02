# 루카스 토레이라 — 손으로 정한 값. build_torreira.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"IT1", "IT2", "IT2P", "GB1", "ES1", "TR1"}
COMP = {("CIT", "Quarter-Finals"): "dk", ("CIT", "Semi-Finals 1st Leg"): "dsf", ("CIT", "Semi-Finals 2nd Leg"): "dsf", ("CIT", "*"): "dc",
        ("LC", "8강"): "dk", ("LC", "*"): "dc", ("FAC", "Semi-Finals"): "dsf", ("FAC", "*"): "dc", ("CDR", "*"): "dc",
        ("TK", "8강"): "dk", ("TK", "4강"): "dsf", ("TK", "결승"): "df", ("TK", "*"): "dc", ("TSC", "2025 4강"): "dsf", ("TSC", "*"): "df",
        ("EL", "Semi-Finals 1st Leg"): "elsf", ("EL", "Semi-Finals 2nd Leg"): "elsf", ("EL", "Final"): "elf",
        ("EL", "intermediate stage 1st leg"): "elk", ("EL", "intermediate stage 2nd leg"): "elk", ("EL", "last 16 1st leg"): "elk", ("EL", "last 16 2nd leg"): "elk",
        ("EL", "Quarter-Finals 1st leg"): "elk", ("EL", "Quarter-Finals 2nd leg"): "elk", ("EL", "*"): "elg", ("CLQ", "*"): "clq",
        ("CL", "intermediate stage 1st leg"): "cl16", ("CL", "intermediate stage 2nd leg"): "cl16", ("CL", "last 16 1st leg"): "cl16", ("CL", "Last 16 1st Leg"): "cl16", ("CL", "Last 16 2nd Leg"): "cl16", ("CL", "*"): "clg"}
OPP_NAME = {"Beşiktaş Jimnastik Kulübü": "Beşiktaş JK", "Bologna Football Club 1909": "Bologna FC 1909", "Çorum FK": "Corum FK", "Amed SFK": "Amed SK", "AEK Athen": "AEK Athens", "AC Sparta Prague": "Sparta Prague",
            "Südtirol": "FC Südtirol", "Cagliari": "Cagliari Calcio", "Pro Vercelli": "FC Pro Vercelli 1892", "Virtus Lanciano": "SS Virtus Lanciano", "Novara": "Novara Calcio 1908", "Perugia": "AC Perugia Calcio", "Bari": "FC Bari 1908", "Salernitana": "US Salernitana 1919",
            "Vicenza": "Vicenza Calcio", "Ternana": "Ternana Calcio", "Como": "Como 1907", "Avellino": "US Avellino 1912", "Cesena": "AC Cesena", "Brescia": "Brescia Calcio", "Trapani": "Trapani Calcio",
            "Spezia": "Spezia Calcio", "Ascoli": "Ascoli Calcio", "Modena": "Modena FC", "Crotone": "FC Crotone", "Bologna": "Bologna FC 1909", "Torino": "Torino FC", "Livorno": "AS Livorno", "Latina": "US Latina Calcio", "Varese": "Varese 1910",
            "Associazione Sportiva Roma": "AS Roma", "Società Sportiva Lazio S.p.A.": "SS Lazio",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "Футбольный клуб \"Локомотив\" Москва": "Lokomotiv Moscow", "Panthessalonikios Athlitikos Omilos Konstantinoupoliton": "PAOK Thessaloniki"}
OPP_D = {}
KEEP = set()
DATE = {}
G_NO = set()
MIN, MIN_EST = {}, set()
KO0 = {"2026-02-04"}   # 튀르키예컵 조별 경기(무승부 1점)
EVMIN = {("2026-09-04", "17"): "16", ("2026-02-28", "45"): "45+2", ("2018-09-26", "93"): "90+3"}
A_NO = {("2016-10-15", 12): "상대 자책골 유도(캄파냐로)", ("2022-05-21", 92): "페널티킥 유도", ("2022-11-12", 45): "페널티킥 유도", ("2024-03-03", 2): "상대 자책골 유도(알무스라티)",
        ("2026-09-09", 5): "상대 자책골 유도(이나시우)", ("2026-10-21", 52): "상대 자책골(벤탈레브)", ("2026-12-04", 65): "득점자 본인 슈팅이 골키퍼에 막혀 되맞고 들어간 골"}
TIE = {"2016-05-29": [1, 0, 0, 0, 0, 0], "2019-05-09": [2, 0, 3, 1, 1, 1], "2024-08-21": [1, 0, 0, 0, 0, 1], "2025-02-20": [2, 1, 1, 4, 0, 1]}
FIN_X = {"2016-05-29": [0, 4, 2, 0], "2024-08-21": [0, 0, 1, 0]}
MAN_ELO = {"2015-08-09": (1133, "이탈리아 3부 2015-16 10위/18팀 (Lega Pro Girone A, 리그 수준 추정)")}
