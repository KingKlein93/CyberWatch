import json
import os
import urllib.request
import urllib.error
import uuid
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

p = Path('push-state.json')
state = json.loads(p.read_text()) if p.exists() else {
    'seen': [], 'bulletins': []
}

news = json.load(open('news.json'))
now = datetime.now(ZoneInfo('Europe/Paris'))

app = os.getenv('ONESIGNAL_APP_ID', '').strip()
key = os.getenv('ONESIGNAL_API_KEY', '').strip()
site = os.getenv('SITE_URL', '').strip()

if not app or not key or not site:
    print('Push non configuré')
    raise SystemExit(0)

def send(tag, title, body, ident):
    payload = {
        'app_id': app,
        'target_channel': 'push',
        'filters': [
            {
                'field': 'tag',
                'key': tag,
                'relation': '=',
                'value': 'yes'
            }
        ],
        'headings': {'en': title},
        'contents': {'en': body[:180]},
        'url': site,
        'idempotency_key': str(
            uuid.uuid5(uuid.NAMESPACE_URL, app + ident)
        )
    }

    req = urllib.request.Request(
        'https://api.onesignal.com/notifications',
        data=json.dumps(payload).encode(),
        headers={
            'Authorization': 'Key ' + key,
            'Content-Type': 'application/json'
        },
        method='POST'
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print('OneSignal HTTP:', r.status, tag)
            print('Réponse:', r.read().decode())
    except urllib.error.HTTPError as e:
        print('Erreur OneSignal:', e.code)
        print('Réponse API:', e.read().decode().replace(key, '***'))
        raise

seen = set(state['seen'])
first = not seen

for a in news['articles']:
    url = a['url']
    t = (a['title'] + ' ' + a['summary']).lower()

    if url in seen:
        continue

    if not first:
        if a['source'] == 'CERT-FR Alertes':
            send(
                'critical',
                'CyberWatch · Alerte officielle',
                a['title'],
                url + 'critical'
            )

        if (
            a['category'] not in ('Russie-Ukraine', 'Police Paris')
            and re.search(r'\b(france|français|française|french)\b', t)
            and re.search(r'attaque|attack|ransom|breach|piratage|fuite', t)
        ):
            send(
                'france',
                'CyberWatch · Incident en France (à vérifier)',
                a['title'],
                url + 'france'
            )

        if (
            re.search(r'critical|critique|cvss\s*[:=]?\s*(?:9[.,]\d|10[.,]0)', t)
            and a['category'] == 'Vulnérabilités'
        ):
            send(
                'cve',
                'CyberWatch · Vulnérabilité potentiellement critique',
                a['title'],
                url + 'cve'
            )

    seen.add(url)

slot = now.date().isoformat() + (
    'T12' if now.hour >= 12 else 'T00'
)

if slot not in state['bulletins']:
    send(
        'noon' if now.hour >= 12 else 'midnight',
        'CyberWatch · Bulletin ' + (
            'de midi' if now.hour >= 12 else 'de minuit'
        ),
        'Les dernières actualités cyber, Ukraine et Paris sont disponibles.',
        slot
    )
    state['bulletins'].append(slot)

state['seen'] = list(seen)
state['bulletins'] = state['bulletins'][-14:]
p.write_text(json.dumps(state))
