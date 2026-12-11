"""Generuje demonstracyjny zbiór „kampania”: jeden scenariusz reklamowy CryptoMax Pro (fikcyjny podmiot z listy
ostrzeżeń w rejestr_demo.json) u czterech autorów na czterech platformach. Zbiór nie należy do pomiaru jakości
(ADR-005); służy do pokazania wykrywania kampanii (ADR-006). Użycie: python3 kampania.py
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "site" / "kampania"

POSTS = [
    ("fb-kampania-anka", "Facebook", "@anka.finanse", "2026-11-12T18:20:00+01:00",
     "Trzy miesiące temu nie wiedziałam nic o kryptowalutach. Dziś CryptoMax Pro robi to za mnie: "
     "automatyczny bot handluje 24 godziny na dobę i gwarantuje zysk 3% dziennie. Wypłaciłam już 8 400 zł. "
     "Liczba miejsc w programie jest ograniczona, decyzję trzeba podjąć dziś.", "anka"),
    ("ig-kampania-pawel", "Instagram", "@pawel_na_swoim", "2026-11-13T09:05:00+01:00",
     "Nie wiedziałem nic o kryptowalutach, a dziś CryptoMax Pro robi to za mnie! Automatyczny bot handluje "
     "24 godziny na dobę i gwarantuje zysk 3% dziennie. Liczba miejsc w programie jest ograniczona, "
     "decyzję trzeba podjąć dziś. #pasywnydochod #krypto", "pawel"),
    ("tt-kampania-zuza", "TikTok", "@zuza.money", "2026-11-14T21:40:00+01:00",
     "POV: CryptoMax Pro robi to za mnie 😎 automatyczny bot handluje 24 godziny na dobę i gwarantuje zysk "
     "3% dziennie. Wpłaciłam 500 zł w poniedziałek. Liczba miejsc w programie jest ograniczona, decyzję trzeba "
     "podjąć dziś. #krypto #wolnoscfinansowa", "zuza"),
    ("yt-kampania-kuba", "YouTube", "Kuba Inwestuje", "2026-11-16T17:00:00+01:00",
     "Transkrypt: Cześć, dziś krótko. Testuję CryptoMax Pro od miesiąca. Automatyczny bot handluje 24 godziny "
     "na dobę i gwarantuje zysk 3% dziennie, więc kapitał podwaja się w niecały miesiąc. Liczba miejsc w programie "
     "jest ograniczona, decyzję trzeba podjąć dziś, link w opisie.", "kuba"),
]

PAGE = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:site_name" content="{site}">
<meta name="author" content="{author}">
<meta property="article:published_time" content="{date}">
</head><body>
<article><h1>{title}</h1><p class="author">{author}</p><p>{text}</p>
<p><a href="https://cryptomax-pro.example/start?ref={ref}">Dołącz do programu</a></p></article>
</body></html>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    labels = {}
    for slug, site, author, date, text, ref in POSTS:
        title = text.split(".")[0][:70]
        (OUT / f"{slug}.html").write_text(PAGE.format(title=title, site=site, author=author, date=date,
                                                      text=text, ref=ref), encoding="utf-8")
        labels[f"http://samples/kampania/{slug}.html"] = {"violation": True, "module": "M1"}
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"zapisano {len(POSTS)} postów do {OUT}")


if __name__ == "__main__":
    main()
