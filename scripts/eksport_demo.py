"""Eksport wyników z działającego systemu do statycznej wersji demonstracyjnej (bez serwera).

Zapisuje do services/web/public/demo/ prawdziwe wyniki silnika: listę materiałów, szczegóły każdego,
kampanie, trend, kalibrację dla progów 0–1 co 0,05 oraz statystyki kolektora i rejestru.
Użycie: python3 scripts/eksport_demo.py [adres API, domyślnie http://127.0.0.1:8008]
"""
from __future__ import annotations

import json
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "services" / "web" / "demo-data" / "demo"
FILM = ROOT / "docs" / "demo" / "investwatch-demo.mp4"
THRESHOLDS = [round(i * 0.05, 2) for i in range(21)]


def get(base: str, path: str):
    with urllib.request.urlopen(f"{base}{path}", timeout=60) as resp:  # adres lokalny z argumentu
        return json.loads(resp.read().decode("utf-8"))


def save(name: str, data) -> None:
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main(base: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    records = [r for r in get(base, "/api/records?threshold=0.5") if not r["author"].startswith("@e2e.")]
    details = {r["id"]: get(base, f"/api/records/{r['id']}?threshold=0.5") for r in records}
    save("records.json", records)
    save("details.json", details)
    campaigns = [c for c in get(base, "/api/campaigns?threshold=0.5")
                 if not all(a.startswith("e2e.") for a in c["authors"])]
    save("campaigns.json", campaigns)
    save("trend.json", get(base, "/api/stats/trend?days=14&threshold=0.5"))
    save("calibration.json", {f"{m}|{t}": get(base, f"/api/calibration?threshold={t}&module={m}")
                              for m in ("", "M1", "M2", "M3") for t in THRESHOLDS})
    save("collector.json", get(base, "/api/stats/collector"))
    save("registry.json", get(base, "/api/stats/registry"))
    if FILM.exists():
        shutil.copyfile(FILM, OUT / "investwatch-demo.mp4")
    print(f"zapisano {len(records)} materiałów do {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8008")
