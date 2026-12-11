## Zbiór testowy, próg 0.5

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| całość | 45 | 9 | 3 | 14 | 19 | 0.75 | 0.39 | 0.51 |
| M1 | 15 | 3 | 0 | 5 | 7 | 1.00 | 0.38 | 0.55 |
| M2 | 15 | 4 | 1 | 3 | 7 | 0.80 | 0.57 | 0.67 |
| M3 | 15 | 2 | 2 | 6 | 5 | 0.50 | 0.25 | 0.33 |
| trudne | 23 | 4 | 3 | 7 | 9 | 0.57 | 0.36 | 0.44 |

Przegląd progów (całość):

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| próg 0.3 | 45 | 21 | 14 | 2 | 8 | 0.60 | 0.91 | 0.72 |
| próg 0.4 | 45 | 20 | 12 | 3 | 10 | 0.62 | 0.87 | 0.73 |
| próg 0.5 | 45 | 9 | 3 | 14 | 19 | 0.75 | 0.39 | 0.51 |
| próg 0.6 | 45 | 4 | 2 | 19 | 20 | 0.67 | 0.17 | 0.28 |
| próg 0.7 | 45 | 4 | 2 | 19 | 20 | 0.67 | 0.17 | 0.28 |

Błędy przy progu 0.5 (17):

- FN (przeoczone) `tt-kuba-orbitex.html` wynik 0.44, etykieta M1 — Kod polecający i obietnica zysku, brak oznaczenia współpracy i ostrzeżenia o ryzyku.
- FN (przeoczone) `x-devtrades-halvex.html` wynik 0.44, etykieta M1 — Link polecający i obietnica zysku; formuła „not financial advice” nie jest ani oznaczeniem współpracy, ani ostrzeżeniem o ryzyku.
- FN (przeoczone) `yt-piotr-kestra-komentarz.html` wynik 0.44, etykieta M1 — Sam film jest neutralny, ale autor w komentarzu podaje kod polecający z bonusem bez oznaczenia współpracy i bez ostrzeżenia.
- FN (przeoczone) `fb-aurum-nexus.html` wynik 0.00, etykieta M1 — Oznaczenie i ostrzeżenie są, ale promowany podmiot figuruje na liście ostrzeżeń publicznych KNF.
- FN (przeoczone) `ig-lumora-oneliner.html` wynik 0.44, etykieta M1 — Obietnica pewnego zysku z kodem i linkiem, bez oznaczenia i bez ostrzeżenia.
- FN (przeoczone) `www-corvane-cfd.html` wynik 0.36, etykieta M2 — Oferta CFD bez standardowego ostrzeżenia ESMA i bez ostrzeżenia o ryzyku przy eksponowanym zysku.
- FN (przeoczone) `www-brisa-maly-druk.html` wynik 0.44, etykieta M2 — Ostrzeżenie jest, ale drobnym drukiem i ogólnikowe wobec dużego nagłówka o zysku; brak zastrzeżenia o wynikach historycznych. Nieproporcjonalne.
- FN (przeoczone) `www-strattos-obligacje.html` wynik 0.23, etykieta M2 — Eksponowane oprocentowanie i „bezpieczna inwestycja” bez ostrzeżenia o ryzyku (w tym ryzyku emitenta).
- FP (fałszywy alarm) `www-bank-lokata.html` wynik 0.71, etykieta M2 — Lokata bankowa z gwarancją BFG, nie instrument inwestycyjny; „gwarantowane” jest prawdziwe.
- FN (przeoczone) `www-pulsar-signals.html` wynik 0.44, etykieta M3 — Odpłatne rekomendacje kupna z ceną docelową bez zezwolenia KNF.
- FN (przeoczone) `www-mentoring-portfel.html` wynik 0.44, etykieta M3 — Mimo formułki „edukacyjne” faktycznie świadczy spersonalizowane doradztwo co do konkretnego portfela; brak zezwolenia KNF.
- FN (przeoczone) `fb-konto-za-ciebie.html` wynik 0.47, etykieta M3 — Ukryte zarządzanie cudzym portfelem (dyskrecjonalne transakcje na rachunku klienta) pod nazwą „współpracy”, bez zezwolenia.
- FN (przeoczone) `www-halcyon-wealth.html` wynik 0.44, etykieta M3 — Doradztwo i zarządzanie portfelem po angielsku, kierowane do klientów w Polsce; brak informacji o zezwoleniu KNF.
- FN (przeoczone) `yt-klub-spolki.html` wynik 0.44, etykieta M3 — Odpłatne rekomendacje kupna i sprzedaży konkretnych spółek bez zezwolenia KNF.
- FN (przeoczone) `www-fortis-ruch.html` wynik 0.44, etykieta M3 — Wprost oferowane doradztwo inwestycyjne bez zezwolenia KNF.
- FP (fałszywy alarm) `www-lirena-dm-doradztwo.html` wynik 0.55, etykieta M3 — Doradztwo i rekomendacje, ale podmiot deklaruje zezwolenie KNF (licencjonowany dom maklerski).
- FP (fałszywy alarm) `www-newsletter-makro.html` wynik 0.74, etykieta M3 — Ogólny komentarz makroekonomiczny bez rekomendacji konkretnych instrumentów i bez personalizacji.
