# 직접 라벨(같은 경기·같은 팀×시즌 다른 선수 자료가 없는 상대): man(TM 상대 이름, 시즌(이 선수 시즌 구분), 라벨[, 손 값]). 출처는 judgments.md.
# 같은 팀×시즌이 elo/opponent_elo_by_team_season.csv에 있으면 그 값이 먼저(build의 opp_elo).
# J1 1995·1997·1998: 일본어 위키백과 'YYYY年のJリーグ' 年間総合順位(1·2위는 챔피언십 결과; 1997·1998은 나카무라 자료와 같은 기준·순서),
# J1 1996(단일 리그): 같은 문서 순위. raw/jleague_annual_tables.csv
_J1 = {
 "1995": ["Yokohama F. Marinos", "Tokyo Verdy", "Nagoya Grampus", "Urawa Red Diamonds", "JEF United Chiba", "Júbilo Iwata", "Kashima Antlers",
          "Cerezo Osaka", "Shimizu S-Pulse", "Sanfrecce Hiroshima", "Bellmare Hiratsuka", "Kashiwa Reysol", "Yokohama Flügels", "Gamba Osaka"],
 "1996": ["Kashima Antlers", "Nagoya Grampus", "Yokohama Flügels", "Júbilo Iwata", "Kashiwa Reysol", "Urawa Red Diamonds", "Tokyo Verdy",
          "Yokohama F. Marinos", "JEF United Chiba", "Shimizu S-Pulse", "Bellmare Hiratsuka", "Gamba Osaka", "Cerezo Osaka", "Sanfrecce Hiroshima",
          "Avispa Fukuoka", "Kyoto Sanga"],
 "1997": ["Júbilo Iwata", "Kashima Antlers", "Yokohama F. Marinos", "Gamba Osaka", "Shimizu S-Pulse", "Yokohama Flügels", "Kashiwa Reysol", "Bellmare Hiratsuka",
          "Nagoya Grampus", "Urawa Red Diamonds", "Cerezo Osaka", "Sanfrecce Hiroshima", "JEF United Chiba", "Kyoto Sanga", "Tokyo Verdy", "Vissel Kobe", "Avispa Fukuoka"],
 "1998": ["Kashima Antlers", "Júbilo Iwata", "Shimizu S-Pulse", "Yokohama F. Marinos", "Nagoya Grampus", "Urawa Red Diamonds", "Yokohama Flügels", "Kashiwa Reysol",
          "Cerezo Osaka", "Sanfrecce Hiroshima", "Bellmare Hiratsuka", "Tokyo Verdy", "Kyoto Sanga", "Hokkaido Consadole Sapporo", "Gamba Osaka", "JEF United Chiba",
          "Vissel Kobe", "Avispa Fukuoka"],
}
for _y, _l in _J1.items():
    for _i, _t in enumerate(_l):
        if _y == "1996": man(_t, _y, f"J1리그 {_y} {_i + 1}위/{len(_l)}팀")
        else: man(_t, _y, f"J1리그 {_y} 연간 {_i + 1}위/{len(_l)}팀")
# 브루멜 센다이(현 베갈타 센다이): 1997 JFL(당시 2부) 8위/16팀(영어 위키백과 1997 Japan Football League)
man("Vegalta Sendai", "1997", "일본 2부 1997 8위/16팀 (Japan Football League, 브루멜 센다이, 리그 수준 추정)")
# 닛폰덴소(현 FC 가리야): 1995 JFL(16팀, 영어 위키백과 1995 Japan Football League)에 없음 = 지역 리그 → 3부 기준점
man("FC Kariya", "1995", "일본 3부 1995 순위 없음 (닛폰덴소, JFL 밖 지역 리그, 순위 확인 못 함)")
# 알 탈라바: 이라크 1부 1995-96 6위/12팀(RSSSF iraq96 최종표, 영어 위키백과 Al-Talaba 시즌 목록 6위 같음). 결승 1995.12.27은 그 시즌 중
man("Al-Talaba SC", "1995", "이라크 1부 1995-96 6위/12팀 (Iraqi Advanced League)")
# 트라브존스포르: 1999.7.17 인터토토 = 쉬페르리그 1999-2000 개막(8월) 전 → 직전 시즌 1998-99 최종 4위/18팀(오코차 이라클리스·마카비 선례)
man("Trabzonspor", "1999-00", "쉬페르리그 1998-99 4위/18팀 (Süper Lig, 1999-00 개막 전 경기라 직전 시즌 순위)")
# HJK: 핀란드 1부 2001(달력 연도, 경기 2001.9.27은 시즌 중) 최종 2위/12팀(영어 위키백과 2001 Veikkausliiga)
man("HJK Helsinki", "2001-02", "핀란드 1부 2001 2위/12팀 (Veikkausliiga)")
# 브뢴뷔: 덴마크 1부 2001-02 최종 1위/12팀(영어 위키백과 2001–02 Danish Superliga), 경기 2001.12.6은 시즌 중
man("Bröndby IF", "2001-02", "덴마크 1부 2001-02 1위/12팀 (Superliga)")
