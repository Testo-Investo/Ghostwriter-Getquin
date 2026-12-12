# Ghostwriter – Vertriebsagent für Marc Knieb

Ziel: Ein Agent, der im Namen von Marc Knieb (Vertrieb) Kunden passende Produkte
anbietet, antwortet, verhandelt und Aufträge in weclapp anlegt – plus ein
Dashboard, das jede Aktion des Agenten nachvollziehbar macht.

## Festgehaltene Entscheidungen (vom Nutzer bestätigt)

- **Datenschutz: geklärt.** Nicht erneut nachfragen.
- **Korrektur:** Marc ist **kein** Microsoft-Admin. Für die Kunden nutzt er
  **Teams mit seinem privaten Microsoft-Konto** (Teams kostenlos). Graph-Chat-APIs
  gibt es dafür nicht → Chatverlauf per Teams-Datenexport (Datei) statt API.
  Für das automatische Senden ist noch zu klären, über welchen Kanal das läuft.
- **Hauptquelle Produkte: Google Sheet „Warenbestand (automated)“**
  (ID `12iVxgJ1iw7i8h3mCTMJwocDi2J2DNOtNDaCicUZ_12Y`, Eigentümer Florian Robrecht,
  wird automatisch aktualisiert). Blatt „Warenbestand“ (~300 Artikel): Hersteller,
  Artikel, EAN, Idealo EK, ⌀ EK, Letzter/⌀ VK, Lager, Verfügbar, Bestandswert,
  Bestand pro Lager (Bergkamen, Bochum, Dortmund, Dropshipping, Hongkong,
  Langenbach, Unna), MPN, idealo_id – danach **eine Preisspalte pro Kunde**
  (~70 B2B-Händler, z. B. Bechtle, Galaxus, notebooksbilliger, AXRO).
  Weitere Blätter: Transportschaeden, Alte Artikel, Self-Order-Log (bestehendes
  Bestellportal, legt bereits Aufträge in weclapp an).
  **Marcs Regeln:** Kunde sieht Artikel + EAN (+ Angebotspreis). Intern: ⌀ EK als
  Untergrenze, „Letzter VK“ als Orientierung für den Preis. Nur „Verfügbar“ > 0
  anbieten, alles mit 0 ignorieren. Andere Spalten vorerst nicht relevant.
  **Der Kunde sieht niemals den EK.** Preis = Letzter VK; ohne letzten VK
  ⌀ EK + 10 %. Artikel mit letztem VK unter ⌀ EK werden weggelassen.
  **Alle Microsoft-Surface-Produkte werden nie angeboten.** Weitere Ausschlüsse (Marc im Chat:
  „X aus dem Angebot löschen“) als Muster in `config/ausschluss.txt` (seit 04.11.: Dreame W10,
  17.11.: Starlink Mini X Kit). Fällt ein Artikel raus, rückt ein anderer nach: das Tagesangebot
  wird auf 10 aufgefüllt (erst Neuware 7 Tage, dann nächstjüngere Lagerware).
  **Mindestmenge (Marc, 02.11.):** nur Artikel mit **mehr als 10 Stück** anbieten, außer der
  Warenwert (Menge × Angebotspreis) liegt über **5.000 €** (`stock.lohnend`). Gilt für
  Tagesangebot und Mix, nicht für Sonderangebote/Pflichtartikel (die nennt Marc selbst).
  **Stündlich aktualisiert, auch die Mengen.** Sortierung: oben stehen die neuesten
  Wareneingänge (Spalte „Letzter WE“). Diese Artikel immer genau beobachten und
  bevorzugt anbieten. **„Neu“ = Wareneingang der letzten 7 Tage** → stehen im
  Angebot immer oben. Kommt neue Ware rein (neu/aufgestockt), wird sofort ein
  Angebot mit diesen Artikeln und Mengen vorbereitet.
  Code: `agent/watch.py` (Snapshots + Änderungen), `agent/offer.py` (Angebot).
  Code: `agent/stock.py`.
  **Blatt „FTP-CONFIG“ enthält Zugangsdaten im Klartext – niemals auslesen,
  speichern, loggen oder ins Repo übernehmen.** Der Agent liest nur „Warenbestand“.
