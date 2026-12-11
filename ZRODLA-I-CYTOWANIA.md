# Źródła, cytowania i licencje

Wymóg HackNation (FAQ, pyt. 11): wcześniej ukończone lub zewnętrzne zasoby, narzędzia i repozytoria trzeba rzetelnie wymienić. Cały kod w `services/` powstał podczas HackNation 2026 (21–22.11.2026). Nie korzystaliśmy z wcześniej napisanego kodu. Układ dokumentów (`docs/`, ten plik) pochodzi z własnego szablonu folderu projektu w repozytorium zespołu (`_szablon-projektu/`), bez kodu.

## Biblioteki i komponenty w działającym rozwiązaniu

| Co | Skąd | Licencja | Do czego użyte |
|---|---|---|---|
| FastAPI | PyPI `fastapi` | MIT | API analizatora i API dla dashboardu |
| Uvicorn | PyPI `uvicorn` | BSD-3-Clause | serwer ASGI |
| python-socketio | PyPI `python-socketio` | MIT | alerty w czasie rzeczywistym (Socket.io) |
| psycopg 3, psycopg-pool | PyPI `psycopg`, `psycopg-pool` | LGPL-3.0 | dostęp do Postgresa |
| redis-py | PyPI `redis` | MIT | klient kolejki |
| RQ | PyPI `rq` | BSD-2-Clause | kolejka zadań pobierania |
| HTTPX | PyPI `httpx` | BSD-3-Clause | pobieranie stron, rotacja User-Agent i proxy, wywołania modelu |
| PyYAML | PyPI `pyyaml` | MIT | reguły modułów w YAML |
| pydantic (zależność FastAPI) | PyPI `pydantic` | MIT | walidacja wejścia API |
| React, React DOM 18.3.1 | npm | MIT | dashboard |
| Recharts 2.15.4 | npm | MIT | wykres trendu i krzywa kalibracji |
| socket.io-client 4.8.4 | npm | MIT | odbiór alertów |
| Vite 7, @vitejs/plugin-react, TypeScript 5.9 | npm | MIT, Apache-2.0 (TypeScript) | budowanie dashboardu |
| PostgreSQL 16 | obraz `postgres:16-alpine` | PostgreSQL License | metadane i wyniki |
| Redis 7 | obraz `redis:7-alpine` | BSD-3-Clause (wersje 7.2 i starsze) / RSALv2-SSPLv1 (7.4+) | kolejka |
| nginx 1.27 | obraz `nginx:1.27-alpine` | BSD-2-Clause | serwer dashboardu i lokalny serwer próbek |
| Ollama 0.40 | obraz `ollama/ollama` | MIT | lokalny silnik inferencji |
| pytest, pip-audit, npm audit | PyPI / npm | MIT, Apache-2.0 | testy i skan zależności (narzędzia deweloperskie, nie w obrazach) |
| Playwright (Chromium) | Microsoft / npm | Apache-2.0 | test w przeglądarce, zrzuty ekranu, nagranie demo i eksport prezentacji do PDF (narzędzie deweloperskie, nie w obrazach) |
| ffmpeg | ffmpeg.org | LGPL/GPL | konwersja nagrania demo do MP4 (narzędzie deweloperskie) |

Pełne przypięte wersje: `services/*/requirements.txt`, `services/web/package-lock.json`.

## Modele w działającym rozwiązaniu

| Model | Skąd | Licencja | Do czego użyty |
|---|---|---|---|
| Gemma 3 4B (`gemma3:4b`) | Google, przez rejestr Ollamy | Gemma Terms of Use | druga opinia przy liście kontrolnej M2; działa lokalnie, opcjonalnie (profil `llm`) |

Rozwiązanie nie korzysta z zewnętrznych, płatnych API.

## Dane

| Co | Skąd | Uwagi |
|---|---|---|
| Wymogi listy kontrolnej M2 i podstawy prawne | dyrektywa 2014/65/UE (MiFID II) art. 24 ust. 3; rozporządzenie delegowane Komisji (UE) 2017/565 art. 44; decyzja ESMA (UE) 2018/796; ustawa z 29.07.2005 o obrocie instrumentami finansowymi art. 69 i 178; ustawa z 23.08.2007 o przeciwdziałaniu nieuczciwym praktykom rynkowym art. 7 | streszczone własnymi słowami w `services/analyzer/rules/*.yaml`; załącznik UKNF z listą wymogów nie był dostępny |
| Lista ostrzeżeń publicznych KNF | https://www.knf.gov.pl/dla_konsumenta/ostrzezenia_publiczne, import `scripts/knf_lista_ostrzezen.py` → `services/analyzer/data/rejestr_knf.json` (zrzut z 21.11.2026) | informacja publiczna KNF; pobierana bez logowania, jedno zapytanie na import |
| Rejestr firm inwestycyjnych (demo) | `services/analyzer/data/rejestr_demo.json` | podmioty fikcyjne; format jak w wyszukiwarce podmiotów KNF |
| Zbiory etykietowane (uczący 16, deweloperski 63, ślepe testowe 45, 60, 60 i 60; demonstracyjny „kampania” 4) | napisane na potrzeby projektu (`services/samples/`) | wszystkie treści, firmy i osoby są fikcyjne; etykiety to ocena człowieka lub osobnego autora bez wglądu w reguły (ADR-005) |
| Opis zadania i regulamin | materiały organizatora HackNation 2026 / UKNF | |

## Narzędzia użyte przy wytwarzaniu kodu

| Narzędzie | Dostawca | Do czego użyte |
|---|---|---|
| Docker, Docker Compose | Docker Inc. | uruchamianie i testy stosu |
| uv / uvx | Astral | uruchamianie testów i ewaluacji bez instalowania zależności globalnie |
| Git, GitHub | | wersjonowanie |
