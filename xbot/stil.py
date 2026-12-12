"""Schreibstil aus dem X-Archiv ableiten.

Marc lädt sein Archiv bei X herunter (Einstellungen → Dein Konto → Archiv deiner Daten),
entpackt es nach data/x_archiv/. Gelesen wird nur data/tweets.js (eigene Posts).
Ergebnis: xbot/stil.md (Stilprofil) und xbot/beispiele.json (typische Posts als Vorlage).
"""

import json
import random
import re
from collections import Counter
from pathlib import Path

from pydantic import BaseModel

from .claude import frage
from .einstellungen import ARCHIV, BEISPIELE, STIL


def lade_tweets(archiv: Path = ARCHIV) -> list[dict]:
    datei = next(archiv.rglob("tweets.js"), None) or next(archiv.rglob("tweet.js"), None)
    if not datei:
        raise SystemExit(f"Keine tweets.js unter {archiv} – X-Archiv dort entpacken.")
    roh = datei.read_text(encoding="utf-8")
    daten = json.loads(roh[roh.index("["):])
    tweets = []
    for eintrag in daten:
        t = eintrag.get("tweet", eintrag)
        text = t.get("full_text", "")
        if text.startswith("RT @"):
            continue                      # Reposts sind nicht Marcs Stil
        tweets.append({
            "text": text,
            "likes": int(t.get("favorite_count", 0)),
            "reposts": int(t.get("retweet_count", 0)),
            "antwort": bool(t.get("in_reply_to_status_id_str")),
            "datum": t.get("created_at", ""),
        })
    return tweets


def kennzahlen(tweets: list[dict]) -> str:
    posts = [t for t in tweets if not t["antwort"]]
    antworten = [t for t in tweets if t["antwort"]]
    laengen = sorted(len(t["text"]) for t in posts) or [0]
    emojis = Counter(c for t in posts for c in t["text"] if ord(c) > 0x2500)
    tags = Counter(h.lower() for t in posts for h in re.findall(r"#\w+", t["text"]))
    return "\n".join([
        f"Eigene Posts: {len(posts)}, Antworten: {len(antworten)}",
        f"Länge Median: {laengen[len(laengen) // 2]} Zeichen",
        f"Anteil mit Emoji: {sum(any(ord(c) > 0x2500 for c in t['text']) for t in posts) / max(len(posts), 1):.0%}",
        f"Häufigste Emojis: {' '.join(e for e, _ in emojis.most_common(12))}",
        f"Häufigste Hashtags: {' '.join(h for h, _ in tags.most_common(15))}",
        f"Anteil mit Link: {sum('http' in t['text'] for t in posts) / max(len(posts), 1):.0%}",
    ])


class Stilprofil(BaseModel):
    profil_markdown: str
    beispiel_indizes: list[int]


SYSTEM = """Du analysierst den Schreibstil eines deutschsprachigen Krypto-Accounts auf X \
(Pseudonym „Testo Investor“), damit später neue Posts im selben Stil entstehen.
Beschreibe konkret und mit kurzen Originalzitaten: Tonfall, Anrede, Satzlänge, typische Wörter und \
Redewendungen, Emojis, Hashtags, Aufbau von Posts, Themen, wie Meinungen und Fragen formuliert \
sind, was nie vorkommt. Schreibe das Profil auf Deutsch als Markdown mit Überschriften, höchstens \
etwa 700 Wörter. Wähle außerdem 25 Posts (per Index) aus, die den Stil am besten zeigen – \
unterschiedliche Themen und Formen."""


def analysiere(archiv: Path = ARCHIV) -> None:
    tweets = lade_tweets(archiv)
    posts = [t for t in tweets if not t["antwort"]]
    if not posts:
        raise SystemExit("Keine eigenen Posts im Archiv gefunden.")
    # die erfolgreichsten und eine Zufallsauswahl, damit das Profil nicht nur Ausreißer sieht
    top = sorted(posts, key=lambda t: t["likes"] + 2 * t["reposts"], reverse=True)[:150]
    rest = [t for t in posts if t not in top]
    random.Random(1).shuffle(rest)
    auswahl = top + rest[:150]
    antworten = [t for t in tweets if t["antwort"]][:60]
    text = (f"# Kennzahlen\n{kennzahlen(tweets)}\n\n# Posts (Index: Likes | Text)\n"
            + "\n".join(f"[{i}] {t['likes']} | {t['text']}" for i, t in enumerate(auswahl))
            + "\n\n# Einige Antworten unter fremden Posts\n"
            + "\n".join(f"- {t['text']}" for t in antworten))
    ergebnis = frage(SYSTEM, text, Stilprofil, effort="high")
    STIL.write_text(ergebnis.profil_markdown.strip() + "\n", encoding="utf-8")
    beispiele = [auswahl[i]["text"] for i in ergebnis.beispiel_indizes if 0 <= i < len(auswahl)]
    BEISPIELE.write_text(json.dumps(beispiele, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Stilprofil → {STIL}, {len(beispiele)} Beispiele → {BEISPIELE}")
