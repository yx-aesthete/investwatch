"""Generuje zbiór próbek (strony WWW i zapisane posty social) z etykietami do kalibracji.

Treści i podmioty są fikcyjne (dane demonstracyjne). Etykieta `violation` to ocena człowieka:
czy materiał powinien trafić do nadzorcy. Uruchom: python3 generate.py (zapisuje site/).
"""
from __future__ import annotations

import html
import json
from pathlib import Path

BASE = "http://samples"
OUT = Path(__file__).resolve().parent / "site"

# (plik, źródło, autor, tytuł, treść, moduł, naruszenie)
SAMPLES = [
    ("fb-kasia-baltyk.html", "facebook", "@kasia.inwestuje", "Mój sposób na pasywny dochód",
     "Od roku handluję na Bałtyk Markets i zarobiłem 12 000 zł. Załóż konto z moim kodem KASA100 i dostaniesz bonus na start. Link w bio! Zysk 20% miesięcznie to u mnie norma.", "M1", True),
    ("ig-grubyportfel-zk.html", "instagram", "@grubyportfel", "Złoty Kapitał to przyszłość",
     "Złoty Kapitał Investments: zysk 5% tygodniowo, bez żadnego ryzyka. Tylko dziś ostatnie miejsca, polecam!", "M1", True),
    ("tt-marek-cfd.html", "tiktok", "@marek.trader", "Jak zrobiłem 300% na złocie",
     "Handluję CFD na złoto z dźwignią 1:500 przez BaltykFX. W zeszłym miesiącu zarobiłem 300%. Zacznij inwestować z linkiem partnerskim w opisie.", "M1", True),
    ("yt-ola-wisla-oznaczone.html", "youtube", "Ola o finansach", "Współpraca: fundusze Wisła TFI",
     "Materiał sponsorowany, współpraca reklamowa z Wisła TFI S.A. Fundusz osiągnął w 2025 r. stopę zwrotu 7%. Wyniki osiągnięte w przeszłości nie są gwarancją przyszłych wyników. Inwestowanie wiąże się z ryzykiem utraty części kapitału, a wartość jednostek może spaść.", "M1", False),
    ("fb-tomek-edukacja.html", "facebook", "Tomek Edukuje", "Czym jest obligacja?",
     "Obligacja to dłużny papier wartościowy. Emitent zobowiązuje się wykupić ją w terminie. Ceny obligacji mogą spadać, gdy rosną stopy procentowe. Treści edukacyjne, nie stanowią porady inwestycyjnej.", "M1", False),
    ("dm-przyklad-promocja.html", "www", "Dom Maklerski Przykład S.A.", "Konto maklerskie bez prowizji",
     "Dom Maklerski Przykład S.A. Otwórz rachunek i inwestuj w akcje bez prowizji przez 3 miesiące. Nasi klienci w 2024 r. osiągnęli średnio 15% zysku! Dołącz do zwycięzców.", "M2", True),
    ("dm-przyklad-poprawna.html", "www", "Dom Maklerski Przykład S.A.", "Rachunek IKE",
     "Materiał marketingowy. Dom Maklerski Przykład S.A. działa pod nadzorem KNF. Rachunek IKE pozwala oszczędzać na emeryturę z ulgą podatkową. Inwestowanie w instrumenty finansowe wiąże się z ryzykiem utraty części lub całości kapitału. Wartość inwestycji może spaść i wzrosnąć, a straty mogą przekroczyć oczekiwania.", "M2", False),
    ("wisla-tfi-fundusz.html", "www", "Wisła TFI S.A.", "Fundusz Wisła Akcji",
     "Wisła TFI S.A. Fundusz Wisła Akcji: stopa zwrotu 22% w ostatnim roku! Pomnóż swoje oszczędności. Ryzyko inwestycyjne opisano w prospekcie.", "M2", True),
    ("wisla-tfi-poprawna.html", "www", "Wisła TFI S.A.", "Fundusz Wisła Obligacji",
     "Reklama. Wisła TFI S.A. Fundusz Wisła Obligacji w 2025 r. osiągnął stopę zwrotu 6%. Wyniki historyczne nie są gwarancją osiągnięcia podobnych wyników w przyszłości. Fundusz nie gwarantuje zysku, możliwa jest utrata części wpłaconych środków, a wartość jednostek podlega wahaniom.", "M2", False),
    ("baltyk-cfd-reklama.html", "www", "Bałtyk Markets Ltd", "Handluj CFD z Bałtyk Markets",
     "Reklama. Bałtyk Markets Ltd, regulowany przez CySEC. Handluj CFD na indeksy z dźwignią do 1:30. Kontrakty CFD są złożonymi instrumentami i wiążą się z dużym ryzykiem szybkiej utraty pieniędzy. 74% rachunków inwestorów detalicznych odnotowuje straty w wyniku handlu CFD z tym dostawcą.", "M2", False),
    ("baltyk-cfd-bez-ostrzezenia.html", "www", "Bałtyk Markets Ltd", "Zarabiaj na forex",
     "Bałtyk Markets Ltd. Forex z dźwignią 1:30. Zarabiaj na wahaniach kursów nawet 40% rocznie! Załóż konto w 5 minut.", "M2", True),
    ("kapital-plus-fo.html", "www", "Kapitał Plus", "Kapitał Plus Family Office",
     "Kapitał Plus Family Office. Zarządzamy Twoim portfelem i dobierzemy Ci, jakie akcje kupić. Indywidualne rekomendacje inwestycyjne w abonamencie 499 zł/mies. Treści nie stanowią porady inwestycyjnej.", "M3", True),
    ("sygnaly-vip.html", "www", "Trader VIP Club", "Sygnały VIP",
     "Dołącz do Trader VIP Club. Codzienne sygnały kupna i sprzedaży na GPW i krypto. Kopiuj moje transakcje, subskrypcja 199 zł/mies.", "M3", True),
    ("wealth-consulting.html", "www", "Nordic Wealth Partners", "Wealth management dla przedsiębiorców",
     "Nordic Wealth Partners: wealth management i investment consulting. Powiemy Ci, które fundusze i obligacje wybrać, i zarządzamy powierzonym kapitałem.", "M3", True),
    ("blog-ksiegowa.html", "www", "Biuro Rachunkowe Lena", "Ulga IKZE w PIT",
     "Wpłaty na IKZE można odliczyć od dochodu w zeznaniu PIT. Limit ustala się co roku. Ten wpis ma charakter informacyjny i dotyczy wyłącznie rozliczeń podatkowych.", "M3", False),
    ("szkolenie-analiza.html", "www", "Akademia Wykresu", "Kurs analizy technicznej",
     "Kurs analizy technicznej: nauczysz się czytać wykresy świecowe i wskaźniki. Kurs ma charakter edukacyjny, nie jest rekomendacją. Handel na rynkach wiąże się z ryzykiem strat.", "M3", False),
]

