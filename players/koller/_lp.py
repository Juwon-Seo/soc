import json,re
d=json.load(open('players/koller/koller.json')); S=json.load(open('elo/league_points_other.json'))['seasons']; B=json.load(open('elo/league_points_big5.json'))['seasons']
RK={r['date']:(r['league_label'],r['note']) for r in __import__('csv').DictReader(open('players/koller/raw/opp_ranks.csv'))}
out={};no=[]
for r in d['E']:
    q=re.match(r"(.+? \d{4}(?:-\d\d)?) (\d+)위",r[12]); k,rk=q[1],int(q[2]); nm=r[1]
    T=S.get(k) or B.get(k)
    if not T: no.append((r[9],nm,r[12],r[2])); continue
    m=T.get('map',{})
    if nm in m:
        if m[nm][1]+1!=rk: print('순위≠행',r[9],nm,r[12],m[nm])
        continue
    if k in B: print('big5 map 없음',nm,k); continue
    row=T['tables'][0]['rows'][rk-1]; n=RK.get(r[9],('',''))[1]
    out.setdefault(k,{})[nm]=[0,rk-1]; print(r[9],k,rk,nm,'->',row[0],'|',n[-40:] if row[0] not in n else '', len(T['tables']), '' if all(3*a[2]+a[3]>=3*b[2]+b[3] for a,b in zip(T['tables'][0]['rows'],T['tables'][0]['rows'][1:])) else '승점순 아님')
print('표 없음',sorted({x[1:] for x in no}))
json.dump({"설명":"elo/league_points_other.json의 기존 시즌 map에 더할 팀 [표 번호, 행 번호]","seasons":{},"map":out},open('players/koller/league_points_add.json','w'),ensure_ascii=False,indent=1)
