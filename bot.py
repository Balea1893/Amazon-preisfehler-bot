"""Free RSS-based Amazon deal alert. Discounts are unverified community claims."""
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

import feedparser
import requests

STATE = Path('seen.json')
FEEDS = ['https://de.camelcamelcamel.com/popular.xml?deal=1']
MIN_DISCOUNT = int(os.getenv('MIN_DISCOUNT', '50'))
TOKEN = os.environ['TELEGRAM_BOT_TOKEN']
CHAT_ID = os.environ['TELEGRAM_CHAT_ID']


def discounts(text):
    return [int(n) for n in re.findall(r'(?<!\d)(\d{1,2}|100)\s*%\s*(?:rabatt|reduziert|ersparnis|günstiger|nachlass|off|discount)?', text, flags=re.I)]


def is_amazon(text):
    return bool(re.search(r'\bamazon(?:\.de|\.com)?\b|amzn\.eu', text, re.I))


def send(message):
    response = requests.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage', data={'chat_id': CHAT_ID, 'text': message, 'disable_web_page_preview': True}, timeout=20)
    response.raise_for_status()
    if not response.json().get('ok'):
        raise RuntimeError('Telegram rejected message')


def main():
    seen = set(json.loads(STATE.read_text()) if STATE.exists() else [])
    updated = set(seen)
    successes = 0
    alerts = 0
    for url in FEEDS:
        try:
            response = requests.get(url, timeout=25, headers={'User-Agent': 'AmazonDealAlerts/1.0 (RSS reader)'})
            response.raise_for_status()
            feed = feedparser.parse(response.content)
            if not feed.entries:
                print(f'No RSS entries: {url}', file=sys.stderr)
                continue
            successes += 1
            for entry in feed.entries:
                key = entry.get('id') or entry.get('link')
                if not key or key in updated:
                    continue
                title = entry.get('title', '')
                summary = re.sub(r'<[^>]+>', ' ', entry.get('summary', ''))
                content = f'{title} {summary} {entry.get("link", "")}'
                # Record all processed entries to avoid alerting on old posts.
                updated.add(key)
                ds = discounts(content)
                if is_amazon(content) and ds and max(ds) >= MIN_DISCOUNT:
                    link = entry.get('link', '')
                    send(f'🔔 Möglicher Amazon-Deal (unbestätigt)\n{title}\nGemeldeter Rabatt: {max(ds)} %\n{link}\nBitte Preis und Händler selbst prüfen.')
                    alerts += 1
        except Exception as exc:
            print(f'Feed failed: {url}: {exc}', file=sys.stderr)
    if not successes:
        raise RuntimeError('No feed could be read. Check RSS_FEEDS and feed availability.')
    # Keep a bounded list of identifiers; no exact chronology required.
    STATE.write_text(json.dumps(sorted(updated)[-5000:], ensure_ascii=False, indent=2) + '\n')
    print(f'Checked {successes} feed(s), sent {alerts} alert(s).')


if __name__ == '__main__':
    main()
if os.getenv("TELEGRAM_TEST") == "1":
    response = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={
            "chat_id": CHAT_ID,
            "text": "✅ Dein Amazon-Preisalarm ist verbunden!"
        },
        timeout=15
    )
    response.raise_for_status()
    sys.exit(0)
