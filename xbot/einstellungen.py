"""Pfade und Einstellungen. Zugangsdaten kommen nur aus .env / xbot.env auf dem Server."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
load_dotenv("xbot.env")

DATA = Path("data/xbot")                  # Tagespläne, Protokoll, X-Archiv (nie committen)
ARCHIV = Path("data/x_archiv")            # entpacktes X-Archiv (data/tweets.js)
STIL = Path("xbot/stil.md")               # Stilprofil (aus dem Archiv erzeugt)
BEISPIELE = Path("xbot/beispiele.json")   # typische eigene Posts als Vorlage

MODELL = os.getenv("XBOT_MODELL", "claude-opus-5-5")
POSTS_PRO_TAG = int(os.getenv("XBOT_POSTS_PRO_TAG", "40"))
START = os.getenv("XBOT_START", "07:00")  # erster Post frühestens
ENDE = os.getenv("XBOT_ENDE", "23:00")    # letzter Post spätestens
ENTWURF_ANZAHL = int(os.getenv("XBOT_KOMMENTAR_ENTWUERFE", "25"))
MAX_ZEICHEN = 280

# Nur wenn XBOT_LIVE=1 wird wirklich gepostet; sonst Probebetrieb (Texte nur ins Protokoll/Bericht).
def live() -> bool:
    return os.getenv("XBOT_LIVE", "0") == "1"


def bericht_an() -> str:
    return os.getenv("XBOT_MAIL_AN") or os.getenv("FREIGABE_AN") or os.environ["MAIL_FROM"]
