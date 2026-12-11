# Proces wytwarzania

Kolejność dla każdej zmiany: **specyfikacja → test → kod → przegląd → audyt zależności → commit**.

| Etap | Standard | Gdzie w repo |
|---|---|---|
| Specyfikacja przed kodem | wymagania z opisu UKNF przepisane na kryteria akceptacji | `docs/KRYTERIA-MAPA.md`, `docs/proces/SPEC-API.md` |
| Decyzje architektury | ADR (Architecture Decision Records, format M. Nygarda) | `docs/proces/adr/` |
| Testy | pytest: 71 testów jednostkowych i regresji klas zjawisk (silnik, moduły, ekstrakcja, pobieranie z ponawianiem, kampanie, import KNF); E2E w przeglądarce (`make e2e`: alert na żywo, czysta konsola); test czystego klonu repozytorium | `services/*/tests`, `tests/e2e/` |
| Pomiar jakości | protokół z jednym ślepym zbiorem na każdą rundę strojenia: cztery ślepe zbiory od osobnych autorów, każdy zacommitowany przed pomiarem (ADR-005) | `services/analyzer/eval_samples.py`, `docs/proces/KALIBRACJA-*.md` |
| Przegląd | niezależny przegląd kodu po każdym etapie (4 przeglądy, 0 krytycznych, 10 wysokich, wszystkie poprawione z testami); ustalenia i co z nimi zrobiono | `docs/proces/PRZEGLADY.md` |
| Łańcuch dostaw | przypięte wersje, `npm audit`, `pip-audit`, sekrety tylko w `.env` | `docs/proces/AUDYT.md` |
| Historia | Conventional Commits (`feat`, `fix`, `docs`, `test`) | `git log` |

## Oś czasu
| Godzina | Kamień milowy |
|---|---|
| 21.11 11:55 | specyfikacja i plan etapów |
| 21.11 11:58 | rdzeń listy kontrolnej M2 z testami |
| 21.11 12:03 | przebieg end-to-end w kontenerach: 16 próbek, kalibracja P=0,88 R=0,78 przy progu 0,5 |
| 21.11 12:11 | dashboard React i druga opinia Gemma (Ollama) |
| 21.11 12:14 | test w przeglądarce na pełnym stosie: alert real-time widoczny, konsola pusta, poprawiony błąd rekordu bez firmy |
| 21.11 12:20 | data publikacji z metadanych do trendu, sygnały social (hasztagi, linki partnerskie), testy ekstrakcji |
| 21.11 12:22 | ślepy zbiór 63 materiałów: silnik E1 F1 0,34 (pełność 0,21), wynik zapisany przed zmianami |
| 21.11 12:24 | poprawki klas zjawisk (tekst bez polskich znaków, zaprzeczenia, nieznane podmioty, naruszenia krytyczne, frazy angielskie), testy regresji |
| 21.11 12:25 | ADR-005, drugi ślepy zbiór 45 materiałów: F1 0,69 (silnik E1: 0,51) |
| 21.11 12:28 | spójność: pełny przebieg przez kolejkę daje te same liczby co ewaluacja offline |
| 21.11 12:40 | E2 zamknięte: przegląd niezależny (2 wysokie poprawione), README, źródła i licencje |
| 21.11 12:47 | Ollama przeniesiona z kontenera na hosta (GPU); w compose tylko adres |
| 21.11 12:58 | wykrywanie kampanii (ADR-006), panel kampanii, statystyki kolektora w UI |
| 21.11 13:05 | przegląd E3: 3 wysokie (awaria przy części materiałów bez podmiotu, puste linki, O(n²)), poprawione z testami |
| 21.11 13:05 | notatka do sprawy (druk/PDF) |
| 21.11 13:20 | trzeci ślepy zbiór (60): F1 0,71 reguły / 0,76 z modelem |
| 21.11 13:25 | E4: scenariusz demo i nagranie skryptem, prezentacja PDF |
| 21.11 13:40 | runda M3 na zbiorze deweloperskim, czwarty ślepy zbiór (60): F1 0,74 / 0,76 |
| 21.11 13:58 | runda precyzji M3 i przeoczeń M1, piąty ślepy zbiór (60): F1 0,74 / 0,77; wniosek: plateau, strojenie przerwane |
| 21.11 14:55 | test czystego klonu wykrył brak `.env.example` w repozytorium; naprawione, start w 26 s |
| 21.11 15:00 | deduplikacja po podobieństwie w przebiegu, `make e2e` (alert 81 ms) |
| 21.11 15:05 | prawdziwa lista ostrzeżeń publicznych KNF (`make registry`) |
| 21.11 15:10 | przegląd po E4: 3 wysokie (fałszywe dopasowania nazw, wydajność dopasowania i deduplikacji), poprawione z testami |
| 21.11 15:20 | test na prawdziwych stronach: strona urzędowa KNF nie jest już fałszywym alarmem; ponawianie przejściowych błędów pobrania |
