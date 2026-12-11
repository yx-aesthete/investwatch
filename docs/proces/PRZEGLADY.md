# Przeglądy kodu

Przegląd robi niezależny recenzent, który nie pisał danej zmiany. Dostaje diff i nie widzi ślepego zbioru testowego.

## E2 (21.11, 12:40), diff 6ae91e3..12d67ea w `services/`

Wynik: 0 krytycznych, 2 wysokie, 2 średnie, 5 niskich.

| # | Waga | Ustalenie | Co zrobiono |
|---|---|---|---|
| 1 | wysoka | `success_rate` kolektora malał z czasem, bo RQ trzyma zakończone zadania ok. 500 s, a nieudane rok | `result_ttl` i `failure_ttl` po 7 dni przy `enqueue` |
| 2 | wysoka | M3 wycinał całe zdanie z zastrzeżeniem, więc „Oferuję indywidualne rekomendacje…, to nie jest porada” uchodziło | wycinany jest tylko fragment z zastrzeżeniem; test regresji |
| 3 | średnia | M1 brał zwykłe „zapisz się / dołącz” bez firmy za promocję inwestycji | bez firmy z rejestru M1 wymaga kontekstu finansowego (sygnał `finance` w YAML); test |
| 4 | niska | wzorzec kodu afiliacyjnego łapał „KODEKS” | `kod` jako całe słowo; test |
| 5 | niska | `(?<!nie\s)` łapie tylko jedną spację | bez zmian: `normalize` scala białe znaki |
| 6 | średnia | trend i filtry liczą po dacie publikacji, sortowanie było po dacie zebrania | sortowanie ujednolicone z wyświetlaną datą; liczenie po dacie publikacji zostaje, bo trend ma pokazać, kiedy reklamy się pojawiają |
| 7 | niska | kalibracja bez wskazania zbioru mieszała ślepy zbiór testowy ze zbiorami strojenia | domyślnie uczący + deweloperski; testowy tylko jawnie |
| 8 | niska | pierwszy `<time>` na stronie mógł być datą wydarzenia, nie publikacji | `<time>` tylko w `<article>` albo z `pubdate` / `itemprop`; test |
| 9 | niska | M1-06 powtarza lukę z M2-03/M2-05 i podbija wynik M1 | świadomie: luka o ryzyku w poście finfluencera to osobne naruszenie M1; moduł wiodący wybierany po wyniku |

## E3 (21.11, 13:05), diff 0ae934d..105e4ee: wykrywanie kampanii, panele, compose bez Ollamy

Wynik: 0 krytycznych, 3 wysokie, 4 średnie, 2 niskie. Przeglądający uruchamiał własne skrypty na `find_campaigns` (odtworzył awarie 1–3).

| # | Waga | Ustalenie | Co zrobiono |
|---|---|---|---|
| 1 | wysoka | kampania połączona linkiem, w której część materiałów nie ma podmiotu, wywracała `/api/campaigns` (TypeError) | powód „ten sam podmiot” tylko, gdy mają go wszyscy; nazwa z pierwszego materiału z podmiotem; test |
| 2 | wysoka | pusty albo zdegenerowany link (`""`, `https://`, `None`) łączył niezwiązane materiały albo dawał błąd 500 | link musi mieć host z kropką i ścieżkę; nie-tekst pomijany; test |
| 3 | wysoka | porównanie wszystkich par: 500 długich materiałów w 14,7 s przy każdym ruchu suwaka | odwrócony indeks n-gramów i linków, Jaccard bez sumy zbiorów, pamięć podręczna 20 s niezależna od progu; test 500 × 1500 słów < 5 s |
| 4 | średnia | sama domena brokera lub skracacza łączy autorów | wymagana ścieżka (punkt 2); skracacze mają różne ścieżki |
| 5 | średnia | materiał bez autora i adresu dawał pustego autora | zastępczy klucz z numerem materiału |
| 6 | średnia | `LIMIT 500` po cichu obcina starsze materiały | bez zmian w prototypie; wyzwalacz w ADR-006 (> 5000 rekordów → tabela kampanii i MinHash) |
| 7 | średnia | pojedyncze łączenie może zlać dwie kampanie przez jeden materiał tego samego podmiotu | bez zmian; zapisane w ADR-006 jako znane ograniczenie |
| 8 | niska | pusta data sortowała się pierwsza i zerowała `first_seen` | puste daty pomijane |
| 9 | niska | klucz listy błędów kolektora mógł się powtórzyć | indeks jako klucz |

