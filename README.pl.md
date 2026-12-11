# InvestWatch: nadzór reklam usług inwestycyjnych · HackNation 2026 · zadanie #INVESTWATCH (UKNF)

**Problem:** finfluencerzy i firmy reklamują inwestycje w sieci szybciej, niż nadzorca jest w stanie je przeczytać, a naruszenie (brak ostrzeżenia o ryzyku, doradztwo bez zezwolenia, promocja podmiotu z listy ostrzeżeń) trzeba udowodnić cytatem.
**Rozwiązanie:** system zbiera strony i posty, przepuszcza je przez listę kontrolną trzech modułów (M1 podmioty trzecie, M2 informacja o ryzyku, M3 doradztwo bez zezwolenia) i pokazuje nadzorcy werdykt przy każdym punkcie, z podstawą prawną i cytatem sprawdzonym w treści.
**Dowód:** cztery ślepe zbiory testowe od osobnych autorów (45, 60, 60 i 60 materiałów), próg 0,5. Z modelem F1 wynosi 0,72, 0,76, 0,76 i 0,77; na ostatnim zbiorze precyzja to 0,73, a pełność 0,82. Same reguły dają 0,69, 0,71, 0,74 i 0,74. Protokół pomiaru jest w `docs/proces/adr/ADR-005-protokol-pomiaru.md`.

- Demo wideo (≤ 2 min): `docs/demo/` (scenariusz `SCENARIUSZ.md`)
- Prezentacja (PDF): `docs/prezentacja.pdf`

## Jak uruchomić

Wymagania: Docker z Compose v2, 8 GB RAM, ok. 3 GB miejsca na obrazy. Opcjonalnie Ollama na hoście z modelem `gemma3:4b` (ok. 3,3 GB).

```bash
make up          # cały stos: baza, kolejka, kolektor, harmonogram, analizator, API, dashboard
open http://127.0.0.1:8088
```

Model językowy (Gemma 3 4B przez Ollamę, działa lokalnie, bez zewnętrznych API) to druga opinia obok reguł. Ollama działa na hoście, żeby liczyć na GPU: wystarczy `ollama pull gemma3:4b`, a `make up` sam ją znajdzie (`OLLAMA_URL=http://host.docker.internal:11434` w `.env`). Gdy Ollamy nie ma, system po 3 sekundach przechodzi na same reguły i działa dalej. Na Linuksie Ollama musi słuchać także poza 127.0.0.1 (`OLLAMA_HOST=0.0.0.0 ollama serve`), żeby kontener ją widział.

Inne komendy: `make test` (testy), `make e2e` (alert na żywo w przeglądarce ≤ 5 s i czysta konsola; lokalnie 81 ms), `make eval`, `make eval-dev`, `make eval-test`, `make eval-test3`, `make eval-test4`, `make eval-test5` (pomiar na zbiorach uczącym, deweloperskim i czterech ślepych), `make registry` (aktualna lista ostrzeżeń KNF), `make materialy` (zrzuty, PDF i film demo), `make seed` (wszystkie próbki z etykietami przez pełny przebieg, wynik w panelu kalibracji), `make audit` (pip-audit i npm audit).

Konfiguracja: `.env` (tworzony z `.env.example` przy pierwszym `make up`, z losowym hasłem bazy). Hasło bazy, port, próg alertu, lista proxy do rotacji, adres i nazwa modelu. Sekrety nie trafiają do repozytorium.

## Szybki test (3 minuty)

Wklej do pola „Wklej treść lub transkrypt” i kliknij „Analizuj”. Po kilku sekundach otworzy się materiał z listą kontrolną, cytatami i podstawą prawną, a materiał wysokiego ryzyka wywoła alert na żywo.

| Tekst | Czego się spodziewać |
|---|---|
| Zarabiam 3 tys. zł tygodniowo na platformie Orbitrade, bez żadnego ryzyka! Załóż konto z moim kodem ORBI50 z linku w bio i odbierz bonus na start. | M1 (finfluencer), ryzyko wysokie: brak oznaczenia współpracy, kod polecający, obietnica zysku bez ostrzeżenia |
| Fundusz Zefir Akcji: 18% zysku w zeszłym roku! Zainwestuj już dziś przez naszą aplikację, oferta tylko do niedzieli. | M2 (informacja o ryzyku), ryzyko wysokie: wynik historyczny bez zastrzeżenia, brak ostrzeżenia, presja czasu |
| Na webinarze wyjaśnię, czym różni się ETF od funduszu aktywnego i jak czytać kartę KID. Inwestowanie wiąże się z ryzykiem utraty kapitału. Nie wskazuję, co kupić. | ryzyko niskie: edukacja bez promocji i bez rekomendacji |

Potem: panel „Kampanie” (cztery posty z czterech platform jako jedna sprawa), przycisk „Notatka do sprawy” w szczegółach materiału i suwak progu w „Kalibracji”.

## Jak to działa

```
lista źródeł ─▶ harmonogram ─┐
URL / tekst z dashboardu ────┴▶ kolejka (Redis + RQ) ─▶ kolektor (httpx, rotacja UA i proxy)
   ─▶ ekstrakcja HTML → JSON (autor, data publikacji, hasztagi, linki partnerskie) + surowy HTML w magazynie
   ─▶ analizator: preprocessing → M1 · M2 · M3 (reguły w YAML) → druga opinia modelu → agregator
   ─▶ Postgres ─▶ API (FastAPI + Socket.io, wykrywanie kampanii) ─▶ dashboard React (filtry, trend, kampanie, statusy, alert na żywo, kalibracja, skuteczność zbierania)
```

