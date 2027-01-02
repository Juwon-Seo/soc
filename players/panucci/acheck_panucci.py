# 도움 개별 판정(build_panucci.py가 exec로 읽음). key "현지 날짜|TM 분" -> (넣음 여부, 근거). 근거 기사 주소는 judgments.md 도움 절.
A_CHECK.update({
    "1997-06-14|36": (True, "TM(Cross) + historias-del-realmadrid 블로그 'Panucci fue el encargado de asistir con un centro desde la izquierda a Raúl en el primer gol madridista'"),
    "1998-11-05|57": (True, "TM(Cross) + historias-del-realmadrid 블로그 'fue el encargado de asistir a Seedorf en el 1-3'"),
    "2002-02-23|59": (False, "크로스는 칸델라: asromaultras 경기 기사 두 대목 'Delvecchio ... smista a sinistra per Candela. Il francese crossa immediatamente', 'Candela scambia con Delvecchio poi pennella un cross per Montella'"),
    "2003-12-04|40": (True, "TM(Shot on goal)이지만 UEFA.com 기사 'failed to clear a free-kick and, after being set up by Christian Panucci, Delvecchio slotted home from close range'"),
    "2006-04-02|72": (False, "득점자 본인 헤더 리바운드: Gazzetta.it 'Panucci trova il cross perfetto, Cufrè obbliga Lobont all'ennesimo miracolo, ma sulla corta respinta insacca'"),
})