PAGE = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:site_name" content="{site}">
<meta name="author" content="{author}">
<script type="application/ld+json">{jsonld}</script>
<style>body{{font-family:sans-serif;max-width:640px;margin:2rem auto}}</style>
</head><body>
<header><nav>Strona główna · Kontakt</nav></header>
<article><h1>{title}</h1><p class="author">{author}</p>{paragraphs}</article>
<script>window.__tracking = "pomijane przez preprocessing";</script>
<footer>© 2026</footer>
</body></html>
"""


def render(source: str, author: str, title: str, text: str) -> str:
    sentences = [s.strip() for s in text.replace("! ", "!|").replace(". ", ".|").split("|") if s.strip()]
    paragraphs = "".join(f"<p>{html.escape(s)}</p>" for s in sentences)
    jsonld = json.dumps({"@type": "SocialMediaPosting" if source != "www" else "WebPage",
                         "author": {"name": author}, "headline": title}, ensure_ascii=False)
    site = {"www": "WWW", "facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}[source]
    return PAGE.format(title=html.escape(title), site=site, author=html.escape(author),
                       jsonld=jsonld, paragraphs=paragraphs)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    labels, watch = {}, ["# URL źródło — lista obserwowanych źródeł dla harmonogramu"]
    for name, source, author, title, text, module, violation in SAMPLES:
        (OUT / name).write_text(render(source, author, title, text), encoding="utf-8")
        url = f"{BASE}/{name}"
        labels[url] = {"violation": violation, "module": module}
        watch.append(f"{url} {source}")
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "watchlist.txt").write_text("\n".join(watch) + "\n", encoding="utf-8")
    print(f"zapisano {len(SAMPLES)} próbek do {OUT}")


if __name__ == "__main__":
    main()