- **Zweite Tabelle „Angebote“**: Kein OneDrive, sondern ein Google Sheet
  (ID `1wlUxlXhqmIwCJMDHvqwRws-Hh1p2oruKoFRokIckLXU`, Eigentümer Robert Grüner,
  mit Marc geteilt). Ändert sich stündlich → automatischer Abruf, kein Upload.
  Viele Tabellenblätter (u. a. Robert ~17.000 Zeilen, Joel, Andy, Moe, Alex,
  Richard, Leifheit, Samsung, NeobutionLLC). Typische Spalten: Marke, Produkt,
  Artikelnr., EAN, EK, Menge, Order, Lieferzeit, Datum, Idealo-Preise, Differenz %,
  Amazon, sowie Spalten pro Vertriebler (Rafa, Mogge, Marc, Alex).
  Der Agent liest nur, schreibt nie in diese Tabelle.
- **Kunden:** Marcs Bestandskunden mit langem Chatverlauf in Teams. Teams-Datenexport
  (`messages.json`, ~82.000 Nachrichten, 107 Einzelchats) liegt lokal unter
  `data/teams_export/` – nie committen. Stilprofil: `docs/STILPROFIL.md`
  (kurz, „du“, „moin“, Angebot als Blöcke Artikel/EAN/Menge x/Preis).
  **Marcs Hauptziel: jeden Morgen pro Kunde ein frisches, kopierfertiges Angebot.**
  Gleiche Produkte für mehrere Kunden sind ausdrücklich ok. Umsetzung im Dashboard
  („Angebote für heute“): je Kunde bis 8 passende Artikel (neu zuerst), aufgefüllt
  mit neuen Wareneingängen auf 10, volle verfügbare Menge. Identische Angebote
  werden zu einer Karte mit allen Kundennamen zusammengefasst. Kundenprofile kommen
  aus `python -m agent.cli profiles` → `data/kunden.json` (als Datei ins Dashboard
  hochgeladen; nach jedem neuen Teams-Export neu erzeugen und ersetzen).
