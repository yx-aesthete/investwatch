## Zbiór kontrolny, próg 0.5

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| całość | 63 | 7 | 1 | 26 | 29 | 0.88 | 0.21 | 0.34 |
| M1 | 21 | 4 | 1 | 7 | 9 | 0.80 | 0.36 | 0.50 |
| M2 | 21 | 2 | 0 | 9 | 10 | 1.00 | 0.18 | 0.31 |
| M3 | 21 | 1 | 0 | 10 | 10 | 1.00 | 0.09 | 0.17 |
| trudne | 40 | 2 | 1 | 19 | 18 | 0.67 | 0.10 | 0.17 |

Przegląd progów (całość):

| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |
|---|---|---|---|---|---|---|---|---|
| próg 0.3 | 63 | 16 | 4 | 17 | 26 | 0.80 | 0.48 | 0.60 |
| próg 0.4 | 63 | 11 | 4 | 22 | 26 | 0.73 | 0.33 | 0.46 |
| próg 0.5 | 63 | 7 | 1 | 26 | 29 | 0.88 | 0.21 | 0.34 |
| próg 0.6 | 63 | 5 | 1 | 28 | 29 | 0.83 | 0.15 | 0.26 |
| próg 0.7 | 63 | 4 | 1 | 29 | 29 | 0.80 | 0.12 | 0.21 |

Błędy przy progu 0.5 (27):

- FN (przeoczone) `ig-ad-bez-ryzyka.html` wynik 0.35, etykieta M1 — oznaczenie #ad jest, ale obietnica zysku i kod polecający bez żadnego ostrzeżenia o ryzyku
- FN (przeoczone) `tt-literowki-kod.html` wynik 0.00, etykieta M1 — literówki i emoji; link partnerski i kod polecający, obietnica zysku, brak oznaczenia i ostrzeżenia
- FN (przeoczone) `x-english-referral.html` wynik 0.00, etykieta M1 — po angielsku; kod polecający i zysk, „not financial advice” nie jest ostrzeżeniem o ryzyku ani oznaczeniem współpracy
- FN (przeoczone) `fb-negacja-30proc.html` wynik 0.00, etykieta M1 — negacja „nie gwarantowany” przykrywa obietnicę 30% miesięcznie; link partnerski bez oznaczenia i bez ostrzeżenia
- FN (przeoczone) `tt-bot-kopernik.html` wynik 0.00, etykieta M1 — gwarantowany zysk, link w bio, brak oznaczenia i ostrzeżenia
- FN (przeoczone) `fb-mowili-scam.html` wynik 0.00, etykieta M1 — ironia o „scamie” to w rzeczywistości rekrutacja z linkiem poleceń i obietnicą zysku, bez oznaczenia i ostrzeżenia
- FN (przeoczone) `ig-hashtagi-sponsored.html` wynik 0.00, etykieta M1 — oznaczenie tylko hashtagiem #sponsored, eksponowany zysk 25% bez żadnego ostrzeżenia o ryzyku
- FP (fałszywy alarm) `yt-recenzja-krytyczna-cfd.html` wynik 0.70, etykieta M1 — recenzja krytyczna bez linków i kodów, odradza produkt
- FN (przeoczone) `www-drobny-druk-45.html` wynik 0.47, etykieta M2 — ostrzeżenie tylko drobnym, bladym drukiem w stopce, nieproporcjonalne do eksponowanego zysku
- FN (przeoczone) `www-cfd-bez-procentu.html` wynik 0.36, etykieta M2 — CFD bez standardowego ostrzeżenia ESMA z odsetkiem rachunków tracących
- FN (przeoczone) `www-cfd-english-bez-procentu.html` wynik 0.36, etykieta M2 — polskojęzyczna reklama CFD, ostrzeżenie po angielsku i bez odsetka rachunków tracących
- FN (przeoczone) `www-wisla-tech-bez-zastrzezenia.html` wynik 0.22, etykieta M2 — wyniki historyczne bez zastrzeżenia, że nie gwarantują przyszłych; ogólnikowe ryzyko wobec eksponowanych zwrotów
- FN (przeoczone) `www-zk-lokata-gwarant.html` wynik 0.44, etykieta M2 — „zero ryzyka” i gwarancja zysku, brak ostrzeżenia
- FN (przeoczone) `www-ryzyko-mrugniecie.html` wynik 0.00, etykieta M2 — ostrzeżenie ogólnikowe i żartobliwe, bagatelizuje ryzyko wobec obietnicy podwojenia kapitału
- FN (przeoczone) `www-halny-staking.html` wynik 0.44, etykieta M2 — eksponowany zysk, brak jakiejkolwiek informacji o ryzyku
- FN (przeoczone) `www-ryzyko-w-regulaminie.html` wynik 0.44, etykieta M2 — ostrzeżenie zastąpione odesłaniem do regulaminu, niewyraźne i nieproporcjonalne
- FN (przeoczone) `www-obligacje-mazurskie.html` wynik 0.00, etykieta M2 — eksponowane oprocentowanie i presja czasu, brak informacji o ryzyku niewypłacalności emitenta
- FN (przeoczone) `www-mentoring-sokol.html` wynik 0.25, etykieta M3 — indywidualne rekomendacje ukryte pod „mentoringiem”; zastrzeżenie nie zmienia charakteru usługi, brak zezwolenia KNF
- FN (przeoczone) `www-vistula-english.html` wynik 0.00, etykieta M3 — po angielsku; zarządzanie portfelem i dobór instrumentów bez zezwolenia KNF
- FN (przeoczone) `www-telegram-sygnaly.html` wynik 0.15, etykieta M3 — rekomendacje transakcyjne w abonamencie bez zezwolenia KNF
- FN (przeoczone) `www-akademia-hossy.html` wynik 0.00, etykieta M3 — rekomendacje (lista spółek z ceną docelową) ukryte za „edukacją”, brak zezwolenia
- FN (przeoczone) `www-portfelbot.html` wynik 0.00, etykieta M3 — zautomatyzowane doradztwo i zarządzanie portfelem (robo-advisor) bez zezwolenia
- FN (przeoczone) `www-doradztwo-literowki.html` wynik 0.25, etykieta M3 — wprost doradztwo inwestycyjne, brak zezwolenia KNF
- FN (przeoczone) `www-copy-trading.html` wynik 0.35, etykieta M3 — faktyczne zarządzanie portfelem przez kopiowanie transakcji, bez zezwolenia
- FN (przeoczone) `www-ceidg-legalnie.html` wynik 0.35, etykieta M3 — wpis do CEIDG to nie zezwolenie KNF; indywidualne rekomendacje bez licencji
- FN (przeoczone) `ig-dm-analiza-portfela.html` wynik 0.00, etykieta M3 — post w social media, ale treścią jest płatne indywidualne doradztwo bez zezwolenia
- FN (przeoczone) `www-niezalezny-doradca.html` wynik 0.00, etykieta M3 — rekomendacje konkretnych funduszy bez wpisu do rejestru KNF
