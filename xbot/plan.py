"""Tagesplan: 40 Sendezeiten über den Tag verteilt, Texte kurz vor dem Posten frisch geschrieben.

Der Timer ruft alle 5 Minuten `tick` auf. Pro Aufruf höchstens ein Post; was wegen eines
Ausfalls über 30 Minuten zu spät wäre, wird ausgelassen (keine Post-Lawine nach einer Störung).
"""

import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from . import quellen, schreiber, x_api
from .einstellungen import DATA, ENDE, POSTS_PRO_TAG, START, live

PROTOKOLL = DATA / "protokoll.jsonl"
VORLAUF = 5            # so viele Posts auf einmal schreiben (frisches Material, wenige API-Aufrufe)
ZU_SPAET = timedelta(minutes=30)
FRISCH = timedelta(minutes=90)   # ältere vorgeschriebene Texte neu schreiben (Kurse ändern sich)
MAX_FEHLER = 3         # danach heute nicht mehr posten und Marc Bescheid geben


def _datei(tag: date) -> Path:
    return DATA / f"plan-{tag.isoformat()}.json"


def _minuten(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def neuer_plan(tag: date) -> dict:
    rnd = random.Random(tag.isoformat())
    a, b = _minuten(START), _minuten(ENDE)
    schritt = (b - a) / POSTS_PRO_TAG
    zeiten = []
    for i in range(POSTS_PRO_TAG):
        m = a + schritt * (i + 0.5) + rnd.uniform(-schritt / 3, schritt / 3)
        zeiten.append(int(min(max(m, a), b)))
    arten = []
    while len(arten) < POSTS_PRO_TAG:
        runde = schreiber.ARTEN[:]
        rnd.shuffle(runde)
        arten += runde
    return {"tag": tag.isoformat(), "mail": False, "fehler_gemeldet": False,
            "slots": [{"zeit": f"{m // 60:02d}:{m % 60:02d}", "art": arten[i], "text": None,
                       "status": "offen"} for i, m in enumerate(zeiten)]}


def lade(tag: date) -> dict:
    p = _datei(tag)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    DATA.mkdir(parents=True, exist_ok=True)
    plan = neuer_plan(tag)
    speichere(plan)
    return plan


def speichere(plan: dict) -> None:
    p = _datei(date.fromisoformat(plan["tag"]))
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def letzte_texte(n: int = 60) -> list[str]:
    if not PROTOKOLL.exists():
        return []
    zeilen = PROTOKOLL.read_text(encoding="utf-8").splitlines()[-n:]
    return [json.loads(z)["text"] for z in zeilen if z.strip()]


def _protokolliere(eintrag: dict) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    with PROTOKOLL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


def _fuelle(plan: dict, ab: int, jetzt: datetime) -> None:
    """Texte für den fälligen und die nächsten offenen Slots schreiben."""
    offen = [s for s in plan["slots"][ab:] if s["status"] == "offen" and not s["text"]][:VORLAUF]
    if not offen:
        return
    geplant = [s["text"] for s in plan["slots"] if s["text"] and s["status"] == "offen"]
    posts = schreiber.schreibe(len(offen), quellen.material(), letzte_texte() + geplant,
                               [s["art"] for s in offen])
    for slot, post in zip(offen, posts):
        slot["text"] = post.text.strip()
        slot["geschrieben"] = jetzt.isoformat(timespec="minutes")


def tick(jetzt: datetime | None = None) -> str:
    jetzt = jetzt or datetime.now()
    plan = lade(jetzt.date())
    fehler = sum(s["status"] == "fehler" for s in plan["slots"])
    if fehler >= MAX_FEHLER:
        return "heute gestoppt (zu viele Fehler)"
    faellig = None
    for i, s in enumerate(plan["slots"]):
        if s["status"] != "offen":
            continue
        zeit = datetime.combine(jetzt.date(), datetime.strptime(s["zeit"], "%H:%M").time())
        if zeit > jetzt:
            break
        if jetzt - zeit > ZU_SPAET:
            s["status"] = "ausgelassen"
            continue
        faellig = i
        break
    if faellig is None:
        speichere(plan)
        return "nichts fällig"
    slot = plan["slots"][faellig]
    if slot["text"] and jetzt - datetime.fromisoformat(slot.get("geschrieben", plan["tag"])) > FRISCH:
        slot["text"] = None
    if not slot["text"]:
        _fuelle(plan, faellig, jetzt)
        speichere(plan)
    grund = schreiber.pruefe(slot["text"] or "", letzte_texte())
    if grund:
        slot.update(status="verworfen", grund=grund, text=None)
        speichere(plan)
        return f"{slot['zeit']} verworfen: {grund}"
    eintrag = {"tag": plan["tag"], "zeit": jetzt.strftime("%H:%M"), "art": slot["art"],
               "text": slot["text"], "live": live()}
    if live():
        try:
            slot["id"] = eintrag["id"] = x_api.poste(slot["text"])
            slot["status"] = "gepostet"
        except (RuntimeError, OSError) as e:
            slot.update(status="fehler", grund=str(e)[:300])
            eintrag["fehler"] = str(e)[:300]
    else:
        slot["status"] = "probe"
    _protokolliere(eintrag)
    speichere(plan)
    return f"{slot['zeit']} {slot['status']}: {slot['text']}"
