# Testo Investor – automatische Krypto-Posts auf X

Läuft auf dem Ghostwriter-Server, aber getrennt vom Angebotsversand (eigener Timer, eigene Sperre,
eigene Schlüssel in `xbot.env`). Freigaben des Ghostwriters hängen nur an `agent/` und `config/` –
Änderungen hier machen keine Freigabe ungültig.

## Was passiert

- **40 Posts pro Tag**, 7–23 Uhr verteilt (leicht zufällige Zeiten). Texte werden kurz vorher
  von Claude geschrieben – mit aktuellen Kursen (CoinGecko), Fear & Greed Index und Schlagzeilen
  (BTC-ECHO, Cointelegraph, CoinDesk, Decrypt), im Stil aus `xbot/stil.md`.
- Mischung: Kurs-Update, Schlagzeilen-Kommentar, Meinung, Frage an die Community, Marktstimmung,
  Kurz erklärt, Mindset.
- Sicherungen: höchstens 280 Zeichen, keine Links, keine Kaufaufforderungen/Gewinnversprechen,
  keine Wiederholungen. Nach 3 Ablehnungen durch X am Tag: Stopp bis morgen + Mail an Marc.
  Nach einem Ausfall werden verpasste Posts ausgelassen, nicht nachgeholt.
- **Morgenmail ab 8 Uhr:** was gestern gepostet wurde + bis zu 25 Kommentar-Entwürfe zu
  passenden fremden Posts. Jeder Entwurf hat einen Knopf „Antwort in X öffnen“ (Antwort ist
  vorausgefüllt) – Marc schickt ab, was er will. **Kommentare werden nie automatisch gepostet**
  (X verbietet automatische Antworten unter fremden Posts; Risiko Sperre + Verlust der Monetarisierung).

## Einrichtung

1. **X-Konto:** Profil → Einstellungen → „Dein Konto“ → Kontoinformationen → **Automatisierung**:
   als automatisiertes Konto kennzeichnen (Pflicht bei X für Bot-Posts).
2. **X-Entwicklerzugang:** developer.x.com mit dem Testo-Investor-Konto, App anlegen,
   Berechtigung **Read and write**, dann Consumer Keys, Access Token + Secret und Bearer Token
   erzeugen. Die API ist kostenpflichtig (aktuellen Tarif dort prüfen).
3. **Anthropic-Schlüssel:** console.anthropic.com → API Keys.
4. Auf dem Server: `bash /opt/ghostwriter/deploy/install_xbot.sh` (fragt die Schlüssel
   unsichtbar ab). Startet im **Probebetrieb**.
5. **Stil:** X-Archiv herunterladen (Einstellungen → Dein Konto → Archiv deiner Daten),
   entpacken nach `/opt/ghostwriter/data/x_archiv/`, dann `.venv/bin/python -m xbot.cli stil`.
   Ergebnis `xbot/stil.md` + `xbot/beispiele.json` (danach ins Repo übernehmen).
6. Ein, zwei Tage Probebetrieb ansehen (Morgenmail), dann live:
   `sed -i 's/^XBOT_LIVE=0/XBOT_LIVE=1/' /opt/ghostwriter/xbot.env`

## Befehle (`.venv/bin/python -m xbot.cli …`)

`probe 5` Posts nur anzeigen · `plan` heutiger Plan · `kommentare` Entwürfe anzeigen ·
`morgenmail` sofort schicken · `stil` Stilprofil erzeugen · `tick` (Timer)

Einstellungen in `xbot.env`: `XBOT_POSTS_PRO_TAG`, `XBOT_START`, `XBOT_ENDE`,
`XBOT_KOMMENTAR_ENTWUERFE`, `XBOT_SUCHE` (X-Suchanfrage), `XBOT_MAIL_AN`, `XBOT_MODELL`.
