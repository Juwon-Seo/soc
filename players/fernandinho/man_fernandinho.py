# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌, 라벨). 출처는 judgments.md 5절.
# build_fernandinho.py가 exec로 읽음(TABLE·key·rd 사용).

# 우크라이나 1부 상대: raw/opp_ranks.csv의 최종 순위(elo/league_points_other.json 위키백과 시즌 순위표, 감점 전 경기장 성적 순)로 라벨.
# 기존 팀×시즌 값이 있으면 그대로 쓰므로 여기서는 없는 것만 만든다. 리그 이름 괄호는 기존 표기(2007-08까지 Vyshcha Liha, 그 뒤 Ukrainian Premier League).
for _r in rd("opp_ranks.csv"):
    if not _r["comp"].startswith("UKR") and _r["comp"] not in ("CL", "CLQ", "UEFA", "EL"): continue
    if not _r["table_key"].startswith("우크라이나 1부") or "/" not in _r["rank_final"]: continue
    _s = _r["league_season"]
    if (key(_r["opponent"]), _s) in TABLE: continue
    _n, _m = _r["rank_final"].split("/")
    _lg = "Vyshcha Liha" if _s <= "2007-08" else "Ukrainian Premier League"
    man(re.sub(r"\s*\(\s*-\s*\d{4}\)|\s*\(-\s*\d{4}\)", "", _r["opponent"]).strip(), _s, f"우크라이나 1부 {_s} {_n}위/{_m}팀 ({_lg})")

# 우크라이나 하부 리그(컵 상대)
man("Desna Chernigiv", "2005-06", "우크라이나 3부 2005-06 순위 없음 (Druha Liha, 1부·2부 순위표에 없음, 리그 수준 추정)")   # en.wiki 2005-06 우크라이나 1부·2부(퍼르샤 리하) 팀 목록에 없음
man("Metalurg Zaporizhya", "2011-12", "우크라이나 2부 2011-12 2위/18팀 (Persha Liha, 승격, 리그 수준 추정)")             # en.wiki 2011-12 Ukrainian First League: 승격 2팀(호베를라·메탈루르흐 자포리자)
man("FC Sevastopol", "2012-13", "우크라이나 2부 2012-13 1위/18팀 (Persha Liha, 우승·승격, 리그 수준 추정)")             # en.wiki 2012-13 Ukrainian First League: 우승 세바스토폴

# 브라질 세리에 A 2004(감점 시즌: 상카에타누 -24점 — elo/penalty_seasons.json, 감점 전 순위)
man("Sport Club Corinthians Paulista", "2004", "브라질 세리에 A 2004 6위/24팀 (감점 전 순위)")   # 공식 5위
man("Esporte Clube Juventude", "2004", "브라질 세리에 A 2004 8위/24팀 (감점 전 순위)")           # 공식 7위
man("Atlético Clube Goianiense", "2024", "브라질 세리에 A 2024 19위/20팀")

# 리가MX(리베르타도레스 2005 준결승 과달라하라): 같은 팀×시즌 기존 라벨(클라우디오 로페스 자료)
man("Deportivo Guadalajara", "2005", "리가MX 2004-05 10위/18팀 (Liga MX 클라우수라 2005, 경기 날짜에 진행 중이던 단계의 전체 순위)")
# 남미 대륙 대회 상대(2024 수다메리카나)
man("Sportivo Ameliano", "2024", "파라과이 1부 2024 아페르투라 9위/12팀 (Copa de Primera 아페르투라 2024, 경기 날짜에 진행 중이던 단계 순위)")   # en.wiki 2024 Copa de Primera 아페르투라 표
man("Dvo. Rayo Zuliano", "2024", "베네수엘라 1부 2024 13위/14팀 (Liga FUTVE 아페르투라 2024 1단계, 경기 날짜에 진행 중이던 단계 순위)")   # en.wiki 2024 Liga FUTVE 아페르투라 1단계 표

# 캄페오나투 파라나엔시 상대: 그 해 전국 리그 단계·순위(브라질 리그 피라미드), 전국 리그에 없으면 주 리그 팀('브라질 5부' 순위 없음)
man("Rio Branco SC", "2023", "브라질 5부 2023 순위 없음 (Campeonato Paranaense 2023 (state league); 리그 수준 추정)")       # 2023 전국 4부까지 참가 없음
man("Cianorte Futebol Clube (PR)", "2023", "브라질 5부 2023 순위 없음 (Campeonato Paranaense 2023 (state league); 리그 수준 추정)")   # 2023 세리에 D 참가 팀 목록에 없음
man("IF São Joseense", "2023", "브라질 4부 2023 36위/64팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # 승점 표(브라질 4부 2023) 36번째
man("FC Cascavel (PR)", "2024", "브라질 4부 2024 47위/64팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # pt.wiki 2024 세리에 D 최종 순위표 47위
man("Maringá FC", "2024", "브라질 4부 2024 3위/64팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")          # pt.wiki 2024 세리에 D 최종 순위표 3위(준결승, 승격)
man("Londrina Esporte Clube (PR)", "2024", "브라질 3부 2024 8위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # 승점 표(브라질 3부 2024) 8번째
man("Operário Ferroviário Esporte Clube (PR)", "2024", "브라질 세리에 B 2024 7위/20팀")   # 승점 표(브라질 세리에 B 2024) 7번째
man("Malutrom", "2005", "브라질 5부 2005 순위 없음 (Campeonato Paranaense 2005 (state league); 리그 수준 추정)")       # 전국 리그 단계 확인 못 함
man("Legia Warszawa", "2006-07", "엑스트라클라사 2006-07 3위/16팀")   # 승점 표(엑스트라클라사 2006-07) 3번째
