"""Posts im Stil von Testo Investor schreiben – aus frischem Material, ohne Wiederholungen."""

import json
import re

from pydantic import BaseModel

from .claude import frage
from .einstellungen import BEISPIELE, MAX_ZEICHEN, STIL

ARTEN = [
    "Kurs-Update (ein Coin, aktuelle Zahl, kurze Einordnung)",
    "Kommentar zu einer Schlagzeile",
    "Meinung / These, gern mit Haltung",
    "Frage an die Community (lädt zum Antworten ein)",
    "Marktstimmung (Fear & Greed, Gesamtmarkt)",
    "Kurz erklärt (ein Begriff oder Mechanismus einfach erklärt)",
    "Mindset (Disziplin, Geduld, langfristig denken – Gym- und Investor-Vergleich)",
]


class Post(BaseModel):
    art: str
    text: str


class Posts(BaseModel):
    posts: list[Post]


REGELN = f"""Feste Regeln (gehen immer vor dem Stilprofil):
- Höchstens {MAX_ZEICHEN} Zeichen pro Post, keine Links, höchstens 2 Hashtags.
- Keine Anlageberatung: keine Kauf-/Verkaufsaufforderungen, keine Kursziele als Versprechen, \
keine Gewinngarantien, keine „100x“-Versprechen, keine Empfehlungen für kleine/unbekannte Coins.
- Keine Werbung, keine Airdrops, keine Gewinnspiele, keine Wallet-Adressen, keine Links.
- Zahlen nur aus dem Material; nichts erfinden. Ohne passende Zahl lieber ohne Zahl schreiben.
- Keine erfundenen Erlebnisse („ich habe heute gekauft …“), keine Personen beleidigen.
- Jeder Post anders als die letzten Posts – andere Einstiege, andere Formulierungen."""


def _stil() -> str:
    profil = STIL.read_text(encoding="utf-8") if STIL.exists() else ""
    beispiele = json.loads(BEISPIELE.read_text(encoding="utf-8")) if BEISPIELE.exists() else []
    teil = f"# Stilprofil\n{profil}"
    if beispiele:
        teil += "\n\n# Typische Posts (nur Stilvorlage, nicht kopieren)\n" + "\n".join(f"- {b}" for b in beispiele)
    return teil


def system() -> str:
    return ("Du schreibst Posts für den X-Account „Testo Investor“ (Krypto, deutsch) genau im Stil "
            "des Inhabers. Das Konto ist als automatisiert gekennzeichnet.\n\n" + _stil() + "\n\n" + REGELN)


def schreibe(anzahl: int, material: str, letzte: list[str], arten: list[str]) -> list[Post]:
    text = (f"Schreibe {anzahl} neue Posts, je einen dieser Art (in dieser Reihenfolge):\n"
            + "\n".join(f"{i + 1}. {a}" for i, a in enumerate(arten))
            + f"\n\n# Aktuelles Material\n{material or '(keine Daten – ohne Zahlen schreiben)'}"
            + "\n\n# Letzte Posts (nicht wiederholen)\n" + "\n".join(f"- {t}" for t in letzte[-40:]))
    posts = frage(system(), text, Posts).posts
    return [p for p in posts if pruefe(p.text, letzte) is None]


VERBOTEN = re.compile(r"https?://|www\.|\b(garantiert|sicherer gewinn|100x|1000x|jetzt kaufen|"
                      r"kauft jetzt|financial advice|airdrop|giveaway)\b", re.I)


def pruefe(text: str, letzte: list[str]) -> str | None:
    """Letzte Sicherung vor dem Posten. Grund als Text, wenn der Post nicht raus darf."""
    t = text.strip()
    if not t:
        return "leer"
    if len(t) > MAX_ZEICHEN:
        return f"zu lang ({len(t)})"
    if VERBOTEN.search(t):
        return "verbotene Formulierung"
    norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
    if norm(t) in {norm(x) for x in letzte}:
        return "Wiederholung"
    return None
