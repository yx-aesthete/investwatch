.PHONY: up down test audit eval eval-dev eval-test eval-test3 eval-test4 eval-test5 seed e2e registry materialy demo-statyczne demo-publikuj

up:            ## cały stos jedną komendą
	test -f .env || python3 scripts/make_env.py
	docker compose up --build -d

registry:      ## pobiera aktualną listę ostrzeżeń publicznych KNF i przeładowuje analizator
	python3 scripts/knf_lista_ostrzezen.py
	docker compose up --build -d analyzer

seed:          ## próbki z etykietami przez pełny przebieg (kolejka, kolektor, model); wynik w panelu kalibracji
	python3 services/samples/seed.py http://127.0.0.1:8088 $(or $(Z),wszystkie)

down:
	docker compose down

test:          ## testy silnika analitycznego
	cd services/analyzer && uvx --with pyyaml --with fastapi --with httpx pytest -q
	cd services/collector && uvx --with httpx pytest -q
	cd services/api && uvx pytest -q tests

eval:          ## ewaluacja na zbiorze etykietowanym (próg jako argument: make eval T=0.5)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) uczacy --raport ../../docs/proces/KALIBRACJA-uczacy.md

eval-dev:      ## zbiór deweloperski (63 próbki, oglądany przy strojeniu)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) deweloperski --raport ../../docs/proces/KALIBRACJA-deweloperski.md

eval-test:     ## ślepy zbiór testowy (powstał po zamrożeniu reguł; ostateczny pomiar)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) testowy --raport ../../docs/proces/KALIBRACJA-testowy.md

eval-test3:    ## trzeci ślepy zbiór (60 próbek, nowy autor; pomiar po rundzie E3, ADR-005)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) testowy3 --raport ../../docs/proces/KALIBRACJA-testowy3.md

eval-test4:    ## czwarty ślepy zbiór (60 próbek, nowy autor; pomiar po rundzie M3, ADR-005)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) testowy4 --raport ../../docs/proces/KALIBRACJA-testowy4.md

eval-test5:    ## piąty ślepy zbiór (60 próbek, nowy autor; pomiar po rundzie precyzji M3 i przeoczeń M1, ADR-005)
	cd services/analyzer && uv run --no-project --with pyyaml --with httpx python eval_samples.py $(or $(T),0.5) testowy5 --raport ../../docs/proces/KALIBRACJA-testowy5.md

e2e:           ## test E2E na działającym stosie: alert na żywo ≤ 5 s i czysta konsola (Playwright)
	cd tests/e2e && npm ci --silent && npx playwright install chromium >/dev/null && node alert-na-zywo.mjs

materialy:     ## zrzuty, prezentacja PDF i film demo z działającego stosu (po make up i make seed; wymaga ffmpeg)
	cd tests/e2e && npm ci --silent && node materialy/zrzuty.mjs ../../docs/prezentacja/shots
	cd tests/e2e && node materialy/pdf.mjs ../../docs/prezentacja/prezentacja.html ../../docs/prezentacja.pdf
	cd tests/e2e && d=$$(mktemp -d) && node materialy/nagraj.mjs $$d && ffmpeg -y -loglevel error -i "$$(ls $$d/*.webm)" -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart ../../docs/demo/investwatch-demo.mp4

demo-statyczne: ## wersja demonstracyjna bez serwera: eksport wyników z działającego stosu i build do dist-demo/
	python3 scripts/eksport_demo.py $(or $(API),http://127.0.0.1:8008)
	cd services/web && VITE_SNAPSHOT=1 npx vite build --outDir ../../dist-demo

demo-publikuj: ## publikacja dist-demo/ na Cloudflare Workers (https://investwatch-demo.madejski.it)
	cd deploy/cloudflare && npx -y wrangler@4 deploy

audit:         ## skan zależności pip i npm (wynik: docs/proces/AUDYT.md)
	for s in analyzer api collector; do echo "== $$s"; uvx pip-audit --disable-pip --no-deps -r services/$$s/requirements.txt || exit 1; done
	cd services/web && npm audit --audit-level=high
