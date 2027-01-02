# 직접 정한 상대 라벨(build_schick.py가 읽음). 순위 출처는 judgments.md 4절.
man("FC Olympia Hradec Králové", "2015-08-01", "체코 4부 2015-16 1위/16팀 (Divize C, 리그 수준 추정)", "2016-07-31")   # 체코어 위키백과 Divize C 2015/2016: 1위 올림피아 흐라데츠크랄로베(28경기 72점, ČFL 승격; 16팀 중 리톨은 기권해 0경기)
# 체코 1부: 영어 위키백과 시즌 순위표(raw/tables/wiki_*Czech_First_League*), elo/league_points_other.json 표와 순서 같음
man("FK Pribram", "2014-08-01", "체코 1부 2014-15 5위/16팀 (Czech First League)", "2015-07-31")
for o_, r_ in [("FK Pribram", 14), ("FK Teplice", 12), ("FC Slovan Liberec", 3), ("FC Banik Ostrava", 16), ("FK Jablonec", 7),
               ("SK Sigma Olomouc", 15), ("1.FC Slovacko", 8), ("FC Zlin", 13)]:
    man(o_, "2015-08-01", f"체코 1부 2015-16 {r_}위/16팀 (Czech First League)", "2016-07-31")
# 독일 하부 리그(DFB 포칼 상대): 영어 위키백과 시즌 순위표
man("SC Paderborn 07", "2023-08-01", "2. 분데스리가 2023-24 7위/18팀", "2024-07-31")
man("SV 07 Elversberg", "2024-08-01", "2. 분데스리가 2024-25 3위/18팀", "2025-07-31")
# 진행 중 2026-27 시즌: Transfermarkt 순위표(2026.12.4 수집, raw/tables/tm_*_2026-27.html.gz)
man("SV Wehen Wiesbaden", "2026-08-01", "독일 3부 2026-27 6위/20팀 (3. Liga, 2026년 12월 4일 현재 순위, 리그 수준 추정)", "2027-07-31")
man("1.FC Köln", "2026-08-01", "분데스리가 2026-27 10위/18팀 (2026년 12월 4일 현재 순위)", "2027-07-31")
man("Lech Poznań", "2026-08-01", "엑스트라클라사 2026-27 1위/18팀 (2026년 12월 4일 현재 순위)", "2027-07-31")
