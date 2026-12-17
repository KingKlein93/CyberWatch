import json
import os
import urllib.request
import urllib.error
import uuid
import time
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
    raise SystemExit('::error::Vérifier ONESIGNAL_APP_ID, ONESIGNAL_API_KEY et SITE_URL')
if app not in Path('push-config.js').read_text():
    raise SystemExit('::error::App ID différent de push-config.js')

def save():
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(state))
    tmp.replace(p)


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
            uuid.uuid5(uuid.NAMESPACE_URL, app + ident + state.get('retry', {}).get(ident, ''))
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

    for attempt in range(3):
        wait = 2 ** (attempt + 1)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.load(r)
            mid = result.get('id')
            if not mid or not str(mid).strip():
                print(f"::warning::{tag} sans ID OneSignal. Vérifier audience, tags et abonnement. "
                      + str(result.get('errors', ''))[:300].replace(key, '***'))
                return False
            print(f"OneSignal accepté | {tag} | {ident if tag in ('noon','midnight') else 'alerte'} | ID {mid}")
            return True
        except urllib.error.HTTPError as e:
            print(f"::error::OneSignal {tag} HTTP {e.code}: " +
                  e.read().decode(errors='replace').replace(key,'***')[:350])
            if e.code != 429 and e.code < 500:
                raise
            delay = e.headers.get('Retry-After','')
            if delay.isdigit():
                wait = max(wait,int(delay))
            elif e.code == 429:
                wait = 60
        except (OSError, ValueError):
            print(f"::warning::OneSignal {tag} indisponible")
        if attempt == 2 or wait > 120:
            raise RuntimeError(f"Envoi {tag} à reprendre au prochain passage")
        time.sleep(wait)

slot = now.date().isoformat() + (
    'T12' if now.hour >= 12 else 'T00'
)

if slot not in state['bulletins']:
    accepted = send(
        'noon' if now.hour >= 12 else 'midnight',
        'CyberWatch · Bulletin ' + (
            'de midi' if now.hour >= 12 else 'de minuit'
        ),
        'Les dernières actualités cyber, Ukraine et Paris sont disponibles.',
        slot
    )
    if not accepted:
        # A definitive response without a message may be cached by OneSignal.
        state['retry'] = {slot: str(uuid.uuid4())}
        save()
    if accepted:
        state.pop('retry', None)
        state['bulletins'].append(slot)
        state['bulletins'] = state['bulletins'][-14:]
        save()
else:
    accepted = True
    print(f'{slot} déjà enregistré')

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

state['seen'] = sorted(seen)
save()
if not accepted:
    raise SystemExit('::error::Bulletin non créé. Nouvelle tentative au prochain passage dans le même créneau.')
