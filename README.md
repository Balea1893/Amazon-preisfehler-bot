# Amazon Preisalarm (kostenlose Basisversion)

Prüft regelmäßig einen öffentlichen RSS-Angebotsfeed und meldet **als Amazon-Angebote gekennzeichnete** Einträge mit einem **im Feed genannten Rabatt von mindestens 50 %** per Telegram. **Keine Amazon-Vollüberwachung, keine historische Preisprüfung und keine verifizierten Preisfehler.** Die standardmäßig eingetragene RSS-URL ist ein Beispiel und konnte nicht live auf Erreichbarkeit geprüft werden. Falls sie nicht funktioniert, muss `RSS_FEEDS` auf einen gültigen öffentlichen RSS-Feed geändert werden.

## Einrichtung mit Android und GitHub

1. ZIP entpacken und den **Inhalt des Ordners** in das öffentliche GitHub-Repository hochladen. Achte darauf, dass `.github/workflows/preisalarm.yml` mit hochgeladen wird. Am Handy ggf. GitHub im Browser als Desktopwebsite öffnen.
2. GitHub-Repository → **Settings → Secrets and variables → Actions → New repository secret**.
3. Secret `TELEGRAM_BOT_TOKEN` anlegen und den **privaten Token aus BotFather** als Wert eingeben. Niemals im Chat oder in Dateien teilen.
4. Secret `TELEGRAM_CHAT_ID` anlegen und die eigene numerische Telegram-Chat-ID als Wert eingeben.
5. Den eigenen Telegram-Bot in Telegram öffnen und `/start` senden.
6. GitHub-Repository → **Actions → Amazon Preisalarm → Run workflow** für einen manuellen Test. Unter dem Lauf die Logs prüfen.
7. Anschließend wird die Aktion ungefähr alle 30 Minuten geplant. GitHub kann geplante Läufe verzögern oder deaktivieren. Es gibt keine Echtzeitgarantie.

**Achtung:** Beim ersten Lauf werden auch bestehende Feed-Einträge geprüft. Es kann mehrere Alarme geben. Falls der Feed keine Einträge liefert, schlägt der Lauf mit einer Fehlermeldung fehl. Das ist kein Telegram-Fehler.

## Technische Grenzen

- Die RSS-Quelle ist nicht Amazon selbst; Rabattprozente stammen aus Angebotsmeldungen und können falsch sein.
- Nur im Feed sichtbare Produkte werden geprüft, nicht sämtliche Amazon-Kategorien oder der gesamte Katalog.
- Standard-Feed: `https://www.mydealz.de/rss/search?q=amazon` (unverifiziert). Anpassbar über Umgebungsvariable `RSS_FEEDS` mit kommagetrennten RSS-URLs.
- Keine Garantie, dass GitHub Actions kostenlos bleibt oder der Feed dauerhaft verfügbar ist. Öffentliche Repositories haben derzeit grundsätzlich kostenlose Standard-Runner, vorbehaltlich Plattformregeln.
- Doppelte Meldungen werden über `seen.json` vermieden. Bei parallel veränderten Repository-Dateien kann der automatische Push fehlschlagen.
