# 알렉산더아놀드 수동 판정 표 (build_alexanderarnold.py 가 exec). 근거 원문은 judgments.md.
# ---- 도움 판정(키 = TM gameId|분). (True, 근거) = 넣음, (False, 근거) = 뺌. 규칙으로 빠지는 것(자책골 유도 등)은 빌드가 처리.
A_CHECK = {
    # 2019.5.7 챔피언스리그 준결승 2차전 바르셀로나전 54분 베이날뒴 - TM만(ESPN 도움자 없음)
    "3177025|54": (False, "크로스가 굴절되어 베이날뒴에게 감(Sports Mole 문자 중계 'deflected into the path of Wijnaldum', SI 'whose cross was deflected into the path of Wijnaldum', NBC 'took a slight deflection'). "
                           "굴절시킨 선수를 적은 출처는 없고 리버풀 선수가 건드렸다는 기사도 없음, ESPN(Opta 계열) 도움자 없음 → 상대 굴절로 보고 뺌"),
    # 2025.7.5 클럽 월드컵 8강 도르트문트전 20분 프란 가르시아 - TM만(ESPN 도움자 없음)
    "4506871|20": (True, "Sky Sports 경기 기사('Alexander-Arnold fizzed a low pass across the box for fellow full-back Fran Garcia', 'Alexander-Arnold's assist for Fran Garcia') · "
                          "AFP(theScore 게재 'a low Trent Alexander-Arnold cutback was swept in by Fran Garcia') · SI('Trent Alexander-Arnold with his second assist in two games')"),
}
FORCE = {}
