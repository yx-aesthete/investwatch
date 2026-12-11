# SPEC: kontrakt API (serwis `api`, port 8000)

Wszystkie odpowiedzi JSON. Frontend woła API przez ścieżkę względną `/api` (nginx w `web` przekazuje do `api:8000`), WebSocket Socket.io pod `/socket.io`.

## Rekord (wynik analizy jednego materiału)
```json
{
  "id": 17,
  "url": "http://samples/finfluencer-krypto.html",
  "source": "www | facebook | instagram | tiktok | youtube",
  "title": "…",
  "author": "nazwa reklamującego (profil, kanał)",
  "entity": {"name": "firma, której dotyczy materiał", "in_register": true, "on_warning_list": false},
  "module": "M1 | M2 | M3",
  "score": 0.81,
  "risk_level": "wysokie | średnie | niskie",
  "status": "nowy | w analizie | potwierdzony | odrzucony",
  "collected_at": "2026-11-21T12:00:00Z",
  "text": "pełny tekst po preprocessingu",
  "proportion": {"gain_chars": 85, "risk_chars": 29, "ratio": 0.34},
  "checklist": [
    {"id": "M2-05", "name": "…", "status": "spełniony | niespełniony | nie dotyczy",
     "reason": "…", "basis": "podstawa prawna", "weight": 0.2, "quote": "dosłowny cytat z text albo null"}
  ],
  "modules": {"M1": {"score": 0.0, "checklist": []}, "M2": {…}, "M3": {…}}
}
```
`risk_level` liczy API z `score` i progu: `score >= threshold` → wysokie, `>= threshold/2` → średnie, inaczej niskie. Domyślny `threshold` 0.5.

## Endpointy
| Metoda | Ścieżka | Opis |
|---|---|---|
| GET | `/api/records?module=&source=&risk=&status=&from=&to=&threshold=` | lista rekordów (bez `text`), najnowsze pierwsze |
| GET | `/api/records/{id}` | pełny rekord |
| PATCH | `/api/records/{id}` body `{"status": "potwierdzony"}` | zmiana statusu |
| POST | `/api/collect` body `{"url": "…", "source": "www"}` | zleca pobranie do kolejki, zwraca `{"job_id": "…"}` |
| POST | `/api/analyze-text` body `{"text": "…", "author": "…", "source": "…"}` | analiza wklejonej treści (transkrypt), zapisuje rekord |
| GET | `/api/stats/trend?days=14&threshold=` | `[{"date": "2026-11-21", "wysokie": 3, "średnie": 2, "niskie": 5}]` |
| GET | `/api/calibration?threshold=0.5&module=` | na zbiorze etykietowanym: `{"threshold":0.5,"tp":..,"fp":..,"fn":..,"tn":..,"precision":..,"recall":..,"curve":[{"threshold":0.1,"precision":..,"recall":..,"fp":..,"fn":..}]}` |
| GET | `/api/campaigns?days=90&threshold=0.5` | kampanie (ADR-006): `[{"id":1,"size":4,"authors":[..],"sources":[..],"entity":{..},"max_score":..,"risk_level":..,"first_seen":..,"last_seen":..,"reasons":[..],"shared_phrases":[..],"records":[{"id":..,"author":..,"source":..,"title":..,"score":..}]}]` |
| POST | `/internal/records` | kolektor zapisuje wynik (tylko sieć wewnętrzna) |

## Zdarzenia Socket.io
- `record:new` → rekord bez `text` (każdy nowy)
- `alert:high` → rekord bez `text`, gdy `score >= ALERT_THRESHOLD` (domyślnie 0.7)
- `record:updated` → `{id, status}`
