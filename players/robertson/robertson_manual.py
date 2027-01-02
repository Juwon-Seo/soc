# 로버트슨 수동 판정 표 (build_robertson.py 가 exec). 근거 원문은 judgments.md.
# ---- 도움 판정(키 = TM gameId|분). (True, 근거) = 넣음, (False, 근거) = 뺌. 규칙으로 빠지는 것(자책골 유도·상대 골 등)은 빌드가 처리.
A_CHECK = {
    # 2013.12.14 킬마녹전 90+1분 굿윌리 - TM만(유형 빈칸), ESPN 도움자 없음. 2014.8 전 TM 일반 유형 도움은 선례대로 유지(반박 기사 없음)
    "2334924|90+1": (True, "2014.8 전 TM 도움(유형 빈칸), 반박하는 기사 없음 — 선례대로 유지"),
}
# ESPN에만 로버트슨 도움(TM은 다른 선수) — 넣지 않음
ESPN_ONLY_NO = {
    "2335033|49": "2014.3.26 인버네스전 49분 고울드 골: ESPN 문자 중계만 로버트슨 도움, TM은 스튜어트 암스트롱(패스). "
                  "Sports Mole은 브릴 골키퍼가 쳐낸 로버트슨 슈팅을 고울드가 밀어 넣었다고 적고(슈팅 리바운드 = 도움 아님), "
                  "The Courier는 로버트슨이 암스트롱에게 내준 뒤 암스트롱의 패스를 고울드가 넣었다고 적음(암스트롱 도움) → 어느 쪽이든 로버트슨 도움 아님",
}
# ---- 새 팀-시즌 순위 라벨((상대, 시즌) → 라벨). 값은 tools/league_rank_apply.py 가 라벨로 계산(승점 표 있으면 승점 방식)
SPL = "스코틀랜드 1부 2013-14 {}위/12팀 ({}Scottish Premiership, 플레이오프·스플릿 뒤 최종 순위)"
FORCE = {
    ("St. Johnstone FC", "2013-14"): SPL.format(6, ""),
    ("Motherwell FC", "2013-14"): SPL.format(2, ""),
    ("Partick Thistle FC", "2013-14"): SPL.format(10, ""),
    ("Kilmarnock FC", "2013-14"): SPL.format(9, ""),
    ("Heart of Midlothian FC", "2013-14"): SPL.format(11, "감점 전 순위; "),   # 공식 12위(승점 15 감점), 감점 전 38점·득실 -20 → 11위
    ("Hibernian FC", "2013-14"): SPL.format(12, "감점 전 순위; "),            # 공식 11위(35점), 하츠 감점을 되돌리면 12위
    ("Charlton Athletic", "2015-16"): "챔피언십 2015-16 22위/24팀",
}
# ---- 비교 계산(--with-qp) 전용: 퀸스 파크 2012-13 상대(스코틀랜드 4부, TM 최종 순위표 raw/tables/tm_SC4_2012.html.gz)
SC4 = "스코틀랜드 4부 2012-13 {}위/10팀 (Scottish Third Division, 리그 수준 추정)"
if WITH_QP:
    FORCE.update({("Elgin City FC", "2012-13"): SC4.format(5), ("Berwick Rangers FC", "2012-13"): SC4.format(4),
                  ("Montrose FC", "2012-13"): SC4.format(6), ("East Stirlingshire FC", "2012-13"): SC4.format(10)})
