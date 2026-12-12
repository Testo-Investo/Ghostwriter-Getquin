"""Frisches Material für die Posts: Kurse, Marktstimmung, Schlagzeilen.

Alles öffentlich und ohne Schlüssel. Fällt eine Quelle aus, geht es mit den anderen weiter.
"""

import html
import re
import xml.etree.ElementTree as ET

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; xbot/1.0)"}
COINS = "bitcoin,ethereum,solana,ripple,binancecoin,cardano,dogecoin"
FEEDS = [
    "https://www.btc-echo.de/feed/",
    "https://cointelegraph.com/rss",
    "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "https://decrypt.co/feed",
]


def kurse() -> str:
    r = requests.get("https://api.coingecko.com/api/v3/coins/markets", headers=UA, timeout=20,
                     params={"vs_currency": "eur", "ids": COINS,
                             "price_change_percentage": "24h,7d"})
    r.raise_for_status()
    zeilen = []
    for c in r.json():
        d24 = c.get("price_change_percentage_24h_in_currency") or 0
        d7 = c.get("price_change_percentage_7d_in_currency") or 0
        zeilen.append(f"{c['symbol'].upper()}: {c['current_price']:,.2f} € "
                      f"(24h {d24:+.1f} %, 7 Tage {d7:+.1f} %)")
    return "\n".join(zeilen)


def stimmung() -> str:
    r = requests.get("https://api.alternative.me/fng/", headers=UA, timeout=20)
    r.raise_for_status()
    d = r.json()["data"][0]
    return f"Fear & Greed Index: {d['value']} ({d['value_classification']})"


def _text(s: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def schlagzeilen(je_feed: int = 6) -> str:
    zeilen = []
    for url in FEEDS:
        try:
            r = requests.get(url, headers=UA, timeout=20)
            r.raise_for_status()
            for item in list(ET.fromstring(r.content).iter("item"))[:je_feed]:
                titel = _text(item.findtext("title"))
                kurz = _text(item.findtext("description"))[:220]
                zeilen.append(f"- {titel} – {kurz}")
        except (requests.RequestException, ET.ParseError) as e:
            print(f"Feed {url} nicht erreichbar: {e}")
    return "\n".join(zeilen)


def material() -> str:
    teile = []
    for name, f in (("Kurse", kurse), ("Marktstimmung", stimmung), ("Schlagzeilen", schlagzeilen)):
        try:
            teile.append(f"## {name}\n{f()}")
        except (requests.RequestException, KeyError, ValueError) as e:
            print(f"{name} nicht verfügbar: {e}")
    return "\n\n".join(teile)
