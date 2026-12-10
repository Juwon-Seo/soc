# 로랑 블랑: 상대 팀×시즌 순위 라벨(build_blanc.py가 exec로 읽음). 출처는 judgments.md 5절.
# 1) 리그 상대: raw/opponent_ranks.csv(영어 위키백과 리그 시즌 순위표 최종 순위·팀 수, 2부 두 조 시절은 조 순위) → 라벨 자동 생성.
#    같은 시즌 컵 경기 상대가 그 시즌 리그 상대이면 같은 라벨(시즌 단위 키).
# 2) 그 밖의 컵·유럽 상대: 아래 직접 라벨(영어 위키백과 각 리그 시즌 순위표).
_LGN = {"FR1": "리그1", "FR2": "리그2", "IT1": "세리에A", "ES1": "라리가", "GB1": "프리미어리그"}
_GRP = {"83/84": "A조", "84/85": "B조", "85/86": "A조", "86/87": "B조"}   # 프랑스어 위키백과 2부 시즌 문서: 몽펠리에 조
def _sea(t): a = int(t[:2]); a = a + (1900 if a > 50 else 2000); return f"{a}-{str(a + 1)[2:]}"
for _r in rd("opponent_ranks.csv"):
    if _r["comp"] not in _LGN or not _r["final_pos"]: continue
    _s = _sea(_r["tm_season"])
    _lv = f'{_LGN[_r["comp"]]} {_s} {_r["final_pos"]}위/{_r["teams"]}팀'
    if _r["comp"] == "FR2": _lv += f' (2부 두 조 시절 {_GRP[_r["tm_season"]]} 순위)'
    man(re.sub(r"\s*\(\s*-\s*\d{4}\)", "", _r["opponent"]).strip(), _s, _lv)

# 컵·유럽 상대(그 시즌 블랑 팀의 리그 상대가 아닌 팀)
man("FC Montceau Bourgogne", "1988-89", "리그2 1988-89 9위/18팀 (2부 두 조 시절 B조 순위)")          # 영어 위키백과 1988–89 French Division 2
man("Louhans-Cuiseaux FC", "1989-90", "리그2 1989-90 13위/18팀 (2부 두 조 시절 A조 순위)")          # 영어 위키백과 1989–90 French Division 2
man("FCSB", "1990-91", "루마니아 1부 1990-91 2위/18팀 (Divizia A)")                                 # 영어 위키백과 1990–91 Divizia A(스테아우아 부쿠레슈티)
man("Olympique de Valence", "1995-96", "리그2 1995-96 15위/22팀")                                    # 영어 위키백과 1995–96 French Division 2(승점 표 15번째)
man("Nîmes Olympique", "1995-96", "프랑스 3부 1995-96 16위/18팀 (National 1 Groupe B, 리그 수준 추정)")   # 프랑스어 위키백과 National 1995-96 B조
man("AS Nancy-Lorraine", "1997-98", "리그2 1997-98 1위/22팀")                                        # 영어 위키백과 1997–98 French Division 2
if FLEURANCE:   # 변형(사용자 확인 항목): 쿠프 드 프랑스 7라운드 상대, 지역 1부 Division d'Honneur = 당시 5부
    man("AS Fleurance", "1986-87", "프랑스 5부 1986-87 순위 없음 (AS Fleurance, Division d'Honneur Midi-Pyrénées, 리그 수준 추정)")
