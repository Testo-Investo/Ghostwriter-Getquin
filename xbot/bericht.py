"""Eine Mail am Morgen: was gestern gepostet wurde + Kommentar-Entwürfe für heute."""

import html
import json
import os
from datetime import date, timedelta
from email.message import EmailMessage
from email.utils import formataddr

from . import kommentare, plan
from .einstellungen import bericht_an, live


def _gestern(tag: date) -> tuple[str, str]:
    p = plan._datei(tag)
    if not p.exists():
        return "Gestern lief noch nichts.", ""
    slots = json.loads(p.read_text(encoding="utf-8"))["slots"]
    zahl = lambda st: sum(s["status"] == st for s in slots)
    kopf = (f"Gestern ({tag:%d.%m.}): {zahl('gepostet')} gepostet, {zahl('probe')} im Probebetrieb, "
            f"{zahl('ausgelassen')} ausgelassen, {zahl('verworfen')} verworfen, {zahl('fehler')} Fehler.")
    zeilen = []
    for s in slots:
        if s["status"] in ("gepostet", "probe"):
            link = f' <a href="https://x.com/i/web/status/{s["id"]}">ansehen</a>' if s.get("id") else ""
            zeilen.append(f"<li><b>{s['zeit']}</b> {html.escape(s['text'] or '')}{link}</li>")
        elif s["status"] == "fehler":
            zeilen.append(f"<li><b>{s['zeit']}</b> Fehler: {html.escape(s.get('grund', ''))}</li>")
    return kopf, "<ol>" + "".join(zeilen) + "</ol>"


def _entwuerfe_html(liste: list[dict]) -> str:
    if not liste:
        return "<p>Heute keine passenden Posts gefunden.</p>"
    teile = []
    for e in liste:
        teile.append(
            f'<div style="border:1px solid #ddd;border-radius:6px;padding:10px;margin:10px 0">'
            f'<div style="color:#666;font-size:13px">@{html.escape(e["autor"])}: '
            f'{html.escape(e["post"][:300])} <a href="{e["url"]}">Post</a></div>'
            f'<div style="margin:8px 0"><b>{html.escape(e["entwurf"])}</b></div>'
            f'<a href="{html.escape(e["antworten"])}" style="background:#111;color:#fff;padding:6px 12px;'
            f'border-radius:14px;text-decoration:none">Antwort in X öffnen</a></div>')
    return "".join(teile)


def morgenmail(heute: date) -> None:
    from agent.mailer import send_raw   # IONOS-Versand wie beim Ghostwriter
    kopf, liste = _gestern(heute - timedelta(days=1))
    try:
        entwuerfe = kommentare.entwuerfe() if os.getenv("X_BEARER_TOKEN") else []
        hinweis = "" if os.getenv("X_BEARER_TOKEN") else "<p>(Kommentar-Entwürfe: X-Suchzugang fehlt noch.)</p>"
    except Exception as e:  # Entwürfe sind Zusatz – der Bericht kommt trotzdem
        entwuerfe, hinweis = [], f"<p>Kommentar-Entwürfe heute nicht möglich: {html.escape(str(e)[:200])}</p>"
    modus = "" if live() else "<p><b>Probebetrieb:</b> nichts wurde wirklich gepostet.</p>"
    msg = EmailMessage()
    msg["Subject"] = f"Testo Investor {heute:%d.%m.}: Bericht + {len(entwuerfe)} Kommentar-Entwürfe"
    msg["From"] = formataddr(("Testo Investor Bot", os.environ["MAIL_FROM"]))
    msg["To"] = bericht_an()
    msg.set_content(kopf + "\n\nDie Entwürfe stehen in der HTML-Ansicht der Mail.")
    msg.add_alternative(
        f"<html><body style='font-family:Arial,sans-serif'>{modus}<h3>{html.escape(kopf)}</h3>{liste}"
        f"<h3>Kommentar-Entwürfe für heute</h3><p>Klick öffnet X mit fertiger Antwort – "
        f"prüfen und abschicken, oder liegen lassen.</p>{hinweis}{_entwuerfe_html(entwuerfe)}"
        f"</body></html>", subtype="html")
    send_raw(msg)


def fehlermail(text: str) -> None:
    from agent.mailer import send_raw
    msg = EmailMessage()
    msg["Subject"] = "Testo Investor: Posten heute angehalten"
    msg["From"] = formataddr(("Testo Investor Bot", os.environ["MAIL_FROM"]))
    msg["To"] = bericht_an()
    msg.set_content(text)
    send_raw(msg)
