# TM에 없는 그레미우 공식 경기(캄페오나투 가우슈·코파 두 브라질) — build_emerson.py가 exec로 읽음.
# 근거: Gremiopedia 경기별 기록지(Ficha Técnica: 선발·교체 시각·카드·득점자와 골 분, raw/gremio_domestic.csv official_comp=1 63경기),
#       25경기는 gremiodados(Correio do Povo·Folha 기반 경기 글 명단)로 명단 재확인. 친선·비공식 20경기(official_comp=0)는 넣지 않음.
# 경기 단위 출전 근거(라인업·교체·그 경기 골)가 있으면 넣는다(크레스포 RSSSF 리그 경기·루시우 가우슈 결승 선례).
# 출전 분: 선발 + 교체 없음 = 90, 선발 + 교체 시각 = 교체 시각, 교체 투입 시각 = 90 − 투입(투입 뒤 교체되면 그 차).
#   'int'(하프타임) = 45분(전반만 뛰었거나 후반 전체), '2T'(후반 중 시각 미상) = 후반 가운데(68분) 교체로 추정,
#   'a'·'b'(시각 미상 자리표시) = 그레미우 시기 Transfermarkt 교체 투입 평균 28분, 선발 뒤 교체 평균 72분으로 추정(루시우·다니 아우베스 선례 — 경력 교체 평균).
GP_NAME = {"Esportivo": "Esportivo", "Bagé": "GE Bagé", "Brasil de Farroupilha": "SE Brasil (Farroupilha)", "Brasil de Pelotas": "GE Brasil (Pelotas)",
           "Caxias": "SER Caxias do Sul (RS)", "Glória": "Grêmio Esportivo Glória", "Grêmio Santanense": "Grêmio Santanense",
           "Guarani de Venâncio Aires": "Guarani FC (Venâncio Aires)", "Guarany de Cruz Alta": "Guarany FC (Cruz Alta)", "Internacional": "Sport Club Internacional",
           "Juventude": "Esporte Clube Juventude", "Passo Fundo": "EC Passo Fundo", "Pelotas": "EC Pelotas", "Santa Cruz-RS": "FC Santa Cruz", "São Luiz": "EC São Luiz",
           "São Paulo-RS": "SC São Paulo (Rio Grande)", "Veranópolis": "Veranópolis EC", "AER Santo Ângelo": "AER Santo Ângelo", "Ypiranga": "Ypiranga FC",
           "Ceará": "Ceará Sporting Club", "Corinthians": "Sport Club Corinthians Paulista", "Vasco": "Clube de Regatas Vasco da Gama", "Vitória": "Esporte Clube Vitória",
           "Desportiva Ferroviária": "Desportiva Ferroviária", "Athletico Paranaense": "Club Athletico Paranaense", "Operário de Campo Grande": "Operário FC (MS)",
           "Palmeiras": "Sociedade Esportiva Palmeiras", "Fortaleza": "Fortaleza Esporte Clube", "Portuguesa": "Portuguesa", "Flamengo": "CR Flamengo"}
SUB_AVG, OUT_AVG = 28, 72
def _gpmin(x):
    """(출전 분, 추정 여부, 설명)"""
    si = re.sub(r"[¹²]", "", x["sub_in"]); so = re.sub(r"[¹²]", "", x["sub_out"])
    def num(v): m_ = re.match(r"^(\d+)[ab]?$", v); return int(m_.group(1)) if m_ else None
    if x["red"]: sys.exit("가우슈 퇴장 처리 없음 " + x["date_local"])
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
    if (sum(1 for g in gl if g[2] == "h") + x["goals_line"].split("||")[0].count("g.c."), sum(1 for g in gl if g[2] == "a") + x["goals_line"].split("||")[-1].count("g.c.")) != (hs, as_) and x["emerson_goals"]:
        sys.exit("득점 줄과 스코어 다름 " + d)
    if x["emerson_goals"]:
        gl.sort(key=lambda g: g[0])
        cnt = {"h": 0, "a": 0}
        for g in gl:
            if g[2] == side and g[3] == "Emerson":
                gf, ga = (cnt["h"], cnt["a"]) if side == "h" else (cnt["a"], cnt["h"])
                GP_E.append(["g", opp_, d, code, g[0], gf, ga, g[4], g[1] if "+" in g[1] else 0, 0])
            cnt[g[2]] += 1
# 도움: Gremiopedia에만 있는 도움 5개 가운데 경기 기사 장면 묘사로 확인된 2개만 넣음(gremiodados 경기 글 — Correio do Povo 기사 옮김):
#  1997.6.11 산타크루스 원정 13분 마르쿠스 파울루 골 '마르쿠스 파울루가 전반 14분 에메르송의 크로스를 마무리'(gremiodados는 14분, 기록지 13분),
#  1997.6.21 브라질 지 펠로타스전(가우슈 준결승 2차전) 55분 마우리시우 판테라 골 '후반 8분 에메르송이 마우리시우에게 찔러 주고 마우리시우가 카시우 손이 닿지 않게 마무리 2-1'(기록지 55분).
GP_ASSIST = {("1997-06-11", 13): "Marcos Paulo", ("1997-06-21", 55): "Maurício Pantera"}
for x in GP_EXTRA:
    d = x["date_local"]; side = "h" if x["home"] == "Grêmio" else "a"; opp_ = GP_NAME[x["away"] if side == "h" else x["home"]]
    gl = sorted(_goals(x["goals_line"]), key=lambda g: g[0]); cnt = {"h": 0, "a": 0}
    for g in gl:
        if (d, g[0]) in GP_ASSIST and g[2] == side:
            if GP_ASSIST[(d, g[0])] != g[3]: sys.exit("도움 득점자 다름 " + d)
            gf, ga = (cnt["h"], cnt["a"]) if side == "h" else (cnt["a"], cnt["h"])
            GP_E.append(["a", opp_, d, _gpcode(x), g[0], gf, ga, 0, 0, g[3]])
        cnt[g[2]] += 1
if len(GP_M) != 63 or len(GP_E) != 12: sys.exit(f"가우슈·코파 두 브라질 추가 수 {len(GP_M)} {len(GP_E)}")
