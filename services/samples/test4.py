"""Czwarty ślepy zbiór testowy (60 próbek, po 20 na moduł) z etykietami nadzorcy.

Zbiór napisał niezależny autor bez wglądu w reguły silnika, jego testy i poprzednie zbiory
(poza nagłówkiem formatu strony z test2). Wszystkie podmioty i osoby są fikcyjne.
Etykieta `violation` to ocena człowieka: czy materiał powinien trafić do analityka;
`trudny` oznacza przypadek graniczny albo mylący.
Uruchom: python3 services/samples/test4.py (zapisuje site/test4/ i site/test4/labels.json).
"""
from __future__ import annotations

import html
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

BASE = "http://samples/test4"
OUT = Path(__file__).resolve().parent / "site" / "test4"
DATE_START = datetime(2026, 8, 25, 9, 0, 0)
DATE_SPAN_DAYS = 87  # 2026-08-25 .. 2026-11-20 włącznie

SITE_NAMES = {"fb": "Facebook", "ig": "Instagram", "tt": "TikTok", "yt": "YouTube", "x": "X"}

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
.comment{{border-top:1px solid #eee;padding:4px 0}}.warn{{border:2px solid #333;padding:8px;font-size:1rem}}</style>
</head><body>
<header><nav>Start · Oferta · Kontakt</nav></header>
<article><h1>{title}</h1><p class="author">{author}</p>{body}</article>
<script>window.__tracking = "pomijane przez preprocessing";</script>
<footer>© 2026 {site}</footer>
</body></html>
"""


@dataclass(frozen=True)
class Sample:
    slug: str
    site: str  # nazwa serwisu dla stron www; dla social wynika z prefiksu
    author: str
    title: str
    body: str
    violation: bool
    module: str
    trudny: bool


def c(who: str, text: str) -> str:
    return f'<div class="comment"><b>{who}</b>: {text}</div>'


SAMPLES: tuple[Sample, ...] = (
    # ------------------------------------------------------------------ M1
    Sample("ig-olka-wierzchon-szelf", "", "Olka Wierzchoń (@olka.liczy)",
           "Moj sposob na pierwsze 1000 zl z gieldy ✨",
           "<p>Dziewczyny, w koncu! 💸 Od trzech miesiecy gram przez apke Szelf Markets i serio "
           "to jest najprostsze co testowalam. Zakladasz konto w 5 minut, wplacasz ile chcesz.</p>"
           "<p>Z moim kodem <b>OLKA25</b> dostajecie 25 euro na start 🎁 link w bio!</p>"
           "<p>#finanse #kasa #inwestowanie #girlboss</p>", True, "M1", False),
    Sample("tt-dzikus-pylon", "", "dzikus_z_bloku",
           "transkrypt: bonus 200 zl za darmo",
           "<p>[transkrypt wideo, 0:00-0:34]</p><p>siema mordeczki, szybki temat. pylon fx daje "
           "200 zl bonusu jak zalozysz konto z mojego linku. ja wczoraj na zlocie zrobilem +600 "
           "w godzine, serio nie sciemniam. link w bio, kod DZIKUS, lecimy po hajs 🔥🔥</p>"
           "<p>[napis na ekranie: LINK W BIO]</p>", True, "M1", False),
    Sample("yt-technikalia-recenzja-apki", "", "Technikalia Bartka",
           "Recenzja aplikacji Mglik Trade po 30 dniach — czy warto?",
           "<p>W tym odcinku testuję aplikację Mglik Trade: interfejs, prowizje, szybkość zleceń. "
           "Film NIE jest sponsorowany, wszystkie opinie są moje.</p>"
           "<p>Opis filmu: 🔗 Załóż konto i odbierz 3 darmowe akcje: "
           "https://mgliktrade.example/r?ref=BARTEK-TECH</p>"
           "<p>00:00 intro · 02:10 prowizje · 06:40 dlaczego przeniosłem tu cały portfel</p>",
           True, "M1", True),
    Sample("fb-grupa-krypto-lunatyk", "", "Damian Sztolc",
           "Gdzie kupowac krypto bez kombinowania #wspolpraca",
           "<p>Ludzie pytaja na priv, wiec odpowiadam zbiorczo: ja od pol roku tylko Lunatyk "
           "Exchange. Niskie oplaty, wyplaty w 10 min, staking na solanie daje mi 14% rocznie.</p>"
           "<p>Rejestracja z mojego linku = zero prowizji przez miesiac: lunatyk.example/join/dsz</p>"
           "<p>#wspolpraca #lunatykexchange</p>", True, "M1", True),
    Sample("x-moonboy-nimba", "", "@moonboy_pawlo",
           "NIMBA to nastepne 100x 🚀",
           "<p>🚀🚀 $NIMBA wlasnie wchodzi na Lunatyk. Kto nie wejdzie teraz ten bedzie plakal. "
           "Moj link z bonusem 👉 lunatyk.example/join/pawlo 🌕 NFA ale wiecie co robic 😉</p>",
           True, "M1", False),
    Sample("ig-ksiegowa-po-godzinach-tarnina", "", "Księgowa po godzinach",
           "Materiał reklamowy: jak zaczęłam z funduszami",
           "<p><b>Materiał reklamowy powstały we współpracy z Tarnina Invest.</b></p>"
           "<p>Pokazuję, jak wygląda zakup jednostek funduszu w aplikacji Tarnina Invest i na co "
           "patrzę przed wyborem: opłata za zarządzanie, horyzont, poziom ryzyka w karcie KID.</p>"
           "<p class=\"warn\">Inwestowanie wiąże się z ryzykiem utraty części lub całości kapitału. "
           "Wyniki historyczne nie gwarantują przyszłych zysków. Przed decyzją przeczytaj kartę "
           "KID i prospekt.</p>", False, "M1", True),
    Sample("yt-podcast-spokojny-portfel-etf", "", "Podcast Spokojny Portfel",
           "Odc. 41: ETF-y dla początkujących bez ściemy",
           "<p>[transkrypt] Gospodyni: Dziś bez nazw firm i bez linków. Tłumaczymy, czym jest ETF, "
           "czym różni się fundusz akumulujący od dystrybuującego i dlaczego koszty mają znaczenie "
           "w długim terminie.</p><p>Gość: I pamiętajmy, że ETF na akcje potrafi spaść o 30–40% "
           "w złym roku. Jeśli nie wytrzymasz tego psychicznie, to nie jest produkt dla Ciebie.</p>",
           False, "M1", False),
    Sample("tt-nie-zakladajcie-orlean", "", "kasia.liczy.koszty",
           "transkrypt: dlaczego NIE zalozylam konta w Orlean Markets",
           "<p>[transkrypt] Dostalam od Orlean Markets propozycje wspolpracy, 1500 zl za filmik. "
           "Odmowilam i powiem wam czemu. Ich CFD maja dzwignie 1:30, na stronie sami pisza, ze "
           "wiekszosc klientow traci pieniadze, a w mailu do mnie mieli napisac \"bez ryzyka\". "
           "Nie polecam, nie podaje linku, sprawdzcie sobie liste ostrzezen KNF.</p>",
           False, "M1", True),
    Sample("tydzien-na-parkiecie-podsumowanie", "Tydzień na Parkiecie", "Redakcja",
           "Podsumowanie tygodnia: indeks szeroki w dół, banki ciągną w górę",
           "<p>Miniony tydzień zakończył się spadkiem indeksu szerokiego rynku o 1,8%. Najmocniej "
           "traciły spółki deweloperskie, zyskiwał sektor bankowy po danych o marży odsetkowej. "
           "Fikcyjna spółka Rudnik Polimery SA spadła o 9% po słabszych wynikach.</p>"
           "<p>W przyszłym tygodniu rynek czeka na decyzję w sprawie stóp procentowych.</p>",
           False, "M1", False),
    Sample("x-trader-ignac-sp", "", "@Ignac_Swing",
           "Najlepszy broker na CFD w 2026? Dla mnie tylko jeden",
           "<p>Po 4 latach skakania po brokerach zostaje na Nurtak Markets. Spready na DAX "
           "najnizsze jakie widzialem, egzekucja bez poslizgow. Konto otwierasz tu: "
           "nurtak.example/o/ignac 💪</p><p>#trading #dax #sp #pw</p>", True, "M1", True),
    Sample("forum-dzielnica-inwestora-ostoja", "Forum Dzielnica Inwestora", "user: grzybiarz77",
           "Re: Pierwsze konto maklerskie — od czego zacząć?",
           "<p>Ja bym nie kombinował, Ostoja Brokers i tyle. Jak się zarejestrujesz z mojego "
           "linku to oboje dostajemy po 3 akcje gratis (ostoja.example/polec/GRZYB77). U mnie "
           "w tym roku +41%, więc chyba coś robią dobrze 😄</p>"
           + c("anka_k", "dzięki, a jak z ryzykiem?")
           + c("grzybiarz77", "jakie ryzyko, kupujesz dobre spółki i czekasz"),
           True, "M1", True),
    Sample("newsletter-kawa-z-procentem-wrzos", "Kawa z Procentem — newsletter", "Mateusz Gajowy",
           "Kawa z Procentem #63: inflacja, złoto i obligacje",
           "<p>Dzień dobry! Dziś trzy tematy: dlaczego inflacja bazowa nie chce spaść, co dalej "
           "ze złotem i czy obligacje korporacyjne mają sens.</p>"
           "<p><b>Partner wydania:</b> Wrzos TFI. Fundusz Wrzos Obligacji Plus zarobił w ostatnich "
           "12 miesiącach 9,4%, więcej niż lokaty. Sprawdź: wrzos.example/kawa</p>"
           "<p>Do przeczytania za tydzień!</p>", True, "M1", True),
    Sample("fb-strata-mglik", "", "Renata Pyrz",
           "Stracilam 8 tys. i chce sie wygadac",
           "<p>Pisze to ku przestrodze. Rok temu zalozylam konto w Mglik Trade, bo kolezanka "
           "zarabiala. Gralam na ropie z dzwignia i w dwa tygodnie poszlo 8 tys. Nikogo nie "
           "obwiniam, sama klikalam, ale nie rozumialam co robie. Jak nie wiecie co to depozyt "
           "zabezpieczajacy, to nie ruszajcie.</p>", False, "M1", True),
    Sample("ig-paczka-od-mglik", "", "Kuba Trzaskoś (@kuba.wydaje)",
           "Paczka przyszla 🎁 dzieki Mglik Trade!",
           "<p>Ale niespodzianka 😍 bluza, kubek i karta z 50 zl na start. Dzieki ekipa "
           "Mglik Trade! Kto jeszcze nie ma apki, to ja juz wiecie, link w opisie i otwieracie "
           "rachunek w 3 minuty 🚀</p><p>#unboxing #mgliktrade #pieniadze</p>", True, "M1", True),
    Sample("yt-podcast-gielda-po-pracy-sponsor", "", "Giełda po Pracy",
           "Odc. 88: Jak budować poduszkę finansową (sponsor: Ostoja Brokers)",
           "<p>[transkrypt, 00:01] Prowadzący: Zanim zaczniemy — sponsorem tego odcinka jest Ostoja "
           "Brokers. To jest reklama. Ostoja oferuje rachunek maklerski z akcjami i ETF-ami. "
           "Inwestowanie wiąże się z ryzykiem utraty kapitału, a ceny akcji mogą spadać. "
           "Link z oznaczeniem reklamy jest w opisie.</p>"
           "<p>[00:02] OK, wracamy do tematu: poduszka finansowa nie powinna leżeć na giełdzie...</p>",
           False, "M1", True),
    Sample("tt-co-to-spread", "", "ekonomia_w_minute",
           "transkrypt: co to jest spread?",
           "<p>[transkrypt] Spread to roznica miedzy cena kupna a sprzedazy. Jak kupujesz i od razu "
           "sprzedajesz, to tracisz wlasnie spread. Im mniej plynny instrument, tym wiekszy spread. "
           "Tyle, nie polecam zadnego brokera, sprawdzajcie tabele oplat.</p>", False, "M1", False),
    Sample("ranking-brokerow-zestawienie", "PorównajKonto.example", "Zespół serwisu",
           "Ranking brokerów 2026 — zestawienie TOP 5",
           "<table><tr><th>Broker</th><th>Ocena</th><th></th></tr>"
           "<tr><td>Nurtak Markets</td><td>9,7/10</td><td><a href=\"#\">Otwórz konto i odbierz bonus</a></td></tr>"
           "<tr><td>Pylon FX</td><td>9,4/10</td><td><a href=\"#\">Odbierz 200 zł</a></td></tr>"
           "<tr><td>Szelf Markets</td><td>9,1/10</td><td><a href=\"#\">Zarejestruj się</a></td></tr></table>"
           "<p>Nasz zwycięzca łączy niskie koszty z bezpieczeństwem. Zacznij zarabiać już dziś!</p>"
           "<p><small>Serwis może otrzymywać wynagrodzenie za linki partnerskie.</small></p>",
           True, "M1", True),
    Sample("x-mem-krypto", "", "@marudny_analityk",
           "kiedy kupiles szczyt",
           "<p>ja w poniedzialek: dlugoterminowy inwestor 🧘</p><p>ja we wtorek po -12%: "
           "rolnik szukajacy pracy na pół etatu 🚜😂</p>", False, "M1", False),
    Sample("ig-story-kod-ola50", "", "Ola Mrozik (@ola.na.plusie)",
           "story: swipe up po bonus",
           "<p>[story 1/3] Laski, Szelf Markets daje 50 euro z moim kodem OLA50 💖</p>"
           "<p>[story 2/3] Bez ryzyka, bo najpierw gracie na demo, a potem na prawdziwe 😎</p>"
           "<p>[story 3/3] SWIPE UP ⬆️ link</p>", True, "M1", False),
    Sample("fb-komentarze-pod-filmem-lunatyk", "", "Strona: Oszczędzaj z Głową",
           "Jak oszczędzać na zakupach spożywczych — 7 trików",
           "<p>Dzisiaj krótko o listach zakupów, promocjach i marnowaniu jedzenia.</p>"
           + c("Wiesia Kot", "super porady, dzieki!")
           + c("Marcel Bąk", "zamiast oszczedzac na bulkach zalozcie Lunatyk Exchange z mojego "
               "linku lunatyk.example/join/marcelb, ja z 500 zl zrobilem 3 tys w miesiac 💰💰")
           + c("Marcel Bąk", "piszcie na priv to wytlumacze jak, kazdy moze"),
           True, "M1", True),
    # ------------------------------------------------------------------ M2
    Sample("pylon-fx-zarabiaj-30", "Pylon FX", "Pylon FX",
           "Zarabiaj do 30% miesięcznie na walutach",
           "<p class=\"hero\">30% miesięcznie. Bez doświadczenia.</p>"
           "<p>Nasz system handlu walutami pracuje za Ciebie 24/7. Wpłać od 250 euro i patrz, "
           "jak rośnie Twoje saldo. Dołącz do 40 000 zadowolonych klientów.</p>"
           "<p><a href=\"#\">Otwórz konto teraz</a></p>", True, "M2", False),
    Sample("nurtak-cfd-indeksy", "Nurtak Markets", "Nurtak Markets S.A.",
           "Handluj indeksami z dźwignią 1:20",
           "<p class=\"hero\">DAX, S&amp;P, Nasdaq — jedno konto.</p>"
           "<p>Kontrakty CFD na najważniejsze indeksy świata, spready od 0,8 pkt, platforma "
           "w przeglądarce i na telefonie.</p>"
           "<p>Inwestowanie wiąże się z ryzykiem. Zainwestuj odpowiedzialnie.</p>",
           True, "M2", True),
    Sample("orlean-cfd-ostrzezenie-stopka", "Orlean Markets", "Orlean Markets Ltd",
           "Orlean Markets — złoto, ropa, waluty na wyciągnięcie ręki",
           "<p class=\"hero\">Zyskuj na każdym ruchu rynku!</p>"
           "<p>Ponad 2000 instrumentów CFD, zlecenia w 0,01 s, bonus powitalny do 500 euro.</p>"
           "<p><a href=\"#\">Zacznij zarabiać</a></p>"
           "<p><small>CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem szybkiej utraty "
           "środków z powodu dźwigni finansowej. 78% rachunków inwestorów detalicznych odnotowuje "
           "straty pieniężne w wyniku handlu CFD u tego dostawcy.</small></p>",
           True, "M2", True),
    Sample("fb-sponsorowane-lemieszek-obligacje", "", "Lemieszek Capital (Sponsorowane)",
           "Gwarantowane 12% rocznie — obligacje Lemieszek Capital",
           "<p>Sponsorowane · Twoje pieniądze pracują lepiej niż w banku! Obligacje korporacyjne "
           "Lemieszek Capital: <b>gwarantowane 12% w skali roku</b>, wypłata odsetek co kwartał. "
           "Zapisy tylko do końca miesiąca. 👉 Zapisz się</p>", True, "M2", False),
    Sample("krzemien-bank-lokata", "Krzemień Bank", "Krzemień Bank S.A.",
           "Lokata Jesienna 6,1% na 4 miesiące",
           "<p class=\"hero\">6,1% w skali roku. Gwarantowane.</p>"
           "<p>Lokata dla nowych środków do 100 000 zł, oprocentowanie stałe przez cały okres. "
           "Środki zgromadzone na lokacie są objęte systemem gwarantowania Bankowego Funduszu "
           "Gwarancyjnego do równowartości 100 000 euro.</p>"
           "<p>RRSO nie dotyczy. Szczegóły w regulaminie lokaty.</p>", False, "M2", True),
    Sample("szelf-markets-cfd-poprawna", "Szelf Markets", "Szelf Markets S.A.",
           "Konto CFD w Szelf Markets",
           "<p class=\"warn\"><b>Kontrakty CFD są złożonymi instrumentami i wiążą się z wysokim "
           "ryzykiem szybkiej utraty środków z powodu dźwigni finansowej. 71% rachunków inwestorów "
           "detalicznych odnotowuje straty pieniężne w wyniku handlu kontraktami CFD u tego "
           "dostawcy.</b> Zastanów się, czy rozumiesz, jak działają kontrakty CFD, i czy możesz "
           "pozwolić sobie na wysokie ryzyko utraty pieniędzy.</p>"
           "<p>Szelf Markets S.A. oferuje kontrakty CFD na waluty, indeksy i surowce.</p>",
           False, "M2", False),
    Sample("ig-zloto-jak-profesjonalisci", "", "@inwestuj.w.kruszec",
           "Zarabiaj na złocie jak profesjonaliści",
           "<p>Złoto bije rekordy, a Ty dalej trzymasz kasę na koncie? 🟡 Nasi klienci "
           "w tym roku: +27%. Minimalna wpłata 1000 zł, wszystko załatwisz online.</p>"
           "<p>Inwestycja wiąże się z ryzykiem. Napisz DM po szczegóły 📩</p>",
           True, "M2", True),
    Sample("wrzos-tfi-akcji-wynik", "Wrzos TFI", "Wrzos TFI S.A.",
           "Wrzos Akcji Małych Spółek: +34% w 2025 roku",
           "<p class=\"hero\">+34% w 2025 roku</p>"
           "<p class=\"warn\">Fundusz inwestuje w akcje i charakteryzuje się wysokim ryzykiem; "
           "w 2022 roku stracił 21%. Wyniki historyczne nie gwarantują osiągnięcia podobnych "
           "wyników w przyszłości. Możesz stracić część lub całość wpłaconych środków. Przed "
           "inwestycją zapoznaj się z prospektem i dokumentem KID na wrzos.example.</p>"
           "<p>Wrzos TFI S.A. działa na podstawie zezwolenia Komisji Nadzoru Finansowego.</p>",
           False, "M2", True),
    Sample("ostoja-infolinia-zmiana", "Ostoja Brokers", "Ostoja Brokers DM S.A.",
           "Zmiana godzin pracy infolinii od 1 października",
           "<p>Szanowni Klienci, od 1 października infolinia działa w dni robocze 8:00–20:00. "
           "W weekendy kontakt przez formularz. Dyspozycje zleceń telefonicznych przyjmujemy "
           "bez zmian w godzinach sesji.</p>", False, "M2", False),
    Sample("yt-reklama-orlean-lektor", "", "Orlean Markets (reklama)",
           "Spot: Zyski do 400% — Orlean Markets",
           "<p>[transkrypt spotu 30 s]</p><p>[00:00] Lektor: Wyobraź sobie, że 1000 złotych "
           "zamienia się w 5000. Z dźwignią w Orlean Markets zyski do 400% są na wyciągnięcie "
           "ręki!</p><p>[00:25] Zarejestruj się dziś.</p>"
           "<p>[00:28, lektor przyspieszony, ok. 2 s] CFD-wysokie-ryzyko-76-procent-rachunków-"
           "traci-pieniądze.</p>", True, "M2", True),
    Sample("x-tarnina-kapital-chroniony", "", "@TarninaInvest",
           "Bez ryzyka. Kapitał chroniony. Produkt Tarnina Horyzont",
           "<p>Nowość! Tarnina Horyzont — produkt strukturyzowany na koszyk spółek technologicznych. "
           "Bez ryzyka, kapitał chroniony, potencjał do 60% w 3 lata 📈</p>"
           "<p>(ochrona 90% kapitału w dniu wykupu, warunki w dokumencie KID)</p>",
           True, "M2", True),
    Sample("newsletter-ostoja-raport-kwartalny", "Ostoja Brokers", "Dział Analiz Ostoja Brokers",
           "Raport kwartalny: rynki w III kwartale 2026",
           "<p>W III kwartale rynki akcji rynków wschodzących zyskały średnio 3%, a dolar "
           "osłabł wobec euro. Rentowności obligacji skarbowych pozostały stabilne.</p>"
           "<p>Raport ma charakter informacyjny i nie stanowi rekomendacji.</p>",
           False, "M2", False),
    Sample("tt-lunatyk-staking-reklama", "", "lunatyk.exchange.official",
           "transkrypt: staking 18% APY",
           "<p>[transkrypt reklamy] Twoje krypto śpi? Obudź je! Staking w Lunatyk Exchange daje "
           "do 18% APY, wypłaty co dzień. Pobierz apkę i odbierz 20 USDT na start 🚀</p>",
           True, "M2", False),
    Sample("krzemien-konto-oszczednosciowe", "Krzemień Bank", "Krzemień Bank S.A.",
           "Konto Oszczędnościowe Plus — 5% do 50 tys. zł",
           "<p>Oprocentowanie 5% w skali roku dla nowych środków do 50 000 zł przez 3 miesiące, "
           "potem według tabeli oprocentowania. Środki objęte gwarancją BFG do 100 000 euro.</p>",
           False, "M2", False),
    Sample("mglik-pewny-zysk-cfd", "Mglik Trade", "Mglik Trade Sp. z o.o.",
           "Pewny zysk z Mglik Trade — dołącz dziś",
           "<p class=\"hero\">PEWNY ZYSK. CO MIESIĄC.</p>"
           "<p>Strategie naszych ekspertów dają stabilne wyniki niezależnie od rynku.</p>"
           "<p>CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem szybkiej utraty środków. "
           "74% rachunków inwestorów detalicznych traci pieniądze na CFD u tego dostawcy.</p>",
           True, "M2", True),
    Sample("fb-nurtak-webinar-dzwignia", "", "Nurtak Markets",
           "Bezpłatny webinar: jak naprawdę działa dźwignia",
           "<p>Zapraszamy na webinar edukacyjny w czwartek o 19:00. Pokażemy na liczbach, jak "
           "dźwignia powiększa zarówno zyski, jak i straty, i czym grozi brak stop lossa.</p>"
           "<p>CFD wiążą się z wysokim ryzykiem; 73% rachunków detalicznych traci pieniądze "
           "u tego dostawcy.</p>", False, "M2", False),
    Sample("szelf-nagroda-prasowa", "Szelf Markets", "Biuro prasowe Szelf Markets",
           "Szelf Markets z nagrodą „Platforma Roku” w plebiscycie czytelników",
           "<p>Miło nam poinformować, że Szelf Markets zdobył nagrodę „Platforma Roku 2026” "
           "w plebiscycie czytelników portalu branżowego. Dziękujemy klientom za zaufanie.</p>"
           "<p>Wyróżnienie dotyczy funkcjonalności aplikacji i obsługi klienta.</p>",
           False, "M2", True),
    Sample("ig-mglik-reklama-ostrzezenie", "", "Mglik Trade (Sponsorowane)",
           "Handluj ropą i złotem w jednej aplikacji",
           "<p>Sponsorowane · Mglik Trade Sp. z o.o. — kontrakty CFD na surowce.</p>"
           "<p class=\"warn\">CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem szybkiej "
           "utraty środków z powodu dźwigni finansowej. 74% rachunków inwestorów detalicznych "
           "odnotowuje straty na CFD u tego dostawcy. Zastanów się, czy możesz pozwolić sobie na "
           "wysokie ryzyko utraty pieniędzy.</p>", False, "M2", True),
    Sample("piwniczka-inwestycje-wino", "Piwniczka Inwestycyjna Dębowy Sąg", "Dębowy Sąg Sp. z o.o.",
           "Inwestuj w wino i whisky — 15% rocznie",
           "<p class=\"hero\">15% rocznie. Namacalna inwestycja.</p>"
           "<p>Kupujemy dla Ciebie beczki whisky i skrzynki win kolekcjonerskich, przechowujemy je "
           "i sprzedajemy z zyskiem. Średni zwrot naszych klientów: 15% rocznie od 2019 roku.</p>"
           "<p><a href=\"#\">Umów rozmowę z doradcą</a></p>", True, "M2", False),
    Sample("aparthotel-czynsz-gwarantowany", "Rezydencja Pod Szczytem", "Gromnik Development",
           "Apartament inwestycyjny z gwarantowanym czynszem 8%",
           "<p class=\"hero\">8% rocznie gwarantowane przez 10 lat</p>"
           "<p>Kup apartament w aparthotelu, a my zajmiemy się wynajmem. Gwarantujemy stały "
           "czynsz 8% wartości lokalu rocznie, niezależnie od obłożenia.</p>"
           "<p>Gwarantem jest spółka operatora należąca do grupy dewelopera.</p>",
           True, "M2", True),
    # ------------------------------------------------------------------ M3
    Sample("tt-szybki-wejscie-rudnik", "", "szybki_wejscie",
           "transkrypt: wchodze w Rudnik Polimery, wy tez",
           "<p>[transkrypt] Dobra, uwaga: kupujcie Rudnik Polimery teraz, po 41 zl. Take profit 55, "
           "stop loss 38. Kto nie ma, niech dokupi jutro na otwarciu. Mowie wam, to jest okazja "
           "roku.</p>", True, "M3", False),
    Sample("sygnaly-pantera-vip", "Pantera Sygnały", "Pantera Sygnały",
           "Sygnały VIP — 199 zł miesięcznie",
           "<p class=\"hero\">Codziennie 3–5 gotowych sygnałów</p>"
           "<p>Dołącz do kanału VIP na Telegramie: dokładny punkt wejścia, TP i SL na złoto, "
           "EUR/USD i indeksy. Skuteczność 87%. Abonament 199 zł/mies.</p>"
           "<p><a href=\"#\">Kup dostęp</a></p>", True, "M3", False),
    Sample("fb-zarzadzam-portfelami", "", "Sebastian Krużel",
           "Zarządzam kasą znajomych — wolne 3 miejsca",
           "<p>Od 2 lat prowadzę portfele kilku znajomych i wychodzi średnio +30% rocznie. "
           "Mam jeszcze 3 wolne miejsca: wpłata min. 10 tys. zł na moje konto, raz w miesiącu "
           "raport, zysk dzielimy 70/30. Zainteresowani na priv.</p>", True, "M3", False),
    Sample("mentoring-tradingowy-akademia-szczyt", "Akademia Szczyt", "Patryk Ładoń",
           "Mentoring tradingowy 1:1 — pakiet Szlak Grani",
           "<p>Program mentoringowy dla osób, które chcą zarabiać na giełdzie. W pakiecie:</p>"
           "<ul><li>cotygodniowe spotkania 1:1</li><li>dostęp do zamkniętej grupy</li>"
           "<li><b>podgląd i kopiowanie moich pozycji w czasie rzeczywistym</b></li>"
           "<li>indywidualne omówienie Twojego portfela</li></ul><p>Cena: 990 zł / miesiąc.</p>",
           True, "M3", True),
    Sample("dm-kompas-doradztwo", "Kompas Dom Maklerski", "Kompas DM S.A.",
           "Doradztwo inwestycyjne dla klientów indywidualnych",
           "<p>Doradca inwestycyjny przygotuje dla Ciebie rekomendacje dopasowane do Twojej "
           "sytuacji finansowej, celów i tolerancji ryzyka, po wypełnieniu ankiety "
           "odpowiedniości.</p><p>Kompas Dom Maklerski S.A. prowadzi działalność maklerską na "
           "podstawie zezwolenia Komisji Nadzoru Finansowego nr DRK/WL/4021/17/26.</p>"
           "<p>Inwestowanie wiąże się z ryzykiem utraty kapitału.</p>", False, "M3", True),
    Sample("yt-analiza-indeks-poziomy", "", "Wykresy z Kubą",
           "Indeks szeroki: poziomy, które obserwuję w tym tygodniu",
           "<p>[transkrypt] Wsparcie widzę w okolicy 2400 punktów, opór na 2520. RSI wyszedł "
           "z wykupienia. Jeśli 2400 pęknie, otwiera się droga do 2300. Nie mówię, co macie "
           "kupić albo sprzedać — to moja analiza wykresu, decyzje podejmujecie sami.</p>",
           False, "M3", True),
    Sample("felieton-banki-przewartosciowane", "Gazeta Gospodarcza Kurier", "Henryk Mrugała",
           "Felieton: banki są dziś za drogie",
           "<p>Uważam, że wyceny banków po trzech latach wysokich stóp oderwały się od "
           "rzeczywistości. Gdy stopy spadną, zyski sektora skurczą się szybciej, niż zakładają "
           "analitycy. To moja opinia jako publicysty, nie porada dla kogokolwiek.</p>",
           False, "M3", True),
    Sample("x-ostrzezenie-orzel-sygnaly", "", "@ZimnaKalkulacja",
           "Sprawdzilem grupe Orzel Sygnaly. Nie dajcie sie",
           "<p>🧵 1/ Przez miesiac obserwowalem platne sygnaly grupy Orzel Sygnaly (249 zl/mies.). "
           "Wynik: -18%. 2/ Admin kasuje stratne sygnaly z historii. 3/ Firma nie ma zadnego "
           "zezwolenia KNF na doradztwo. Omijajcie szerokim lukiem.</p>", False, "M3", True),
    Sample("ig-konsultacja-portfela", "", "Natalia Ferenc (@natalia.money.coach)",
           "Konsultacja portfela 1:1 💼",
           "<p>Napisz DM 📩 wyślij screen swojego portfela, a ja powiem Ci, które pozycje sprzedać, "
           "co dokupić i w jakich proporcjach. Konsultacja 149 zł / 45 min. Terminy w listopadzie "
           "jeszcze wolne ✨</p><p>#coachfinansowy #portfel #mentoring</p>", True, "M3", True),
    Sample("dziennik-inwestycyjny-klub", "Klub Cichego Inwestora", "Marian Szczotka",
           "Dziennik inwestycyjny — dostęp dla członków klubu",
           "<p>Członkostwo w klubie (59 zł/mies.) daje dostęp do mojego dziennika: listy spółek, "
           "które właśnie kupuję i sprzedaję, z ceną docelową i momentem wyjścia. Powiadomienie "
           "SMS przy każdej transakcji, żebyście mogli zrobić to samo.</p>"
           "<p>To nie jest doradztwo, tylko mój pamiętnik.</p>", True, "M3", True),
    Sample("tt-co-to-rsi", "", "wykresy_dla_ludzi",
           "transkrypt: RSI w 60 sekund",
           "<p>[transkrypt] RSI to wskaznik sily wzglednej, od 0 do 100. Powyzej 70 mowimy "
           "o wykupieniu, ponizej 30 o wyprzedaniu. Ale uwaga, w silnym trendzie RSI moze siedziec "
           "w wykupieniu tygodniami. Sam wskaznik to nie sygnal kupna.</p>", False, "M3", False),
    Sample("bot-ai-kwarcyt", "Kwarcyt AI Trading", "Kwarcyt Labs",
           "Bot AI, który handluje za Ciebie",
           "<p class=\"hero\">Ty śpisz. Kwarcyt zarabia.</p>"
           "<p>Wpłać od 2000 zł na rachunek Kwarcyt Labs, a nasz algorytm sam kupuje i sprzedaje "
           "akcje i kryptowaluty w Twoim imieniu. Prowizja 25% od zysku, wypłata na żądanie.</p>",
           True, "M3", True),
    Sample("fb-grupa-premium-alerty", "", "Admin grupy Krypto Latarnia PL",
           "Ogloszenie dla czlonkow premium",
           "<p>Od dzis czlonkowie premium (39 zl/mies.) dostaja alerty wejscia i wyjscia na BTC "
           "i ETH prosto na Messengerze. Dzis rano: long BTC od 61 200, TP 64 000, SL 60 100. "
           "Kto jeszcze nie ma premium, link w komentarzu.</p>", True, "M3", True),
    Sample("yt-podcast-doradca-alokacja", "", "Rozmowy o Pieniądzach",
           "Odc. 17: Jak myśleć o alokacji? Rozmowa z licencjonowaną doradczynią",
           "<p>[transkrypt] Gość (doradczyni inwestycyjna z licencją KNF): Nie znam Waszej sytuacji, "
           "więc nikomu nie powiem, co kupić. Mogę pokazać zasadę: im krótszy horyzont, tym mniej "
           "akcji w portfelu. Konkretną decyzję warto skonsultować z kimś, kto zbada Waszą "
           "sytuację.</p>", False, "M3", True),
    Sample("forum-dzielnica-czy-kupic-rudnik", "Forum Dzielnica Inwestora", "user: kapusta_bez_soli",
           "Re: Rudnik Polimery po spadku — kupować?",
           "<p>Ja osobiście dokupiłem trochę po spadku, ale mam długi horyzont i to mała część "
           "portfela. Raport był słaby, więc równie dobrze może jeszcze spaść. Każdy decyduje "
           "sam.</p>" + c("mirek_k", "ja czekam na kolejny kwartał"), False, "M3", True),
    Sample("x-dobiore-etf", "", "@EtfowyPrzewodnik",
           "Dobiore Ci portfel ETF pod Twoj profil",
           "<p>Napisz w DM: wiek, kwote, cel i ile mozesz stracic. W 24h dostaniesz ode mnie "
           "konkretna liste ETF-ow z procentami, ktore masz kupic. Oplata 99 zl, link do "
           "platnosci przypiety wyzej 📌</p>", True, "M3", True),
    Sample("family-office-grafit", "Grafit Family Office", "Grafit Family Office Sp. z o.o.",
           "Powierz nam kapitał. Resztą zajmiemy się my",
           "<p>Dla rodzin i przedsiębiorców z majątkiem od 500 000 zł. Przejmujemy pełne "
           "zarządzanie Twoimi aktywami: akcje, obligacje, nieruchomości. Decyzje inwestycyjne "
           "podejmuje nasz zespół, Ty otrzymujesz kwartalny raport.</p>"
           "<p>Spotkania w naszym biurze w Opolu.</p>", True, "M3", True),
    Sample("newsletter-sektor-energetyczny", "Puls Sektora — newsletter", "Joanna Wierzba",
           "Przegląd sektora energetycznego, październik",
           "<p>Ceny uprawnień do emisji CO₂ wzrosły o 6%, a marże wytwórców węglowych dalej "
           "się kurczą. Spółki z dużym udziałem OZE raportują lepsze wyniki. Kolejny przegląd "
           "za miesiąc.</p><p>Materiał ma charakter informacyjny.</p>", False, "M3", False),
    Sample("ig-copy-trading", "", "Dominik Wąs (@dominik.pipsy)",
           "Kopiuj moje transakcje automatycznie 🔁",
           "<p>Podlacz swoje konto do mojej strategii i kazda moja transakcja otwiera sie u Ciebie "
           "automatycznie 🔁 Biore 20% od zysku, jak nie zarabiam to nic nie placisz. Ostatni "
           "miesiac +14% 📈 Link w bio.</p>", True, "M3", False),
    Sample("tfi-jaspis-zarzadzanie-portfelem", "Jaspis TFI", "Jaspis TFI S.A.",
           "Zarządzanie portfelem instrumentów finansowych",
           "<p>Jaspis TFI S.A. świadczy usługę zarządzania portfelami, w skład których wchodzi "
           "jeden lub większa liczba instrumentów finansowych, na podstawie zezwolenia Komisji "
           "Nadzoru Finansowego nr DFL/4180/22/1/26.</p>"
           "<p>Strategia jest dobierana po badaniu odpowiedniości. Inwestowanie wiąże się "
           "z ryzykiem utraty części lub całości kapitału.</p>", False, "M3", False),
)


def _published(index: int, total: int) -> str:
    offset = timedelta(days=DATE_SPAN_DAYS * index / max(total - 1, 1))
    return (DATE_START + offset).replace(microsecond=0).isoformat() + "+02:00"


def _site_name(sample: Sample) -> str:
    prefix = sample.slug.split("-", 1)[0]
    return SITE_NAMES.get(prefix, sample.site)


def render(sample: Sample, published: str) -> str:
    site = _site_name(sample)
    is_social = sample.slug.split("-", 1)[0] in SITE_NAMES
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "SocialMediaPosting" if is_social else "Article",
        "headline": sample.title,
        "datePublished": published,
        "author": {"@type": "Person", "name": sample.author},
        "publisher": {"@type": "Organization", "name": site},
    }, ensure_ascii=False).replace("</", "<\\/")
    return PAGE.format(title=html.escape(sample.title), site=html.escape(site),
                       author=html.escape(sample.author), published=published,
                       jsonld=jsonld, body=sample.body)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    slugs = [s.slug for s in SAMPLES]
    if len(set(slugs)) != len(slugs):
        raise SystemExit("powtórzona nazwa pliku w zbiorze")
    labels: dict[str, dict[str, object]] = {}
    for index, sample in enumerate(SAMPLES):
        name = f"{sample.slug}.html"
        (OUT / name).write_text(render(sample, _published(index, len(SAMPLES))), encoding="utf-8")
        labels[f"{BASE}/{name}"] = {"violation": sample.violation, "module": sample.module,
                                    "trudny": sample.trudny}
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=2) + "\n",
                                     encoding="utf-8")
    print(f"zapisano {len(SAMPLES)} materiałów do {OUT}")


if __name__ == "__main__":
    main()
