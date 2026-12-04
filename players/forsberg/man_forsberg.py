# 직접 정한 상대 라벨(build_forsberg.py가 읽음). 순위 출처는 judgments.md 4절(raw/ranks.txt·tables/, RSSSF·ESPN 순위표).
def yr(y): return (f"{y}-01-01", f"{y}-12-31")
# 슈페레탄(스웨덴 2부) — raw/ranks.txt(en.wiki 시즌 문서), RSSSF zwed20xx 최종 순위표와 대조
for y, rows in ((2009, (("Falkenbergs FF", 6), ("Mjällby AIF", 1), ("Landskrona BoIS", 8))),
                (2010, (("Jönköpings Södra IF", 13), ("Örgryte IS", 9), ("Assyriska FF", 4), ("Hammarby IF", 8), ("AFC Eskilstuna", 16), ("Falkenbergs FF", 7), ("Östers IF", 14))),
                (2011, (("Landskrona BoIS", 10), ("Hammarby IF", 11), ("Degerfors IF", 5), ("Östers IF", 4), ("Falkenbergs FF", 7), ("Qviding FIF", 16), ("IFK Värnamo", 13), ("IK Brage", 14), ("Ängelholms FF", 3)))):
    for o, rk in rows:
        man(o, *yr(y)[:1], f"스웨덴 2부 {y} {rk}위/16팀 (Superettan)", yr(y)[1])
