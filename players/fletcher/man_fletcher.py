# 대런 플레처 — 손으로 정한 값. build_fletcher.py가 exec로 읽음. 근거는 judgments.md
def comp_of(g):
    c, r = g["comp"], g["round"].lower()
    if c in ("GB1", "GB2"): return "lg"
    if c in ("GBCS", "USC"): return "df"
    if c == "KLUB": return "cwc"
    if c in ("FAC", "CGB"):
        if r == "결승": return "df"
        if "준결승" in r: return "dsf"
        if r == "8강": return "dk"
        return "dc"
    if c == "CL":
        if "group" in r: return "clg"
        if "예선" in r: return "clq"
        return "cl16" if "16강" in r else "clsf" if "준결승" in r else {"8강": "clk"}[r.split(" ")[0]]
    raise KeyError((c, r))
def ko_of(g, comp):   # 단판 1, 리그식·두 경기 합산 0
    return 0 if comp in ("lg", "clg", "elg") or "차전" in g["round"] else 1
# 두 경기 합산: [차전, 홈, (2차전이면) 1차전 우리·상대 득점, 원정 다득점, 연장]
TIE = {"2010-01-27": [2, 1, 1, 2, 1, 1], "2010-02-16": [1, 0, 0, 0, 1, 1], "2010-03-10": [2, 1, 3, 2, 1, 1]}
SKIP_GAMES = set()
OPP_NAME = {"Dinamo Bucharest": "FC Dinamo 1948", "Panathinaikos FC": "Panathinaikos"}
MIN_FIX = {"2003-10-01": 1, "2006-11-11": 1, "2010-12-07": 1, "2012-12-26": 1, "2014-11-08": 1,   # 추가시간 교체 출전, 저장소 관례대로 1분
           "2008-08-10": 90}   # 커뮤니티 실드 2008은 연장 없이 승부차기(긱스·스콜스·에브라 자료 90분)
MINUTE_FIX = {}
SCORE_FIX = {}
FIN_FIX = {"2010-02-16": [3, 2, 0, 4, 0, 0], "2016-02-10": [1, 1, 1]}   # 1차전 + 2차전 결과, 승부차기 승
ADD_ASSISTS = []
ADD_CAND = []
A_YES = set()
A_NO = {
    ("2005-12-14", 35): "루니가 수비수 잭슨의 발끝에서 공을 다시 빼앗아 혼자 만든 골(아이리시타임스)",
    ("2010-03-27", 69): "플레처의 슛을 골키퍼가 쳐낸 공",
    ("2015-01-04", 64): "플레처가 돌려놓은 공이 상대 수비수에게 맞고 떨어짐(스포츠몰)",
}
SCORER = {}
LAB_D = {}
MAN_ELO = {}
