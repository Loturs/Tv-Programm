"""Daily Google News RSS discovery; links are leads, NOT verified broadcast schedules."""
import datetime as dt,json,pathlib,urllib.parse,urllib.request,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parent
queries={
 'TV':'Fernsehprogramm heute ARD ZDF RTL ProSieben Sender Programm',
 'Sport':'Sport live TV heute Deutschland Übertragung Fußball Handball Basketball Tennis',
 'Rennsport':'Motorsport DTM WRC WEC 24h Nürburgring 2027 Zeitplan TV Übertragung',
 'Wintersport':'Wintersport Biathlon Skispringen Ski alpin Weltcup TV Programm heute',
 'Twitch':'Gronkh Steinwallen HandOfBlood Twitch Streamplan',
 'Quellen':'offene freie TV EPG XMLTV Programmdaten Lizenz Deutschland'
}
items=[];warnings=[];success=0
for category,q in queries.items():
 url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'de','gl':'DE','ceid':'DE:de'})
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; TVPlanner/1.0)'})
  with urllib.request.urlopen(req,timeout=20) as response: raw=response.read(1_500_000)
  root=ET.fromstring(raw); success+=1
  for entry in root.findall('./channel/item')[:8]:
   title=entry.findtext('title','').strip();link=entry.findtext('link','').strip();date=entry.findtext('pubDate','').strip()
   if title and link.startswith('https://'):
    items.append({'category':category,'title':title,'url':link,'published':date,'type':'Recherchehinweis – nicht verifizierter Sendetermin'})
 except Exception as e:warnings.append(category+': '+type(e).__name__)
p=ROOT/'data/discovery.json'
if success:
 p.write_text(json.dumps({'updatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'items':items,'warnings':warnings,'successfulQueries':success},ensure_ascii=False,indent=2),encoding='utf-8')
print('Recherchefeeds:',success,'Hinweise:',len(items),'Fehler:',warnings)
