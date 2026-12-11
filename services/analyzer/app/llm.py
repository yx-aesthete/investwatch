"""Druga opinia modelu językowego (Ollama, model open source) dla listy kontrolnej.

Zasada: model może tylko dołożyć dowód naruszenia. Jego cytat jest sprawdzany w treści;
cytat, którego nie ma w materiale, jest odrzucany razem z opinią (ADR-003).
"""
from __future__ import annotations

import json
import logging
import os

import httpx

from .checklist import NIE_DOTYCZY, NIESPELNIONY, SPELNIONY
from .evidence import quote_in_text

log = logging.getLogger("analyzer.llm")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:4b")
TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "90"))
MAX_CHARS = 6000

PROMPT = """Jesteś analitykiem nadzoru rynku finansowego (KNF). Oceń materiał marketingowy względem KAŻDEGO wymogu z listy.
Dla każdego wymogu podaj jego id (np. M2-03), status "spełniony", "niespełniony" albo "nie dotyczy"
oraz "quote": krótki DOSŁOWNY fragment materiału (skopiowany znak w znak), który uzasadnia ocenę, albo "" gdy brak.
Zwróć dokładnie tyle pozycji, ile jest wymogów.

WYMOGI:
{requirements}

MATERIAŁ:
\"\"\"{text}\"\"\"
"""


def enabled() -> bool:
    return bool(OLLAMA_URL)


def _schema(ids: list[str]) -> dict:
    """Wymuszony kształt odpowiedzi (structured outputs w Ollamie)."""
    item = {
        "type": "object",
        "properties": {
            "id": {"type": "string", "enum": ids},
            "status": {"type": "string", "enum": [SPELNIONY, NIESPELNIONY, NIE_DOTYCZY]},
            "quote": {"type": "string"},
        },
        "required": ["id", "status", "quote"],
    }
    return {"type": "object", "properties": {"items": {"type": "array", "items": item}}, "required": ["items"]}


def _ask(text: str, checklist: list[dict]) -> list[dict]:
    reqs = "\n".join(f"- {c['id']}: {c['name']}" for c in checklist)
    body = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": PROMPT.format(requirements=reqs, text=text[:MAX_CHARS])}],
        "format": _schema([c["id"] for c in checklist]),
        "stream": False,
        "options": {"temperature": 0},
    }
    resp = httpx.post(f"{OLLAMA_URL}/api/chat", json=body, timeout=httpx.Timeout(TIMEOUT, connect=3.0))  # brak Ollamy: szybki powrót do reguł
    resp.raise_for_status()
    content = resp.json()["message"]["content"]
    items = json.loads(content).get("items", [])
    return [i for i in items if isinstance(i, dict) and "id" in i]


def review(text: str, checklist: list[dict]) -> tuple[list[dict], dict]:
    """Zwraca listę kontrolną uzupełnioną o opinię modelu i podsumowanie (ile cytatów odrzucono)."""
    summary = {"model": OLLAMA_MODEL, "used": False, "escalated": 0, "rejected_quotes": 0, "error": None}
    if not enabled():
        return checklist, summary
    try:
        opinions = {i["id"]: i for i in _ask(text, checklist)}
    except (httpx.HTTPError, json.JSONDecodeError, KeyError, ValueError) as exc:
        log.warning("model niedostępny: %s", exc)
        return checklist, {**summary, "error": type(exc).__name__}

    out = []
    for item in checklist:
        op = opinions.get(item["id"])
        if not op or op.get("status") not in (SPELNIONY, NIESPELNIONY, NIE_DOTYCZY):
            out.append(item)
            continue
        quote = str(op.get("quote") or "").strip()
        verified = bool(quote) and quote_in_text(quote, text)
        if quote and not verified:
            summary["rejected_quotes"] += 1
        model_view = {"status": op["status"], "quote": quote if verified else None, "quote_rejected": bool(quote) and not verified}
        if item["status"] == SPELNIONY and op["status"] == NIESPELNIONY and verified:
            summary["escalated"] += 1
            out.append({**item, "status": NIESPELNIONY, "quote": quote, "source": "model",
                        "reason": "Model wskazał naruszenie, cytat potwierdzony w treści.", "model": model_view})
        else:
            out.append({**item, "model": model_view})
    return out, {**summary, "used": True}
