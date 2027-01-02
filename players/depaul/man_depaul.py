# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대). build_depaul.py가 exec로 읽음.
# man(TM 상대 이름, 시즌(이 선수 시즌 구분 또는 통합표 시즌 표기), 라벨[, 손 값]) / mand(TM 상대 이름, 현지 날짜, 라벨) — 출처는 judgments.md.
# 아르헨티나: 경기 날짜에 진행 중이던 단계의 최종 순위(en.wiki 시즌 문서 순위표 = elo/league_points_other 표), 라벨은 같은 단계 다른 선수 자료 표기
mand("CA San Martín (San Juan)", "2013-03-09", "아르헨티나 1부 2012-13 피날 9위/20팀 (Torneo Final 2013 최종 순위)")
mand("CA Lanús", "2013-08-14", "아르헨티나 1부 이니시알 2013 2위/20팀")          # 코파 수다메리카나(이니시알 2013 8월 2일 개막 뒤)
mand("CA River Plate", "2013-11-24", "아르헨티나 1부 이니시알 2013 17위/20팀")
mand("AMSD Atlético de Rafaela", "2014-03-29", "아르헨티나 1부 피날 2014 16위/20팀 (Torneo Final 2014)")
# 볼리비아: 리베르타도레스 2016 조별 — 같은 팀·같은 대회 다른 선수 자료(2016.4.7) 라벨
mand("Bolívar La Paz", "2016-02-24", "볼리비아 1부 2015-16 5위/12팀 (Liga de Fútbol Profesional Boliviano, 연간 합산 순위)")
# 아르헨티나 3부: 2016 토르네오 페데랄 A(2.7~6.26) 전체 15위/25팀(D조 3위/5팀, 2단계 진출 못 함) — en.wiki 2016 Torneo Federal A
mand("Club de Gimnasia y Tiro", "2016-05-25", "아르헨티나 3부 2016 15위/25팀 (Torneo Federal A 전체 순위, 1단계 D조 3위/5팀, 리그 수준 추정)")
# 이탈리아 3부: 세리에 C 2019-20 B조 4위/20팀(코로나로 6월 8일 정규 시즌 종료, calcioefinanza·en.wiki B조 표) — 경기(8.18)는 개막 직전
mand("FC Südtirol", "2019-08-18", "이탈리아 3부 2019-20 4위/20팀 (Serie C Girone B, 리그 수준 추정)")
# MLS 2026 정규리그 최종 22위/30팀(en.wiki MLS 2026 표 = elo/league_points_other 'MLS 2026')
mand("Red Bull New York", "2026-04-11", "MLS 2026 22위/30팀 (Major League Soccer, 정규리그 최종 순위)")
mand("Club Estudiantes de La Plata", "2014-04-01", "아르헨티나 1부 피날 2014 3위/20팀 (Torneo Final 2014)")   # 리베르타도레스 아닌 리그 경기(피날 2014 진행 중)
# 이탈리아 2부: 세리에B 2020-21 최종 12위/20팀(en.wiki 2020-21 Serie B 표 = elo/league_points_other '세리에B 2020-21' 12번째 행) — 코파 이탈리아 3라운드(2020.10.28, 시즌 진행 중이나 저장소 관례대로 그 시즌 최종 순위)
mand("LR Vicenza", "2020-10-28", "세리에B 2020-21 12위/20팀")
