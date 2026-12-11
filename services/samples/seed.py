"""Zleca pobranie wszystkich próbek z etykietami przez API (pełny przebieg: kolejka → kolektor → analyzer z modelem).

Użycie: python3 seed.py [adres API, domyślnie http://127.0.0.1:8088] [zbiór: uczacy|deweloperski|testowy|kampania|wszystkie]
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parent / "site"
SETS = {"uczacy": SITE / "labels.json", "deweloperski": SITE / "holdout" / "labels.json",
        "testowy": SITE / "test2" / "labels.json", "kampania": SITE / "kampania" / "labels.json"}
PREFIX_SOURCE = {"fb": "facebook", "ig": "instagram", "tt": "tiktok", "yt": "youtube"}


def main(api: str, which: str) -> None:
    files = list(SETS.values()) if which == "wszystkie" else [SETS[which]]
    sent = 0
    for path in files:
        if not path.exists():
            print(f"pomijam {path.relative_to(SITE)}: brak pliku")
            continue
        for url in json.loads(path.read_text(encoding="utf-8")):
            prefix = url.rsplit("/", 1)[1].split("-", 1)[0]
            body = json.dumps({"url": url, "source": PREFIX_SOURCE.get(prefix, "www")}).encode()
            req = urllib.request.Request(f"{api}/api/collect", data=body, headers={"content-type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as resp:  # adres lokalny z argumentu
                resp.read()
            sent += 1
    print(f"zlecono {sent} pobrań")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8088",
         sys.argv[2] if len(sys.argv) > 2 else "wszystkie")
