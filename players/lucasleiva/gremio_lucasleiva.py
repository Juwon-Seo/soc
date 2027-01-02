# TM에 없는 캄페오나투 가우슈 2006 17경기 — build_lucasleiva.py가 exec로 읽음(에메르송 선례와 같은 기준).
# 근거: Gremiopedia 경기별 기록지(Ficha Técnica: 선발·교체 시각·카드·득점자와 골 분, raw/gremio_domestic.csv official_comp=1).
#  15경기는 gremiodados(신문 기사 옮김)·gremio.net(구단 당시 기사)·Tribuna do Paraná 명단·기사로도 출전 확인,
#  2경기(2006-03-02 산타크루스, 2006-03-11 유벤투지)는 명단이 Gremiopedia만(3.11은 gremio.net 기사로 경기·스코어·득점자 확인, 루카스 언급 없음).
#  친선(2006-06-24 캄보리우)은 넣지 않음. 출전 분: 선발·교체 없음 90, 교체 80, 퇴장 67.
GP_NAME = {"Esportivo": "Esportivo", "Farroupilha": "GA Farroupilha", "Internacional": "Sport Club Internacional", "Juventude": "Esporte Clube Juventude",
           "Santa Cruz-RS": "FC Santa Cruz", "São Luiz": "EC São Luiz", "Veranópolis": "Veranópolis EC"}
SUB_AVG, OUT_AVG = 28, 72
def _gpmin(x):
    """(출전 분, 추정 여부, 설명)"""
    si = re.sub(r"[¹²]", "", x["sub_in"]); so = re.sub(r"[¹²]", "", x["sub_out"])
    def num(v): m_ = re.match(r"^(\d+)[ab]?$", v); return int(m_.group(1)) if m_ else None
    if x["red"]:
        if x["role"] != "start" or so: sys.exit("퇴장 처리 확인 " + x["date_local"])
        return int(x["red"]), 0, "선발 " + x["red"] + "분 퇴장"
    if x["role"] == "start":
        if not so: return 90, 0, "선발 풀타임"
        if num(so) is not None: return num(so), 0, f"선발 {num(so)}분 교체"
        if so == "int": return 45, 0, "선발 하프타임 교체"
        if so.startswith("2T"): return 68, 1, "선발, 후반 시각 미상 교체(68분 추정)"
        if so in ("a", "b"): return OUT_AVG, 1, f"선발, 교체 시각 미상({OUT_AVG}분 추정)"
    else:
        if num(si) is not None:
            return ((num(so) if num(so) is not None else 90) - num(si)), 0, f"{num(si)}분 투입" + (f" {num(so)}분 교체" if num(so) is not None else "")
        if si == "int": return 45, 0, "하프타임 투입"
        if si.startswith("2T"): return 22, 1, "후반 시각 미상 투입(68분 투입 추정)"
        if si in ("a", "b"): return SUB_AVG, 1, f"투입 시각 미상({SUB_AVG}분 추정)"
    sys.exit("분 해석 실패 " + x["date_local"] + " " + x["role"] + " " + si + " " + so)
def _gpcode(x):
    if x["competition"] == "Campeonato Gaúcho": return "dc"
    r = x["round"]
    if r.startswith("Final"): return "df"
    if r.startswith("Semifinal"): return "dsf"
    if r.startswith("4ª de Final"): return "dk"
    if r.startswith(("1ª Fase", "8ª de Final")): return "dc"
    sys.exit("코파 두 브라질 단계 " + r)
def _goals(line):
    """득점 줄 'A [m] B [m] ( pen ) || [m] C' -> [[분 정렬값, 표기, 편 h/a, 득점자, PK]]. 홈 쪽은 이름 뒤에 분, 원정 쪽은 분 뒤에 이름."""
    out = []
    for si_, part in enumerate(line.split("||")):
        part = re.sub(r"\{Gol contra[^}]*\}\s*\d+'\s*\(\s*g\.c\.\s*\)", "[OG]", part)
        cur, pend = None, []
        for tok in re.findall(r"\[[^\]]+\]|\(\s*pen\s*\)|[^\[\]()]+", part):
            tok = tok.strip()
            if not tok: continue
            if tok.startswith("["):
                mm = tok[1:-1]
                if mm == "OG": continue
                a_, _, b_ = mm.partition("+"); g = [int(a_) + (int(b_) if b_ else 0), mm, "ha"[si_], cur if si_ == 0 else None, 0]
                out.append(g)
                if si_ == 1: pend.append(g)
            elif tok.startswith("("): out[-1][4] = 1
            else:
                cur = tok
                if si_ == 1:
                    for g in pend: g[3] = tok
                    pend = []
    return out
GP_EXTRA = [x for x in rd("gremio_domestic.csv") if x["official_comp"] == "1"]
GP_M, GP_E, GP_LOG = [], [], []
for x in GP_EXTRA:
    d = x["date_local"]
    o = x["away"] if x["home"] == "Grêmio" else x["home"]
    side = "h" if x["home"] == "Grêmio" else "a"
    opp_ = GP_NAME[o]; code = _gpcode(x); mn, est, why = _gpmin(x)
    GP_M.append([d, opp_, code, mn] + ([1] if est else []))
    GP_LOG.append((d, x["competition"], x["round"], o, x["score_home_away"], why, x["second_source"][:60]))
    gl = _goals(x["goals_line"])
    hs, as_ = map(int, x["score_home_away"].split("-"))
    if (sum(1 for g in gl if g[2] == "h") + x["goals_line"].split("||")[0].count("g.c."), sum(1 for g in gl if g[2] == "a") + x["goals_line"].split("||")[-1].count("g.c.")) != (hs, as_) and x["lucas_goals"]:
        sys.exit("득점 줄과 스코어 다름 " + d)
    if x["lucas_goals"]:
        gl.sort(key=lambda g: g[0])
        cnt = {"h": 0, "a": 0}
        for g in gl:
            if g[2] == side and g[3] == "Lucas":
                gf, ga = (cnt["h"], cnt["a"]) if side == "h" else (cnt["a"], cnt["h"])
                GP_E.append(["g", opp_, d, code, g[0], gf, ga, g[4], g[1] if "+" in g[1] else 0, 0])
            cnt[g[2]] += 1
# 도움: Gremiopedia에만 있는 도움(2006-01-18 48분·2006-02-12 31분)은 기사 장면이 패스 도움으로 확인되지 않아 넣지 않음(judgments.md).
if len(GP_M) != 17 or len(GP_E) != 3: sys.exit(f"가우슈 추가 수 {len(GP_M)} {len(GP_E)}")
