"""Cytat jako dowód: werdykt bez cytatu obecnego w treści jest odrzucany."""
from __future__ import annotations

import re


def _canon(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def quote_in_text(quote: str, text: str) -> bool:
    """Czy cytat (po ujednoliceniu spacji i wielkości liter) występuje dosłownie w treści."""
    q = _canon(quote)
    return bool(q) and q in _canon(text)


def locate(quote: str, text: str) -> tuple[int, int] | None:
    """Pozycja cytatu w treści (do podświetlenia w dashboardzie)."""
    idx = text.lower().find(quote.lower())
    if idx < 0:
        return None
    return idx, idx + len(quote)
