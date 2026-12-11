# ADR-001: Pięć lekkich serwisów zamiast monorepo aplikacji

- Status: przyjęta (21.11, 12:00)
- Kontekst: specyfikacja UKNF wymaga separacji frontendu, backendu i silnika AI oraz startu jedną komendą.
- Decyzja: `collector` (pobieranie, kolejka RQ), `analyzer` (preprocessing i moduły M1–M3, bezstanowy), `api` (REST, Socket.io, jedyny właściciel bazy), `web` (React), `scheduler` (okresowa aktualizacja). Postgres, Redis i magazyn obiektów jako osobne kontenery. Każdy serwis ma własny Dockerfile i listę zależności.
- Konsekwencje: analyzer skaluje się poziomo bez stanu; kolektor skaluje się liczbą workerów RQ (`docker compose up --scale collector=4`). Kontrakt między serwisami w `SPEC-API.md`.
