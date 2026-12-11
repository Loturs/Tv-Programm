"""Daily free-source refresh: YouTube Atom + CC0 Formula 1 schedule. No paid APIs."""
import datetime as dt
import json
import pathlib
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
subprocess.run([sys.executable, str(ROOT / 'update.py')], check=True)
subprocess.run([sys.executable, str(ROOT / 'discover.py')], check=True)
source = 'https://raw.githubusercontent.com/open-sports-data/formula1/main/json/2027.json'
path = ROOT / 'data/racing.json'
status_path = ROOT / 'data/source_status.json'
now = dt.datetime.now(dt.timezone.utc).isoformat()
status = json.loads(status_path.read_text(encoding='utf-8')) if status_path.exists() else {}
status.setdefault('sources', {})
status['lastRun'] = now
status['sources']['youtube'] = {'mode': 'daily RSS', 'status': 'see data/updates.json', 'source': 'YouTube Atom feeds'}
try:
    req = urllib.request.Request(source, headers={'User-Agent': 'RomanTVPlanner/1.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read(2_000_000)
    obj = json.loads(raw)
    rounds = obj.get('rounds', [])
    if not isinstance(rounds, list) or len(rounds) < 5:
        raise ValueError('Too few rounds')
    entries = json.loads(path.read_text(encoding='utf-8'))
    replacement = []
    for round_ in rounds:
        sessions = round_.get('sessions', [])
        dates = sorted({s.get('date') for s in sessions if isinstance(s, dict) and isinstance(s.get('date'), str) and len(s['date']) == 10})
        if not dates:
            continue
        title = round_.get('grand_prix', '')
        if not title:
            continue
        replacement.append({'series': 'Formel 1', 'group': 'Formel-Rennsport', 'start': dates[0], 'end': dates[-1], 'title': title, 'source': source, 'access': 'unbekannt'})
    if len(replacement) < 5:
        raise ValueError('No valid F1 rounds')
    entries = [e for e in entries if e.get('series') != 'Formel 1'] + replacement
    entries.sort(key=lambda e: (e['start'], e['series']))
    path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')
    status['sources']['formula1'] = {'mode': 'daily', 'status': 'ok', 'updatedAt': now, 'events': len(replacement), 'source': source, 'license': 'CC0-1.0'}
except Exception as e:
    status['sources']['formula1'] = {'mode': 'daily', 'status': 'error: ' + type(e).__name__, 'source': source, 'note': 'previous calendar retained'}
for key in ('dtm', 'wec', 'wrc', 'nls', 'winter', 'sport', 'tv', 'twitch'):
    status['sources'][key] = {'mode': 'not automated', 'status': 'no verified reusable free feed configured'}
status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
print('Daily update finished', status['sources']['formula1'])
