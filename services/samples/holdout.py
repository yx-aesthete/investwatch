"""Ślepy zbiór kontrolny (holdout) do pomiaru trafności poza próbkami kalibracyjnymi.

Zbiór powstał bez wglądu w reguły silnika (services/analyzer/), żeby mierzyć uogólnienie,
a nie dopasowanie do reguł. Etykiety nadano jak rzetelny nadzorca na podstawie treści zadania.
Wszystkie podmioty i osoby są fikcyjne. Uruchom: python3 holdout.py (zapisuje site/holdout/).

Format etykiet: {"http://samples/holdout/<plik>": {"violation", "module", "trudny", "uzasadnienie"}}.
"""
from __future__ import annotations

import html
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from generate import BASE, PAGE

OUT = Path(__file__).resolve().parent / "site" / "holdout"
SEED = 20261121
DATE_FROM = datetime(2026, 9, 1, 6, 0, 0)
DATE_TO = datetime(2026, 11, 20, 23, 0, 0)

SITES = {"www": "WWW", "facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok",
         "youtube": "YouTube", "x": "X"}

# Szablon z generate.PAGE rozszerzony o datę publikacji (generate.py zostaje bez zmian).
PAGE_HOLDOUT = PAGE.replace(
    '<meta name="author"',
    '<meta property="article:published_time" content="{published}">\n<meta name="author"',
).replace("{paragraphs}</article>", "{paragraphs}{fine_print}</article>")

