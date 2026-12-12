"""Offizielle X-API (v2): eigenen Post veröffentlichen, aktuelle Posts suchen.

Zugang aus xbot.env: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET (OAuth 1.0a,
Konto Testo Investor, Schreibrechte) und X_BEARER_TOKEN (Suche).
"""

import os

import requests
from requests_oauthlib import OAuth1

API = "https://api.x.com/2"


def _oauth() -> OAuth1:
    return OAuth1(os.environ["X_API_KEY"], os.environ["X_API_SECRET"],
                  os.environ["X_ACCESS_TOKEN"], os.environ["X_ACCESS_SECRET"])


def poste(text: str) -> str:
    """Veröffentlicht einen Post, gibt die ID zurück."""
    r = requests.post(f"{API}/tweets", json={"text": text}, auth=_oauth(), timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(f"X lehnt ab ({r.status_code}): {r.text[:300]}")
    return r.json()["data"]["id"]


def suche(abfrage: str, anzahl: int = 100) -> list[dict]:
    """Aktuelle Posts der letzten 7 Tage, mit Kennzahlen und Autor."""
    r = requests.get(f"{API}/tweets/search/recent", timeout=30,
                     headers={"Authorization": f"Bearer {os.environ['X_BEARER_TOKEN']}"},
                     params={"query": abfrage, "max_results": min(max(anzahl, 10), 100),
                             "tweet.fields": "public_metrics,created_at,lang,author_id",
                             "expansions": "author_id", "user.fields": "username,public_metrics"})
    if r.status_code >= 400:
        raise RuntimeError(f"X-Suche fehlgeschlagen ({r.status_code}): {r.text[:300]}")
    j = r.json()
    nutzer = {u["id"]: u for u in j.get("includes", {}).get("users", [])}
    for t in j.get("data", []):
        t["autor"] = nutzer.get(t["author_id"], {})
    return j.get("data", [])
