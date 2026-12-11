import datetime as dt,json,pathlib,urllib.parse,urllib.request,xml.etree.ElementTree as ET
root=pathlib.Path(__file__).resolve().parent
queries={'TV':'Fernsehprogramm heute ARD ZDF RTL','Sport':'Sport live TV heute Deutschland','Rennsport':'DTM WRC WEC Formel 1 Übertragung 2027','Wintersport':'Biathlon Skispringen Ski alpin TV Programm','Twitch':'Gronkh Steinwallen HandOfBlood Streamplan'}
items=[];errors=[];success=0
for cat,q in queries.items():
 url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'de','gl':'DE','ceid':'DE:de'})
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as response:xml=response.read(1500000)
  feed=ET.fromstring(xml);success+=1
  for e in feed.findall('./channel/item')[:8]:
   title=e.findtext('title','');link=e.findtext('link','')
   if title and link.startswith('https://'):items.append({'category':cat,'title':title,'url':link,'published':e.findtext('pubDate','')})
 except Exception as ex:errors.append(cat+': '+type(ex).__name__)
if success:(root/'data/discovery.json').write_text(json.dumps({'updatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'items':items,'warnings':errors},ensure_ascii=False,indent=2))
print('Recherche:',success,'Feeds,',len(items),'Hinweise')
