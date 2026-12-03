# 클럽 SOC 계산기 v1.334 (dist/club-soc.html)의 pStats·value 결과(all.json, 계산기에서 직접 뽑음)를 선수 요약 행으로 만든다.
import json,collections,statistics as st,sys
SRC=sys.argv[1]; OUT=sys.argv[2]
D=json.load(open(SRC))
POSK={'CF':'중앙 공격수','SS':'처진 공격수','LW':'왼쪽 윙어','RW':'오른쪽 윙어','AM':'공격형 MF','CM':'중앙 MF','LB':'왼쪽 풀백','RB':'오른쪽 풀백','CB':'중앙 수비수','DM':'수비형 MF'}
def cls(c):
    if c=='lg': return 'league'
    if c.startswith('cl'): return 'ucl'
    if c[0]=='d': return 'cup'
    return 'other'
rows=[]
for d in D:
    base=sum((0.8 if r['pk'] else 1) if r['t']=='goal' else 0.6 for r in d['recs'])
    c=collections.Counter()
    for r in d['recs']: c[cls(r['comp'])]+=r['v']
    gs=sum(r['v'] for r in d['recs'] if r['t']=='goal')
    el=[r['elo'] for r in d['recs'] if r['elo']>0]
    h=d['hon'] or {}; t=h.get('t') or {}; a=h.get('a') or {}
    rows.append({'player':d['n'],'id':d['id'],'position':POSK.get(d['pos'],d['pos']),'active':'현역' if not d['ret'] else '은퇴',
      'soc':round(d['soc'],2),'goals':d['g'],'assists':d['a'],'games':d['m'],'minutes':d['min'],
      'soc_per90':round(d['soc']/d['min']*90,3),'best3':round(d['pk3'],2),'best5':round(d['pk5'],2),'best10':round(d['pk10'],2),
      'multiplier':round(d['soc']/base,3),'avg_opp_elo':round(sum(el)/len(el)),
      'goal_share':round(gs/d['soc'],3),'league_share':round(c['league']/d['soc'],3),'ucl_share':round(c['ucl']/d['soc'],3),
      'ucl_titles':len(t.get('UCL',[])),'trophies':sum(len(v) for v in t.values()),'ballon_dor':len(a.get('BDO',[])),
      'ga':d['g']+d['a'],'car':round(d['car'],2),'car3':round(d['car3'],2),'car5':round(d['car5'],2),'car10':round(d['car10'],2),'car_old':round(.5*d['soc']+d['pk3']+d['pk5'],2),'mean_S':round(sum(r['S'] for r in d['recs'])/len(d['recs']),3),'mean_O':round(sum(r['O'] for r in d['recs'])/len(d['recs']),3),'mean_C':round(sum(r['C'] for r in d['recs'])/len(d['recs']),3),
      'debut_year':int(min(m['date'] for m in d['ms'])[:4])})
rows.sort(key=lambda r:-r['soc'])
for i,r in enumerate(rows,1): r['rank']=i
for i,r in enumerate(sorted(rows,key=lambda r:-r['car']),1): r['car_rank']=i
# car_old: v1.237~v1.333 식(누적 SOC × 0.5 + 3-peak 평균 + 5-peak 평균, 있는 시즌만 평균) — 새 식과 비교용
for i,r in enumerate(sorted(rows,key=lambda r:-r['car_old']),1): r['car_old_rank']=i
code=open(__file__).read()
json.dump({'rows':rows,'meta':[{'label':'make_files.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'클럽 SOC 계산기 v1.334 계산 결과(선수 360명, 2026-12-03)'}]},open(OUT+'/players.json','w'),ensure_ascii=False)
son=[d for d in D if d['id']=='son'][0]
ys=collections.Counter(); mins=collections.Counter(); club={}
for r in son['recs']: ys[r['season']]+=r['v']; club.setdefault(r['season'],r['club'])
for m in son['ms']: mins[m['season']]+=m['min']
srows=[{'season':s,'soc':round(ys[s],2),'minutes':mins[s],'club':club.get(s,'')} for s in sorted(set(ys)|set(mins))]
json.dump({'rows':srows,'meta':[{'label':'make_files.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'클럽 SOC 계산기 v1.334 손흥민 시즌별 SOC 합계(시즌 구분은 계산기 기준)'}]},open(OUT+'/son_seasons.json','w'),ensure_ascii=False)
print(len(rows),len(srows),srows)
# 선수×시즌 SOC(시즌 구분은 계산기 기준). 출전 900분 이상 시즌만 분석에 쓴다.
yrows=[]
for d in D:
    v=collections.Counter(); g=collections.Counter(); a=collections.Counter(); mn=collections.Counter(); cl={}
    for r in d['recs']:
        v[r['season']]+=r['v']; (g if r['t']=='goal' else a)[r['season']]+=1
        c=cl.setdefault(r['season'],[])
        if r['club'] not in c: c.append(r['club'])
    for m in d['ms']: mn[m['season']]+=m['min']
    for s in sorted(set(v)|set(mn)):
        yrows.append({'player':d['n'],'id':d['id'],'season':s,'club':' · '.join(cl.get(s,[])) or '','minutes':mn[s],'soc':round(v[s],2),'goals':g[s],'assists':a[s]})
json.dump({'rows':yrows,'meta':[{'label':'make_files.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'클럽 SOC 계산기 v1.334 선수 360명의 시즌별 SOC·골·도움·출전 분(시즌 구분은 계산기 기준)'}]},open(OUT+'/seasons150.json','w'),ensure_ascii=False)
print(len(yrows),sum(1 for r in yrows if r['minutes']>=900))
