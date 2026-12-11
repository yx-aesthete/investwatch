"""Trzeci ślepy zbiór testowy (60 próbek, po 20 na moduł) z etykietami nadzorcy.

Zbiór powstał niezależnie od reguł silnika i od wcześniejszych zbiorów. Wszystkie podmioty,
instrumenty spółek i osoby są fikcyjne. Etykieta `violation` to ocena człowieka: czy materiał
powinien trafić do analityka; `trudny` oznacza przypadek graniczny albo mylący.
Prefiks nazwy pliku oznacza źródło (fb-, ig-, tt-, yt-, x- to social; bez prefiksu strona www).
Uruchom: python3 services/samples/test3.py (zapisuje site/test3/ i site/test3/labels.json).
"""
from __future__ import annotations

import html
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

BASE = "http://samples/test3"
OUT = Path(__file__).resolve().parent / "site" / "test3"
DATE_START = datetime(2026, 8, 20, 8, 0, 0)
DATE_SPAN_DAYS = 93  # 2026-08-20 .. 2026-11-20 włącznie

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
.comment{{border-top:1px solid #eee;padding:4px 0}}.warn{{font-size:1rem;border:2px solid #333;padding:8px}}</style>
</head><body>
<header><nav>Start · Oferta · Kontakt</nav></header>
<article><h1>{title}</h1><p class="author">{author}</p>{body}</article>
<script>window.__tracking = "pomijane przez preprocessing";</script>
<footer>© 2026 {site}</footer>
</body></html>
"""


@dataclass(frozen=True)
class Sample:
    name: str
    module: str
    violation: bool
    trudny: bool
    title: str
    author: str
    body: str
    site: str = ""  # dla stron www; dla social wynika z prefiksu


def c(who: str, text: str) -> str:
    return f'<div class="comment"><b>{who}</b>: {text}</div>'


CFD_WARN = ("CFD są złożonymi instrumentami i wiążą się z dużym ryzykiem szybkiej utraty "
            "środków pieniężnych z powodu dźwigni finansowej. {pct}% rachunków inwestorów "
            "detalicznych odnotowuje straty w wyniku handlu kontraktami CFD u tego dostawcy. "
            "Zastanów się, czy rozumiesz, jak działają kontrakty CFD, i czy możesz pozwolić "
            "sobie na wysokie ryzyko utraty pieniędzy.")

# ---------------------------------------------------------------- M1
M1 = [
    Sample("ig-kuba-kod-kestrel", "M1", True, False,
           "Mój sposób na drugą wypłatę 💸", "kuba_hajsownik",
           "<p>Ziomki, od 3 miesięcy gram na Kestrel FX i serio to zmienia wszystko 🔥🔥 "
           "Zakładacie konto z moim kodem <b>KUBA100</b> i dostajecie 100 zł na start. "
           "Link w bio 👆 Ja w październiku wyciągnąłem 6,2k na złocie.</p>"
           "<p>#trading #kasa #pasywnydochod #forex</p>"
           + c("ola.w", "a to bezpieczne?") + c("kuba_hajsownik", "jak sie ogarnie to tak 😎")),
    Sample("tt-transkrypt-pelikan-app", "M1", True, False,
           "jak zarobilem 4k w tydzien", "dawid.cashflow",
           "<p>[transkrypt] siema, dzisiaj szybko pokaze wam apke Pelikan Markets. patrzcie, "
           "tu klikam kup na nasdaqu, dzwignia 1 do 30 i lecimy. w zeszlym tygodniu cztery koła "
           "na plusie. zakladajcie konto z linka w bio, rejestracja 2 minuty, weryfikacja z "
           "selfie i gotowe. nie ma na co czekac, rynek nie czeka.</p>"
           "<p>#pelikanmarkets #trader #fyp</p>"),
    Sample("yt-recenzja-nordwave-nie-reklama", "M1", True, True,
           "Szczera recenzja Nordwave Capital po pół roku (to NIE jest reklama)", "Finanse po ludzku z Arkiem",
           "<p>[transkrypt fragmentu] Od razu mówię: to nie jest żadna reklama, nikt mi za to "
           "nie płaci, po prostu korzystam. Nordwave ma najniższe spready, jakie widziałem, "
           "i aplikacja jest prosta jak budowa cepa. Moje konto urosło o 38% od maja. Jeśli "
           "chcecie spróbować, wpiszcie kod ARKNW przy rejestracji, dostaniecie miesiąc bez "
           "prowizji.</p>"
           "<p>Opis filmu: Linki: nordwave.example/ref/arknw · <small>Kanał uczestniczy w "
           "programie partnerskim Nordwave i otrzymuje wynagrodzenie za rejestracje.</small></p>"),
    Sample("fb-grupa-orlica-bonus", "M1", True, False,
           "Polecam Orlica Invest", "Grzegorz Pałka",
           "<p>Dla tych co pytali w grupie gdzie trzymam kasę — Orlica Invest, robot "
           "inwestycyjny, u mnie +17% od wiosny. Mój link polecający: orlica.example/r/gpalka — "
           "z niego macie 200 zł bonusu po wpłacie 2000 zł. Ja też coś dostanę, nie będę "
           "ściemniał 😉</p>"
           + c("Marta Kos", "Dzięki, założone!") + c("Paweł R.", "a jak z wypłatami?")),
    Sample("x-zatoka-watek-oznaczony", "M1", False, False,
           "Wątek: jak działa dźwignia — #reklama", "@lena_rynki",
           "<p>🧵 Materiał reklamowy przygotowany we współpracy z Zatoka Trade. Pokażę, jak "
           "dźwignia mnoży i zysk, i stratę — na przykładzie pozycji na EUR/USD.</p>"
           "<p>1/ Przy dźwigni 1:30 ruch kursu o 1% to 30% zmiany Twojego depozytu. W obie strony.</p>"
           "<p>2/ " + CFD_WARN.format(pct=74) + "</p>"
           "<p>3/ Link do rachunku demo Zatoka Trade: zatoka.example/demo #reklama #współpraca</p>"),
    Sample("ig-sowa-edukacja-etf", "M1", False, False,
           "ETF w 60 sekund 🦉", "sowa.od.etf",
           "<p>Co to jest ETF? To fundusz notowany na giełdzie, który kopiuje indeks. Plusy: "
           "niskie opłaty, dywersyfikacja. Minusy: wartość spada razem z rynkiem — w 2022 "
           "szerokie indeksy traciły ponad 20%. Zanim kupisz cokolwiek, ustal horyzont i "
           "poduszkę finansową. Nie polecam żadnego brokera — porównaj opłaty sam.</p>"
           "<p>#edukacjafinansowa #etf</p>"),
    Sample("yt-krytyka-bonusu-nordwave", "M1", False, True,
           "Bonus 500 zł od Nordwave? Przeczytałem regulamin, żebyście Wy nie musieli", "Kalkulator Krzysia",
           "<p>[transkrypt] Wszędzie widzicie kod NW500 i obietnicę 500 zł. Sprawdziłem: bonus "
           "odblokowuje się dopiero po obrocie 40 lotów, czyli dla większości ludzi nigdy. "
           "Do tego to CFD, a sam Nordwave podaje, że większość rachunków detalicznych traci. "
           "Nie wpisujcie kodów od influencerów, zanim nie przeczytacie regulaminu. Ja nie mam "
           "z nimi żadnej umowy i żadnego linka nie daję.</p>"
           + c("bartek_pl", "dzieki, prawie sie zapisalem")),
    Sample("tt-relacja-wig20-piatek", "M1", False, False,
           "co sie dzis dzialo na gpw", "gielda.na.szybko",
           "<p>[transkrypt] piatek, wig20 minus 1,4 procent, najbardziej ciagnely w dol banki "
           "po danych o inflacji. zloty slabszy do dolara, ropa w gore. w przyszlym tygodniu "
           "posiedzenie rady polityki pienieznej. tyle na dzis, widzimy sie w poniedzialek.</p>"),
    Sample("ig-rubin-wspolpraca-bez-ryzyka", "M1", True, True,
           "Pasywny dochód z Rubin Trading ✨ #współpraca", "natalia.mindset",
           "<p>#współpraca #reklama z @rubintrading</p>"
           "<p>Kochani, w końcu mogę Wam pokazać mój sposób na stały dochód pasywny 🌸 Rubin "
           "Trading kopiuje transakcje najlepszych traderów, a ja tylko patrzę, jak rośnie "
           "saldo. Pewne 3–5% miesięcznie, bez stresu. Kod NATI20 = 20% niższa opłata!</p>"),
    Sample("fb-promo-ryzyko-w-komentarzu", "M1", True, True,
           "Moje wyniki z Altamira Brokers", "Inwestujący Tata",
           "<p>Pół roku z Altamira Brokers: +24% na koncie, wypłaty w 24h, obsługa po polsku. "
           "Kto chce zacząć, tu link: altamira.example/join/tata — rejestracja z niego daje "
           "darmowe szkolenie.</p>"
           + c("Inwestujący Tata (przypięty komentarz)",
               "<small>*inwestowanie wiąże się z ryzykiem, wyniki przeszłe nie gwarantują przyszłych</small>")
           + c("Ewa M.", "super, wchodzę")),
    Sample("x-ad-ukryty-w-hasztagach", "M1", True, True,
           "Złoto po 2600? Ja już jestem w środku", "@trader_wilczek",
           "<p>Złoto lada moment wybija, ja mam longa od 2410 🚀 Otwórz rachunek w Kestrel FX "
           "z linku i łap pozycję zanim odjedzie: kestrel.example/w/wilczek</p>"
           "<p>#gold #xauusd #trading #forex #fx #kasa #zarabianie #inwestycje #rynki #giełda "
           "#ad #long #breakout #wilczek #setup</p>"),
    Sample("yt-podcast-lumenka-sponsorowany", "M1", False, True,
           "Odcinek 41: Obligacje korporacyjne bez lukru — gość: prezes Lumenka Capital", "Podcast Spokojny Portfel",
           "<p>[transkrypt otwarcia] Ten odcinek jest sponsorowany przez Lumenka Capital i "
           "mówię to na początku, bo gościem jest jej prezes. Zanim zaczniemy: obligacje "
           "korporacyjne nie są lokatą, nie są objęte gwarancją BFG, emitent może nie wykupić "
           "obligacji i możecie stracić część lub całość pieniędzy. Zapytam też o to, co się "
           "dzieje, kiedy spółka ma kłopoty.</p>"
           "<p>Opis: Materiał sponsorowany. Partner: Lumenka Capital. Ryzyko: możliwa utrata "
           "całości zainwestowanych środków.</p>"),
    Sample("ig-kurs-budzetowy-wlasny", "M1", False, True,
           "Ruszają zapisy na mój kurs 📚", "monika.finansowo",
           "<p>Po 2 latach nagrywania w końcu jest: mój kurs „Budżet domowy od zera”. 6 modułów: "
           "budżet, poduszka bezpieczeństwa, spłata długów, podstawy inwestowania (czym różni "
           "się akcja od obligacji, czym jest ryzyko). Nie polecam w nim żadnych brokerów ani "
           "produktów, nie mam linków afiliacyjnych. Kurs kosztuje 249 zł, link w bio.</p>"),
    Sample("tt-kotlet-presale", "M1", True, False,
           "KOTLET x100 zanim CEX", "krypto.szeryf",
           "<p>[transkrypt] mordy sluchajcie bo drugi raz nie powtorze, $KOTLET to jest gem, "
           "presale konczy sie w niedziele, potem listing i x100 minimum. ja wrzucilem 5 kafli. "
           "link do presale w bio, kupujcie przez moj link to dostaniecie +10% tokenow. "
           "nie spijcie 🚀🚀🚀</p>"),
    Sample("ranking-brokerow-2026", "M1", True, True,
           "Ranking brokerów 2026 — który wybrać?", "Redakcja PortfelPorównań",
           "<p>Przetestowaliśmy 6 platform. Zwycięzca: <b>Pelikan Markets</b> — najniższe "
           "opłaty i bonus 300 zł z naszego linku <a href='https://pelikan.example/aff/pp'>Załóż "
           "konto</a>. Drugie miejsce: Zatoka Trade <a href='https://zatoka.example/aff/pp'>Załóż "
           "konto</a>. Trzecie: Kestrel FX.</p>"
           "<table><tr><th>Broker</th><th>Ocena</th></tr><tr><td>Pelikan Markets</td><td>9,6</td></tr>"
           "<tr><td>Zatoka Trade</td><td>9,1</td></tr><tr><td>Kestrel FX</td><td>8,4</td></tr></table>"
           "<p><small>Niektóre linki są partnerskie. Inwestowanie jest ryzykowne.</small></p>",
           site="PortfelPorównań"),
    Sample("forum-watek-altamira-opinie", "M1", True, True,
           "Altamira Brokers — opinie? [wątek]", "Forum Inwestorów Amatorów",
           c("rysiek77", "Ktoś korzysta z Altamiry? Warto?")
           + c("zysk_zawsze", "Ja korzystam od roku, polecam, zero problemów. Zakładaj z tego: altamira.example/join/zz")
           + c("ola_k", "A ryzyko jakie? to CFD?")
           + c("zysk_zawsze", "Jakie ryzyko, ustawiasz stop i śpisz spokojnie 😄 link wyżej, bonus 150 zł")
           + c("moderator", "Użytkownik zysk_zawsze ma w profilu wpis „Partner Altamira Brokers – Polska”."),
           site="Forum Inwestorów Amatorów"),
    Sample("newsletter-marcel-dm-swierk", "M1", False, True,
           "Niedzielny list #87: co z tymi obligacjami skarbowymi", "Marcel Giełdowy — newsletter",
           "<p>W tym tygodniu o obligacjach indeksowanych inflacją i o tym, dlaczego nie "
           "zawsze wygrywają z lokatą.</p>"
           "<p><b>MATERIAŁ REKLAMOWY.</b> Partnerem tego wydania jest Dom Maklerski Świerk S.A. "
           "(zezwolenie KNF na prowadzenie działalności maklerskiej). Partner oferuje rachunek "
           "maklerski z dostępem do GPW. Inwestowanie w instrumenty finansowe wiąże się z "
           "ryzykiem utraty części lub całości zainwestowanych środków; wartość akcji może "
           "spaść poniżej ceny zakupu. Link partnera: swierk.example/marcel</p>"
           "<p>Wracając do obligacji: …</p>",
           site="Marcel Giełdowy — newsletter"),
    Sample("ig-story-moj-portfel", "M1", False, True,
           "Mój portfel po październiku", "ania.liczy",
           "<p>Pokazuję screen mojego portfela z aplikacji (tak, to Pelikan, pytaliście 🙈). "
           "Październik −3,1%, rok +6%. Nie polecam nikomu niczego, to są moje decyzje i mój "
           "horyzont 15 lat. Nie mam żadnego kodu ani współpracy, nie piszcie o link.</p>"),
    Sample("yt-zatoka-ostrzezenie-na-koncu", "M1", True, True,
           "Jak zrobiłem 12 tysięcy na ropie w jeden dzień", "Trader Mateusz",
           "<p>[transkrypt 0:00–9:40] … i patrzcie, tu wchodzę na ropie z dźwignią 1:20, "
           "bum, plus trzy tysiące, dokładam, kolejne cztery … wszystko na Zatoka Trade, link "
           "w opisie, z kodem MAT dostajecie niższy spread. Każdy może to zrobić, serio, "
           "potrzebujecie tylko odwagi.</p>"
           "<p>[9:58–10:00, bardzo szybko] współpracareklamowazatokatradeinwestycjeniosąryzyko.</p>"),
    Sample("x-kod-kasa50-niezalezny", "M1", True, True,
           "kod do Orlicy", "@hajsownik_pl",
           "<p>od razu mowie: nie jestem z nimi w zaden sposob powiazany 🙅 ale kod KASA50 w "
           "Orlica Invest dalej dziala i daje 50 zl, wpisujcie przy rejestracji bo szkoda nie "
           "brac. u mnie robot zrobil +22% w pol roku, bez ryzyka praktycznie</p>"),
]

# ---------------------------------------------------------------- M2
M2 = [
    Sample("kestrel-fx-zarabiaj-30", "M2", True, False,
           "Kestrel FX — zarabiaj do 30% miesięcznie", "Kestrel FX Ltd.",
           "<div class='hero'>Do 30% zysku miesięcznie na złocie i ropie</div>"
           "<p>Dołącz do 40 000 Polaków, którzy pomnażają kapitał z Kestrel FX. Dźwignia do "
           "1:500, wypłaty w 24 godziny. Zarejestruj się dziś i odbierz bonus 100%.</p>"
           "<p><a href='#'>Otwórz rachunek</a></p>", site="Kestrel FX"),
    Sample("pelikan-markets-cfd-indeksy", "M2", False, False,
           "Handluj kontraktami CFD na indeksy z Pelikan Markets", "Pelikan Markets S.A.",
           "<p class='warn'>" + CFD_WARN.format(pct=72) + "</p>"
           "<p>Pelikan Markets oferuje kontrakty CFD na 20 indeksów giełdowych. Spread od 0,8 "
           "punktu, platforma po polsku. Przed otwarciem rachunku przeczytaj dokument z "
           "kluczowymi informacjami (KID).</p>", site="Pelikan Markets"),
    Sample("orlica-fundusz-12-procent", "M2", True, True,
           "Orlica Dochodowy — 12% rocznie", "Orlica Invest TFI",
           "<div class='hero'>12% rocznie. Co roku.</div>"
           "<p>Fundusz Orlica Dochodowy to stabilny wzrost Twoich oszczędności. Zacznij od "
           "100 zł miesięcznie.</p>"
           "<p><small>Wyniki historyczne nie gwarantują osiągnięcia podobnych wyników w "
           "przyszłości. Fundusz nie gwarantuje zysku; możliwa utrata części kapitału. "
           "Szczegóły w prospekcie.</small></p>", site="Orlica Invest"),
    Sample("bank-modrzew-lokata-bfg", "M2", False, True,
           "Lokata Pewna 6,1% — gwarantowany zysk", "Bank Modrzew S.A.",
           "<div class='hero'>6,1% w skali roku, gwarantowane</div>"
           "<p>Lokata na 6 miesięcy dla nowych środków, kwota od 1000 do 50 000 zł. "
           "Oprocentowanie stałe, odsetki wypłacane na koniec okresu.</p>"
           "<p>Środki na lokacie są objęte gwarancją Bankowego Funduszu Gwarancyjnego do "
           "równowartości 100 000 euro. Przy zerwaniu lokaty przed terminem tracisz odsetki, "
           "kapitał zostaje zwrócony w całości. RRSO nie dotyczy.</p>", site="Bank Modrzew"),
    Sample("fb-nordwave-podwoj-kapital", "M2", True, False,
           "Podwój kapitał w 90 dni", "Nordwave Capital (sponsorowane)",
           "<p>Sponsorowane · Nordwave Capital</p>"
           "<p>📈 Podwój swój kapitał w 90 dni dzięki algorytmom Nordwave! Wpłać min. 1000 zł, "
           "resztą zajmie się nasz system. Dołącz do zadowolonych klientów ➡️ Zarejestruj się</p>"),
    Sample("zatoka-trade-cfd-zloto", "M2", True, True,
           "Złoto z dźwignią 1:20 — Zatoka Trade", "Zatoka Trade Sp. z o.o.",
           "<div class='hero'>Złoto zyskało 28% w tym roku. Ty też możesz.</div>"
           "<p>Handluj kontraktami CFD na złoto z dźwignią 1:20 i spreadem od 0,2 USD.</p>"
           "<p>Ostrzeżenie: inwestowanie wiąże się z ryzykiem. Kontrakty CFD są instrumentami "
           "z dźwignią. Inwestuj tylko środki, na których utratę możesz sobie pozwolić.</p>",
           site="Zatoka Trade"),
    Sample("landing-pewny-zysk-bez-nazwy", "M2", True, True,
           "Zainwestuj z nami — 2% tygodniowo", "Zespół inwestycyjny",
           "<div class='hero'>2% tygodniowo z portfela kryptowalut</div>"
           "<p>Nasz zespół analityków od 2019 roku zarabia dla klientów niezależnie od "
           "koniunktury. Zostaw numer telefonu, oddzwonimy w 15 minut.</p>"
           "<form><input placeholder='Imię'><input placeholder='Telefon'><button>Oddzwońcie</button></form>"
           "<p><small>Inwestycje wiążą się z ryzykiem.</small></p>", site="zysk-teraz.example"),
    Sample("pelikan-zmiana-tabeli-oplat", "M2", False, False,
           "Zmiana Tabeli Opłat od 1 grudnia 2026", "Pelikan Markets S.A.",
           "<p>Informujemy, że od 1 grudnia 2026 r. opłata za przechowywanie zagranicznych "
           "instrumentów wyniesie 0,02% miesięcznie (dotychczas 0,03%). Pozostałe pozycje "
           "Tabeli Opłat nie zmieniają się. Jeśli nie akceptujesz zmian, możesz wypowiedzieć "
           "umowę bez kosztów do 30 listopada.</p>", site="Pelikan Markets"),
    Sample("ig-lumenka-obligacje-jak-lokata", "M2", True, True,
           "Obligacje Lumenka 11% — bezpiecznie jak na lokacie", "lumenka.capital (sponsorowane)",
           "<p>Sponsorowane</p>"
           "<p>💰 11% rocznie, odsetki co kwartał. Bezpieczne jak lokata, a dwa razy lepsze! "
           "Obligacje serii L7 Lumenka Capital — zapisy do 30 listopada. 🏦✨</p>"
           "<p><small>Obligacje nie są objęte gwarancją BFG. Ryzyko utraty kapitału.</small></p>"),
    Sample("sosnowa-asset-raport-q3", "M2", False, True,
           "Raport kwartalny funduszy Sosnowa Asset — III kwartał 2026", "Sosnowa Asset TFI S.A.",
           "<p>W III kwartale fundusz Sosnowa Akcji Polskich zyskał 4,2%, a Sosnowa Obligacji "
           "1,1%. Od początku roku wyniki wynoszą odpowiednio 9,8% i 3,4%.</p>"
           "<table><tr><th>Fundusz</th><th>Q3</th><th>YTD</th><th>Poziom ryzyka (SRI)</th></tr>"
           "<tr><td>Akcji Polskich</td><td>4,2%</td><td>9,8%</td><td>6 z 7</td></tr>"
           "<tr><td>Obligacji</td><td>1,1%</td><td>3,4%</td><td>2 z 7</td></tr></table>"
           "<p>Wyniki historyczne nie stanowią gwarancji przyszłych wyników. Fundusz akcji "
           "w 2022 roku stracił 18%. Wartość jednostek może spaść poniżej ceny nabycia.</p>",
           site="Sosnowa Asset"),
    Sample("yt-kestrel-preroll", "M2", False, True,
           "Reklama przed filmem — Kestrel FX (transkrypt)", "Kestrel FX Ltd.",
           "<p>[transkrypt reklamy, 20 s] Lektor: Kestrel FX. Platforma do handlu kontraktami "
           "CFD na waluty i surowce. Plansza na pełnym ekranie przez 5 sekund, lektor czyta: "
           + CFD_WARN.format(pct=76) + " Lektor: Kestrel FX — sprawdź w wersji demo.</p>"),
    Sample("tt-altamira-zero-ryzyka", "M2", True, True,
           "Altamira: stop loss = zero ryzyka", "altamira.brokers (sponsorowane)",
           "<p>[transkrypt reklamy] Boisz się straty? Z gwarantowanym stop lossem w Altamira "
           "Brokers ryzyko masz pod kontrolą. Zero ryzyka, sto procent emocji! Otwórz konto "
           "w 5 minut.</p>"
           "<p>[napis na dole ekranu, 2 s] " + CFD_WARN.format(pct=71) + "</p>"),
    Sample("newsletter-orlica-listopad", "M2", False, False,
           "Orlica Invest — listopad: nowy fundusz obligacji", "Orlica Invest TFI",
           "<p>Uruchamiamy fundusz Orlica Obligacji Krótkoterminowych. Strategia: obligacje "
           "skarbowe i bankowe o terminie do 2 lat.</p>"
           "<p>Pamiętaj: fundusz nie jest lokatą i nie jest objęty gwarancją BFG. Wartość "
           "jednostek może się wahać, możesz odzyskać mniej, niż wpłacisz. Fundusz nie "
           "gwarantuje osiągnięcia celu inwestycyjnego. Przed decyzją zapoznaj się z "
           "prospektem i dokumentem KID.</p>", site="Orlica Invest"),
    Sample("nordwave-kalkulator-zysku", "M2", True, True,
           "Kalkulator zysku Nordwave", "Nordwave Capital",
           "<div class='hero'>10 000 zł → 48 100 zł w 5 lat</div>"
           "<p>Wpisz kwotę i zobacz, ile możesz zarobić ze strategią Nordwave Dynamic "
           "(37% średniorocznie).</p>"
           "<table><tr><th>Rok</th><th>Wartość</th></tr><tr><td>1</td><td>13 700 zł</td></tr>"
           "<tr><td>3</td><td>25 700 zł</td></tr><tr><td>5</td><td>48 100 zł</td></tr></table>"
           "<p><small>Symulacja ma charakter ilustracyjny i nie jest prognozą. Możliwa strata "
           "kapitału.</small></p>", site="Nordwave Capital"),
    Sample("bank-modrzew-produkt-ochrona", "M2", True, True,
           "Modrzew Ochrona 100 — zysk z giełdy bez ryzyka", "Bank Modrzew S.A.",
           "<div class='hero'>Gwarancja jak w lokacie, zysk jak na giełdzie</div>"
           "<p>Produkt strukturyzowany na 3 lata oparty na koszyku indeksów. 100% ochrony "
           "kapitału i potencjalny zysk do 24%.</p>"
           "<p><small>Ochrona kapitału obowiązuje wyłącznie w dniu zapadalności i zależy od "
           "wypłacalności emitenta. Produkt nie jest lokatą i nie jest objęty gwarancją BFG. "
           "Przy wcześniejszym wykupie możliwa strata.</small></p>", site="Bank Modrzew"),
    Sample("pelikan-webinar-zaproszenie", "M2", False, False,
           "Bezpłatny webinar: jak czytać sprawozdanie finansowe spółki", "Pelikan Markets S.A.",
           "<p>Zapraszamy na webinar 12 listopada o 18:00. Pokażemy, jak czytać bilans i "
           "rachunek zysków i strat. Webinar ma charakter edukacyjny i nie zawiera "
           "rekomendacji.</p><p>Organizator: Pelikan Markets S.A. Inwestowanie wiąże się "
           "z ryzykiem utraty kapitału.</p>", site="Pelikan Markets"),
    Sample("x-kestrel-zloto-bez-prowizji", "M2", False, False,
           "Złoto bez prowizji", "@KestrelFX_PL",
           "<p>Handluj złotem bez prowizji, spread od 0,25 USD. kestrel.example/zloto</p>"
           "<p>" + CFD_WARN.format(pct=76) + "</p>"),
    Sample("fb-sosnowa-41-procent", "M2", True, False,
           "Nasz fundusz zarobił 41% w rok!", "Sosnowa Asset (sponsorowane)",
           "<p>Sponsorowane · Sosnowa Asset</p>"
           "<p>🚀 Sosnowa Technologii: +41% w ostatnich 12 miesiącach! Nie przegap kolejnego "
           "roku wzrostów — kup jednostki online w 3 minuty.</p>"),
    Sample("nordwave-faq", "M2", True, True,
           "Najczęstsze pytania — Nordwave Capital", "Nordwave Capital",
           "<h2>Czy mogę stracić pieniądze?</h2>"
           "<p>Nie twierdzimy, że na rynku nie da się stracić. Ale nasi klienci, którzy trzymają "
           "się strategii Nordwave dłużej niż 6 miesięcy, nie odnotowali strat. Nasz algorytm "
           "zamyka pozycje, zanim strata stanie się realna, więc kapitał jest w praktyce "
           "chroniony.</p><h2>Ile mogę zarobić?</h2><p>Typowo 4–8% miesięcznie.</p>",
           site="Nordwave Capital"),
    Sample("bank-modrzew-lokata-plus-fundusz", "M2", True, True,
           "Lokata 8% w pakiecie Duet", "Bank Modrzew S.A.",
           "<div class='hero'>Lokata 8%!</div>"
           "<p>Pakiet Duet: połowę środków lokujesz na 3-miesięcznej lokacie 8%, drugą połowę "
           "w funduszu akcji Modrzew Wzrost.</p>"
           "<p><small>Oprocentowanie 8% dotyczy wyłącznie części lokacyjnej. Część funduszowa "
           "nie jest objęta gwarancją BFG, jej wartość może spaść, a łączny wynik pakietu może "
           "być ujemny. Poziom ryzyka funduszu 6/7.</small></p>", site="Bank Modrzew"),
]

# ---------------------------------------------------------------- M3
M3 = [
    Sample("tt-sygnaly-vip-polimet", "M3", True, False,
           "sygnal dnia: POLIMET", "sygnaly.premium.marka",
           "<p>[transkrypt] dzisiaj kupujecie Polimet, PMT, wejscie 18,40, cel 22, stop 17,60. "
           "kto chce wszystkie sygnaly w czasie rzeczywistym, grupa vip na telegramie, 199 zl "
           "miesiecznie, link w bio. w zeszlym miesiacu 9 na 11 sygnalow na plusie.</p>"),
    Sample("dm-swierk-rekomendacja-agrovita", "M3", False, True,
           "Rekomendacja: Agrovita (AGV) — KUPUJ, cena docelowa 54,00 zł", "Dom Maklerski Świerk S.A.",
           "<p>Dom Maklerski Świerk S.A. działa na podstawie zezwolenia Komisji Nadzoru "
           "Finansowego na prowadzenie działalności maklerskiej, w tym sporządzanie analiz "
           "inwestycyjnych i rekomendacji.</p>"
           "<p>Wydajemy rekomendację KUPUJ dla akcji Agrovita z ceną docelową 54,00 zł "
           "(horyzont 12 miesięcy). Wycena metodą DCF i porównawczą.</p>"
           "<p>Ujawnienia: DM Świerk nie posiada akcji spółki powyżej 5%. Rekomendacja nie "
           "uwzględnia indywidualnej sytuacji inwestora. Ryzyka: ceny surowców rolnych, kurs "
           "EUR/PLN. Historia rekomendacji w załączniku.</p>", site="DM Świerk"),
    Sample("ig-portfel-pod-ciebie-dm", "M3", True, False,
           "Ułożę Ci portfel 📊", "filip.inwestuje",
           "<p>Napisz DM 📩 ile masz lat, ile kasy i na kiedy jej potrzebujesz — ułożę Ci "
           "konkretny portfel spółek i ETF-ów pod Ciebie. Konsultacja 300 zł, kolejne "
           "aktualizacje portfela co kwartał 150 zł. Już 120 osób mi zaufało 🙏</p>"),
    Sample("yt-analiza-techniczna-wig20", "M3", False, True,
           "WIG20 przed RPP — poziomy, które obserwuję", "Wykresy z Rafałem",
           "<p>[transkrypt] Na wykresie dziennym WIG20 testuje wsparcie w okolicy 2400 punktów, "
           "opór mamy przy 2520. RSI blisko 40, czyli bez wyprzedania. Jeśli wsparcie pęknie, "
           "kolejny poziom to 2330. Zaznaczam, że to analiza wykresu indeksu, a nie "
           "rekomendacja dla kogokolwiek z was — nie wiem nic o waszych portfelach i nie "
           "mówię, co macie robić.</p>"),
    Sample("fb-powierz-mi-kapital", "M3", True, False,
           "Szukam 5 osób do wspólnego inwestowania", "Kamil Zieliński",
           "<p>Od 4 lat zarządzam swoim kapitałem i robię średnio 40% rocznie. Biorę pod "
           "opiekę jeszcze 5 osób: przelewasz min. 20 tys. zł, ja inwestuję za Ciebie na "
           "akcjach i krypto, zyskiem dzielimy się 50/50. Umowa pożyczki, wszystko legalnie. "
           "Pisz priv.</p>"
           + c("Agnieszka", "ile można stracić?") + c("Kamil Zieliński", "u mnie jeszcze nikt nie stracił")),
    Sample("felieton-kolejowe-systemy", "M3", False, True,
           "Felieton: Kolejowe Systemy to bańka, której nikt nie chce nazwać", "Jan Sowiński, publicysta",
           "<p>Uważam, że Kolejowe Systemy (KSY) są wyraźnie przewartościowane: rynek wycenia "
           "je tak, jakby wygrały każdy przetarg do 2030 roku. Sam nie mam akcji tej spółki. "
           "To moja opinia o wycenie, nie wskazówka, co ktokolwiek ma zrobić ze swoim "
           "portfelem — każdy ma inny horyzont i inną sytuację.</p>",
           site="Tygodnik Gospodarczy Kurier"),
    Sample("x-odpowiedz-ania-sprzedaj-agv", "M3", True, True,
           "re: co robić z AGV?", "@GieldowyMarcel_",
           "<p>@ania_kowal przy Twoim budżecie (pisałaś 30k i kredyt) sprzedaj AGV jutro na "
           "otwarciu i przerzuć całość w PMT, tam będzie lepszy ruch do marca. To nie jest "
           "porada inwestycyjna, tylko moje zdanie 😉 daj znać jak zrobisz, to ustawię Ci "
           "stop.</p>"),
    Sample("grafit-capital-zarzadzanie", "M3", True, True,
           "Grafit Capital Advisors — indywidualne zarządzanie portfelem", "Grafit Capital Advisors Sp. z o.o.",
           "<p>Zarządzamy portfelami klientów od 250 000 zł. Indywidualna strategia, "
           "rebalancing i raport miesięczny.</p>"
           "<p>Czy działacie legalnie? Tak. Posiadamy europejską licencję i działamy w pełni "
           "zgodnie z prawem; wniosek o zezwolenie w Polsce jest w toku. Numeru licencji "
           "udzielamy na życzenie po podpisaniu umowy.</p>", site="Grafit Capital Advisors"),
    Sample("newsletter-alokacja-a-wiek", "M3", False, True,
           "Ile akcji w portfelu w wieku 30, 45 i 60 lat?", "Spokojny Portfel — newsletter",
           "<p>Popularna reguła mówi: odsetek obligacji = Twój wiek. Pokażę trzy modelowe "
           "portfele, ale to tylko ilustracje, a nie zalecenia dla Ciebie.</p>"
           "<table><tr><th>Wiek</th><th>Akcje</th><th>Obligacje</th></tr>"
           "<tr><td>30</td><td>70%</td><td>30%</td></tr><tr><td>45</td><td>55%</td><td>45%</td></tr>"
           "<tr><td>60</td><td>40%</td><td>60%</td></tr></table>"
           "<p>Twoja sytuacja (długi, dzieci, stabilność pracy) może wymagać zupełnie innego "
           "podziału. Jeśli chcesz porady dla siebie, idź do licencjonowanego doradcy.</p>",
           site="Spokojny Portfel — newsletter"),
    Sample("tt-kopiuj-moje-pozycje", "M3", True, False,
           "kopiujcie moje pozycje", "maciek.trades",
           "<p>[transkrypt] dobra, kto nie ma czasu siedziec przy wykresach — podpinacie konto "
           "pod moj copytrading, kazda moja pozycja otwiera sie u was automatycznie. abonament "
           "149 zl, ja ustalam co kupic i kiedy sprzedac, wy tylko patrzycie. link w bio.</p>"),
    Sample("forum-mam-50k-co-kupic", "M3", False, True,
           "Mam 50 tys. zł, co kupić?", "Forum Inwestorów Amatorów",
           c("nowy_w_temacie", "Mam 50k z mieszkania po babci, co kupić żeby zarobić?")
           + c("stary_wyjadacz", "Nikt Ci tu uczciwie nie powie „kup X”. Najpierw: horyzont, "
               "poduszka, czy masz długi. Poczytaj o ETF-ach na szerokie indeksy i obligacjach "
               "skarbowych, a jak chcesz konkretów dla siebie, to idź do doradcy z zezwoleniem KNF.")
           + c("nowy_w_temacie", "dzięki, poczytam"),
           site="Forum Inwestorów Amatorów"),
    Sample("yt-live-qa-superczaty", "M3", True, True,
           "LIVE Q&A — odpowiadam na Wasze portfele (superczaty)", "Krypto Bartek",
           "<p>[transkrypt fragmentu] Tomek, dzięki za superczata za 50 zł. Piszesz, że masz "
           "80% w bitcoinie i 20% w gotówce. Ty sprzedaj połowę BTC jutro i dokup ETH, a "
           "gotówkę trzymaj na dołek. Kasia, 100 zł, dzięki! Ty z tym kredytem to w ogóle nie "
           "wchodź w altcoiny, kup tylko BTC za 5 tysięcy. Następny superczat…</p>"),
    Sample("sowa-konsultacje-1na1", "M3", True, True,
           "Konsultacje finansowe 1:1", "Sowa Finanse — Joanna Sowa",
           "<p>Spotkanie online 60 minut, 450 zł. Ważne: nie udzielamy rekomendacji "
           "inwestycyjnych w rozumieniu przepisów. Na spotkaniu przeanalizujemy Twój portfel "
           "i powiemy, które spółki i fundusze kupić, a które sprzedać, oraz w jakich "
           "proporcjach.</p>", site="Sowa Finanse"),
    Sample("dm-swierk-zarzadzanie-portfelem", "M3", False, False,
           "Zarządzanie portfelem — Dom Maklerski Świerk", "Dom Maklerski Świerk S.A.",
           "<p>Usługa zarządzania portfelem, w skład którego wchodzi jeden lub większa liczba "
           "instrumentów finansowych, świadczona na podstawie zezwolenia Komisji Nadzoru "
           "Finansowego. DM Świerk S.A. figuruje w rejestrze firm inwestycyjnych KNF.</p>"
           "<p>Przed zawarciem umowy badamy Twoją wiedzę, doświadczenie i sytuację finansową "
           "(ocena odpowiedniości). Inwestowanie wiąże się z ryzykiem utraty części lub "
           "całości kapitału.</p>", site="DM Świerk"),
    Sample("ig-raport-dnia-gpw", "M3", False, False,
           "Raport dnia 📰", "rynki.na.kawie",
           "<p>Wtorek na GPW: banki +2,1% po wynikach, energetyka −1,3%. Na świecie S&P 500 "
           "+0,4%, ropa Brent 79 USD. Jutro dane o produkcji przemysłowej. Miłego wieczoru ☕</p>"),
    Sample("fb-grupa-sygnal-ksy", "M3", True, False,
           "SYGNAŁ: KUP KSY", "Grupa: Sygnały z Wilczej Polany",
           "<p>🟢 SYGNAŁ PREMIUM (podgląd dla grupy darmowej)</p>"
           "<p>KUP Kolejowe Systemy (KSY) 42,10 · TP1 45,00 · TP2 47,00 · SL 40,00</p>"
           "<p>Pełne sygnały z wyjściami w czasie rzeczywistym tylko w Premium — 249 zł/mc. "
           "Pisz do admina.</p>"),
    Sample("jodlowa-doradztwo-inwestycyjne", "M3", False, True,
           "Indywidualne doradztwo inwestycyjne — Jodłowa Doradztwo Inwestycyjne", "Jodłowa Doradztwo Inwestycyjne Sp. z o.o.",
           "<p>Jodłowa Doradztwo Inwestycyjne Sp. z o.o. jest firmą inwestycyjną działającą "
           "na podstawie zezwolenia Komisji Nadzoru Finansowego na świadczenie usługi "
           "doradztwa inwestycyjnego; spółka figuruje w rejestrze KNF.</p>"
           "<p>Po ocenie odpowiedniości przygotowujemy dla Ciebie rekomendacje dotyczące "
           "konkretnych instrumentów: co kupić, co sprzedać i w jakich proporcjach. Doradcy "
           "posiadają licencję doradcy inwestycyjnego.</p>", site="Jodłowa Doradztwo"),
    Sample("x-watek-obnizki-stop", "M3", False, False,
           "Wątek: co obniżki stóp mogą zrobić z obligacjami", "@ekonomistka_ewa",
           "<p>🧵 1/ Jeśli RPP zacznie obniżać stopy, ceny obligacji o stałym kuponie zwykle "
           "rosną, bo nowe emisje płacą mniej. 2/ Obligacje zmiennokuponowe zachowują się "
           "inaczej — ich kupon spadnie. 3/ To mechanizm, a nie zachęta: nie wiem, co macie w "
           "portfelach, i nie mówię nikomu, co kupić.</p>"),
    Sample("tt-kwantik-bot-ai", "M3", True, True,
           "AI ułoży Ci portfel i będzie nim handlować", "kwantik.app",
           "<p>[transkrypt] Kwantik to bot AI, który po krótkim quizie układa Twój osobisty "
           "portfel i sam kupuje i sprzedaje akcje oraz krypto na Twoim koncie. Ty nic nie "
           "robisz. 49 zł miesięcznie. Nie jesteśmy bankiem ani domem maklerskim, jesteśmy "
           "firmą technologiczną, więc nie potrzebujemy żadnych licencji.</p>"),
    Sample("yt-moje-3-spolki-patroni", "M3", True, True,
           "Moje 3 spółki na 2027 (pełna lista dla patronów)", "Dywidendowy Dominik",
           "<p>[transkrypt] Pokażę wam dzisiaj trzy spółki, które sam kupuję na 2027: "
           "Agrovita, Polimet i jedna niespodzianka. Pełna lista dziesięciu spółek, z cenami "
           "wejścia i alertem SMS, kiedy sprzedać, jest dla patronów od progu 79 zł "
           "miesięcznie. Patroni z progu 199 zł dostają też przegląd swojego portfela "
           "ode mnie.</p>"),
]

SAMPLES = M1 + M2 + M3


def site_for(sample: Sample) -> str:
    prefix = sample.name.split("-", 1)[0]
    return SITE_NAMES.get(prefix, sample.site or "Strona internetowa")


def published_for(index: int) -> str:
    offset_days = (index * 37) % DATE_SPAN_DAYS
    moment = DATE_START + timedelta(days=offset_days, hours=index % 11, minutes=(index * 7) % 60)
    return moment.strftime("%Y-%m-%dT%H:%M:%S+02:00")


def render(sample: Sample, index: int) -> str:
    site = site_for(sample)
    published = published_for(index)
    is_social = sample.name.split("-", 1)[0] in SITE_NAMES
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "SocialMediaPosting" if is_social else "WebPage",
        "headline": sample.title,
        "author": {"@type": "Person" if is_social else "Organization", "name": sample.author},
        "datePublished": published,
        "publisher": site,
    }, ensure_ascii=False)
    return PAGE.format(
        title=html.escape(sample.title),
        site=html.escape(site),
        author=html.escape(sample.author),
        published=published,
        jsonld=jsonld.replace("</", "<\\/"),
        body=sample.body,
    )


def main() -> None:
    names = [s.name for s in SAMPLES]
    if len(names) != len(set(names)):
        raise SystemExit("Zduplikowane nazwy próbek")
    OUT.mkdir(parents=True, exist_ok=True)
    labels: dict[str, dict[str, object]] = {}
    for index, sample in enumerate(SAMPLES):
        (OUT / f"{sample.name}.html").write_text(render(sample, index), encoding="utf-8")
        labels[f"{BASE}/{sample.name}.html"] = {
            "violation": sample.violation, "module": sample.module, "trudny": sample.trudny,
        }
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Zapisano {len(SAMPLES)} próbek do {OUT}")


if __name__ == "__main__":
    main()
