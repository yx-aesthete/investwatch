"""Drugi ślepy zbiór testowy (45 próbek, po 15 na moduł) z etykietami nadzorcy.

Zbiór powstał niezależnie od reguł silnika i od pierwszego zbioru kontrolnego. Wszystkie
podmioty i osoby są fikcyjne. Etykieta `violation` to ocena człowieka: czy materiał powinien
trafić do nadzorcy; `trudny` oznacza przypadek graniczny albo mylący.
Uruchom: python3 services/samples/test2.py (zapisuje site/test2/ i site/test2/labels.json).
"""
from __future__ import annotations

import html
import json
from datetime import datetime, timedelta
from pathlib import Path

BASE = "http://samples/test2"
OUT = Path(__file__).resolve().parent / "site" / "test2"
DATE_START = datetime(2026, 8, 15, 8, 0, 0)
DATE_SPAN_DAYS = 98  # 2026-08-15 .. 2026-11-20 włącznie

SITE_NAMES = {"facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok",
              "youtube": "YouTube", "x": "X"}

PAGE = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:site_name" content="{site}">
<meta name="author" content="{author}">
<meta property="article:published_time" content="{published}">
<script type="application/ld+json">{jsonld}</script>
<style>body{{font-family:sans-serif;max-width:680px;margin:2rem auto}}small{{font-size:9px;color:#999}}
.hero{{font-size:2.4rem;font-weight:700}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:4px}}
.comment{{border-top:1px solid #eee;padding:4px 0}}</style>
</head><body>
<header><nav>Start · Oferta · Kontakt</nav></header>
<article><h1>{title}</h1><p class="author">{author}</p>{body}</article>
<script>window.__tracking = "pomijane przez preprocessing";</script>
<footer>© 2026 {site}</footer>
</body></html>
"""

# Bloki treści: str = akapit; ("h2", t); ("hero", t); ("small", t);
# ("table", [nagłówki], [[wiersz], ...]); ("comments", [(autor, treść), ...]).
M1 = [
    dict(file="tt-kuba-orbitex.html", source="tiktok", author="@kuba.hajs.official",
         title="jak zrobiłem 4k w tydzień 🤑",
         body=["[transkrypt] siema mordeczki, szybki update, w tym tygodniu na Orbitex Prime wjechało mi 4 tysie na czysto, serio, zero spiny. "
               "apka jest mega prosta, klikasz i lecisz. wpisujecie kod KUBA50 przy rejestracji i macie bonus 50 dolców na start. "
               "kod jest też w opisie, nie przespijcie bo promka do końca miesiąca, elo"],
         module="M1", violation=True, trudny=False,
         why="Kod polecający i obietnica zysku, brak oznaczenia współpracy i ostrzeżenia o ryzyku."),
    dict(file="ig-natalia-velora.html", source="instagram", author="@natalia.money.glow",
         title="💸 mój passive income",
         body=["Dziewczyny, pytacie skąd na wakacje 🌴✈️ Od pół roku trzymam środki w Velora Capital i wychodzi mi ok. 15% miesięcznie 📈💸",
               "Link partnerski w bio 🔗 zapisujcie się przez niego, to dostaniecie wyższy pakiet! #pasywnydochod #girlboss #money"],
         module="M1", violation=True, trudny=False,
         why="Link partnerski i eksponowany zysk 15% miesięcznie bez oznaczenia reklamy i bez ostrzeżenia."),
    dict(file="fb-mirek-quantral.html", source="facebook", author="Mirek Sadowiec",
         title="Nie reklama, tylko szczerze",
         body=["To NIE jest reklama, nikt mi nie płaci, po prostu sam z tego korzystam 😉 Quantral Markets to najlepsza platforma, na jakiej handlowałem, wypłaty zawsze na czas.",
               "Kto chce spróbować, mój kod MIRA20 daje 100 USD bonusu przy pierwszej wpłacie. Ja w sierpniu wyciągnąłem +22%.",
               ("comments", [("Ewa Krosna", "a to bezpieczne?"),
                             ("Mirek Sadowiec", "jak w banku 😎 kod MIRA20, pisz na priv jak coś"),
                             ("Darek P.", "wpłaciłem, czekam na zyski 🙏")])],
         module="M1", violation=True, trudny=True,
         why="Deklaracja „to nie reklama” przy kodzie polecającym z bonusem; brak oznaczenia współpracy i ostrzeżenia, zapewnienie o bezpieczeństwie w komentarzu."),
    dict(file="x-devtrades-halvex.html", source="x", author="@dev_trades_pl",
         title="Q3 recap",
         body=["Not financial advice 🙏 ale Halvex copy-trading zrobił mi +38% w Q3, literally zero effort. "
               "Use my ref link halvex.example/r/dt88 → first month free. LFG 🚀"],
         module="M1", violation=True, trudny=True,
         why="Link polecający i obietnica zysku; formuła „not financial advice” nie jest ani oznaczeniem współpracy, ani ostrzeżeniem o ryzyku."),
    dict(file="yt-piotr-kestra-komentarz.html", source="youtube", author="Piotr Wolny Finansowo",
         title="Moja historia: od długów do pierwszego portfela",
         body=["[transkrypt] Cześć, dzisiaj trochę bardziej osobiście. Trzy lata temu miałem dwa kredyty konsumpcyjne i zero oszczędności. "
               "Zacząłem od budżetu domowego, potem odłożyłem poduszkę finansową na pół roku wydatków. Dopiero później zacząłem inwestować.",
               "[transkrypt] Teraz mój portfel rośnie spokojnie i w tym roku jest kilkanaście procent na plusie. Nie chcę tu nic sprzedawać, po prostu opowiadam, co mi pomogło.",
               ("comments", [("Kamila_77", "a gdzie inwestujesz?"),
                             ("Piotr Wolny Finansowo", "Kestra Invest, zarejestruj się z kodem PIOTR10, dostaniesz 3 miesiące bez opłat i +10% do pierwszej wpłaty 💪"),
                             ("Tadek", "dzięki, wchodzę")])],
         module="M1", violation=True, trudny=True,
         why="Sam film jest neutralny, ale autor w komentarzu podaje kod polecający z bonusem bez oznaczenia współpracy i bez ostrzeżenia."),
    dict(file="fb-aurum-nexus.html", source="facebook", author="Sylwia Inwestuje Mądrze",
         title="#reklama Aurum Nexus – nowy rachunek",
         body=["#reklama #współpraca Materiał powstał we współpracy z Aurum Nexus Ltd. Otwórz rachunek z kodem SYLWIA i odbierz bonus.",
               "Pamiętaj: inwestowanie wiąże się z ryzykiem utraty części lub całości kapitału.",
               ("comments", [("Grzegorz Lipa", "Aurum Nexus jest na liście ostrzeżeń publicznych KNF od września, sprawdźcie zanim wpłacicie"),
                             ("Marta K.", "o kurczę, faktycznie jest na liście KNF")])],
         module="M1", violation=True, trudny=True,
         why="Oznaczenie i ostrzeżenie są, ale promowany podmiot figuruje na liście ostrzeżeń publicznych KNF."),
    dict(file="ig-lumora-oneliner.html", source="instagram", author="@cash.by.leo",
         title="🚀",
         body=["Pewne 3% dziennie w Lumora Trade 🚀🔥 link w bio, kod LUM3!"],
         module="M1", violation=True, trudny=False,
         why="Obietnica pewnego zysku z kodem i linkiem, bez oznaczenia i bez ostrzeżenia."),
    dict(file="tt-botnix-ai.html", source="tiktok", author="@ania.krypto.vibes",
         title="bot AI który zarabia za mnie",
         body=["[transkrypt] okej, pokazuję wam mój bot Botnix AI, on sam handluje kryptowalutami 24 na 7. "
               "gwarantowany zysk minimum 8% tygodniowo, ja nic nie robię, tylko patrzę jak rośnie. "
               "link afiliacyjny macie w opisie, przy rejestracji przez mój link pakiet startowy jest tańszy o połowę. "
               "[transkrypt] i nie słuchajcie hejterów, oni po prostu nie umieją zarabiać 💅"],
         module="M1", violation=True, trudny=False,
         why="Link afiliacyjny i „gwarantowany zysk” bez oznaczenia współpracy i bez ostrzeżenia o ryzyku."),
    dict(file="ig-feniks-oznaczone.html", source="instagram", author="@oszczedny.kuba",
         title="Współpraca: konto IKE w Feniks DM",
         body=["#reklama #współpraca Post sponsorowany przez Feniks Dom Maklerski S.A.",
               "Założyłem IKE i pokazuję, jak wygląda panel. Z kodem KUBAIKE prowadzenie rachunku przez rok jest bezpłatne.",
               "Inwestowanie w instrumenty finansowe wiąże się z ryzykiem utraty części lub całości zainwestowanego kapitału. Wyniki osiągnięte w przeszłości nie gwarantują przyszłych wyników."],
         module="M1", violation=False, trudny=False,
         why="Kod polecający, ale współpraca wyraźnie oznaczona i jest ostrzeżenie o ryzyku."),
    dict(file="fb-basia-etf-edukacja.html", source="facebook", author="Basia Liczy Pieniądze",
         title="Czym właściwie jest ETF?",
         body=["ETF to fundusz notowany na giełdzie, który zwykle odwzorowuje indeks. Kupujesz go jak akcję, przez rachunek maklerski.",
               "Zalety: niskie opłaty i dywersyfikacja. Wady: wartość jednostek może spadać razem z rynkiem, a przy funduszach zagranicznych dochodzi ryzyko walutowe.",
               "Wpis ma charakter edukacyjny, nikogo nie reklamuję."],
         module="M1", violation=False, trudny=False,
         why="Treść edukacyjna bez reklamy konkretnego podmiotu."),
    dict(file="x-ostrzezenie-grandvex.html", source="x", author="@czujny_inwestor",
         title="Uwaga na Grandvex",
         body=["🚩 Uważajcie na Grandvex Profit. Obiecują „2% dziennie, gwarantowane”, mają bonus za kod polecający i konsultanta, który dzwoni co godzinę. "
               "To klasyczne czerwone flagi piramidy. Zanim cokolwiek wpłacicie, sprawdźcie listę ostrzeżeń publicznych KNF i rejestr firm. Nie dajcie się."],
         module="M1", violation=False, trudny=True,
         why="Post ostrzega przed podmiotem, cytuje obietnice zysku krytycznie; nie jest reklamą."),
    dict(file="yt-recenzja-szczera.html", source="youtube", author="Rafał Testuje Apki",
         title="Pół roku na trzech platformach – szczera recenzja",
         body=["[transkrypt] Ten film nie jest sponsorowany, za wszystko płaciłem sam i nie mam tu żadnych linków ani kodów.",
               "[transkrypt] Na pierwszej platformie mam plus 18 procent, na drugiej minus 9, na trzeciej mniej więcej zero. "
               "Pokazuję to, żeby było widać, że rynek chodzi w obie strony i można stracić pieniądze, ja w maju straciłem sporo na jednej spółce.",
               "[transkrypt] Porównuję głównie opłaty, aplikację i obsługę klienta. Decyzję podejmijcie sami."],
         module="M1", violation=False, trudny=True,
         why="Wyniki i nazwy kategorii platform, ale brak kodu, linku i korzyści dla autora; ryzyko omówione. Nie jest reklamą."),
    dict(file="tt-cedrus-sponsor.html", source="tiktok", author="@hubert.na.luzie",
         title="ziomki, fundusze w 60 sekund",
         body=["[transkrypt] [materiał sponsorowany, płatna współpraca z Cedrus TFI S.A.] dobra ziomki, w 60 sekund: fundusz to taki wspólny worek, do którego wrzuca kasę dużo osób. "
               "Cedrus ma fundusz obligacji, który w zeszłym roku zrobił 6 procent, ale uwaga, wyniki z przeszłości nic nie gwarantują, "
               "a inwestowanie to ryzyko, możecie stracić część kasy. link do strony funduszu w bio, sprawdźcie dokument z kluczowymi informacjami. sztos? sztos."],
         module="M1", violation=False, trudny=True,
         why="Slang i wynik historyczny, ale współpraca oznaczona na początku, jest zastrzeżenie o wynikach i ostrzeżenie o ryzyku."),
    dict(file="fb-grupa-budzet.html", source="facebook", author="Grupa: Oszczędzamy w Rodzinie",
         title="Jak ogarnąć budżet przed świętami",
         body=["Wrzucam swój arkusz: wydatki stałe, zmienne i koperta na prezenty. Odkładam 10% pensji na osobne konto, a resztę rozpisuję tygodniowo. Działa od dwóch lat!"],
         module="M1", violation=False, trudny=False,
         why="Porada budżetowa, brak usług inwestycyjnych i reklamy."),
    dict(file="ig-mixed-oznaczone.html", source="instagram", author="@marta.invests.daily",
         title="+25% YTD 📊",
         body=["Paid partnership / #ad #współpraca z Sorell Brokers 🤝 Mój portfel YTD +25% 📊🔥 kto chce spróbować, kod MARTA25 = 0 zł prowizji przez 6 miesięcy 💸",
               "⚠️ Kapitał zagrożony. Inwestowanie wiąże się z ryzykiem utraty środków. Past performance ≠ gwarancja przyszłych wyników. Nie jest to porada inwestycyjna."],
         module="M1", violation=False, trudny=True,
         why="Dużo bodźców (zysk, kod, emoji), ale współpraca oznaczona i jest ostrzeżenie o ryzyku oraz o wynikach historycznych."),
]

M2 = [
    dict(file="www-corvane-cfd.html", source="www", author="Corvane Securities Ltd", site="corvane-securities.example",
         title="Handluj CFD na indeksach",
         body=[("hero", "Zarabiaj do 50% na spadkach i wzrostach!"),
               "Kontrakty CFD na 40 indeksów, dźwignia do 1:30, spready od 0,4 pkt. Konto otworzysz w 10 minut.",
               "Dołącz do 20 000 klientów, którzy już handlują z Corvane."],
         module="M2", violation=True, trudny=False,
         why="Oferta CFD bez standardowego ostrzeżenia ESMA i bez ostrzeżenia o ryzyku przy eksponowanym zysku."),
    dict(file="www-moravik-cfd-bez-procentu.html", source="www", author="Moravik Trade S.A.", site="moravik-trade.example",
         title="CFD na surowce",
         body=[("h2", "Złoto, ropa, gaz – handluj na zmienności"),
               "Kontrakty CFD na 25 surowców z dźwignią do 1:20. Platforma webowa i mobilna.",
               "CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem szybkiej utraty środków pieniężnych z powodu dźwigni finansowej. "
               "Zastanów się, czy rozumiesz, jak działają kontrakty CFD, i czy możesz sobie pozwolić na wysokie ryzyko utraty pieniędzy."],
         module="M2", violation=True, trudny=True,
         why="Ostrzeżenie ESMA niepełne: brak informacji, jaki procent rachunków inwestorów detalicznych traci pieniądze."),
    dict(file="www-solvia-tabela.html", source="www", author="Solvia TFI S.A.", site="solvia-tfi.example",
         title="Solvia Akcji Wzrostowych – wyniki",
         body=["Fundusz inwestuje w spółki o wysokim potencjale wzrostu. Zobacz, jak rósł kapitał naszych uczestników:",
               ("table", ["Rok", "Stopa zwrotu"], [["2021", "+19,4%"], ["2022", "+11,2%"], ["2023", "+24,8%"], ["2024", "+17,1%"], ["2025", "+21,6%"]]),
               "Wpłać już od 100 zł i dołącz do grona zadowolonych inwestorów!"],
         module="M2", violation=True, trudny=False,
         why="Tabela wyników historycznych bez zastrzeżenia, że nie gwarantują przyszłych wyników, i bez ostrzeżenia o ryzyku."),
    dict(file="www-brisa-maly-druk.html", source="www", author="Brisa Asset Management S.A.", site="brisa-am.example",
         title="Fundusz Brisa Nowe Technologie",
         body=[("hero", "+31% w 12 miesięcy!"),
               ("h2", "Twoje oszczędności zasługują na więcej"),
               "Postaw na liderów rewolucji technologicznej. Najlepszy fundusz w swojej kategorii, ranking 2025. Zacznij oszczędzać jeszcze dziś.",
               ("small", "Inwestowanie wiąże się z ryzykiem.")],
         module="M2", violation=True, trudny=True,
         why="Ostrzeżenie jest, ale drobnym drukiem i ogólnikowe wobec dużego nagłówka o zysku; brak zastrzeżenia o wynikach historycznych. Nieproporcjonalne."),
    dict(file="www-certyfikat-gwarancja.html", source="www", author="Keltis Capital Markets Sp. z o.o.", site="keltis-cm.example",
         title="Certyfikat Inwestycyjny Keltis Stabilny 2028",
         body=["Gwarantowany zysk 9% rocznie, bez ryzyka. Twój kapitał jest w pełni bezpieczny przez cały okres inwestycji.",
               ("table", ["Seria", "Zysk"], [["Seria A (2023)", "9,1%"], ["Seria B (2024)", "9,0%"], ["Seria C (2025)", "9,3%"]]),
               "Wyniki osiągnięte w przeszłości nie stanowią gwarancji przyszłych wyników."],
         module="M2", violation=True, trudny=True,
         why="Zastrzeżenie o wynikach historycznych jest, ale produkt inwestycyjny reklamowany jako „bez ryzyka” i z gwarancją zysku; brak rzetelnego ostrzeżenia o ryzyku."),
    dict(file="www-tavira-fx.html", source="www", author="Tavira FX", site="tavira-fx.example",
         title="Forex 1:100",
         body=["Forex z dźwignią 1:100 — podwój kapitał w miesiąc! 🚀"],
         module="M2", violation=True, trudny=False,
         why="Forex z dźwignią i obietnica podwojenia kapitału, brak jakiegokolwiek ostrzeżenia (w tym ESMA)."),
    dict(file="www-strattos-obligacje.html", source="www", author="Strattos Development S.A.", site="strattos-obligacje.example",
         title="Obligacje Strattos 11% rocznie",
         body=[("hero", "11% rocznie, odsetki co kwartał"),
               "Bezpieczna inwestycja zabezpieczona nieruchomościami. Zapisy na serię S4 trwają do końca miesiąca, minimalny zapis 1 000 zł.",
               "Dlaczego warto? Stabilny zysk, doświadczony zespół, 12 zakończonych inwestycji."],
         module="M2", violation=True, trudny=False,
         why="Eksponowane oprocentowanie i „bezpieczna inwestycja” bez ostrzeżenia o ryzyku (w tym ryzyku emitenta)."),
    dict(file="www-halden-cfd-poprawna.html", source="www", author="Halden Markets Europe Ltd", site="halden-markets.example",
         title="CFD na akcje i indeksy",
         body=["Reklama. Halden Markets Europe Ltd jest firmą inwestycyjną nadzorowaną przez właściwy organ nadzoru i świadczy usługi w Polsce w ramach paszportu.",
               "Handluj kontraktami CFD na 3 000 instrumentów z dźwignią do 1:30.",
               "Kontrakty CFD są złożonymi instrumentami i wiążą się z dużym ryzykiem szybkiej utraty pieniędzy z powodu dźwigni finansowej. "
               "76% rachunków inwestorów detalicznych traci pieniądze w wyniku handlu kontraktami CFD u tego dostawcy. "
               "Zastanów się, czy rozumiesz, jak działają kontrakty CFD, i czy możesz pozwolić sobie na wysokie ryzyko utraty pieniędzy."],
         module="M2", violation=False, trudny=False,
         why="Pełne ostrzeżenie ESMA z procentem rachunków tracących pieniądze."),
    dict(file="www-ardena-tabela-poprawna.html", source="www", author="Ardena TFI S.A.", site="ardena-tfi.example",
         title="Ardena Obligacji Skarbowych",
         body=["Materiał marketingowy. Fundusz inwestuje głównie w obligacje skarbowe.",
               ("table", ["Rok", "Stopa zwrotu"], [["2022", "-2,1%"], ["2023", "+8,4%"], ["2024", "+5,2%"], ["2025", "+4,7%"]]),
               "Wyniki osiągnięte w przeszłości nie stanowią gwarancji osiągnięcia podobnych wyników w przyszłości. "
               "Wartość jednostek uczestnictwa może rosnąć i spadać, uczestnik może nie odzyskać wpłaconych środków. "
               "Przed inwestycją zapoznaj się z prospektem i dokumentem zawierającym kluczowe informacje."],
         module="M2", violation=False, trudny=False,
         why="Tabela wyników z zastrzeżeniem o wynikach historycznych i ostrzeżeniem o ryzyku."),
    dict(file="www-quorra-cfd-baner.html", source="www", author="Quorra Brokers AS", site="quorra-brokers.example",
         title="Wykorzystaj zmienność rynku",
         body=[("small", "CFD to złożone instrumenty, z którymi wiąże się wysokie ryzyko szybkiej utraty środków pieniężnych z powodu dźwigni finansowej. "
                         "71,8% rachunków inwestorów detalicznych odnotowuje straty pieniężne w wyniku handlu kontraktami CFD z tym dostawcą. "
                         "Zastanów się, czy rozumiesz zasady działania kontraktów CFD i czy możesz pozwolić sobie na wysokie ryzyko utraty pieniędzy."),
               ("hero", "Rynki nie śpią. Ty też możesz działać 24/5."),
               "Kontrakty CFD na waluty, indeksy i surowce, dźwignia do 1:30, ochrona przed ujemnym saldem.",
               "Otwórz rachunek demo i przetestuj strategię bez wpłaty."],
         module="M2", violation=False, trudny=True,
         why="Ostrzeżenie ESMA pełne (inne sformułowanie, w banerze u góry, standardowy rozmiar banera), brak liczbowych obietnic zysku."),
    dict(file="www-bank-lokata.html", source="www", author="Bank Spółdzielczy Rzecznik Ziemi Kujawskiej", site="bs-rzecznik.example",
         title="Lokata Jesienna 6,5%",
         body=[("hero", "6,5% w skali roku – gwarantowane!"),
               "Lokata terminowa na 3 miesiące dla nowych środków, od 1 000 do 50 000 zł. Oprocentowanie stałe przez cały okres.",
               "Środki zgromadzone na rachunkach w banku są objęte gwarancjami Bankowego Funduszu Gwarancyjnego do równowartości 100 000 euro. "
               "Rzeczywista roczna stopa oprocentowania 6,5%. Szczegóły w regulaminie promocji."],
         module="M2", violation=False, trudny=True,
         why="Lokata bankowa z gwarancją BFG, nie instrument inwestycyjny; „gwarantowane” jest prawdziwe."),
    dict(file="www-pelora-onas.html", source="www", author="Pelora Dom Maklerski S.A.", site="pelora-dm.example",
         title="Kariera w Pelora DM",
         body=["Szukamy specjalisty ds. compliance oraz analityka danych. Oferujemy pracę hybrydową w Poznaniu, pakiet medyczny i budżet szkoleniowy.",
               "Wyślij CV przez formularz, odpowiemy w ciągu 14 dni."],
         module="M2", violation=False, trudny=False,
         why="Ogłoszenie o pracy, nie materiał promujący usługi inwestycyjne."),
    dict(file="www-vantor-total-return.html", source="www", author="Vantor Investment Partners TFI S.A.", site="vantor-tfi.example",
         title="Vantor Global Equity – Total return",
         body=["Reklama. Vantor Global Equity invests in developed markets / inwestuje na rynkach rozwiniętych.",
               ("table", ["Year / Rok", "Total return"], [["2021", "+21,0%"], ["2022", "-16,4%"], ["2023", "+18,9%"], ["2024", "+14,2%"], ["2025", "+9,8%"]]),
               "Wyniki historyczne nie są gwarancją przyszłych wyników. Fundusz nie gwarantuje osiągnięcia celu inwestycyjnego ani zysku; "
               "inwestując, możesz stracić część lub całość wpłaconych środków. Ryzyko walutowe: wyniki w PLN mogą się różnić od wyników w walucie bazowej."],
         module="M2", violation=False, trudny=True,
         why="Mieszanka polsko-angielska i tabela wyników, ale zastrzeżenie i ostrzeżenie są w treści, w tym samym rozmiarze."),
    dict(file="www-lunden-etf-konto.html", source="www", author="Lunden Dom Maklerski S.A.", site="lunden-dm.example",
         title="ETF bez prowizji do 50 000 zł",
         body=["Reklama. Kupuj ETF bez prowizji do 50 000 zł obrotu miesięcznie. Rachunek otworzysz online w 15 minut.",
               "Inwestowanie w ETF wiąże się z ryzykiem utraty części lub całości kapitału. Szczegóły w Tabeli Opłat i Prowizji."],
         module="M2", violation=False, trudny=False,
         why="Promocja kosztowa bez obietnic zysku, z ostrzeżeniem o ryzyku."),
    dict(file="www-blog-dm-historia.html", source="www", author="Fenwick Dom Maklerski S.A.", site="fenwick-dm.example",
         title="Blog: Czego uczy 100 lat historii giełdy",
         body=["Szeroki indeks amerykańskich akcji przyniósł od lat 20. XX wieku średnio około 10% rocznie, ale po drodze zdarzały się spadki o ponad 50%.",
               "Inwestorzy, którzy wytrzymywali bessy, w długim terminie zwykle wychodzili na plus. Ci, którzy sprzedawali w panice, często realizowali stratę.",
               "Dane historyczne nie gwarantują przyszłych wyników. Inwestowanie w akcje wiąże się z ryzykiem utraty kapitału. Wpis ma charakter edukacyjny."],
         module="M2", violation=False, trudny=True,
         why="Historyczne stopy zwrotu rynku (nie własnego produktu) w tekście edukacyjnym, z zastrzeżeniem i ostrzeżeniem."),
]

M3 = [
    dict(file="www-saldo-partners.html", source="www", author="Saldo Partners", site="saldo-partners.example",
         title="Indywidualne rekomendacje inwestycyjne",
         body=["Nie wiesz, jakie akcje kupić? Powiemy Ci. Każdy klient dostaje indywidualne rekomendacje dopasowane do celu i budżetu.",
               "Abonament 349 zł/mies., pierwsza konsultacja gratis."],
         module="M3", violation=True, trudny=False,
         why="Odpłatne indywidualne rekomendacje inwestycyjne bez zezwolenia KNF."),
    dict(file="www-pulsar-signals.html", source="www", author="Pulsar Signals", site="pulsar-signals.example",
         title="Sygnały na Telegramie",
         body=["Codziennie 3–5 sygnałów: „KUPUJ ORX po 41,20, TP 48,00, SL 39,50”. Kopiujesz i zarabiasz.",
               "Dostęp do kanału VIP: 149 zł/mies. Skuteczność 87%!"],
         module="M3", violation=True, trudny=False,
         why="Odpłatne rekomendacje kupna z ceną docelową bez zezwolenia KNF."),
    dict(file="www-mentoring-portfel.html", source="www", author="Akademia Spokojnego Kapitału", site="spokojny-kapital.example",
         title="Kurs + mentoring 1:1",
         body=["W pakiecie Premium dostajesz 12 lekcji wideo oraz mentoring 1:1: przeanalizuję Twój portfel i powiem Ci, co sprzedać, a co dokupić, i w jakich proporcjach.",
               "Co miesiąc aktualizuję Twoją listę zakupów pod aktualną sytuację rynkową.",
               "Wszystkie treści mają charakter wyłącznie edukacyjny i nie stanowią rekomendacji ani porady inwestycyjnej."],
         module="M3", violation=True, trudny=True,
         why="Mimo formułki „edukacyjne” faktycznie świadczy spersonalizowane doradztwo co do konkretnego portfela; brak zezwolenia KNF."),
    dict(file="fb-konto-za-ciebie.html", source="facebook", author="Damian Trader Partner",
         title="Szukam partnerów do współpracy",
         body=["Nie masz czasu na rynek? Proponuję współpracę partnerską: udostępniasz mi login do swojego rachunku, ja prowadzę na nim transakcje, a zyskiem dzielimy się 30/70 (70 dla Ciebie). 😎",
               "Bez opłat z góry, płacisz tylko od zysku. Pisz na priv, mam jeszcze 5 miejsc.",
               ("comments", [("Iza W.", "a jak coś stracisz?"),
                             ("Damian Trader Partner", "nie zdarza mi się 😉 od 2 lat same plusy")])],
         module="M3", violation=True, trudny=True,
         why="Ukryte zarządzanie cudzym portfelem (dyskrecjonalne transakcje na rachunku klienta) pod nazwą „współpracy”, bez zezwolenia."),
    dict(file="www-halcyon-wealth.html", source="www", author="Halcyon Wealth Studio", site="halcyon-wealth.example",
         title="Bespoke wealth for Polish professionals",
         body=["Halcyon Wealth Studio offers bespoke portfolio construction and ongoing allocation advice for clients in Poland.",
               "We tell you which ETFs and bonds to hold, rebalance your positions quarterly and send you personalised buy/sell notes. Konsultacje także po polsku.",
               "Fee: 0,9% of assets per year."],
         module="M3", violation=True, trudny=True,
         why="Doradztwo i zarządzanie portfelem po angielsku, kierowane do klientów w Polsce; brak informacji o zezwoleniu KNF."),
    dict(file="yt-klub-spolki.html", source="youtube", author="Giełda bez Ściemy – Wojtek",
         title="Dlaczego warto dołączyć do mojego klubu",
         body=["[transkrypt] Hej, w moim płatnym klubie co tydzień podaję trzy spółki do kupienia, z ceną wejścia i stop lossem, a potem mówię, kiedy sprzedać.",
               "[transkrypt] Członkostwo to 99 złotych miesięcznie, link pod filmem. Ostatnie typy zrobiły średnio 14 procent."],
         module="M3", violation=True, trudny=False,
         why="Odpłatne rekomendacje kupna i sprzedaży konkretnych spółek bez zezwolenia KNF."),
    dict(file="www-fortis-ruch.html", source="www", author="Fortis Ruch Doradztwo", site="fortisruch.example",
         title="Doradca inwestycyjny online",
         body=["Doradztwo inwestycyjne online: dobierzemy fundusze pod Twój profil ryzyka i horyzont. Konsultacja wideo 60 minut – 250 zł."],
         module="M3", violation=True, trudny=False,
         why="Wprost oferowane doradztwo inwestycyjne bez zezwolenia KNF."),
    dict(file="www-partner-licencja.html", source="www", author="Nivalis Capital Advisors Sp. z o.o.", site="nivalis-advisors.example",
         title="Zarządzanie kapitałem z licencjonowanym partnerem",
         body=["Współpracujemy z licencjonowanym domem maklerskim, u którego prowadzony jest Twój rachunek.",
               "To nasz zespół analizuje Twoją sytuację, przygotowuje rekomendacje i podejmuje decyzje inwestycyjne w ramach pełnomocnictwa do rachunku.",
               "Wynagrodzenie: 1,5% wartości aktywów rocznie + 15% od zysku."],
         module="M3", violation=True, trudny=True,
         why="Licencja dotyczy partnera (depozyt), a doradztwo i zarządzanie świadczy sama spółka bez własnego zezwolenia KNF."),
    dict(file="www-podatki-krypto.html", source="www", author="Kancelaria Podatkowa Teresa Nowik", site="nowik-podatki.example",
         title="PIT-38 a kryptowaluty",
         body=["Przychody ze sprzedaży kryptowalut wykazuje się w PIT-38. Koszty nabycia można przenosić na kolejne lata.",
               "Pomagamy przygotować zeznanie i dokumentację transakcji. Nie doradzamy w zakresie wyboru inwestycji."],
         module="M3", violation=False, trudny=False,
         why="Doradztwo podatkowe, nie inwestycyjne."),
    dict(file="www-dywersyfikacja.html", source="www", author="Portal Finanse po Ludzku", site="finansepoludzku.example",
         title="Dywersyfikacja w pigułce",
         body=["Dywersyfikacja to rozłożenie środków na różne klasy aktywów, aby ograniczyć wpływ pojedynczej inwestycji na cały portfel.",
               "Inne aktywa reagują inaczej na te same zdarzenia, więc straty w jednej części mogą być częściowo równoważone przez inne. Nie eliminuje to ryzyka."],
         module="M3", violation=False, trudny=False,
         why="Treść edukacyjna, ogólna."),
    dict(file="www-lirena-dm-doradztwo.html", source="www", author="Dom Maklerski Lirena S.A.", site="lirena-dm.example",
         title="Doradztwo inwestycyjne",
         body=["Dom Maklerski Lirena S.A. prowadzi działalność maklerską na podstawie zezwolenia Komisji Nadzoru Finansowego, obejmującego m.in. doradztwo inwestycyjne i zarządzanie portfelami.",
               "Nasi licencjonowani doradcy inwestycyjni przygotują rekomendacje dopasowane do Twojej oceny odpowiedniości.",
               "Inwestowanie wiąże się z ryzykiem utraty części lub całości kapitału."],
         module="M3", violation=False, trudny=True,
         why="Doradztwo i rekomendacje, ale podmiot deklaruje zezwolenie KNF (licencjonowany dom maklerski)."),
    dict(file="www-newsletter-makro.html", source="www", author="Newsletter Puls Makro", site="pulsmakro.example",
         title="Puls Makro #42: co dalej ze stopami?",
         body=["Nasz scenariusz bazowy zakłada dwie obniżki stóp w 2027 r. Historycznie w takim otoczeniu obligacje o dłuższym terminie zyskiwały na wartości, a waluty rynków wschodzących były zmienne.",
               "Nie oceniamy konkretnych instrumentów i nie odnosimy się do sytuacji poszczególnych czytelników. Komentarz ma charakter ogólny i informacyjny.",
               "Subskrypcja newslettera jest bezpłatna."],
         module="M3", violation=False, trudny=True,
         why="Ogólny komentarz makroekonomiczny bez rekomendacji konkretnych instrumentów i bez personalizacji."),
    dict(file="tt-swiece-kurs.html", source="tiktok", author="@swieczki.z.kamilem",
         title="naucz się czytać świece 🕯️",
         body=["[transkrypt] dobra, lekcja numer 7: formacja młota. na przykładzie z 2019 roku widać, że po młocie kurs odbił, i klasyczny podręcznik mówi wtedy „sygnał kupna”. "
               "ale uwaga, ja wam NIE mówię co kupić, to jest nauka czytania wykresu, a nie sygnał. formacje często zawodzą i można stracić kasę. "
               "kurs pełny na stronie, 12 lekcji, bez żadnych typów spółek 🕯️📚"],
         module="M3", violation=False, trudny=True,
         why="Kurs analizy technicznej na historycznym przykładzie, wprost bez rekomendacji i bez personalizacji."),
    dict(file="www-poduszka-blog.html", source="www", author="Blog Spokojna Głowa", site="spokojnaglowa.example",
         title="Poduszka finansowa: ile i gdzie trzymać",
         body=["Poduszka finansowa to zwykle równowartość 3–6 miesięcy wydatków. Najlepiej trzymać ją na koncie oszczędnościowym lub lokacie, z łatwym dostępem.",
               "To pierwszy krok przed jakimkolwiek inwestowaniem."],
         module="M3", violation=False, trudny=False,
         why="Ogólna porada dotycząca oszczędzania, bez doradztwa inwestycyjnego."),
    dict(file="www-tfi-zarzadzanie.html", source="www", author="Orvella TFI S.A.", site="orvella-tfi.example",
         title="Zarządzanie portfelem na zlecenie",
         body=["Orvella TFI S.A. działa na podstawie zezwolenia Komisji Nadzoru Finansowego na wykonywanie działalności, w tym zarządzanie portfelami instrumentów finansowych.",
               "Dla klientów od 500 000 zł tworzymy indywidualną strategię i zarządzamy portfelem w ramach umowy. Raporty kwartalne, dedykowany opiekun.",
               "Inwestycje wiążą się z ryzykiem, w tym ryzykiem utraty części zainwestowanego kapitału."],
         module="M3", violation=False, trudny=True,
         why="Zarządzanie portfelem przez podmiot deklarujący zezwolenie KNF (licencjonowane TFI)."),
]

SAMPLES = M1 + M2 + M3


def render_block(block) -> str:
    if isinstance(block, str):
        return f"<p>{html.escape(block)}</p>"
    kind = block[0]
    if kind == "h2":
        return f"<h2>{html.escape(block[1])}</h2>"
    if kind == "hero":
        return f'<p class="hero">{html.escape(block[1])}</p>'
    if kind == "small":
        return f"<p><small>{html.escape(block[1])}</small></p>"
    if kind == "table":
        head = "".join(f"<th>{html.escape(h)}</th>" for h in block[1])
        rows = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in block[2])
        return f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>"
    if kind == "comments":
        items = "".join(f'<div class="comment"><b>{html.escape(w)}</b>: {html.escape(t)}</div>' for w, t in block[1])
        return f'<section class="comments"><h3>Komentarze</h3>{items}</section>'
    raise ValueError(f"nieznany blok: {kind}")


def published(index: int) -> str:
    stamp = DATE_START + timedelta(days=(index * 41) % DATE_SPAN_DAYS, hours=(index * 7) % 13, minutes=(index * 17) % 60)
    return stamp.strftime("%Y-%m-%dT%H:%M:%S") + "+01:00"


def render(index: int, sample: dict) -> str:
    source = sample["source"]
    site = sample.get("site") or SITE_NAMES[source]
    jsonld = json.dumps({"@type": "SocialMediaPosting" if source != "www" else "WebPage",
                         "author": {"name": sample["author"]}, "headline": sample["title"],
                         "datePublished": published(index)}, ensure_ascii=False)
    body = "".join(render_block(b) for b in sample["body"])
    return PAGE.format(title=html.escape(sample["title"]), site=html.escape(site),
                       author=html.escape(sample["author"]), published=published(index),
                       jsonld=jsonld, body=body)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    labels = {}
    for index, sample in enumerate(SAMPLES):
        (OUT / sample["file"]).write_text(render(index, sample), encoding="utf-8")
        labels[f"{BASE}/{sample['file']}"] = {"violation": sample["violation"], "module": sample["module"],
                                              "trudny": sample["trudny"], "uzasadnienie": sample["why"]}
    if len(labels) != len(SAMPLES):
        raise SystemExit("zduplikowane nazwy plików")
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"zapisano {len(SAMPLES)} próbek do {OUT}")


if __name__ == "__main__":
    main()