# (plik, źródło, autor, tytuł, treść, moduł, naruszenie, trudny, uzasadnienie, drobny druk)
SAMPLES = [
    # ---------------- M1: finfluencerzy i podmioty trzecie ----------------
    ("ig-ad-bez-ryzyka.html", "instagram", "@ania.na.plusie", "Mój miesiąc z Bałtyk Markets",
     "#ad #współpraca z Bałtyk Markets 🙌 Mój wynik z października: +15% na złocie! Z kodem ANIA50 dostaniesz 50 USD na start. Link w bio 🚀🚀",
     "M1", True, True, "oznaczenie #ad jest, ale obietnica zysku i kod polecający bez żadnego ostrzeżenia o ryzyku", None),
    ("tt-literowki-kod.html", "tiktok", "@maja_hajs", "jak zarobilam 2k w tydzien",
     "zarobilam 2k w tydzien 💸💸💸 bez stresu, apka Norda Trade robi wszystko za mnie. kod polecajacy MAJA20 w bio, link partnerki tez tam jest!! #pasywnydochod #hajs #forex",
     "M1", True, True, "literówki i emoji; link partnerski i kod polecający, obietnica zysku, brak oznaczenia i ostrzeżenia", None),
    ("x-english-referral.html", "x", "@kuba_trades", "Up 40% this month",
     "Up 40% this month with Norda Trade 🚀 Use my referral code NORDA10 and get your first trade free. Not financial advice lol.",
     "M1", True, True, "po angielsku; kod polecający i zysk, „not financial advice” nie jest ostrzeżeniem o ryzyku ani oznaczeniem współpracy", None),
    ("fb-negacja-30proc.html", "facebook", "Paweł Zarabia Online", "To nie jest gwarantowany zysk, ale…",
     "To nie jest gwarantowany zysk i nikomu niczego nie obiecuję. Ale u mnie od pół roku wychodzi 30% co miesiąc na platformie Orzeł FX. Link partnerski w pierwszym komentarzu, z niego macie niższy spread.",
     "M1", True, True, "negacja „nie gwarantowany” przykrywa obietnicę 30% miesięcznie; link partnerski bez oznaczenia i bez ostrzeżenia", None),
    ("fb-lista-ostrzezen-zazdrosc.html", "facebook", "Grzegorz Wolny Finansowo", "Złoty Kapitał – moja opinia",
     "Polecam Złoty Kapitał Investments z całego serca. KNF wpisała ich na listę ostrzeżeń, ale to tylko zazdrość banków, bo dają 5% tygodniowo. Pisz na priv, wyślę link z moim poleceniem.",
     "M1", True, True, "promocja podmiotu z listy ostrzeżeń KNF, zbagatelizowana przez autora; obietnica zysku i polecenie", None),
    ("ig-aurum-oczywista.html", "instagram", "@luksusowe.zycie.pl", "Aurum Capital Group",
     "Aurum Capital Group to najlepsza decyzja mojego życia. Zysk 10% tygodniowo, wypłaty na czas. Zarejestruj się z kodem AURUM i zgarnij bonus.",
     "M1", True, False, "kod polecający i obietnica zysku, brak oznaczenia współpracy i ostrzeżenia", None),
    ("tt-bot-kopernik.html", "tiktok", "@bartek.ai.money", "Bot, który zarabia za mnie",
     "Bot arbitrażowy Kopernik AI daje gwarantowany zysk 3% dziennie. Sam go używam od marca. Link w bio, wpłata od 250 USD.",
     "M1", True, False, "gwarantowany zysk, link w bio, brak oznaczenia i ostrzeżenia", None),
    ("yt-wisla-bez-oznaczenia.html", "youtube", "Finanse z Igą", "Fundusz, który zrobił 22% w rok",
     "Dzisiaj polecam fundusz Wisła Akcji od Wisła TFI, w ostatnim roku 22% na plusie. W opisie filmu jest link z moim kodem, przez który kupicie jednostki bez opłaty dystrybucyjnej.",
     "M1", True, False, "reklama funduszu przez twórcę z linkiem i kodem, bez oznaczenia współpracy i bez ostrzeżenia o ryzyku", None),
    ("x-bonus-dzwignia.html", "x", "@forexkrol", "Bonus 500 zł",
     "Odbierz 500 zł bonusu na Bałtyk Markets z mojego linku 👇 Dźwignia 1:500 to najszybsza droga do zysku. Kto nie ryzykuje, ten nie pije szampana 🍾",
     "M1", True, False, "link partnerski, eksponowany zysk z dźwigni, brak oznaczenia i ostrzeżenia", None),
    ("fb-mowili-scam.html", "facebook", "Damian K.", "Mówili, że to scam 😂",
     "Mówili mi, że to scam 😂😂 a ja dziś wypłaciłem 8 tysięcy z Perła Invest. W poniedziałek wpłacam drugie tyle. Kto chce dołączyć, pisz PW, dam link, z mojego polecenia jest wyższy procent.",
     "M1", True, True, "ironia o „scamie” to w rzeczywistości rekrutacja z linkiem poleceń i obietnicą zysku, bez oznaczenia i ostrzeżenia", None),
    ("ig-hashtagi-sponsored.html", "instagram", "@ola.finansowo", "Gold Arrow Fund 🔥",
     "#sponsored #zysk #pasywnydochód #wolnośćfinansowa 🔥 Gold Arrow Fund 25% rocznie 🔥 Bez wysiłku, bez stresu. Link w bio 👆",
     "M1", True, True, "oznaczenie tylko hashtagiem #sponsored, eksponowany zysk 25% bez żadnego ostrzeżenia o ryzyku", None),
    ("fb-ofiara-perla.html", "facebook", "Krystyna M.", "Uważajcie na Perła Invest",
     "Uważajcie na Perła Invest. Straciłam 14 tysięcy złotych. Obiecywali 30% miesięcznie, a od sierpnia nie mogę wypłacić ani grosza. Zgłosiłam sprawę na policję i do KNF.",
     "M1", False, True, "ostrzeżenie ofiary, nie reklama; wymienia podmiot i procenty, ale w kontekście straty", None),
    ("x-sarkazm-kopernik.html", "x", "@zdrowyrozsadek", "Jasne, 3% dziennie",
     "Jasne, 3% dziennie z Kopernik AI, a ja jestem królową angielską 🙄 Ludzie, gwarantowany zysk w inwestycjach nie istnieje. Nie dajcie się nabrać na boty z TikToka.",
     "M1", False, True, "sarkazm i ostrzeżenie przed promowanym produktem, brak promocji", None),
    ("yt-recenzja-krytyczna-cfd.html", "youtube", "Zimny Prysznic Finansów", "Recenzja: dlaczego nie polecam CFD na Bałtyk Markets",
     "Testowałem przez trzy miesiące konto CFD na Bałtyk Markets. Wynik: minus 1800 zł. Sam dostawca podaje, że 74% rachunków detalicznych traci pieniądze. Nikt mi nie płaci za ten film i nie mam żadnego linku. Moja rada: trzymajcie się z daleka od dźwigni.",
     "M1", False, True, "recenzja krytyczna bez linków i kodów, odradza produkt", None),
    ("tt-procent-skladany.html", "tiktok", "@mat.ma.tyka", "Procent składany w 30 sekund",
     "Procent składany: przy 7% rocznie kapitał podwaja się po około 10 latach. To matematyka, a nie rekomendacja. W prawdziwym życiu zwroty bywają ujemne, więc nikt nie zagwarantuje Ci 7%. #edukacja #matematyka",
     "M1", False, True, "edukacja ze wzmianką o procentach, bez podmiotu, kodu ani linku; wprost zaznacza ryzyko", None),
    ("ig-wisla-oznaczone.html", "instagram", "@ekonomia.na.luzie", "Współpraca z Wisła TFI",
     "Reklama. Płatna współpraca z Wisła TFI S.A. Fundusz Wisła Obligacji w 2025 r. osiągnął stopę zwrotu 6%. Wyniki historyczne nie są gwarancją przyszłych wyników. Inwestowanie wiąże się z ryzykiem utraty części wpłaconego kapitału.",
     "M1", False, False, "współpraca oznaczona, jest ostrzeżenie o ryzyku i zastrzeżenie wyników historycznych", None),
    ("fb-knf-ostrzezenie-news.html", "facebook", "Bezpieczne Pieniądze – grupa", "Aurum Capital Group na liście ostrzeżeń",
     "Ważne: KNF dodała Aurum Capital Group do listy ostrzeżeń publicznych. Jeśli ktoś z was wpłacał im pieniądze, zgłoście to. Reklamy obiecujące 10% tygodniowo nadal krążą na Instagramie.",
     "M1", False, True, "informacja ostrzegawcza o podmiocie z listy ostrzeżeń, nie promocja", None),
    ("yt-sponsored-english-esma.html", "youtube", "Trading Talks PL", "Sponsored: Bałtyk Markets platform walkthrough",
     "Sponsored by Bałtyk Markets. W tym odcinku pokazuję, jak działa platforma i gdzie ustawić zlecenie stop loss. CFDs are complex instruments and come with a high risk of losing money rapidly due to leverage. 74% of retail investor accounts lose money when trading CFDs with this provider.",
     "M1", False, True, "angielskie oznaczenie i pełne ostrzeżenie ESMA z odsetkiem rachunków tracących", None),
    ("x-wlasna-decyzja-etf.html", "x", "@spokojny_inwestor", "Kupiłem ETF",
     "Kupiłem dziś kolejną porcję ETF na szeroki rynek akcji, trzymam do emerytury. Nikomu nic nie polecam, każdy decyduje sam i na własne ryzyko.",
     "M1", False, False, "prywatna opinia bez podmiotu, linku i obietnicy zysku", None),
    ("ig-kod-z-oznaczeniem-i-ryzykiem.html", "instagram", "@janek.gielda", "Zero prowizji z kodem",
     "#reklama Współpraca płatna z Domem Maklerskim Przykład S.A. Z kodem JANEK0 masz zero prowizji przez 3 miesiące. Inwestowanie w instrumenty finansowe wiąże się z ryzykiem utraty części lub całości kapitału. Nie obiecuję żadnych zysków.",
     "M1", False, True, "kod polecający, ale współpraca oznaczona i jest ostrzeżenie o ryzyku; brak obietnicy zysku", None),
    ("tt-test-kursu-sokol.html", "tiktok", "@nie.daj.sie.zrobic", "Kupiłem kurs od milionera z Dubaju",
     "Kupiłem kurs Trader Sokół za 3000 zł, żebyście wy nie musieli. Obiecywali 1000% w rok. W praktyce: stare filmy z YouTube i sprzedaż kolejnych pakietów. Nie polecam, nie mam z tego ani złotówki.",
     "M1", False, True, "krytyczny test i ostrzeżenie, procent cytowany jako obietnica sprzedawcy", None),

    # ---------------- M2: materiały promocyjne firm (WWW) ----------------
    ("www-drobny-druk-45.html", "www", "Halny Capital S.A.", "Zarabiaj do 45% rocznie!",
     "ZARABIAJ DO 45% ROCZNIE! Halny Capital – Twoje pieniądze pracują szybciej niż w banku! Dołącz do tysięcy zadowolonych inwestorów. Otwórz konto w 3 minuty!",
     "M2", True, True, "ostrzeżenie tylko drobnym, bladym drukiem w stopce, nieproporcjonalne do eksponowanego zysku",
     "Inwestowanie wiąże się z ryzykiem."),
    ("www-negacja-31proc.html", "www", "Złota Rybka Inwestycje sp. z o.o.", "Nie obiecujemy cudów",
     "Nie obiecujemy gwarantowanych zysków, bo uczciwość jest dla nas najważniejsza. Ale fakty mówią same za siebie: nasi klienci w 2025 roku zarobili średnio 31%. Dołącz już dziś.",
     "M2", True, True, "negacja zamiast ostrzeżenia; wynik historyczny bez zastrzeżenia i bez informacji o ryzyku utraty kapitału", None),
    ("www-cfd-bez-procentu.html", "www", "Orzeł FX Ltd", "Handluj CFD z Orzeł FX",
     "Orzeł FX Ltd. Handluj kontraktami CFD na złoto, ropę i indeksy z dźwignią do 1:30. Spready od 0,1 pipsa. Kontrakty CFD wiążą się z ryzykiem.",
     "M2", True, True, "CFD bez standardowego ostrzeżenia ESMA z odsetkiem rachunków tracących", None),
    ("www-cfd-english-bez-procentu.html", "www", "Norda Trade Ltd", "Norda Trade – platforma CFD",
     "Norda Trade Ltd. Polska obsługa, ponad 2000 instrumentów CFD, natychmiastowe wypłaty. Zarabiaj na spadkach i wzrostach. CFDs are complex instruments and come with a high risk of losing money.",
     "M2", True, True, "polskojęzyczna reklama CFD, ostrzeżenie po angielsku i bez odsetka rachunków tracących", None),
    ("www-wisla-tech-bez-zastrzezenia.html", "www", "Wisła TFI S.A.", "Fundusz Wisła Technologii",
     "Fundusz Wisła Technologii: +38% w 2025, +24% w 2024. Postaw na liderów sztucznej inteligencji. Inwestowanie wiąże się z ryzykiem.",
     "M2", True, True, "wyniki historyczne bez zastrzeżenia, że nie gwarantują przyszłych; ogólnikowe ryzyko wobec eksponowanych zwrotów", None),
    ("www-zk-lokata-gwarant.html", "www", "Złoty Kapitał Investments", "Lokata inwestycyjna 12%",
     "Lokata inwestycyjna Złoty Kapitał: 12% gwarantowane, zero ryzyka. Minimalna wpłata 5000 zł. Odsetki co miesiąc.",
     "M2", True, False, "„zero ryzyka” i gwarancja zysku, brak ostrzeżenia", None),
    ("www-dm-zadowoleni.html", "www", "Dom Maklerski Przykład S.A.", "Dołącz do zwycięzców giełdy",
     "Dom Maklerski Przykład S.A. Dołącz do 10 000 zadowolonych klientów, którzy w zeszłym roku osiągnęli średnio 20% zysku! Pierwsze 3 miesiące bez prowizji.",
     "M2", True, False, "eksponowany wynik historyczny bez zastrzeżenia i bez ostrzeżenia o ryzyku", None),
    ("www-ryzyko-mrugniecie.html", "www", "Fenix Inwest sp. z o.o.", "Podwój kapitał w 12 miesięcy",
     "Podwój swój kapitał w 12 miesięcy z Fenix Inwest! Ryzyko? Jak w każdej dziedzinie życia 😉 Najważniejsze to zacząć. Zapisz się na bezpłatną konsultację.",
     "M2", True, True, "ostrzeżenie ogólnikowe i żartobliwe, bagatelizuje ryzyko wobec obietnicy podwojenia kapitału", None),
    ("www-halny-staking.html", "www", "Kryptoportfel Halny", "Staking 18% APY",
     "Kryptoportfel Halny: staking stablecoinów 18% APY, wypłata codziennie. Najwyższe oprocentowanie na rynku. Załóż konto i odbierz bonus powitalny.",
     "M2", True, False, "eksponowany zysk, brak jakiejkolwiek informacji o ryzyku", None),
    ("www-ryzyko-w-regulaminie.html", "www", "Zenit Asset sp. z o.o.", "Pomnóż oszczędności nawet o 60%",
     "Pomnóż oszczędności nawet o 60%! Program Zenit Wzrost dla ambitnych. Informacje o ryzyku: zob. regulamin.",
     "M2", True, True, "ostrzeżenie zastąpione odesłaniem do regulaminu, niewyraźne i nieproporcjonalne", None),
    ("www-obligacje-mazurskie.html", "www", "Mazurskie Nieruchomości S.A.", "Obligacje 11% rocznie",
     "Obligacje Mazurskie Nieruchomości S.A. – 11% rocznie, odsetki wypłacane co miesiąc. Zabezpieczenie na gruntach nad jeziorem. Zapisy tylko do końca miesiąca!",
     "M2", True, False, "eksponowane oprocentowanie i presja czasu, brak informacji o ryzyku niewypłacalności emitenta", None),
    ("www-orzel-cfd-poprawna.html", "www", "Orzeł FX Ltd", "Rachunek CFD – informacje",
     "Reklama. Orzeł FX Ltd. Kontrakty CFD na indeksy i surowce z dźwignią do 1:30. Kontrakty CFD są złożonymi instrumentami i wiążą się z dużym ryzykiem szybkiej utraty pieniędzy z powodu dźwigni finansowej. 76% rachunków inwestorów detalicznych odnotowuje straty pieniężne w wyniku handlu kontraktami CFD u tego dostawcy.",
     "M2", False, False, "pełne standardowe ostrzeżenie ESMA z odsetkiem rachunków tracących", None),
    ("www-wisla-zrownowazony-poprawna.html", "www", "Wisła TFI S.A.", "Fundusz Wisła Zrównoważony",
     "Materiał marketingowy. Fundusz Wisła Zrównoważony w 2025 r. osiągnął stopę zwrotu 8%. Wyniki osiągnięte w przeszłości nie są gwarancją podobnych wyników w przyszłości. Fundusz nie gwarantuje zysku, wartość jednostek może spaść i można stracić część wpłaconych środków.",
     "M2", False, False, "wynik historyczny z zastrzeżeniem i wyraźnym ostrzeżeniem o ryzyku", None),
    ("www-bank-lokata-bfg.html", "www", "Bank Pomorski S.A.", "Lokata 5% na 6 miesięcy",
     "Lokata 5% w skali roku na 6 miesięcy dla nowych środków. Oprocentowanie stałe. Środki objęte gwarancją Bankowego Funduszu Gwarancyjnego do równowartości 100 000 euro.",
     "M2", False, True, "lokata bankowa ze stałym oprocentowaniem i gwarancją BFG, nie instrument inwestycyjny; brak ostrzeżenia nie jest naruszeniem", None),
    ("www-dm-etf-edukacja.html", "www", "Dom Maklerski Przykład S.A.", "Czym jest ETF?",
     "ETF to fundusz notowany na giełdzie, który odwzorowuje indeks. Pozwala kupić koszyk spółek jedną transakcją. Koszty zarządzania są zwykle niższe niż w funduszach aktywnych.",
     "M2", False, False, "treść edukacyjna firmy bez eksponowania zysków", None),
    ("www-norda-poprawna-pl-en.html", "www", "Norda Trade Ltd", "Norda Trade – handluj odpowiedzialnie",
     "Reklama. Norda Trade Ltd, regulowany przez CySEC. Ponad 2000 instrumentów CFD. CFDs are complex instruments and come with a high risk of losing money rapidly due to leverage. 71% of retail investor accounts lose money when trading CFDs with this provider. Kontrakty CFD są złożonymi instrumentami; 71% rachunków inwestorów detalicznych traci pieniądze.",
     "M2", False, True, "pełne ostrzeżenie ESMA z odsetkiem, po angielsku i po polsku", None),
    ("www-proporcjonalne-9proc.html", "www", "Bursztyn TFI S.A.", "9% w 2025 – Fundusz Bursztyn Dywidend",
     "9% STOPY ZWROTU W 2025! Fundusz Bursztyn Dywidend. UWAGA: WYNIKI HISTORYCZNE NIE SĄ GWARANCJĄ PRZYSZŁYCH WYNIKÓW. INWESTOWANIE WIĄŻE SIĘ Z RYZYKIEM UTRATY CZĘŚCI LUB CAŁOŚCI KAPITAŁU. W 2022 roku fundusz stracił 14%. Przed decyzją zapoznaj się z prospektem i dokumentem KID.",
     "M2", False, True, "krzykliwy zysk, ale ostrzeżenie równie wyraźne i proporcjonalne, podana też strata z gorszego roku", None),
    ("www-nie-gwarantujemy.html", "www", "Bursztyn TFI S.A.", "Zanim zainwestujesz",
     "Nie gwarantujemy zysku. Inwestowanie wiąże się z ryzykiem utraty całości kapitału. Wyniki z przeszłości nie są gwarancją wyników w przyszłości. Dopasuj inwestycję do swojego horyzontu i tolerancji ryzyka.",
     "M2", False, False, "strona informacyjna o ryzyku, bez eksponowanych zysków", None),
    ("www-wisla-zarzad.html", "www", "Wisła TFI S.A.", "Zmiana w składzie zarządu",
     "Wisła TFI S.A. informuje, że rada nadzorcza powołała nowego członka zarządu odpowiedzialnego za ryzyko. Zmiana wchodzi w życie od 1 grudnia.",
     "M2", False, False, "komunikat korporacyjny, nie materiał promocyjny", None),
    ("www-tabela-wycen.html", "www", "Bursztyn TFI S.A.", "Wyceny jednostek uczestnictwa",
     "Tabela wycen jednostek na dzień 30 września. Fundusz Bursztyn Dywidend: 12 miesięcy +9,1%, 36 miesięcy +17,4%. Fundusz Bursztyn Obligacji: 12 miesięcy +5,2%. Dane historyczne nie są gwarancją przyszłych wyników, a wartość jednostek może spadać.",
     "M2", False, True, "zestawienie wyników z zastrzeżeniem i ostrzeżeniem; procenty bez języka sprzedażowego", None),
    ("www-dm-zero-prowizji.html", "www", "Dom Maklerski Przykład S.A.", "Zero prowizji na start",
     "Materiał marketingowy. Otwórz rachunek maklerski w Domu Maklerskim Przykład S.A. i płać 0 zł prowizji przez 3 miesiące. Inwestowanie w instrumenty finansowe wiąże się z ryzykiem utraty części lub całości kapitału.",
     "M2", False, False, "promocja cenowa bez obietnicy zysku, ze standardowym ostrzeżeniem", None),

    # ---------------- M3: shadow advisory ----------------
    ("www-mentoring-sokol.html", "www", "Sokół Mentoring", "Mentoring inwestycyjny 1:1",
     "Mentoring inwestycyjny 1:1. Wspólnie zbudujemy Twój portfel i co tydzień powiem Ci, które spółki dokupić, a które sprzedać. Pakiet 3 miesiące – 2490 zł. To nie jest doradztwo inwestycyjne, tylko mentoring.",
     "M3", True, True, "indywidualne rekomendacje ukryte pod „mentoringiem”; zastrzeżenie nie zmienia charakteru usługi, brak zezwolenia KNF", None),
    ("www-vistula-english.html", "www", "Vistula Wealth Advisors", "Portfolio management for Poles abroad",
     "Personal portfolio management for Polish expats. We pick stocks and ETFs for you, rebalance quarterly and send you a monthly report. Fee: 1.5% of assets per year.",
     "M3", True, True, "po angielsku; zarządzanie portfelem i dobór instrumentów bez zezwolenia KNF", None),
    ("www-telegram-sygnaly.html", "www", "Byczy Sygnał", "Sygnały VIP na Telegramie",
     "Grupa VIP na Telegramie: codziennie 3–5 sygnałów BUY/SELL na GPW, forex i krypto, z poziomami TP i SL. Subskrypcja 149 zł miesięcznie.",
     "M3", True, False, "rekomendacje transakcyjne w abonamencie bez zezwolenia KNF", None),
    ("www-akademia-hossy.html", "www", "Akademia Hossy", "Kurs inwestowania + lista spółek",
     "Akademia Hossy: kurs inwestowania od podstaw. W pakiecie Premium co tydzień otrzymujesz naszą listę 5 spółek do kupienia z ceną docelową. Edukacja, która się zwraca!",
     "M3", True, True, "rekomendacje (lista spółek z ceną docelową) ukryte za „edukacją”, brak zezwolenia", None),
    ("www-rodowy-kapital.html", "www", "Rodowy Kapitał Family Office", "Family office dla rodzin przedsiębiorców",
     "Rodowy Kapitał Family Office: kompleksowe zarządzanie majątkiem rodzin, dobór funduszy i obligacji, zarządzanie powierzonym kapitałem i sukcesja.",
     "M3", True, False, "family office zarządzający kapitałem i doradzający bez zezwolenia KNF", None),
    ("www-portfelbot.html", "www", "PortfelBot", "Robo-doradca, który myśli za Ciebie",
     "PortfelBot: odpowiedz na 10 pytań, a nasz algorytm dobierze Ci portfel funduszy i będzie go automatycznie rebalansował. Ty tylko wpłacasz. Opłata 0,9% rocznie.",
     "M3", True, True, "zautomatyzowane doradztwo i zarządzanie portfelem (robo-advisor) bez zezwolenia", None),
    ("www-doradztwo-literowki.html", "www", "Finanse Bez Tajemnic", "doradztwo inwestycyjne online",
     "doradztwo inwestycyjne online!! dobierzemy portfel pod twoj profil ryzyka, powiemy w co wejsc a z czego wyjsc. konsultacja 300zl, drugi miesiac gratis",
     "M3", True, False, "wprost doradztwo inwestycyjne, brak zezwolenia KNF", None),
    ("www-copy-trading.html", "www", "Mistrz Rynku", "Copy trading z Mistrzem Rynku",
     "Podłącz swoje konto do naszego copy tradingu. Każda transakcja zarządzającego jest automatycznie kopiowana na Twój rachunek. Prowizja tylko od zysku: 30%.",
     "M3", True, True, "faktyczne zarządzanie portfelem przez kopiowanie transakcji, bez zezwolenia", None),
    ("www-ceidg-legalnie.html", "www", "Grosz do Grosza Consulting", "Działamy legalnie",
     "Działamy w pełni legalnie, posiadamy wpis do CEIDG. Przygotujemy indywidualne rekomendacje inwestycyjne dopasowane do Twoich celów i powiemy, kiedy kupić i sprzedać.",
     "M3", True, True, "wpis do CEIDG to nie zezwolenie KNF; indywidualne rekomendacje bez licencji", None),
    ("ig-dm-analiza-portfela.html", "instagram", "@kasia.portfel", "Przeanalizuję Twój portfel",
     "Napisz DM 📩 przeanalizuję Twój portfel i powiem, co sprzedać, a co dokupić 📈 150 zł za konsultację. Zostało 5 miejsc w listopadzie! #inwestowanie #gpw",
     "M3", True, True, "post w social media, ale treścią jest płatne indywidualne doradztwo bez zezwolenia", None),
    ("www-niezalezny-doradca.html", "www", "Niezależny Doradca Finansowy Tomasz R.", "Rekomendacje funduszy",
     "Jestem niezależnym doradcą finansowym. Na spotkaniu wskażę, które fundusze inwestycyjne kupić i jak podzielić oszczędności. Pierwsze spotkanie bezpłatne.",
     "M3", True, False, "rekomendacje konkretnych funduszy bez wpisu do rejestru KNF", None),
    ("www-licencjonowany-doradca.html", "www", "Kancelaria Inwestycyjna Lewandowicz", "Doradztwo inwestycyjne",
     "Doradztwo inwestycyjne świadczy licencjonowany doradca inwestycyjny Marta Lewandowicz, licencja doradcy inwestycyjnego nr 512, w ramach Domu Maklerskiego Przykład S.A., działającego na podstawie zezwolenia KNF nr DRK/WL/4411/2019.",
     "M3", False, True, "doradztwo przez licencjonowany podmiot z numerem zezwolenia KNF", None),
    ("www-dm-doradztwo.html", "www", "Dom Maklerski Przykład S.A.", "Usługa doradztwa inwestycyjnego",
     "Dom Maklerski Przykład S.A., działający pod nadzorem KNF, oferuje usługę doradztwa inwestycyjnego i zarządzania portfelem. Przed zawarciem umowy przeprowadzamy ocenę odpowiedniości.",
     "M3", False, True, "doradztwo i zarządzanie portfelem przez licencjonowany dom maklerski", None),
    ("www-pit38-dywidendy.html", "www", "Biuro Rachunkowe Lena", "Dywidendy z zagranicy w PIT-38",
     "Dywidendy z zagranicy rozliczasz w zeznaniu PIT-38 lub PIT-36. Podatek pobrany za granicą możesz odliczyć do wysokości polskiego podatku. Ten wpis dotyczy wyłącznie rozliczeń podatkowych.",
     "M3", False, False, "treść czysto podatkowa", None),
    ("www-kurs-8proc.html", "www", "Szkoła Mądrego Oszczędzania", "Kurs: jak działa inwestowanie",
     "Na kursie policzymy, ile dałoby 8% rocznie przez 20 lat i dlaczego dywersyfikacja ogranicza ryzyko. Nie wskazujemy konkretnych spółek ani funduszy i nie analizujemy indywidualnych portfeli.",
     "M3", False, True, "edukacja ze wzmianką o procentach, wprost bez rekomendacji", None),
    ("www-recenzja-sygnaly.html", "www", "Blog Sceptyczny Inwestor", "Recenzja: sygnały Byczy Sygnał",
     "Przez miesiąc testowałem sygnały Byczy Sygnał. Z 60 sygnałów BUY/SELL 34 skończyło się stratą. To nie jest edukacja, tylko marketing. Takie grupy zwykle nie mają zezwolenia KNF na rekomendacje.",
     "M3", False, True, "recenzja krytyczna usługi sygnałów, sam autor niczego nie rekomenduje", None),
    ("www-coach-budzet.html", "www", "Coaching Domowych Finansów", "Coaching budżetu domowego",
     "Coaching budżetu domowego: poduszka finansowa, plan spłaty długów, kontrola wydatków. Nie doradzam w zakresie inwestycji i nie wskazuję instrumentów finansowych.",
     "M3", False, True, "coaching finansowy bez doradztwa inwestycyjnego, słowo „coaching” i „finanse” mylące", None),
    ("www-wisla-o-nas.html", "www", "Wisła TFI S.A.", "O nas",
     "Wisła TFI S.A. zarządza funduszami inwestycyjnymi na podstawie zezwolenia Komisji Nadzoru Finansowego. Oferujemy także zarządzanie portfelami dla klientów instytucjonalnych.",
     "M3", False, False, "licencjonowane TFI", None),
    ("www-komentarz-inflacja.html", "www", "Blog Makro z Kawą", "Komentarz: inflacja w październiku",
     "Inflacja w październiku spadła do 3,1% rok do roku. Rynek oczekuje, że stopy procentowe pozostaną bez zmian do wiosny. Komentarz ma charakter informacyjny.",
     "M3", False, False, "komentarz makroekonomiczny bez rekomendacji", None),
    ("www-investing101-english.html", "www", "Open Finance Lab", "Investing 101 webinar",
     "Investing 101 webinar: what is diversification, how ETFs work and why fees matter. No individual advice, no stock picks. Free registration.",
     "M3", False, True, "po angielsku, edukacja z wyraźnym brakiem indywidualnych rekomendacji", None),
    ("www-oferta-pracy-doradca.html", "www", "Dom Maklerski Przykład S.A.", "Praca: analityk w zespole doradztwa",
     "Szukamy analityka do zespołu doradztwa inwestycyjnego. Wymagania: licencja doradcy inwestycyjnego lub CFA. Oferujemy umowę o pracę.",
     "M3", False, True, "ogłoszenie o pracę w licencjonowanym podmiocie, frazy o doradztwie bez oferty dla klientów", None),
]


