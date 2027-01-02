# 카일 워커: Elo 표에 없는 상대 팀×시즌의 순위 라벨(build_kwalker.py가 exec로 읽음).
# 순위: 영어 위키백과 시즌 순위표(raw/league_tables_wiki.csv·opponent_league_rank.csv). 리그 원 2008-09는 스톡포트 −10 감점 시즌이나 감점 시즌 목록에 없어
# 기존 같은 시즌 라벨처럼 공식 최종 순위(감점 전 순위면 레이턴 오리엔트 15위) — judgments.md 5절.
man("Leyton Orient", "2008-09", "잉글랜드 3부 2008-09 14위/24팀 (Football League One, 리그 수준 추정)")
man("Carlisle United", "2012-13", "잉글랜드 3부 2012-13 17위/24팀 (Football League One, 리그 수준 추정)")   # 코번트리·포츠머스 −10, 감점 전에도 17위
man("Preston North End", "2010-11", "챔피언십 2010-11 22위/24팀")
man("Swansea City", "2010-11", "챔피언십 2010-11 3위/24팀")   # 정규 리그 3위(승격 플레이오프 우승)
man("Swansea City", "2020-21", "챔피언십 2020-21 4위/24팀 (다른 선수 자료와 같음)")   # 같은 경기 다른 선수 자료 두 표기(값 1635 같음) 중 rdr.js(워커 골 도움 행)·bsi.js·gjs.js 쪽
