"""Free YouTube Atom feeds; preserve last good data if every request fails."""
import datetime as dt
import json
import pathlib
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
cfg = json.loads((ROOT / 'channels.json').read_text(encoding='utf-8'))
path = ROOT / 'data/updates.json'
previous = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
now = dt.datetime.now(dt.timezone.utc)
ns = {'a': 'http://www.w3.org/2005/Atom'}
items = []
warnings = []
success = 0
for channel in cfg.get('youtube', []):
    cid = channel.get('channelId', '').strip()
    if not cid:
        continue
    if not (cid.startswith('UC') and len(cid) == 24):
        warnings.append('Kanal-ID ungültig: ' + channel['name'])
        continue
    try:
        req = urllib.request.Request('https://www.youtube.com/feeds/videos.xml?channel_id=' + cid, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as resp:
            feed = ET.fromstring(resp.read(2_000_000))
        success += 1
        for entry in feed.findall('a:entry', ns):
            title = entry.findtext('a:title', '', ns)
            published = entry.findtext('a:published', '', ns)
            link = entry.find('a:link', ns)
            url = link.get('href', '') if link is not None else ''
            if not (title and published and url.startswith('https://www.youtube.com/')):
                continue
            try:
                pub = dt.datetime.fromisoformat(published.replace('Z', '+00:00'))
            except ValueError:
                continue
            if dt.timedelta(0) <= now - pub <= dt.timedelta(days=7):
                items.append({'title': title, 'published': published, 'url': url, 'channel': channel['name'], 'category': channel.get('category', 'Videos')})
    except Exception as exc:
        warnings.append(channel['name'] + ': ' + type(exc).__name__)
if success:
    # Preserve entries from failed channels until their 7-day window expires.
    seen = {v['url'] for v in items}
    for old in previous.get('youtube', []):
        if old.get('url') in seen:
            continue
        try:
            pub = dt.datetime.fromisoformat(old['published'].replace('Z', '+00:00'))
            if dt.timedelta(0) <= now - pub <= dt.timedelta(days=7):
                items.append(old)
                seen.add(old['url'])
        except (ValueError, KeyError, TypeError):
            pass
    items.sort(key=lambda v: v['published'], reverse=True)
    path.write_text(json.dumps({'updatedAt': now.isoformat(), 'youtube': items, 'warnings': warnings, 'feedsSucceeded': success}, ensure_ascii=False, indent=2), encoding='utf-8')
print('Erfolgreiche Feeds:', success, 'Videos:', len(items), 'Warnungen:', warnings)