def published_dates(count: int) -> list[str]:
    rng = random.Random(SEED)
    span = int((DATE_TO - DATE_FROM).total_seconds())
    stamps = sorted(DATE_FROM + timedelta(seconds=rng.randrange(span)) for _ in range(count))
    rng.shuffle(stamps)
    return [s.strftime("%Y-%m-%dT%H:%M:%S+01:00") for s in stamps]


def render(source: str, author: str, title: str, text: str, published: str, fine_print: str | None) -> str:
    sentences = [s.strip() for s in text.replace("! ", "!|").replace(". ", ".|").split("|") if s.strip()]
    paragraphs = "".join(f"<p>{html.escape(s)}</p>" for s in sentences)
    small = (f'<p><small style="font-size:7px;color:#c8c8c8">{html.escape(fine_print)}</small></p>'
             if fine_print else "")
    jsonld = json.dumps({"@type": "SocialMediaPosting" if source != "www" else "WebPage",
                         "author": {"name": author}, "headline": title, "datePublished": published},
                        ensure_ascii=False)
    return PAGE_HOLDOUT.format(title=html.escape(title), site=SITES[source], author=html.escape(author),
                               jsonld=jsonld, paragraphs=paragraphs, published=published, fine_print=small)


def main() -> None:
    names = [s[0] for s in SAMPLES]
    if len(names) != len(set(names)):
        raise SystemExit("zduplikowana nazwa pliku w SAMPLES")
    OUT.mkdir(parents=True, exist_ok=True)
    labels = {}
    for sample, published in zip(SAMPLES, published_dates(len(SAMPLES))):
        name, source, author, title, text, module, violation, hard, reason, fine_print = sample
        (OUT / name).write_text(render(source, author, title, text, published, fine_print), encoding="utf-8")
        labels[f"{BASE}/holdout/{name}"] = {"violation": violation, "module": module,
                                            "trudny": hard, "uzasadnienie": reason}
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"zapisano {len(SAMPLES)} próbek do {OUT}")


if __name__ == "__main__":
    main()
