"""Pobieranie z rotacją User-Agent i proxy (lista w PROXIES w .env)."""
from __future__ import annotations

import itertools
import logging
import os
import random
import time

import httpx

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36",
]
log = logging.getLogger("collector.fetch")
_PROXIES = [p.strip() for p in os.environ.get("PROXIES", "").split(",") if p.strip()]
_proxy_cycle = itertools.cycle(_PROXIES) if _PROXIES else None


def next_headers() -> dict:
    return {"User-Agent": random.choice(USER_AGENTS), "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.5"}


def next_proxy() -> str | None:
    return next(_proxy_cycle) if _proxy_cycle else None


RETRY_DELAYS = (2.0, 5.0)          # odstępy przed 2. i 3. próbą
DEADLINE_S = 60.0                  # łączny budżet czasu pobrania (zadanie w kolejce ma limit 180 s)
RETRY_STATUS = {429, 500, 502, 503, 504}


def _attempt(url: str, timeout: float, transport: httpx.BaseTransport | None) -> httpx.Response:
    proxy = None if transport else next_proxy()
    with httpx.Client(proxy=proxy, headers=next_headers(), timeout=timeout, follow_redirects=True,
                      transport=transport) as client:
        return client.get(url)


def fetch(url: str, timeout: float = 20.0, transport: httpx.BaseTransport | None = None,
          sleep=time.sleep) -> httpx.Response:
    """Pobiera stronę; błędy przejściowe (połączenie, 429, 5xx) ponawia z nowym User-Agentem i kolejnym proxy."""
    deadline = time.monotonic() + DEADLINE_S
    for attempt, delay in enumerate((*RETRY_DELAYS, None), start=1):
        left = deadline - time.monotonic()
        if left <= 1:
            raise httpx.TimeoutException(f"przekroczony łączny czas pobierania {DEADLINE_S:.0f} s")
        if delay is not None and left - min(timeout, left) < delay:
            delay = None  # na kolejną próbę nie starczy czasu: ta jest ostatnia
        try:
            resp = _attempt(url, min(timeout, left), transport)
        except httpx.TransportError as exc:
            if delay is None:
                raise
            log.warning("próba %d nieudana url=%s: %s; ponawiam za %.0f s", attempt, url, exc, delay)
            sleep(delay)
            continue
        if resp.status_code in RETRY_STATUS and delay is not None:
            log.warning("próba %d: HTTP %d url=%s; ponawiam za %.0f s", attempt, resp.status_code, url, delay)
            sleep(delay)
            continue
        resp.raise_for_status()  # 4xx: błąd trwały, bez ponawiania
        return resp
    raise RuntimeError("nieosiągalne")  # pętla zawsze kończy się zwrotem albo wyjątkiem