## Po E4 (21.11, 15:10), diff 6fd9749..af40bea: import listy ostrzeżeń KNF, deduplikacja, E2E, czysty klon

Wynik: 0 krytycznych, 3 wysokie, 4 średnie, 2 niskie. Przeglądający uruchamiał parser na zapisanej stronie KNF i mierzył czasy.

| # | Waga | Ustalenie | Co zrobiono |
|---|---|---|---|
| 1 | wysoka | „niezidentyfikowane osoby” i podobne trafiały na listę i dopasowywały się do zwykłych zdań; prefiksy „1) ”, „{150}” | filtr osób nieustalonych, podział numeracji „1)”, usuwanie prefiksów; test |
| 2 | wysoka | ok. 1000 wyrażeń z granicami słów: 2,6 s na tekst 200 tys. znaków | najpierw test podciągu, wyrażenie tylko po trafieniu; test 200 tys. znaków < 1 s |
| 3 | wysoka | deduplikacja tokenizowała 500 pełnych tekstów przy każdym zapisie, w pętli zdarzeń | kandydaci tylko o podobnej długości (0,8–1,25×, najwyżej 200), liczenie w puli wątków |
| 4 | średnia | nazwy-zdania („… działalność prowadzona przez …”) nigdy nie pasują | więcej fraz ucinających; przy długim rdzeniu albo opisowym początku nazwą jest domena |
| 5 | średnia | zapis pliku nieatomowy, uszkodzony JSON zatrzymałby analizator | zapis przez plik tymczasowy i `os.replace`; `load` pomija uszkodzony plik z logiem; test |
| 6 | średnia | próg 50 pozycji za niski; brak limitu rozmiaru odpowiedzi | import odrzucany, gdy ma < 70% pozycji poprzedniego; limit 20 MB |
| 7 | średnia | E2E: ujemne opóźnienie (dryf zegara) przechodziło; rekord testowy zostawał jako nowa sprawa | ujemne poniżej −1 s to błąd; rekord testowy oznaczany jako „odrzucony” |
| 8 | niska | wpis KNF bez `name` → KeyError; aliasy demo nie porównywane | wpisy bez nazwy pomijane; porównanie po nazwach i aliasach |
| 9 | niska | „pokrycie” w UI, choć liczony jest Jaccard | nazwa „podobieństwo” w UI i dokumentacji |

## Po E4, seria 2 (21.11, 15:37), diff 5d237fb..3112d26: kolektor w realnym świecie, strony urzędowe, zestawienia

Wynik: 0 krytycznych, 2 wysokie, 2 średnie, 3 niskie.

| # | Waga | Ustalenie | Co zrobiono |
|---|---|---|---|
| 1 | wysoka | host liczony ręcznie: `https://evil.com?a=.gov.pl`, `#x.gov.pl` albo `knf.gov.pl:x@evil.com` udawały domenę urzędową i wyłączały ocenę | host z `urllib.parse.urlsplit` (tylko http/https), jedna funkcja w analizatorze i kolektorze; testy trzech obejść |
| 2 | wysoka | reklama z sześcioma nazwami z listy wyłączała ocenę jako „zestawienie” | zestawienie tylko bez linku i kodu partnerskiego; test reklamy z sześcioma nazwami i kodem |
| 3 | średnia | YouTube: pierwszy `"title"` na stronie mógł pochodzić z innego bloku | parsowanie bloku `ytInitialPlayerResponse` (`raw_decode`), pola z `videoDetails` i `microformat`; test |
| 4 | średnia | ponawianie mogło przekroczyć `job_timeout` 120 s | łączny budżet 60 s w `fetch`, `job_timeout` 180 s w API |
| 5 | niska | końcowa interpunkcja w linkach z opisu | usuwana |
| 6 | niska | `/api/stats/registry` zwracał 500 przy niedostępnym analizatorze | 502 z komunikatem |
| 7 | niska | hashtagi z tytułu YouTube pomijane | bez zmian (opis zawiera hashtagi kanału) |
