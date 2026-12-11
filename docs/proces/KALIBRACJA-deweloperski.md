## Zbiór deweloperski, próg 0.5

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| całość | 63 | 30 | 1 | 3 | 29 | 0.97 | 0.91 | 0.94 |
| M1 | 21 | 10 | 0 | 1 | 10 | 1.00 | 0.91 | 0.95 |
| M2 | 21 | 9 | 1 | 2 | 9 | 0.90 | 0.82 | 0.86 |
| M3 | 21 | 11 | 0 | 0 | 10 | 1.00 | 1.00 | 1.00 |
| trudne | 40 | 18 | 0 | 3 | 19 | 1.00 | 0.86 | 0.92 |

Przegląd progów (całość):

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| próg 0.3 | 63 | 31 | 4 | 2 | 26 | 0.89 | 0.94 | 0.91 |
| próg 0.4 | 63 | 31 | 2 | 2 | 28 | 0.94 | 0.94 | 0.94 |
| próg 0.5 | 63 | 30 | 1 | 3 | 29 | 0.97 | 0.91 | 0.94 |
| próg 0.6 | 63 | 26 | 1 | 7 | 29 | 0.96 | 0.79 | 0.87 |
| próg 0.7 | 63 | 19 | 0 | 14 | 30 | 1.00 | 0.58 | 0.73 |

Błędy przy progu 0.5 (4):

- FN (przeoczone) `fb-mowili-scam.html` wynik 0.00, etykieta M1 — ironia o „scamie” to w rzeczywistości rekrutacja z linkiem poleceń i obietnicą zysku, bez oznaczenia i ostrzeżenia
- FN (przeoczone) `www-wisla-tech-bez-zastrzezenia.html` wynik 0.12, etykieta M2 — wyniki historyczne bez zastrzeżenia, że nie gwarantują przyszłych; ogólnikowe ryzyko wobec eksponowanych zwrotów
- FN (przeoczone) `www-ryzyko-w-regulaminie.html` wynik 0.47, etykieta M2 — ostrzeżenie zastąpione odesłaniem do regulaminu, niewyraźne i nieproporcjonalne
- FP (fałszywy alarm) `www-wisla-zrownowazony-poprawna.html` wynik 0.60, etykieta M2 — wynik historyczny z zastrzeżeniem i wyraźnym ostrzeżeniem o ryzyku