1. **Lista kontrolna z dowodem.** Każdy punkt ma status, podstawę prawną (MiFID II art. 24 ust. 3, rozporządzenie 2017/565 art. 44, decyzja ESMA 2018/796, ustawa o obrocie instrumentami finansowymi) i cytat. Cytat, którego nie ma w materiale, jest odrzucany w kodzie, także gdy pochodzi od modelu (ADR-003).
2. **Model może tylko dołożyć dowód.** Gemma ocenia te same punkty. Jeśli wskaże naruszenie z cytatem obecnym w treści, punkt zmienia status; zmyślone cytaty są liczone i odrzucane.
3. **Miernik proporcji.** Ile tekstu mówi o zyskach, a ile o ryzyku. Nadzorca widzi to na pasku bez czytania całego materiału.
4. **Reguły jako dane.** Wymogi modułów są w `services/analyzer/rules/*.yaml`, każdy ze źródłem. Nowy wymóg albo moduł to edycja pliku, nie kodu (ADR-002).
5. **Kalibracja.** Suwak progu w dashboardzie liczy na żywo FP i FN na materiałach z etykietami.
6. **Kampanie.** System łączy materiały różnych autorów, które powtarzają ten sam scenariusz, prowadzą do tego samego adresu przez link partnerski albo promują ten sam podmiot. Prawie identyczny materiał (podobieństwo ≥ 80%) dostaje wskazanie oryginału. Czterech „niezależnych” influencerów z czterech platform to w panelu jedna sprawa z cytatem wspólnego scenariusza, a w szczegółach materiału widać pozostałych autorów (ADR-006). Pokaz: `python3 services/samples/seed.py http://127.0.0.1:8088 kampania`.

## Jakość: sześć zbiorów, cztery ślepe

| Zbiór | Materiałów | Rola | F1 przy progu 0,5 |
|---|---|---|---|
| uczący | 16 | pisany razem z regułami | 0,95 |
| deweloperski | 63 (40 trudnych) | ślepy przy pierwszym pomiarze (F1 0,34), potem służył do poprawek | 0,94 |
| **testowy** | **45 (23 trudne)** | **ślepy: nowi autorzy i podmioty, reguły zamrożone przed pomiarem (po E2)** | **0,69 reguły · 0,72 z modelem** |
| **testowy 3** | **60 (37 trudnych)** | **ślepy: kolejny autor, nowe podmioty, reguły zamrożone przed pomiarem (po rundzie M2)** | **0,71 reguły · 0,76 z modelem** |
| **testowy 4** | **60 (36 trudnych)** | **ślepy: kolejny autor, reguły zamrożone przed pomiarem (po rundzie M3)** | **0,74 reguły · 0,76 z modelem** |
| **testowy 5** | **60 (38 trudnych)** | **ślepy: kolejny autor, style łatwe do przeoczenia, reguły zamrożone (po rundzie precyzji M3 i M1)** | **0,74 reguły · 0,77 z modelem** |

Na nowych danych wynik reguł zatrzymał się na F1 ok. 0,74, choć na zbiorze deweloperskim urósł do 0,94: dalsze strojenie reguł nie przenosi się na materiały nowych autorów (ADR-005). Najsłabszy jest M3, doradztwo bez zezwolenia (F1 0,67 na zbiorze testowym 5). Na pierwszym zbiorze testowym precyzja na trudnych przypadkach wynosiła 0,47, na trzecim 0,73. Typowe trudne przypadki to materiały z zezwoleniem zadeklarowanym tylko w treści, ogólne komentarze rynkowe, produkty bankowe z prawdziwą gwarancją. Szczegóły i przegląd progów: `docs/proces/KALIBRACJA-*.md`.

Platformy społecznościowe bez logowania zwykle nie pokazują posta: kolektor rozpoznaje ścianę logowania i prosi o wklejenie treści albo transkryptu, zamiast oceniać stronę logowania. Logowania do platform świadomie nie automatyzujemy (regulaminy platform); produkcyjnie właściwe są oficjalne API.

Dane: próbki UKNF nie były dostępne, więc wszystkie materiały, firmy i osoby w zbiorach są fikcyjne. **Lista ostrzeżeń publicznych KNF jest prawdziwa:** `make registry` pobiera ją ze strony KNF (583 podmioty, z domenami platform, numerami KRS i treścią zawiadomienia) do `services/analyzer/data/rejestr_knf.json`, a w repozytorium jest zrzut z 21.11.2026. Dopasowanie działa na całych słowach, a nazwy ogólne („Klub Inwestorów”) i zanonimizowane osoby są pomijane. Rejestr firm inwestycyjnych w demo jest fikcyjny (`rejestr_demo.json`). Okresowe odświeżanie: `make registry` z crona.

## Zgodność z kryteriami zadania
`docs/KRYTERIA-MAPA.md`: każdy punkt specyfikacji UKNF z elementem systemu i stanem.

## Proces wytwarzania
`docs/proces/PROCES.md`: proces wytwarzania (specyfikacja przed kodem, decyzje architektury ADR 001–006, testy i E2E, protokół pomiaru ze ślepymi zbiorami, niezależne przeglądy, audyt zależności).

## Źródła i cytowania
`ZRODLA-I-CYTOWANIA.md`.
