# ADR-006: Wykrywanie kampanii (ten sam scenariusz u wielu autorów)

- Status: przyjęta (21.11, 13:30)
- Kontekst: pojedynczy post ocenia lista kontrolna M1–M3. Nadzorca widzi jednak dopiero razem, że czterech niezależnych z pozoru influencerów na czterech platformach powtarza ten sam scenariusz tego samego podmiotu. To sygnał zorganizowanej akcji reklamowej (najczęściej nielegalnej firmy z listy ostrzeżeń), a jedna sprawa zamiast czterech oszczędza czas analityka.
- Decyzja:
  1. Graf materiałów z ostatnich 90 dni (do 500). Krawędź, gdy materiały mają wspólny adres docelowy linku partnerskiego (bez parametrów `ref=`, bo kod polecający różni się u każdego autora), albo pokrycie 4-gramów słów (Jaccard) ≥ 0,30, albo ten sam podmiot i pokrycie ≥ 0,12.
  2. Kampania to spójna składowa z co najmniej dwoma różnymi autorami. Jeden autor powtarzający własny tekst nie jest kampanią.
  3. Wspólne frazy wycinamy z oryginalnego tekstu (pozycje słów w źródle), więc każdy cytat da się odnaleźć w materiale, jak w ADR-003.
  4. Liczymy na żądanie w `api` (`GET /api/campaigns`), bez osobnej tabeli. Normalizacja jak w regułach: bez wielkich liter i polskich znaków.
- Odrzucone: osadzenia z modelu językowego (droższe, wymagają modelu w ścieżce krytycznej, trudniej je wytłumaczyć jury i analitykowi); MinHash/LSH (przy setkach rekordów porównanie wszystkich par trwa milisekundy, LSH dodałby złożoność bez zysku).
- Konsekwencje: koszt O(n²) par; przy dziesiątkach tysięcy rekordów trzeba przejść na MinHash/LSH i zapisywać kampanie w tabeli (wyzwalacz: > 5000 rekordów w oknie). Progi wybrane na demonstracyjnym zbiorze `site/kampania/` (4 posty) i testach jednostkowych; nie mierzyliśmy ich na zbiorze ślepym, bo nie mamy etykiet kampanii.

## Po przeglądzie (21.11, 13:05)

- Pary kandydatów z odwróconego indeksu (wspólny n-gram albo link), nie wszystkie pary; n-gram obecny w ponad 50 materiałach (formułka) pomijamy, link partnerski nigdy. 500 materiałów po 1500 słów liczy się poniżej 5 s, typowe posty w milisekundach.
- Wynik trzymany 20 s w pamięci `api`, niezależnie od progu (próg zmienia tylko poziom ryzyka kampanii).
- Link partnerski łączy tylko z hostem i ścieżką. Znane ograniczenia: pojedyncze łączenie (jeden materiał może zlać dwie kampanie tego samego podmiotu), okno 500 najnowszych materiałów bez sygnału obcięcia.
