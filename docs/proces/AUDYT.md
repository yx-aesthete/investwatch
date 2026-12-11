# Audyt zależności

| Data | Narzędzie | Zakres | Wynik |
|---|---|---|---|
| 21.11 12:06 | pip-audit 2.x (`--disable-pip --no-deps`, pełne drzewo przypięte przez `uv pip compile`) | analyzer, api, collector | 0 znanych podatności (wcześniej: starlette 0.41.3 z 4 podatnościami → podbite do 1.10.0) |
| 21.11 12:10 | npm audit `--audit-level=high` | web | 0 podatności |
| 21.11 13:29 | `make audit` (pip-audit + npm audit), po E3/E4 | analyzer, api, collector, web | 0 znanych podatności |

Polecenie: `make audit`. Sekrety tylko w `.env` (w `.gitignore`), wzór w `.env.example`.
