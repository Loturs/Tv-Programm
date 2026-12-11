import subprocess,sys,pathlib,datetime as dt,json,urllib.request
root=pathlib.Path(__file__).resolve().parent
for script in ['update.py','discover.py']:subprocess.run([sys.executable,str(root/script)],check=True)
path=root/'data/racing.json';status=root/'data/source_status.json'
now=dt.datetime.now(dt.timezone.utc).isoformat()
src='https://raw.githubusercontent.com/open-sports-data/formula1/main/json/2027.json'
result={'lastRun':now,'formula1':'not updated','youtube':'see updates.json','discovery':'see discovery.json'}
try:
 with urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as r:raw=json.loads(r.read(2000000))
 rounds=raw.get('rounds',[])
 if len(rounds)<5:raise ValueError('Too few rounds')
 events=[]
 for r in rounds:
  dates=sorted({x.get('date') for x in r.get('sessions',[]) if isinstance(x.get('date'),str) and len(x['date'])==10})
  if dates and r.get('grand_prix'):events.append({'series':'Formel 1','start':dates[0],'end':dates[-1],'title':r['grand_prix'],'source':src,'access':'unbekannt'})
 if len(events)<5:raise ValueError('Invalid calendar')
 existing=json.loads(path.read_text()) if path.exists() else []
 path.write_text(json.dumps([e for e in existing if e.get('series')!='Formel 1']+events,ensure_ascii=False,indent=2))
 result['formula1']='ok '+str(len(events))
except Exception as ex:result['formula1']='failed '+type(ex).__name__+'; last valid data retained'
status.write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(result)
