# ADR-002: Wymogi listy kontrolnej w YAML, nie w kodzie

- Status: przyjęta (21.11, 11:58)
- Kontekst: załącznik UKNF z listą wymogów dla informacji o ryzyku nie był dostępny; wymogi będą się zmieniać (wytyczne, nowe produkty).
- Decyzja: każdy wymóg to wpis YAML: id, nazwa, podstawa prawna, waga, warunek zastosowania, wzorce. Kod tylko je wykonuje.
- Konsekwencje: nadzorca może dodać wymóg bez programisty; każdy werdykt w UI pokazuje podstawę. Nowy moduł analityczny = nowy plik reguł + funkcja oceny.
