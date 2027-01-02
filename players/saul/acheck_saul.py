# 도움 개별 판정(build_saul.py가 exec로 읽음). 근거 기사 주소는 judgments.md 도움 절.
# key "현지 날짜|분" -> (넣음 여부, 근거)
A_CHECK.update({
    "2018-04-05|40": (False, "상대 수비수가 잡지 못하고 흘린 공 — TM만 도움(패스), ESPN 경기 기록·선수 통계·UEFA 경기 기록 모두 도움 없음. Observador '마티외가 공을 다루다 엉켜 그리즈만이 단독 기회', FourFourTwo '마티외의 거친 터치를 그리즈만이 낚아챔', ESPN Deportes '마티외가 사울의 부드러운 패스를 컨트롤하지 못하고 그리즈만에게 공을 남겨 줌', Sports Mole '마티외의 실수'(문자 중계는 '다리 사이로 흘린 듯')"),
})
# TM에 사울 도움 행이 없는 도움: (gameId, TM 골 시각) -> 근거
# 넣지 않은 후보: 2017-12-02 레알 소시에다드 88분 그리즈만(FourFourTwo '굴절된 헤더', TM·ESPN 해설·ESPN 선수 통계(도움 1 = 63분 필리피 루이스 골) 도움 없음)
ADD_A.update({})
