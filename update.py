import datetime as dt,json,pathlib,urllib.request,xml.etree.ElementTree as ET
root=pathlib.Path(__file__).resolve().parent
cfg=json.loads((root/'channels.json').read_text())
path=root/'data/updates.json'
prev=json.loads(path.read_text()) if path.exists() else {'youtube':[]}
now=dt.datetime.now(dt.timezone.utc)
items=[];success=0;warnings=[];ns={'a':'http://www.w3.org/2005/Atom'}
for ch in cfg['youtube']:
 cid=ch.get('channelId','')
 if not (cid.startswith('UC') and len(cid)==24):continue
 try:
  req=urllib.request.Request('https://www.youtube.com/feeds/videos.xml?channel_id='+cid,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=20) as response:feed=ET.fromstring(response.read(2000000))
  success+=1
  for e in feed.findall('a:entry',ns):
   title=e.findtext('a:title','',ns);pub=e.findtext('a:published','',ns);l=e.find('a:link',ns);url=l.get('href','') if l is not None else ''
   try:age=now-dt.datetime.fromisoformat(pub.replace('Z','+00:00'))
   except ValueError:continue
   if title and url.startswith('https://') and dt.timedelta(0)<=age<=dt.timedelta(days=7):items.append({'title':title,'published':pub,'url':url,'channel':ch['name'],'category':ch['category']})
 except Exception as ex:warnings.append(ch['name']+': '+type(ex).__name__)
if success:
 seen={v['url'] for v in items}
 for old in prev.get('youtube',[]):
  try:
   age=now-dt.datetime.fromisoformat(old['published'].replace('Z','+00:00'))
   if old['url'] not in seen and dt.timedelta(0)<=age<=dt.timedelta(days=7):items.append(old)
  except (KeyError,ValueError,TypeError):pass
 items.sort(key=lambda x:x['published'],reverse=True)
 path.write_text(json.dumps({'updatedAt':now.isoformat(),'youtube':items,'warnings':warnings},ensure_ascii=False,indent=2))
print('YouTube Feeds:',success,'Videos:',len(items),'Warnungen:',warnings)
