"""Zadania kolejki RQ: pobierz -> wyodrębnij -> zapisz obiekt -> analizuj -> zapisz rekord."""
from __future__ import annotations

import hashlib
import logging
import os
from pathlib import Path

import httpx

import re

from extract import extract, platform_wall, social_signals, youtube_details
from fetch import fetch

log = logging.getLogger("collector")
ANALYZER_URL = os.environ.get("ANALYZER_URL", "http://analyzer:8001")
API_URL = os.environ.get("API_URL", "http://api:8000")
OBJECTS_DIR = Path(os.environ.get("OBJECTS_DIR", "/objects"))


def store_object(html: str) -> str:
    """Magazyn treści: surowy HTML pod kluczem SHA-256 (wolumen; interfejs jak object storage)."""
    key = hashlib.sha256(html.encode("utf-8")).hexdigest() + ".html"
    path = OBJECTS_DIR / key[:2] / key
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(html, encoding="utf-8")
    return f"{key[:2]}/{key}"


def _links(text: str) -> list[str]:
    """Adresy z tekstu opisu, bez końcowej interpunkcji („…/start).”)."""
    return [u.rstrip(".,;:!?)]}»”") for u in re.findall(r"https?://[^\s<>\"']+", text)]


class ContentUnavailable(Exception):
    """Strona nie zawiera treści do analizy (np. ściana logowania platformy)."""


def collect(url: str, source: str = "www") -> dict:
    resp = fetch(url)
    doc = extract(resp.text, str(resp.url))
    wall = platform_wall(resp.text, str(resp.url))
    if wall:
        log.warning("pominięto url=%s: %s", url, wall)
        raise ContentUnavailable(wall)
    object_key = store_object(resp.text)
    video = youtube_details(resp.text, str(resp.url))
    if video:  # opis filmu zamiast pustej strony odtwarzacza
        doc = {**doc, "author": doc["author"] or video["channel"], "title": video["title"] or doc["title"],
               "published_at": doc["published_at"] or video["published_at"],
               "signals": social_signals(video["description"], _links(video["description"]))}
        payload = {"text": f"{video['title']}\n{video['description']}", "author": doc["author"], "url": doc["url"]}
    else:
        payload = {"html": doc["html"], "author": doc["author"], "url": doc["url"]}
    with httpx.Client(timeout=180) as client:
        analysis = client.post(f"{ANALYZER_URL}/analyze", json=payload)
        analysis.raise_for_status()
        result = analysis.json()
        record = {
            "url": url, "source": doc["source"] if doc["source"] != "www" else source,
            "title": doc["title"], "author": doc["author"], "object_key": object_key,
            "published_at": doc["published_at"], "signals": doc["signals"],
            **{k: result[k] for k in ("module", "score", "content_hash", "entity", "proportion",
                                      "checklist", "modules", "text")},
        }
        saved = client.post(f"{API_URL}/internal/records", json=record)
        saved.raise_for_status()
    log.info("pobrano url=%s modul=%s wynik=%.2f", url, result["module"], result["score"])
    return {"url": url, **saved.json()}
