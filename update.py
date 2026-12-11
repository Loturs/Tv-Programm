"""Public YouTube RSS update. No API keys, payments, or fabricated entries."""
import json,datetime,urllib.request,xml.etree.ElementTree as ET,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
cfg=json.loads((ROOT/'channels.json').read_text(encoding='utf-8'))
items=[];warnings=[];success=0
ns={'a':'http://www.w3.org/2005/Atom'}
for channel in cfg.get('youtube',[]):
    cid=channel.get('channelId','').strip()
    if not cid:
        continue
    if not cid.startswith('UC') or len(cid)!=24:
        warnings.append('Ungültige Kanal-ID: '+channel['name']);continue
    try:
        req=urllib.request.Request('https://www.youtube.com/feeds/videos.xml?channel_id='+cid,headers={'User-Agent':'RomanTVPlanner/1.0'})
        with urllib.request.urlopen(req,timeout=18) as response: xml=response.read(2_000_000)
        feed=ET.fromstring(xml);success+=1
        for entry in feed.findall('a:entry',ns):
            title=entry.findtext('a:title','',ns)
            published=entry.findtext('a:published','',ns)
            link=entry.find('a:link',ns)
            url=link.get('href','') if link is not None else ''
            if title and published and url:
                try:
                    age=datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(published.replace('Z','+00:00'))
                    if age.days>7 or age.total_seconds()<0:continue
                except ValueError:continue
                items.append({'title':title,'published':published,'url':url,'channel':channel['name'],'category':channel.get('category','Videos')})
    except Exception as ex:warnings.append(channel['name']+': Abruf fehlgeschlagen ('+type(ex).__name__+')')
output=ROOT/'data/updates.json'
if success:
    output.write_text(json.dumps({'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'youtube':items,'warnings':warnings},ensure_ascii=False,indent=2),encoding='utf-8')
else:
    # Preserve previous good data on total failure or when no IDs are configured.
    print('Kein erfolgreicher Feed-Abruf; vorhandene Daten bleiben erhalten.')
print('Feeds erfolgreich:',success,'Videos:',len(items),'Warnungen:',warnings)
