# 계산기 수록 선수의 21-22~25-26 시즌(실제 SOC)과 5대 리그 추정 행을 골·도움·출전 분으로 짝지어 추정 오차를 본다.
import json,statistics as st
import sys; B=sys.argv[1].rstrip("/")+"/"
E=json.load(open(B+'league5s.json'))['rows'];S=json.load(open(B+'seasons150.json'))['rows']
SE={'2021-22':'21-22','2022-23':'22-23','2023-24':'23-24','2024-25':'24-25','2025-26':'25-26'}
by={}
for r in E: by.setdefault(r['season'],[]).append(r)
pairs=[];cand=[]
for i,s_ in enumerate(S):
  if s_['season'] not in SE or s_['minutes']<900: continue
  for r in by[SE[s_['season']]]:
    if r['minutes']<600: continue
    d=abs(r['minutes']-s_['minutes'])/90+3*abs(r['goals']-s_['goals'])+2*abs(r['assists']-s_['assists'])
    if d<=6: cand.append((d,i,id(r),r))
cand.sort(key=lambda x:x[0]);ui=set();ur=set()
for d,i,rid,r in cand:
  if i in ui or rid in ur: continue
  ui.add(i);ur.add(rid);pairs.append((S[i],r,d))
ratio=[p[1]['soc']/p[0]['soc'] for p in pairs if p[0]['soc']>3]
print('matched',len(pairs),'of',sum(1 for s in S if s['season'] in SE and s['minutes']>=900))
print('median est/actual',round(st.median(ratio),3),'IQR',[round(x,3) for x in st.quantiles(ratio,n=4)])
print('within ±15%',round(sum(1 for x in ratio if .85<=x<=1.15)/len(ratio)*100,1),'%')
for s,r,d in sorted(pairs,key=lambda p:-p[0]['soc'])[:25]: print(s['season'],s['player'],r['player'],s['soc'],r['soc'],round(r['soc']/s['soc'],2))
json.dump([{'season':s['season'],'player':s['player'],'tm':r['player'],'actual':s['soc'],'est':r['soc'],'goals':s['goals'],'assists':s['assists']} for s,r,d in pairs],open(B+'calib5.json','w'),ensure_ascii=False)
# 이름 대응: 같은 계산기 선수가 2시즌 이상 같은 Transfermarkt 이름과 짝지어지면 확정, 그 이름으로 모든 시즌을 다시 짝지음
import collections
cnt=collections.defaultdict(collections.Counter)
for s,r,d in pairs: cnt[s['player']][r['player']]+=1
MAP={k:c.most_common(1)[0][0] for k,c in cnt.items() if c.most_common(1)[0][1]>=2}
final=[]
for s in S:
  if s['season'] not in SE or s['minutes']<900 or s['player'] not in MAP: continue
  c=[r for r in by[SE[s['season']]] if r['player']==MAP[s['player']]]
  if len(c)==1 and abs(c[0]['minutes']-s['minutes'])<=450: final.append((s,c[0]))
rt=[r['soc']/s['soc'] for s,r in final if s['soc']>=5]
print('MAP',len(MAP),'final pairs',len(final),'ratio n',len(rt),'median',round(st.median(rt),3),'IQR',[round(x,3) for x in st.quantiles(rt,n=4)],'within15',round(100*sum(.85<=x<=1.15 for x in rt)/len(rt),1),'within25',round(100*sum(.75<=x<=1.25 for x in rt)/len(rt),1))
for lo,hi in ((5,15),(15,30),(30,50),(50,200)):
  x=[r['soc']/s['soc'] for s,r in final if lo<=s['soc']<hi]
  if x: print(lo,hi,len(x),round(st.median(x),3))
print(sorted(MAP.items())[:200])
json.dump([{'season':s['season'],'player':s['player'],'tm':r['player'],'actual':s['soc'],'est':r['soc'],'goals':s['goals'],'assists':s['assists']} for s,r in final],open(B+'calib5.json','w'),ensure_ascii=False)
