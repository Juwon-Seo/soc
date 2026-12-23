# TM에 없는 캄페오나투 파라나엔시(주 리그) 2004·2005 27경기 — build_miranda.py가 exec로 읽음(에메르송·루카스 레이바의 가우슈와 같은 기준).
# 근거: Helênicos(historiadocoritiba.com.br) 경기별 기록지(선발·교체·득점자, raw/coritiba_domestic.csv official_comp=1) + Tribuna do Paraná 당시 기사.
#  기사에 전체 명단이 없는 6경기(2004.2.22·2.26·2.29·3.7·3.14·3.21)는 선발만 확인 → 90분 추정(다섯째 값 1).
#  2005.3.6 호마전은 선발, 알란과 교체됐는데 시각 미상 → 72분 추정. 2005.4.17 결승 2차전은 11분 퇴장(승부차기 패).
GP_NAME = {"MALUTROM (PR)": "Malutrom", "FRANCISCO BELTRÃO (PR)": "Francisco Beltrão", "ADAP (PR)": "ADAP", "RIO BRANCO (PR)": "Rio Branco SC (PR)", "LONDRINA (PR)": "Londrina Esporte Clube (PR)",
           "PARANAVAÍ (PR)": "AC Paranavaí (PR)", "CIANORTE (PR)": "Cianorte Futebol Clube (PR)", "ATLÉTICO PARANAENSE (PR)": "Club Athletico Paranaense",
           "ENGENHEIRO BELTRÃO (PR)": "Engenheiro Beltrão", "ROMA (PR)": "Roma Apucarana", "UNIÃO BANDEIRANTE (PR)": "União Bandeirante", "PARANÁ CLUBE (PR)": "Paraná Clube", "IRATY (PR)": "Iraty SC (PR)"}
OUT_AVG = 72
GP_M, GP_E, GP_LOG = [], [], []
GP_TIE = {"2005-03-31": [1, 0, 0, 0, 0, 0]}   # 준결승 1차전 원정(이라티), 원정 다득점·연장 없음
GP_PK = {"2004-02-26": 1, "2004-02-29": 0, "2005-03-31": 1}
for x in rd("coritiba_domestic.csv"):
    if x["official_comp"] != "1": continue
    d = x["date_local"]; o_ = GP_NAME[x["opponent"]]
    if x["role"] != "start": sys.exit("파라나엔시 역할 " + d)
    if d == "2005-03-06": mn, est, why = OUT_AVG, 1, f"선발, 교체 시각 미상({OUT_AVG}분 추정)"
    elif "추정" in x["minutes_note"]: mn, est, why = 90, 1, "선발, 전체 명단 기사 없음(90분 추정)"
    else: mn, est, why = int(x["minutes_evidence"]), 0, x["minutes_note"]
    GP_M.append([d, o_, "dc", mn] + ([1] if est else []))
    GP_LOG.append((d, o_, x["score_coritiba_opp"], x["round"], why))
    if x["miranda_goal_minute"]:
        if int(x["penalty"]) != GP_PK[d]: sys.exit("PK 다름 " + d)
        gf, ga = map(int, x["score_before_coritiba_opp"].split("-"))
        GP_E.append(["g", o_, d, "dc", int(x["miranda_goal_minute"]), gf, ga, GP_PK[d], 0, 0])
if len(GP_M) != 27 or len(GP_E) != 3: sys.exit(f"파라나엔시 추가 수 {len(GP_M)} {len(GP_E)}")