- **E-Mail-Angebote (nächster Schritt):** Marc verschickt heute Serienbriefe mit
  Outlook + Excel-Liste an Webshop-Kunden; Postfach liegt bei **IONOS**. Ersatz:
  `agent/mailer.py` – eine eigene Mail pro Empfänger (kein BCC), Vorschau zuerst,
  Testversand an Marc, dann Versand mit Pause zwischen den Mails, Abmeldeliste.
  SMTP (smtp.ionos.de:587) ist aus der Claude-Cloud-Umgebung nicht erreichbar →
  Versand vom Server oder Marcs Rechner; Zugangsdaten nur als Secret dort.
  Marcs vier Serienbrief-Listen (deutsch, englisch, englisch Messe, Dubai; 182
  Adressen) liegen als **Google-Tabellen im Drive-Ordner „Ghostwriter
  Mailinglisten“** (ID `1Wb8dHpE8gImBG9gGiCrhrp5EoQKkJ3Vq`, mit dem Dienstkonto
  `ghostwriter-leser@psyched-ray-513112-i7.iam.gserviceaccount.com` geteilt).
  Marc pflegt sie nur noch dort; `fetch-lists` holt sie vor jedem Versand nach
  `data/mailinglisten/` (nie committen). Dubai-Liste am 29.10. bereinigt:
  Namen waren gegenüber den Adressen verrutscht → nur eindeutig zuordenbare Namen
  behalten (Rest „Hi,“), hotmail.conn/gmait.com korrigiert, 4 unlesbare Adressen
  entfernt (pradotechnotogv, cfelativity, iackys, amtaroupinc); alte Fassung liegt
  als „… (ALT, fehlerhaft)“ außerhalb des Ordners. Englisch,
  wenn der Dateiname „engl“ enthält; Spalte „Produkt(e)“ = Marken/Kategorien.
  **Marcs Vorgaben:** Absender **marc@neobution.com**, Signatur folgt (→
  `config/signatur.txt` + `config/signatur_logo.png`). **5–10 Artikel pro Mail.** **Dubai-Liste in US-Dollar**
  zum EZB-Tageskurs (aufgerundet), Lieferbedingung „ex works Germany“ für alle
  englischen Listen. **Ein Angebot am Tag (Marc, 29.10.: „nicht stündlich“)** →
  `mail-neu`: Freigabe-Mail nur im Lauf um **9:30** (`ANGEBOT_UM`=9), Versand nach FREIGABE
  beim nächsten Lauf (ab 10:30); Artikel, die noch in keiner Mail standen (Merkliste
  `data/mail_state.json`); höchstens eine Mail pro Tag. **Antwort „MIX“** → neue
  Freigabe-Mail mit gemischtem Angebot aus dem ganzen Bestand, auch ältere Artikel
  (`mailer.mix_items`, je Kunde bis zur Hälfte seine Marken, Zufall fest per Seed im
  Antrag). Ohne neue Ware um 9:30 kommt automatisch ein Mix zur Freigabe.
  **Wochen-Mix (Marc, 30.10.: „einmal die Woche, auch in Zukunft“):** mittwochs (`MIX_TAG`=2)
  ist das Tagesangebot immer ein Mix aus dem ganzen Bestand. **Auch im Mix stehen neue
  Wareneingänge (7 Tage) immer oben** (neueste zuerst, höchstens `MIX_NEU_MAX`=7, Rest zufällig
  älter) – 11.11.: der Mix war rein zufällig und ließ 4 neue Artikel des Tages weg. **WhatsApp/Teams:** jede
  Freigabe-Mail enthält das Angebot zusätzlich als kopierfertigen Text (Deutsch, Englisch,
  Englisch in $), `mailer.whatsapp_text`; Marc nutzt dafür WhatsApp-Business-Broadcast-Listen.
  Kundenpreise aus den Preisspalten pro Kunde: vorerst nicht (Marc).
  **Pflichtartikel `config/pflichtartikel.json`:** Marc sagt „am Montag auf jeden Fall X rein,
  Menge/Preis“ → Eintrag mit `datum` (JJJJ-MM-TT), steht im Tagesangebot an dem Tag bei jedem
  Kunden ganz oben (auch im Mix und in den WhatsApp-Texten), Menge/Preis wie von Marc genannt;
  wird im Antrag gespeichert. 02.11.2026: Zebra ZD411d, 200 Stück, 233 €. 11.11.: Echo Show 8 weiß 125 €,
  Echo Dot Blue 35 €, Lenovo Dock 7500 Gen 2 159 €, Dock 5500 139 €. **Befehle von Hand laden
  den Warenbestand vorher frisch** (11.11.: neue Ware fehlte, weil der Stand vom Stundenlauf war).
  **Preise ändern (Marc: „X auf 34 € ändern“):** `config/preise.json` `{"ean","preis","bis"}`, gilt bis
  einschließlich `bis` (Standard: nur heute) überall statt letztem VK, nie unter EK
  (`stock._feste_preise`). 17.11.: Echo Dot Blue 34 €, Dreame X60 Pro Ultra Complete 805 €.
  **Freigabe vor jedem Versand (Marcs Wunsch):** `mail-neu` schickt zuerst eine
  Freigabe-Mail an Marc ([GW-…] im Betreff, je Liste eine Beispiel-Mail im Anhang);
  erst wenn Marc mit „FREIGABE“ antwortet (per IMAP imap.ionos.de gelesen), geht
  der Versand raus; „STOPP“ verwirft, ohne Antwort verfällt der Antrag nach 3 Tagen
  (`agent/freigabe.py`). **Unbeantwortete Freigabe vom Vortag** verfällt im 9:30-Lauf des
  nächsten Tages, damit jeder Tag sein eigenes Angebot bekommt (11.11.: Montag offen gelassen →
  Di/Mi kam nichts). **Versand genau 5 Minuten nach Marcs FREIGABE-Antwort**
  (Zeit aus dem Date-Kopf seiner Mail; bis dahin kann er noch STOPP schicken):
  Minuten-Lauf `ghostwriter-freigabe.timer` (Mo–Fr 8–17 Uhr, `deploy/run_freigabe.sh`,
  `--nur-antworten`), gegenseitig gesperrt mit dem Stundenlauf (flock /run/ghostwriter.lock).
  **Marc will Änderungen nur hier im Chat machen, nie per
  Mail-Antwort** (Tippfehler-Risiko); die Antwort bleibt nur FREIGABE/STOPP/MIX. Eine
  Freigabe gilt nur für genau den Code-Stand (git HEAD) und Bestand, den Marc gesehen
  hat; nach jedem Push wird ein offener Antrag ungültig und sofort neu verschickt
  (gleiche Art wie vorher, Mix bleibt Mix; nicht im Minuten-Lauf). Der Server
  holt Änderungen selbst (`git pull` am Anfang von `run_hourly.sh`).
  **Sonderangebote (manuell):** Marc postet im Chat, was der Einkauf schickt (z. B.
  WhatsApp). Claude schreibt daraus `config/sonderangebot.json` mit neuer `id`
  (`{"id","anlass","artikel":[{"artikel","ean","menge","preis"}]}`, Preise € netto),
  zeigt Marc die Artikel zur Kontrolle, committet und pusht. Der Server schickt
  beim nächsten Lauf (Mo–Fr 8:30–16:30) eine Freigabe-Mail [SO-…]; nach FREIGABE geht
  es an alle Listen (alle bekommen dieselben Artikel, Dubai in $). Jede `id` nur
  einmal; zählt nicht gegen „eine Mail pro Tag“ (`agent/sonder.py`, `mail-sonder`).
  Optional mit eigenen Texten (`texte.de/en`: betreff, intro, zusatz, outro – Claude
  übersetzt für die englischen Listen), Rubriken je Artikel (`gruppe`/`gruppe_en`) und
  englischen Artikelnamen (`artikel_en`), Produktbild je Artikel (`bild`: Pfad unter `config/bilder/`,
  Claude verkleinert Marcs Bild auf 440 px JPEG; in der Mail 220 px breit, in der Freigabe-Mail
  zusätzlich als Anhang für WhatsApp). Surface/Mindestmenge gelten hier nicht: was Marc
  selbst als Sonderangebot schreibt, geht so raus (02.11.: Lagerräumung inkl. Surface).
  **Geplanter Versand:** `versand_ab` (z. B. „2026-11-03T09:00“) – Freigabe-Mail sofort, nach
  FREIGABE wartet der Minuten-Lauf bis zu dieser Zeit. `ersetzt_tagesangebot: true` → an dem Tag
  kein normales Tagesangebot (Marc: „morgen erst mal keine weitere E-Mail“). Nach Marcs
  FREIGABE bis zum Versand nichts pushen (Freigabe hängt am Code-Stand). Mit `tag` statt
  `versand_ab` ersetzt ein Sonderangebot das Tagesangebot sofort (offene GW-Freigabe wird
  verworfen) – so am 04.11.: Marc wollte genau die Artikel der 9:31-Mix-Freigabe ohne W10;
  ein Mix lässt sich nach dem Neuanfordern nicht wiederherstellen (Seed überschrieben).
  **Postfach (stündlich, `postfach`, Posteingang + Spam-Ordner – Rückläufer landen oft im Spam):** Abwesenheitsnotizen → IMAP-Ordner
  „Abwesenheitsnotizen“; Rückläufer (dauerhaft, 5.x.x) → Adresse sofort aus der
  Google-Tabelle löschen (Dienstkonto braucht dafür **Bearbeiter** auf dem Listen-Ordner),
  zusätzlich gesperrt in `data/unzustellbar.txt`, Mail in Ordner „Unzustellbar“,
  Info-Mail an Marc mit den Adressen. Nach jedem Versand **Versand-Bericht** an Marc
  („… verschickt – x von y Mails raus“) – Marc muss nicht ins Server-Log (journalctl).
  **IONOS-Limit: 20 Mails pro SMTP-Verbindung** → `send_all` verbindet alle 15 Mails neu
  (am 29.10. gingen deshalb nur 75 von 184 raus). Beim Versand mit 550 abgelehnte
  Adressen werden wie Rückläufer gelöscht. Nachholen: `mail-sonder --nachholen`
  (nur an Adressen ohne „gesendet“ mit gleichem Betreff im Protokoll; Betreff enthält
  das Datum → am selben Tag nachholen). Auswertung: `versand-status [Datum]`.
  **Nie doppelt, abgebrochener Versand wird fortgesetzt (30.10.):** IONOS sperrte nach ~141
  Mails mit „451 local error in processing“ (Versandlimit), der Bericht scheiterte, der Lauf
  brach ab, ohne den Antrag abzuschließen – der nächste Lauf schickte alles erneut (IONOS
  lehnte zum Glück alles ab). Jetzt: Antrag bekommt `versand_gestartet`; Folgeläufe am
  selben Tag schicken nur an Adressen ohne „gesendet“ seit Versandbeginn und schließen
  erst ab, wenn keine vorübergehenden Fehler mehr offen sind (Code-Stand egal). Nach 5
  Ablehnungen (451) in Folge hält `send_all` an. Bericht-Fehler brechen nichts mehr ab.
  Fortsetzen nur im Stundenlauf (nie im Minuten-Lauf – sonst kam am 30.10. jede Minute ein
  Bericht), höchstens 3 Versuche, Bericht beim Fortsetzen nur, wenn etwas rausging.
  Versand-Sperre `/run/ghostwriter-versand.lock`: Timer und Befehl von Hand laufen nie
  gleichzeitig.
  **02.11.: Kunden bekamen eine Mail bis zu 10×.** Ursache: `_verbinden()` beim Neuverbinden
  (alle 15 Mails) scheiterte (IONOS-Timeout) und war ungefangen → Absturz vor „erledigt“ → der
  Minuten-Lauf startete das Sonderangebot jede Minute von vorne. Jetzt gefangen (30 s warten, dann
  Versand anhalten, Rest holt der Stundenlauf nach). Timer auf dem Server
  per `systemctl disable` aus, bis Marc wieder freigibt). Harte Sperre in `send_all`: nie dieselbe
  Mail (Betreff) zweimal am Tag an dieselbe Adresse, höchstens `MAX_PRO_TAG`=2 Mails pro Adresse
  und Tag, egal aus welchem Ablauf. Nach-Versand-Schritte (Bericht, 550er löschen) können den
  Lauf nicht mehr abbrechen; Sonderangebot merkt `versand_gestartet` vor dem Versand.
  **Sperrliste `config/sperrliste.txt`** (im Repo): Marc sagt im Chat „nie mehr anschreiben“
  → Adresse dort eintragen und pushen; nie angeschrieben, der Stundenlauf löscht sie aus
  den Google-Tabellen (Info-Mail „auf deinen Wunsch gesperrt“). Seit 30.10.: msales@mwtuae.com,
  info@betterbuys.nl (lehnten jede Mail ab). Der Drive-Connector kann keine Zeilen löschen.
  **Neue Kontakte am selben Tag:** ist das Sonderangebot heute schon raus, schickt jeder
  weitere `mail-sonder`-Lauf es automatisch an neu eingetragene Kontakte nach. Die
  mail-Befehle holen die Listen vorher selbst frisch aus Drive (auch von Hand gestartet).
  Gleiche Adresse mehrfach in den Listen → nur eine Mail.
  **Mengen ab 1.000 Stück als „1.000+“** (Mail, Dashboard,
  Teams-Entwurf). Deutsch: „Preise netto, innerhalb Deutschlands frei Haus“,
  Ausland/Englisch: „Prices net, ex works Germany“.
