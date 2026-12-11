# InvestWatch

Prototype for supervising online investment-service ads: it collects finfluencer pages and posts, checks each one against a regulatory checklist and shows the supervisor a verdict backed by a verified quote.

Built at HackNation 2026 (Bydgoszcz, 21–22 November 2026) for the challenge set by UKNF, the Office of the Polish Financial Supervision Authority. Static demo: [investwatch-demo.madejski.it](https://investwatch-demo.madejski.it).

![Dashboard](docs/prezentacja/shots/dashboard.png)

## What it does

- **Checklist in three areas.** Every page, post or pasted transcript is checked for third-party advertising (finfluencers promoting a firm), risk disclosure in marketing material and investment advice given without a licence.
- **Verdict with evidence.** Each checklist item gets a status, a legal basis (MiFID II art. 24(3), Delegated Regulation 2017/565 art. 44, ESMA decision 2018/796, the Polish Act on Trading in Financial Instruments) and a quote. A quote that does not occur in the material is rejected by code.
- **Campaigns.** Posts by different authors that repeat the same script, lead to the same affiliate link or promote the same entity are grouped into one case. Near-duplicates (similarity of 80% or more) point to the original.
- **KNF public warning list.** Entities from the regulator's public warning list are recognised in the text (583 entities in the snapshot from 21.11.2026; `make registry` refreshes it).
- **One-click case note.** A one-page note for the file, printable to PDF, straight from the record view.
- **Live alerts and calibration.** High-risk material raises a live alert in the dashboard; a threshold slider recomputes false positives and false negatives on labelled samples.

| Record detail | Campaign | Case note |
|---|---|---|
| ![Detail](docs/prezentacja/shots/detal.png) | ![Campaign](docs/prezentacja/shots/kampania.png) | ![Case note](docs/prezentacja/shots/notatka.png) |

## How it works

```mermaid
flowchart LR
  W[Watch list + scheduler] --> Q[Redis / RQ queue]
  D[URL or text from dashboard] --> Q
  Q --> C[Collector: httpx, UA and proxy rotation]
  C --> X[HTML to JSON: author, date, hashtags, affiliate links]
  X --> A[Analyzer: YAML rules + optional LLM second opinion]
  A --> P[(Postgres)]
  P --> API[FastAPI + Socket.IO, campaign detection]
  API --> UI[React dashboard]
```

1. **Rules as data.** The requirements of each area live in `services/analyzer/rules/*.yaml`, each with its source. A new requirement is a file edit, not a code change (ADR-002).
2. **The model can only add evidence.** A local Gemma 3 4B (via Ollama) rates the same items. It can change an item's status only with a quote that is present in the text; invented quotes are counted and dropped (ADR-003). Without Ollama the system falls back to rules after 3 seconds.
3. **Gain-vs-risk meter.** How much of the text talks about profit and how much about risk, shown as a bar.
4. **Login walls are detected.** Social platforms usually hide posts from anonymous visitors; the collector recognises the login page and asks for pasted text instead of scoring it. Platform logins are deliberately not automated.

## Measuring quality

Rules were frozen before each blind set was written, and every tuning round got a new blind set from a separate author. At a threshold of 0.5:

| Set | Items | F1, rules only | F1, rules + model |
|---|---|---|---|
| Blind test 1 | 45 | 0.69 | 0.72 |
| Blind test 3 | 60 | 0.71 | 0.76 |
| Blind test 4 | 60 | 0.74 | 0.76 |
| Blind test 5 | 60 | 0.74 | 0.77 |

On the development set the rules reached 0.94, but on new authors they plateaued around 0.74, so tuning was stopped (ADR-005). The weakest area is advice without a licence. All sample materials, firms and people are fictitious; the KNF warning list is real public data.

## Tech stack

Python 3, FastAPI, Socket.IO, Redis + RQ, PostgreSQL 16, httpx · React 18, TypeScript, Vite, Recharts · Ollama with Gemma 3 4B (optional) · Docker Compose · pytest, Playwright · Cloudflare Workers for the static demo.

## Run it locally

Requirements: Docker with Compose v2, about 8 GB RAM. Optional: Ollama on the host with `gemma3:4b`.

```bash
make up                 # postgres, redis, collector, scheduler, analyzer, API, dashboard
open http://127.0.0.1:8088
ollama pull gemma3:4b   # optional second opinion; picked up via OLLAMA_URL in .env
```

`make up` creates `.env` from `.env.example` with a random database password. Other targets: `make test` (unit tests), `make e2e` (live alert in the browser, Playwright), `make eval-test` … `make eval-test5` (blind sets), `make registry` (refresh the KNF list), `make seed` (labelled samples through the full pipeline), `make audit` (pip-audit and npm audit).

Quick check: paste the text below into the "Wklej treść lub transkrypt" field and click "Analizuj". It should come back as high risk (no sponsorship label, referral code, profit promise without a risk warning) and raise a live alert.

```text
Zarabiam 3 tys. zł tygodniowo na platformie Orbitrade, bez żadnego ryzyka! Załóż konto z moim kodem ORBI50 z linku w bio i odbierz bonus na start.
```

## Project structure

```
services/analyzer   checklist engine, YAML rules, quote verification, LLM client, KNF registry
services/collector  fetching with retries and rotation, HTML extraction, scheduler
services/api        FastAPI, Socket.IO, campaign detection, calibration
services/web        React dashboard (also builds the static demo)
services/samples    labelled fictitious sample site and blind test sets
docs/proces         ADR 001–006, calibration reports, dependency audit
tests/e2e           Playwright scenarios and demo recording
```

## Status

Hackathon prototype, not maintained. The UI and documentation are in Polish.

More of my work: [madejski.ai](https://madejski.ai)
