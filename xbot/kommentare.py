"""Kommentar-Entwürfe für Marc: passende fremde Posts + Antwortvorschlag im eigenen Stil.

Es wird nichts automatisch kommentiert. Marc bekommt pro Entwurf einen Link, der X mit
vorausgefüllter Antwort öffnet – prüfen, abschicken oder einfach liegen lassen.
"""

import os
from urllib.parse import urlencode

from pydantic import BaseModel

from . import schreiber, x_api
from .claude import frage
from .einstellungen import ENTWURF_ANZAHL

ABFRAGE = os.getenv("XBOT_SUCHE",
                    "(bitcoin OR btc OR krypto OR ethereum OR altcoins OR kryptowährung) "
                    "lang:de -is:retweet -is:reply")
MIN_FOLLOWER = 1000


class Entwurf(BaseModel):
    index: int
    antwort: str


class Entwuerfe(BaseModel):
    entwuerfe: list[Entwurf]


def antwort_link(tweet_id: str, text: str) -> str:
    return "https://x.com/intent/post?" + urlencode({"in_reply_to": tweet_id, "text": text})


def entwuerfe() -> list[dict]:
    treffer = [t for t in x_api.suche(ABFRAGE, 100)
               if t["autor"].get("public_metrics", {}).get("followers_count", 0) >= MIN_FOLLOWER]
    m = lambda t: t["public_metrics"]
    treffer.sort(key=lambda t: m(t)["like_count"] + 3 * m(t)["reply_count"] + 2 * m(t)["retweet_count"],
                 reverse=True)
    auswahl = treffer[:ENTWURF_ANZAHL + 10]
    if not auswahl:
        return []
    text = (f"Schreibe für bis zu {ENTWURF_ANZAHL} dieser Posts eine Antwort von Testo Investor. "
            "Nur wo eine Antwort etwas beiträgt (Einordnung, Gegenposition, Erfahrung als Haltung, "
            "kluge Frage) – keine Floskeln, keine Eigenwerbung, nicht „Folg mir“. Höchstens 200 Zeichen.\n\n"
            + "\n".join(f"[{i}] @{t['autor'].get('username', '?')}: {t['text']}" for i, t in enumerate(auswahl)))
    ergebnis = frage(schreiber.system(), text, Entwuerfe)
    liste = []
    for e in ergebnis.entwuerfe:
        if not 0 <= e.index < len(auswahl) or schreiber.pruefe(e.antwort, []):
            continue
        t = auswahl[e.index]
        liste.append({"autor": t["autor"].get("username", "?"), "post": t["text"],
                      "url": f"https://x.com/i/web/status/{t['id']}",
                      "entwurf": e.antwort, "antworten": antwort_link(t["id"], e.antwort)})
    return liste[:ENTWURF_ANZAHL]
