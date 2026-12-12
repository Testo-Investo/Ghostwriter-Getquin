"""Einstieg: python -m xbot.cli <befehl>

  tick              vom Timer alle 5 Minuten: fälligen Post schreiben und veröffentlichen,
                    ab 8 Uhr einmal täglich die Morgenmail (Bericht + Kommentar-Entwürfe)
  stil              Stilprofil aus dem X-Archiv (data/x_archiv/) erzeugen
  probe [n]         n Posts schreiben und nur anzeigen (Standard 5) – nichts wird gepostet
  plan              heutigen Plan anzeigen
  kommentare        Kommentar-Entwürfe nur anzeigen
  morgenmail        Morgenmail sofort schicken
"""

import sys
from datetime import date, datetime

from . import bericht, kommentare, plan, quellen, schreiber, stil
from .einstellungen import live

MORGENMAIL_AB = 8


def tick() -> None:
    jetzt = datetime.now()
    print(plan.tick(jetzt))
    p = plan.lade(jetzt.date())
    if not p["mail"] and jetzt.hour >= MORGENMAIL_AB:
        p["mail"] = True            # vorher merken: lieber eine Mail verpassen als zehn schicken
        plan.speichere(p)
        try:
            bericht.morgenmail(jetzt.date())
            print("Morgenmail verschickt")
        except Exception as e:
            print(f"Morgenmail fehlgeschlagen: {e}")
    fehler = [s for s in p["slots"] if s["status"] == "fehler"]
    if len(fehler) >= plan.MAX_FEHLER and not p["fehler_gemeldet"]:
        p["fehler_gemeldet"] = True
        plan.speichere(p)
        try:
            bericht.fehlermail("X hat heute mehrfach abgelehnt, Posten ist bis morgen angehalten.\n\n"
                               + "\n".join(f"{s['zeit']}: {s.get('grund', '')}" for s in fehler))
        except Exception as e:
            print(f"Fehlermail fehlgeschlagen: {e}")


def main() -> None:
    befehl = sys.argv[1] if len(sys.argv) > 1 else "tick"
    if befehl == "tick":
        tick()
    elif befehl == "stil":
        stil.analysiere()
    elif befehl == "probe":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
        arten = (schreiber.ARTEN * 10)[:n]
        for p in schreiber.schreibe(n, quellen.material(), plan.letzte_texte(), arten):
            print(f"[{p.art}] ({len(p.text)} Zeichen)\n{p.text}\n")
    elif befehl == "plan":
        p = plan.lade(date.today())
        print(f"{'LIVE' if live() else 'PROBEBETRIEB'} – {p['tag']}")
        for s in p["slots"]:
            print(f"{s['zeit']} {s['status']:<11} {s['art'][:30]:<30} {(s['text'] or '')[:80]}")
    elif befehl == "kommentare":
        for e in kommentare.entwuerfe():
            print(f"@{e['autor']}: {e['post'][:120]}\n→ {e['entwurf']}\n{e['antworten']}\n")
    elif befehl == "morgenmail":
        bericht.morgenmail(date.today())
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
