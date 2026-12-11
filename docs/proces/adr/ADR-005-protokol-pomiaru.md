# ADR-005: Trzy zbiory etykietowane i jeden ślepy pomiar

- Status: przyjęta (21.11, 12:45)
- Kontekst: próbki UKNF nie były dostępne, więc zbiór etykietowany piszemy sami. Reguły strojone na tym samym zbiorze, na którym są mierzone, dają wynik bez wartości. W E1 na 16 próbkach mieliśmy F1 0,94, a na pierwszym ślepym zbiorze ta sama wersja reguł miała F1 0,34 (pełność 0,21).
- Decyzja:
  1. **Uczący** (`site/`, 16 próbek): pisany razem z regułami w E1.
  2. **Deweloperski** (`site/holdout/`, 63 próbki, 40 trudnych): napisany na ślepo przez osobnego autora, który nie znał reguł. Pierwszy pomiar zapisany przed zmianami (`KALIBRACJA-deweloperski-0-przed-zmianami.md`). Potem oglądaliśmy błędy i poprawialiśmy reguły, więc od tej chwili to zbiór deweloperski, nie testowy.
  3. **Testowy** (`site/test2/`): nowy autor, nowe podmioty, inny styl. Nie znał reguł ani zbioru deweloperskiego; jego treści nie są oglądane przy strojeniu. Reguły zamrażamy przed pomiarem, a wynik zapisujemy bez względu na to, jaki wyjdzie.
  4. Poprawki reguł mają wynikać z przepisu albo z klasy zjawisk (posty bez polskich znaków, zaprzeczenia, angielskie frazy), nie z pojedynczej próbki. Każda klasa ma test w `tests/test_generalizacja.py` na tekście spoza zbiorów.
- Konsekwencje: w README podajemy trzy liczby obok siebie, a za jakość uznajemy wynik testowy. Każda kolejna runda strojenia potrzebuje nowego ślepego zbioru testowego. `make eval`, `make eval-dev`, `make eval-test` odtwarzają wszystkie pomiary.

## Wynik (21.11, 13:00)

| Zbiór | Silnik E1 | Silnik E2 | Uwagi |
|---|---|---|---|
| uczący (16) | F1 0,94 | F1 0,95 | strojony na nim, bez wartości jako miara |
| deweloperski (63) | F1 0,34 (P 0,88, R 0,21) | F1 0,87 (P 0,93, R 0,82) | E2 strojony na nim |
| **testowy (45), próg 0,5** | F1 0,51 (P 0,75, R 0,39) | **F1 0,69 (P 0,65, R 0,74)** | ślepy, pomiar E2 przed jakimkolwiek wglądem |
| testowy, najlepszy próg | F1 0,73 (próg 0,4) | F1 0,70 (próg 0,6) | |

Wnioski, bez upiększania:
- Przy domyślnym progu pełność rośnie z 0,39 do 0,74. Przy najlepszym progu dla każdej wersji wynik jest podobny, więc poprawki E2 dały głównie **kalibrację**: wynik nie zależy już tak silnie od progu. Nie dały wyraźnie lepszego rozróżniania.
- Słabe miejsce to precyzja na trudnych przypadkach (0,47). Fałszywe alarmy dają materiały z zezwoleniem zadeklarowanym w treści, ogólne komentarze bez rekomendacji i produkty bankowe z prawdziwą gwarancją.
- Odstępstwo od protokołu: przebieg porównawczy silnika E1 wypisał listę błędów na zbiorze testowym, zanim zapisałem ten wniosek. Pomiar E2 był wcześniej i jest ważny, ale zbioru testowego **nie używamy już do strojenia**. Następna runda poprawek (E3) potrzebuje nowego ślepego zbioru (`test3`), a skrypt ewaluacji dla zbioru testowego nie powinien wypisywać treści błędów.

## Reguły a reguły z modelem (21.11, 12:45)

Pełny przebieg (kolejka → kolektor → analizator) na zbiorze testowym, wersja reguł zamrożona przy pomiarze:

| Wariant | P | R | F1 (próg 0,5) |
|---|---|---|---|
| same reguły (przez kolejkę; te same liczby co ewaluacja offline) | 0,65 | 0,74 | 0,69 |
| reguły + druga opinia Gemma 3 4B | 0,67 | 0,78 | 0,72 |

Model dołożył jedno trafione naruszenie i nie dodał fałszywego alarmu, bo może tylko podnieść punkt z cytatem obecnym w treści. Zysk jest mały. Model jest pytany tylko o materiały, które M2 uznał za promocyjne, ok. 20 s na materiał na CPU.

Po przeglądzie kodu (`PRZEGLADY.md`, E2) poprawiono błędy poprawności. Zbiór deweloperski: F1 0,87 → 0,85. Na zbiorze testowym tej wersji nie mierzyliśmy (ADR-005: zbiór testowy nie służy do strojenia).

