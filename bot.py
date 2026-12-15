"""Kostenloser RSS-Angebotsmelder; keine historische Amazon-Preisprüfung."""
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

import feedparser
import requests

FEEDS = ["https://de.camelcamelcamel.com/popular.xml?deal=1"]
MIN_DISCOUNT = 50
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]


def send(message):
    response = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": message, "disable_web_page_preview": True},
        timeout=20,
    )
    response.raise_for_status()
    if not response.json().get("ok"):
        raise RuntimeError("Telegram hat die Nachricht abgelehnt")


def main():
    # Einmaliges Zeitfenster pro Tag, ungefähr 09:00 Uhr deutscher Winterzeit.
    # GitHub Actions kann Läufe verzögern oder auslassen.
    now = datetime.now(timezone.utc)
    daily_status = now.hour == 8 and now.minute < 30
    checked = 0
    alerts = 0
    for url in FEEDS:
        try:
            response = requests.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0 (compatible; RSSReader/1.0)"})
            response.raise_for_status()
            feed = feedparser.parse(response.content)
            if not feed.entries:
                print(f"Keine RSS-Einträge unter {url}")
                continue
            checked += 1
            for entry in feed.entries:
                title = entry.get("title", "")
                summary = re.sub(r"<[^>]+>", " ", entry.get("summary", ""))
                content = f"{title} {summary}"
                if not re.search(r"amazon(?:\.de)?|amzn\.eu", content, re.I):
                    continue
                matches = re.findall(r"(?<!\d)(\d{1,2}|100)\s*%", content)
                if not matches or max(map(int, matches)) < MIN_DISCOUNT:
                    continue
                # Nur ganz frische Einträge, damit bei GitHub Actions ohne
                # dauerhafte Speicherung nicht dieselben Meldungen wiederholt werden.
                published = entry.get("published_parsed") or entry.get("updated_parsed")
                if not published:
                    continue
                from calendar import timegm
                age = datetime.now(timezone.utc) - datetime.fromtimestamp(timegm(published), timezone.utc)
                if not timedelta(0) <= age <= timedelta(minutes=35):
                    continue
                send(f"🔔 Möglicher Amazon-Rabatt (nicht verifiziert)\n{title}\n{entry.get('link', '')}\nBitte aktuellen Preis und Vergleichspreis prüfen.")
                alerts += 1
        except Exception as exc:
            print(f"Quelle fehlgeschlagen: {exc}", file=sys.stderr)
    print(f"RSS-Quellen mit Einträgen: {checked}; Angebotsmeldungen: {alerts}")
    if checked == 0:
        print("WARNUNG: Die RSS-Quelle liefert keine lesbaren Angebote. Die Preisüberwachung ist nicht bestätigt.")
    if daily_status:
        state = ("Quelle liefert Einträge" if checked else "Keine lesbaren Angebotsdaten – Überwachung eingeschränkt")
        send(f"📋 Amazon-Preisalarm Tagesstatus\nProgramm ausgeführt. {state}.\nAngebotsmeldungen in diesem Durchlauf: {alerts}.\nHinweis: Kein vollständiger Amazon-Preisvergleich.")


if __name__ == "__main__":
    main()


