# ADR-004: Redis + RQ jako kolejka zadań, pętla harmonogramu zamiast Airflow

- Status: przyjęta (21.11, 12:00)
- Kontekst: specyfikacja wymaga kolejki open source i CronJoba lub orchestratora; zespół jednoosobowy, 24 h.
- Decyzja: RQ (Redis Queue) do zadań pobierania; serwis `scheduler` co `INTERVAL_MINUTES` zleca ponowne pobranie listy obserwowanych źródeł.
- Konsekwencje: mało elementów, łatwy restart. Przejście na Celery lub Kubernetes CronJob nie zmienia kodu zadań (`jobs.collect`).