- **Auftragssoftware:** weclapp (REST-API mit API-Token).
- **Betrieb:** Keine VM auf Marcs PC. **Server: Hetzner Cloud CPX02, Nürnberg,
  Ubuntu 26.04, IPv4 2.31.88.120, Name „ghostwriter“** (Marc loggt sich per
  PowerShell `ssh root@2.31.88.120` ein; die Browser-Konsole kann nicht einfügen).
  Code unter `/opt/ghostwriter` (Clone dieses Repos), Einrichtung mit
  `deploy/install.sh` (fragt IONOS-Passwort unsichtbar ab → `.env`, chmod 600),
  stündlicher Lauf per systemd-Timer `ghostwriter.timer` (**Mo–Fr 8:30–16:30**, Marc: „8:30–17 Uhr reicht“,
  Wochenende nichts; Zeitplan in `deploy/ghostwriter.timer`, der Server übernimmt ihn selbst;
  `deploy/run_hourly.sh`: fetch-stock, fetch-lists, postfach, mail-sonder, mail-neu). Google-Zugang auf dem
  Server über Dienstkonto, Schlüssel in `config/secrets/google.json` (nie committen).
- **Zugangsdaten:** Niemals Passwörter im Chat oder im Repo. Azure-App +
  OAuth (Device-Code-Login) für Graph, API-Token für weclapp, alles in `.env`.

