# Mapa: kryterium → dowód

Zasada: każde kryterium ma dowód widoczny w ≤ 3 minuty czytania zgłoszenia (próg 50% punktów, regulamin § 6 ust. 6).

## Kryteria oceny (regulamin § 5 ust. 4)

| Kryterium | Waga | Co pokazujemy | Gdzie juror to zobaczy | Stan |
|---|---|---|---|---|
| Aspekt technologiczny, gotowość demo | 30% | `make up` stawia cały stos; wklejony tekst lub URL → rekord z listą kontrolną i alert na żywo | README „Jak uruchomić”, demo 0:00–0:40 | ☑ |
| Innowacyjność wykonania (proces wytwarzania) | 20% | opisany proces wytwarzania (niezależny przegląd, autorzy zbiorów ślepych bez wglądu w reguły), specyfikacja API przed kodem, ADR 001–006, 71 testów + E2E, cztery ślepe zbiory zacommitowane przed pomiarem, 4 niezależne przeglądy z tabelą poprawek, test czystego klonu, audyt zależności | `docs/proces/PROCES.md`, `docs/proces/` | ☑ |
| Architektura, skalowalność, rozbudowa | 20% | 8 kontenerów, kolejka RQ (kolektor skaluje się `--scale collector=N`), reguły modułów w YAML, nowy moduł = nowy plik reguł | README „Jak to działa”, ADR-001, ADR-002 | ☑ |
| Wpasowanie w specyfikację i technologie | 20% | tabela niżej: każdy punkt opisu → element | ta strona | ☑ (luki oznaczone) |
| Atrakcyjność, zaskoczenie | 10% | wykrywanie kampanii (ten sam scenariusz u wielu autorów i platform, wspólny link partnerski, cytat wspólnej frazy; ADR-006), cytat sprawdzany w kodzie przy każdym punkcie, pasek „zyski a ryzyko”, suwak progu z FP/FN | demo: panel „Kampanie” | ✔ |

## Specyfikacja (opis pkt 2–3) → element

| Wymaganie z opisu | Element | Stan |
|---|---|---|
| Kolejka zadań open source | Redis + RQ, `services/collector/jobs.py`, ADR-004 | ☑ |
| httpx do WWW | `services/collector/fetch.py` | ☑ |
| Parsery social, rotacja User-Agent i proxy | `fetch.py` (rotacja UA, `PROXIES` w `.env`), `extract.py` (źródło, autor, data publikacji, hasztagi, linki partnerskie z zapisanych postów) | ☑ |
| Ekstrakcja HTML → JSON | `extract.py`, test `services/collector/tests` | ☑ |
| SQL metadanych + magazyn treści | Postgres (`records`), surowy HTML pod kluczem SHA-256 w wolumenie | ☑ |
| Okresowa aktualizacja (harmonogram) | `scheduler.py`, lista obserwowanych źródeł | ☑ |
| Preprocessing: HTML, normalizacja, deduplikacja | `preprocess.py`: usuwanie HTML i skryptów, normalizacja; deduplikacja dokładna (hash treści + URL w bazie) i po podobieństwie: przy zapisie API porównuje n-gramy z ostatnimi 500 materiałami i oznacza prawie duplikat (podobieństwo Jaccarda 4-gramów ≥ 0,8, kandydaci o podobnej długości) ze wskazaniem oryginału; ten sam scenariusz u różnych autorów łączy panel kampanii (ADR-006). Embeddingi świadomie pominięte: n-gramy wystarczają i są wytłumaczalne | ☑ |
| Darmowy model przez Ollamę | Gemma 3 4B, druga opinia z cytatem sprawdzanym w kodzie, tryb zapasowy bez modelu | ☑ |
| Scoring 0–1 i kategoria wg progu | `modules.py`, `risk_level` w API | ☑ |
| Agregator M1+M2+M3 | `analyze()` zwraca jeden obiekt z wynikami modułów | ☑ |
| M1: firma z rejestru, reklamujący, treść, URL | `registry.py`: prawdziwa lista ostrzeżeń KNF (583 podmioty, `make registry`, okresowo z crona) + fikcyjny rejestr firm w demo; w szczegółach materiału widać źródło i datę pobrania | ☑ |
| M2: wymogi listy, ryzyko dostateczne, proporcjonalne, wyraźne | `rules/m2_informacja_o_ryzyku.yaml` (każdy wymóg ze źródłem), miernik proporcji | ☑ |
| M3: frazy doradztwa + brak w rejestrze | `rules/m3_shadow_advisory.yaml` | ☑ |
| Dashboard: filtry data/źródło/ryzyko/moduł | React, filtry po dacie publikacji (gdy znana) | ☑ |
| Wykres trendu | Recharts, dzień publikacji | ☑ |
| Zmiana statusu | nowy / w analizie / potwierdzony / odrzucony | ☑ |
| Alert w czasie rzeczywistym | Socket.io `alert:high` | ☑ |
| Kalibracja progu FP/FN | panel kalibracji + `make eval`, `make eval-dev`, `make eval-test` | ☑ |
| Skan zależności | `make audit` (pip-audit, npm audit), `docs/proces/AUDYT.md` | ☑ |
| Sekrety w `.env` | `.env.example` bez wartości, `.env` w `.gitignore` | ☑ |

## Lista sprawdzeń jury (opis pkt 6) → test

| Jury sprawdza | Test | Stan |
|---|---|---|
| Skuteczność scrapingu | `GET /api/stats/collector`: zakończone, nieudane, skuteczność, przyczyny ostatnich błędów; `make seed` przepuszcza 124 materiały przez kolejkę; karta „Zbieranie treści” w dashboardzie; test na prawdziwych stronach (21.11): Wikipedia i lista ostrzeżeń KNF pobrane, strona z błędem 500 zapisana z przyczyną. Strony urzędowe i zestawienia wielu podmiotów nie są oznaczane jako reklamy; błędy przejściowe (połączenie, 429, 5xx) ponawiane z nową tożsamością; ściana logowania Instagrama, TikToka i Facebooka rozpoznawana i zgłaszana z prośbą o wklejenie treści zamiast fałszywego alarmu; YouTube: pełny opis filmu, kanał i data z danych strony (wcześniej trafiała tylko stopka) | ☑ |
| Trafność + wpływ progu | `make eval-test`: ślepy zbiór, macierz pomyłek per moduł, przegląd progów; panel kalibracji w dashboardzie | ☑ |
| Stabilność UI i real-time | `make e2e`: nowy materiał wysokiego ryzyka → alert Socket.io w dashboardzie w 81 ms od zapisu (limit 5 s), konsola bez błędów i ostrzeżeń; czysty klon repozytorium startuje `make up` w 26 s | ☑ |
| Biblioteki i bezpieczeństwo | `make audit` | ☑ |
| Konsola | pusta w demo | ☑ (E1) |
