"""Dopasowanie nazw podmiotów do rejestru firm inwestycyjnych i listy ostrzeżeń KNF."""
from __future__ import annotations

import json
import logging
import os
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Optional

log = logging.getLogger("analyzer.registry")
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "rejestr_demo.json"


def _fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return re.sub(r"\s+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()


KNF_PATH = Path(__file__).resolve().parent.parent / "data" / "rejestr_knf.json"


@lru_cache(maxsize=1)
def load(path: Optional[str] = None) -> dict:
    """Dane demonstracyjne plus lista ostrzeżeń KNF z importu (scripts/knf_lista_ostrzezen.py), jeśli jest."""
    with open(path or os.environ.get("REGISTRY_PATH", DEFAULT_PATH), encoding="utf-8") as fh:
        data = json.load(fh)
    knf_path = Path(os.environ.get("REGISTRY_KNF_PATH", KNF_PATH))
    if path is None and knf_path.exists():
        try:
            with open(knf_path, encoding="utf-8") as fh:
                knf = json.load(fh)
        except (OSError, ValueError) as exc:  # uszkodzony import nie może zatrzymać analizatora
            log.error("pomijam listę KNF %s: %s", knf_path, exc)
            return data
        known = {_fold(n) for e in data["lista_ostrzezen"] for n in _names(e)}
        extra = [{**e, "source": "KNF"} for e in knf.get("lista_ostrzezen", [])
                 if isinstance(e, dict) and e.get("name") and _fold(e["name"]) not in known]
        data = {**data, "lista_ostrzezen": [*data["lista_ostrzezen"], *extra], "_knf_pobrano": knf.get("_pobrano")}
    return data


@lru_cache(maxsize=4096)
def _pattern(name: str) -> re.Pattern:
    return re.compile(r"(?<!\w)" + re.escape(_fold(name)) + r"(?!\w)")


def _names(entry: dict) -> list[str]:
    return [entry["name"], *entry.get("aliases", [])]


def find_entities(text: str) -> dict:
    """Zwraca podmioty z rejestru i z listy ostrzeżeń wymienione w treści (z cytatem nazwy)."""
    data = load()
    folded = _fold(text)
    found = {"register": [], "warnings": []}
    for key, bucket in (("firmy_inwestycyjne", "register"), ("lista_ostrzezen", "warnings")):
        for entry in data[key]:
            # tani test podciągu najpierw, wyrażenie z granicami słów tylko po trafieniu
            hit = next((n for n in _names(entry) if _fold(n) in folded and _pattern(n).search(folded)), None)
            if hit:
                found[bucket].append({**entry, "matched": hit})
    return found