## Phasen

0. Fundament: Azure-App-Registrierung, Repo, Server
1. **Lesen & Lernen (aktuell):** Produktkatalog laden, Teams-Chats exportieren,
   Stilprofil und Kundenprofile ableiten – es wird nichts gesendet.
2. Senden mit Freigabe über das Dashboard
3. Teilautonomie innerhalb fester Regeln (Rabattgrenzen, Auftragswert)
4. Weitere Kanäle: Outlook-E-Mail, WhatsApp Business API

## Offene Punkte an Marc

- Welche der ~70 Händler im Warenbestand sind Marcs Kunden in Teams?
- Rolle der Tabelle „Angebote“ neben dem Warenbestand?
- Bestellportal/Self-Order von Florian für Aufträge mitnutzen statt eigener weclapp-Anbindung?
- Dauerzugriff aufs Google Sheet für den Server: Google-Dienstkonto (nur Lesen)
- Kanal für das automatische Senden: Firmen-Teams (über IT), E-Mail oder WhatsApp Business?
- Hat die Firma Microsoft 365 mit IT-Admin?
- Verhandlungsregeln: max. Rabatt beim Verhandeln, Freigabegrenze in €
- Angebotsfrequenz pro Kunde
- KI-Hinweis in Nachrichten vs. Freigabe jeder Nachricht (EU AI Act Art. 50)