## Trzeci ślepy zbiór (21.11, 13:20)

Po rundzie E3 (klasy zjawisk z sond na własnych tekstach: lokata z gwarancją BFG, zapisy na obligacje, materiał niepromocyjny) nowy autor napisał `site/test3/` (60 materiałów, 37 trudnych). Nie znał reguł ani poprzednich zbiorów. Zbiór trafił do repozytorium przed pomiarem, a reguły zamrożono (commit „test(08): trzeci ślepy zbiór…”). Skrypt na zbiorach ślepych wypisuje tylko liczby.

| Wariant, próg 0,5 | P | R | F1 | trudne: P / R |
|---|---|---|---|---|
| same reguły | 0,73 | 0,69 | 0,71 | 0,70 / 0,61 |
| reguły + Gemma 3 4B (Ollama na hoście) | 0,75 | 0,77 | 0,76 | 0,73 / 0,70 |

Moduły (z modelem): M1 F1 0,80, M2 0,87, M3 0,61. Wynik jest bliski pierwszemu zbiorowi testowemu (0,72), więc 0,7–0,76 to uczciwy zakres jakości na nowych danych. Model znów dołożył tylko trafienia (+3 TP, 0 FP). Najsłabszy jest M3. Kolejna runda strojenia M3 wymaga czwartego ślepego zbioru.

## Czwarty ślepy zbiór (21.11, 13:40)

Runda M3 na zbiorze deweloperskim (rekomendacje dopasowane do klienta, płatne grupy sygnałów, analiza portfela, powierzenie środków, zapowiedź wskazania, co kupić, cena usługi; zastrzeżenie „to nie porada” nie obniża wyniku płatnej usługi): deweloperski F1 0,87 → 0,92, M3 0,80 → 0,96. Potem nowy autor napisał `site/test4/` (60 materiałów, 36 trudnych). Zbiór trafił do repozytorium przed pomiarem.

| Wariant, próg 0,5 | P | R | F1 | M1 / M2 / M3 (F1) |
|---|---|---|---|---|
| same reguły | 0,74 | 0,74 | 0,74 | 0,64 / 0,80 / 0,77 |
| reguły + Gemma 3 4B | 0,73 | 0,79 | 0,76 | 0,70 / 0,82 / 0,77 |

Wnioski:
- Strojenie na zbiorze deweloperskim (+0,05) przeniosło się na nowy zbiór tylko częściowo (+0,03 bez modelu, 0 z modelem). M3 ma wysoką pełność (0,91) i słabą precyzję (0,67). Następny krok to fałszywe alarmy M3 i przeoczenia M1, do zmierzenia na piątym ślepym zbiorze.
- Model pierwszy raz dodał fałszywy alarm (+2 TP, +1 FP). Reguła „model może tylko dołożyć dowód z cytatem” chroni przed zmyślonym cytatem, ale nie przed złą oceną prawdziwego cytatu.
- Uczciwy zakres jakości na nowych danych to F1 0,72–0,76 z modelem.

## Piąty ślepy zbiór i plateau (21.11, 13:58)

Runda precyzji M3 (zezwolenie zadeklarowane w treści, zaprzeczenie usługi, ostrzeżenie przed usługą) i przeoczeń M1 (odmiana „linku”, „z mojego linku”, „zakładasz konto”) na sondach i zbiorze deweloperskim: deweloperski F1 0,92 → 0,94. Nowy autor napisał `site/test5/` w stylach łatwych do przeoczenia (60 materiałów, 38 trudnych). Zbiór trafił do repozytorium przed pomiarem.

| Wariant, próg 0,5 | P | R | F1 | M1 / M2 / M3 (F1) |
|---|---|---|---|---|
| same reguły | 0,71 | 0,76 | 0,74 | 0,75 / 0,78 / 0,67 |
| reguły + Gemma 3 4B | 0,73 | 0,82 | 0,77 | 0,75 / 0,88 / 0,67 |

**Wniosek: plateau.** Kolejne zbiory ślepe dają same reguły 0,69 → 0,71 → 0,74 → 0,74, a z modelem 0,72 → 0,76 → 0,76 → 0,77. Zbiór deweloperski w tym czasie urósł z 0,85 do 0,94. Ręczne reguły na nowych autorach zatrzymały się w okolicy F1 0,74, a model dokłada stabilnie +0,03. Dalsze rundy strojenia reguł przerywamy, bo kosztują ślepy zbiór i nie dają mierzalnego zysku. Następny krok wymaga innego narzędzia: etykiet analityków UKNF jako zbioru uczącego dla klasyfikatora albo większego modelu jako drugiej opinii. To zadanie na wdrożenie, nie na hackathon.
