# Transfermarkt API: 5대 리그 구단 시즌 명단(club/{id}/squad?season=Y) → 선수 정보(players?ids[]=) 포지션. 연결 1개, 3.2초 간격.
import json,urllib.request,time,os,gzip
H={'User-Agent':'Mozilla/5.0','Accept':'*/*'}; B='https://tmapi-alpha.transfermarkt.technology/'
last=[0]
def get(path,fn):
  if os.path.exists(fn): return json.load(gzip.open(fn,'rt'))
  for k in range(5):
    w=3.2-(time.time()-last[0]); 
    if w>0: time.sleep(w)
    last[0]=time.time()
    try:
      d=json.loads(urllib.request.urlopen(urllib.request.Request(B+path,headers=H),timeout=60).read())
      json.dump(d,gzip.open(fn,'wt')); return d
    except Exception as e:
      c=getattr(e,'code',None); print('retry',c,path,flush=True); time.sleep(90 if c in (403,405,429,202) else 10)
  print('FAIL',path,flush=True); return None
C=json.load(open('clubs_from_games.json')); os.makedirs('sq',exist_ok=True); os.makedirs('pl',exist_ok=True)
ids=set(); n=0
for k,v in sorted(C.items()):
  sea,comp=k.split('|'); Y=2000+int(sea[:2])
  for cid,nm in v:
    d=get(f'club/{cid}/squad?season={Y}',f'sq/{cid}_{Y}.json.gz'); n+=1
    if d and d.get('success'): ids.update(x['playerId'] for x in d['data']['squad'])
  print(k,'clubs',len(v),'players so far',len(ids),flush=True)
ids=sorted(ids); print('players',len(ids),flush=True)
for i in range(0,len(ids),50):
  q='&'.join('ids[]='+x for x in ids[i:i+50]); get('players?'+q,f'pl/p_{i:05d}.json.gz')
  if i%1000==0: print('players batch',i,flush=True)
print('DONE',flush=True)
