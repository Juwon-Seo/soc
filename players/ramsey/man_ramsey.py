# 애런 램지 — 손으로 정한 값. build_ramsey.py가 exec로 읽음. 근거는 judgments.md
LEAGUE = {"GB1", "GB2", "IT1", "SC1", "FR1", "MEXA"}
QF = {"Quarter-Finals", "Sixth Round"}          # FA컵 6라운드 = 8강
def comp_of(c, r):
    if c in LEAGUE: return "lg"
    if c in ("FAC", "CGB", "CIT", "SFA"):
        return "df" if r == "Final" else "dsf" if r.startswith("Semi-Finals") else "dk" if r in QF else "dc"
    if c in ("GBCS", "SCI"): return "df"
    if c == "CLQ": return "clq"
    if c == "ECLQ": return "ecq"
    if c == "CL": return "clg" if r.startswith("Group") else "cl16"
    if c == "EL": return "elg" if r.startswith("Group") else "elf" if r == "Final" else "elsf" if r.startswith("Semi") else "elk"
    if c == "UECL": return "ecg" if r.startswith("Group") else "eck"
    raise SystemExit(f"대회 코드 없음 {c} {r}")
# 원자료 상대 이름 → 저장소 표기
OPP_NAME = {"Bayern Munich": "FC Bayern Munich", "AO FK Zenit Sankt-Peterburg": "Zenit St. Petersburg", "Associazione Sportiva Roma": "AS Roma", "Beşiktaş Jimnastik Kulübü": "Beşiktaş JK",
            "Bologna Football Club 1909": "Bologna FC 1909", "Heart of Midlothian FC": "Heart of Midlothian FC", "Malmö Fotbollförening": "Malmö FF", "Olympiacos": "Olympiacos Piraeus",
            "Olympiakos Syndesmos Filathlon Peiraios": "Olympiacos Piraeus", "PFK CSKA Moskva": "CSKA Moscow", "Società Sportiva Lazio S.p.A.": "SS Lazio", "Sheriff Tiraspol": "FC Sheriff Tiraspol",
            'Футбольный клуб "Локомотив" Москва': "Lokomotiv Moscow", "US Sassuolo": "US Sassuolo", "FC Juárez": "FC Juárez"}
PEN2 = {"2009-03-11": 1}                        # 승부차기로 갈린 2차전
KEEP = {"Chasetown FC", "Annan Athletic FC"}    # 저장소에 없던 상대
# 넣지 않은 도움: (날짜, 분) → 이유
A_NO = {("2012-01-29", 54): "페널티킥 유도", ("2017-09-25", 67): "페널티킥 유도", ("2017-11-26", 92): "페널티킥 유도", ("2021-03-06", 60): "페널티킥 유도", ("2022-08-31", 22): "페널티킥 유도",
        ("2012-09-15", 71): "골대를 맞고 나온 본인 슛의 리바운드", ("2014-04-20", 54): "골키퍼가 막은 본인 슛의 리바운드", ("2019-01-05", 82): "골키퍼가 막은 본인 슛의 리바운드",
        ("2016-10-29", 78): "막힌 본인 슛의 리바운드", ("2012-01-02", 21): "상대(켈리)에 맞고 굴절된 크로스",
        ("2011-09-24", 89): "사냐의 컷백", ("2013-04-06", 50): "로시츠키가 골키퍼에 막힌 자기 슛을 다시 넣음", ("2017-01-14", 73): "이워비의 컷백이 흐른 공"}
# 기존 라벨이 없는 상대: 날짜 → (Elo, 라벨). 값은 순위 도구 결과
MAN_ELO = {}
exec(open(os.path.join(HERE, "man_elo.py"), encoding="utf-8").read()) if os.path.exists(os.path.join(HERE, "man_elo.py")) else None
