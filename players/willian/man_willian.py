# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌, 라벨). 출처는 judgments.md 5절.
# build_willian.py가 exec로 읽음(TABLE·key·rd 사용).

# 우크라이나 1부 상대: raw/opp_ranks.csv의 최종 순위(elo/league_points_other.json 위키백과 시즌 순위표, 감점 전 경기장 성적 순)로 라벨.
# 기존 팀×시즌 값이 있으면 그대로 쓰므로 여기서는 없는 것만 만든다. 리그 이름 괄호는 기존 표기(2007-08까지 Vyshcha Liha, 그 뒤 Ukrainian Premier League — 페르난지뉴 자료와 같음).
for _r in rd("opp_ranks.csv"):
    if not _r["table_key"].startswith("우크라이나 1부") or "/" not in _r["rank_final"]: continue
    _s = _r["league_season"]
    if (key(_r["opponent"]), _s) in TABLE: continue
    _n, _m = _r["rank_final"].split("/")
    _lg = "Vyshcha Liha" if _s <= "2007-08" else "Ukrainian Premier League"
    man(re.sub(r"\s*\(\s*-\s*\d{4}\)|\s*\(-\s*\d{4}\)", "", _r["opponent"]).strip(), _s, f"우크라이나 1부 {_s} {_n}위/{_m}팀 ({_lg})")

# 우크라이나컵 상대(그 시즌 리그 순위)
man("Chornomorets Odesa", "2007-08", "우크라이나 1부 2007-08 7위/16팀 (Vyshcha Liha)")              # 승점 표(우크라이나 1부 2007-08) 7번째
man("Goverla Uzhgorod", "2008-09", "우크라이나 2부 2008-09 1위/18팀 (Persha Liha, 우승·승격, 리그 수준 추정)")   # en.wiki 2008-09 Ukrainian First League: 자카르파티야 우즈호로드 1위(18팀)
man("Dnister Ovidiopol", "2009-10", "우크라이나 2부 2009-10 11위/18팀 (Persha Liha, 리그 수준 추정)")             # en.wiki 2009-10 Ukrainian First League 11위(18팀)
man("FC Poltava", "2010-11", "우크라이나 3부 2010-11 2위/12팀 (Ukrainian Second League (Druha Liha) Group B, 리그 수준 추정)")   # en.wiki 2010-11 Ukrainian Second League B조 2위(12팀)
man("Goverla Uzhgorod", "2012-13", "우크라이나 1부 2012-13 15위/16팀 (Ukrainian Premier League)")   # 승점 표(우크라이나 1부 2012-13) 15번째(같은 시즌 리그 상대와 같음)

# 브라질
man("CR Flamengo", "2007", "브라질 세리에 A 2007 3위/20팀")   # 승점 표(브라질 세리에 A 2007) 3번째
man("Associação Atlética Ponte Preta", "2022", "브라질 세리에 B 2022 12위/20팀")   # en.wiki 2022 Série B 12위
man("São Bernardo FC", "2022", "브라질 4부 2022 4위/64팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # 승점 표(브라질 4부 2022) 4번째
man("EC São Luiz", "2026", "브라질 4부 2026 16위/96팀 (Campeonato Brasileiro Série D, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # 승점 표(브라질 4부 2026, 진행 중 표시) 16번째
man("Esporte Clube Juventude", "2026", "브라질 세리에 B 2026 2위/20팀")   # en.wiki 2026 Série B 2위(승격)
man("AD Confiança", "2026", "브라질 3부 2026 20위/20팀 (Campeonato Brasileiro Série C, 플레이오프·스플릿 뒤 최종 순위, 리그 수준 추정)")   # en.wiki 2026 Série C 1단계 20위(강등)

# 유럽
man("Videoton FC Fehérvár", "2018-19", "헝가리 1부 2018-19 2위/12팀 (Nemzeti Bajnokság I)")   # 같은 경기 모라타 자료(이름 'MOL Vidi FC') 라벨
man("Volos FC", "2024-25", "그리스 1부 2024-25 11위/14팀 (Super League Greece, 플레이오프·스플릿 뒤 최종 순위)")   # 승점 표(그리스 1부 2024-25) 11번째