## Struktur

- `agent/graph.py` – Microsoft-Graph-Client (MSAL, Token-Cache)
- `agent/catalog.py` – Produktliste laden (lokale Datei oder Freigabelink; Google Sheet folgt)
- `agent/teams_export.py` – Teams-Chatverläufe lokal nach `data/` exportieren
- `agent/stock.py` – Warenbestand parsen und filtern (Verfügbar > 0)
- `agent/watch.py` – stündliche Snapshots, Änderungen (neu, aufgestockt, geht weg, Preis), neue Wareneingänge
- `agent/offer.py` – Angebot bauen (neue Wareneingänge oben) und Sofort-Angebot bei neuer Ware
- `dashboard/cockpit.html` – Seite des Dashboards „Ghostwriter Vertriebs-Cockpit“
  (https://claude.ai/artifact/8RveMqVctyypA3NCDRyHdQ, liest den Warenbestand live über
  Google Drive; die Regeln stehen dort als Berechnung). Bei Regeländerungen beide anpassen.
- `agent/teams_file.py` – Teams-Datenexport (privates Teams) einlesen, Namen auflösen
- `agent/profiles.py` – Kundenprofile (Marken, EANs) und passende Artikel, Angebotsentwurf in Marcs Format
- `agent/mailer.py` – Angebots-Serienmail über IONOS (Vorschau, Test, Versand, Protokoll)
- `agent/freigabe.py` – Freigabe per Antwort-Mail (Antrag an Marc, IMAP-Prüfung der Antwort)
- `agent/sonder.py` – Sonderangebot aus `config/sonderangebot.json` (aus dem Chat)
- `agent/postfach.py` – Abwesenheitsnotizen wegsortieren, Rückläufer aus den Listen löschen
- `agent/cli.py` – Einstieg: `python -m agent.cli <befehl>`
- Freigaben hängen nur am Stand von `agent/` und `config/` (`freigabe.code_version`).
  (Preiswache für hsnstore.de am 12.11. auf Marcs Wunsch wieder gelöscht: Cloudflare sperrt den Server.)
- `data/` – lokale Exporte, nie committen (enthält Kundendaten)
- `xbot/` – **Testo Investor (X, Krypto, Pseudonym), 12.12.2026:** Marc will 40 Posts/Tag
  vollautomatisch, getrennt vom Vertrieb (eigener Timer `deploy/xbot.timer` alle 5 Min. 7–23 Uhr,
  Schlüssel in `xbot.env`, Einrichtung `deploy/install_xbot.sh`, Anleitung `xbot/README.md`).
  **800 automatische Kommentare/Tag unter fremden Posts abgelehnt** (X verbietet automatische
  Antworten, Sperr-/Monetarisierungsrisiko; auch kein „menschlich wirkender“ Browser-Bot) –
  stattdessen Morgenmail mit Kommentar-Entwürfen + Link „Antwort in X öffnen“, Marc schickt selbst ab.
  Konto muss bei X als automatisiert gekennzeichnet sein. Keine Anlageberatung/Kaufaufrufe in Posts.
  Startet im Probebetrieb (`XBOT_LIVE=0`). Stil aus Marcs X-Archiv (`xbot.cli stil`) – Archiv steht noch aus.
