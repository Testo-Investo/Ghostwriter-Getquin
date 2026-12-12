"""Claude-Aufruf mit strukturierter Antwort (Pydantic) und Fallback bei Ablehnung."""

from typing import TypeVar

import anthropic
from pydantic import BaseModel

from .einstellungen import MODELL

T = TypeVar("T", bound=BaseModel)
_client: anthropic.Anthropic | None = None


def _c() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()   # ANTHROPIC_API_KEY aus xbot.env
    return _client


def frage(system: str, text: str, format: type[T], effort: str = "medium",
          max_tokens: int = 16000) -> T:
    """Eine Anfrage, Antwort als validiertes Pydantic-Objekt. Fehler gehen an den Aufrufer."""
    antwort = _c().beta.messages.parse(
        model=MODELL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": text}],
        output_format=format,
        output_config={"effort": effort},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if antwort.stop_reason == "refusal":
        raise RuntimeError(f"Claude hat abgelehnt (request {antwort._request_id})")
    if antwort.stop_reason == "max_tokens" or antwort.parsed_output is None:
        raise RuntimeError(f"Antwort unvollständig ({antwort.stop_reason}, request {antwort._request_id})")
    return antwort.parsed_output
