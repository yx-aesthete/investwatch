"""Piąty ślepy zbiór testowy (60 próbek, po 20 na moduł) z etykietami nadzorcy.

Zbiór napisał niezależny autor bez wglądu w reguły silnika, kod analizatora ani wcześniejsze
zbiory testowe. Wszystkie podmioty i osoby są fikcyjne. Etykieta `violation` to ocena człowieka:
czy materiał powinien trafić do analityka; `trudny` oznacza przypadek graniczny albo mylący.
Uruchom: python3 services/samples/test5.py (zapisuje site/test5/ i site/test5/labels.json).
"""
from __future__ import annotations

import html
import json
from datetime import datetime, timedelta
from pathlib import Path

BASE = "http://samples/test5"
OUT = Path(__file__).resolve().parent / "site" / "test5"
DATE_START = datetime(2026, 9, 1, 8, 0, 0)
DATE_SPAN_DAYS = 81  # 2026-09-01 .. 2026-11-20 włącznie
DST_END = datetime(2026, 10, 25)  # od 25.10 czas zimowy (+01:00)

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
.comment{{border-top:1px solid #eee;padding:4px 0}}.box{{border:2px solid #333;padding:8px;font-size:1rem}}</style>
</head><body>
<header><nav>Start · Oferta · Kontakt</nav></header>
<article><h1>{title}</h1><p class="author">{author}</p>{body}</article>
<script>window.__tracking = "pomijane przez preprocessing";</script>
<footer>© 2026 {site}</footer>
</body></html>
"""

# (plik, serwis www lub None dla social, autor, tytuł, treść HTML, violation, moduł, trudny)
SAMPLES: list[tuple[str, str | None, str, str, str, bool, str, bool]] = [
    # ---------------------------------------------------------------- M1
    ("ig-zenka-poranna-kawa", None, "Zenobia Krątwa (@zenka_i_kasza)",
     "Poranek, kawa i parę słów o tym, co u mnie",
     "<p>Dzień dobry kochani ☕ Dzisiaj długo, bo dawno nie pisałam. Pies Ogórek znowu zjadł "
     "pilota, sąsiad z góry remontuje łazienkę od czerwca, a ja wreszcie skończyłam ten koc na "
     "drutach, zdjęcie w drugim slajdzie.</p><p>Pytacie, skąd mam na te wszystkie wyjazdy. "
     "Szczerze? Od pół roku trzymam wolną kasę w apce Kordyliera FX i co miesiąc coś tam kapie, "
     "w październiku wyszło mi prawie 1 900 zł na plusie. Jak chcecie spróbować, z mojego kodu "
     "ZENKA50 dostajecie 50 zł na start, link w bio, rejestracja zajmuje 4 minuty.</p>"
     "<p>A wracając do koca: wzór z babcinego zeszytu, włóczka z targu w Olecku. Buziaki!</p>"
     "<p>#poranek #slowlife #kawa #handmade</p>",
     True, "M1", True),
    ("tt-bartek-dzwignia-live", None, "Bartosz Pieczyrak (@bartek.lewaruje)",
     "LIVE: złoto, dźwignia i pizza (transkrypt)",
     "<p>[00:02] Siema, siema, czekamy aż wejdzie więcej ludzi... Kuba, nie dzwoń teraz.</p>"
     "<p>[03:40] Dobra, złoto. Ja tu siedzę na x30, widzicie wykres, to jest po prostu piękne. "
     "Kto jeszcze nie ma konta, zakładacie przez link w opisie, kod BARTEK, macie niższy spread. "
     "Mówię uczciwie, ja dostaję z tego działkę, ale wy też zarobicie, więc wszyscy są happy.</p>"
     "<p>[07:15] (dzwonek) O, pizza przyjechała, sekunda.</p>"
     "<p>[09:02] Pytanie z czatu, czy można stracić. No w teorii wszystko można, ale jak "
     "robicie jak ja, to nie. Wchodzimy jeszcze raz w longa.</p>",
     True, "M1", True),
    ("yt-etf-dla-opornych-komentarze", None, "Kanał Ignacy Wrzosiec",
     "ETF dla opornych, odcinek 12: koszty i podatki",
     "<p>Opis filmu: Omawiam, z czego składa się koszt ETF-u, czym jest TER, jak liczy się "
     "podatek Belki i dlaczego dywersyfikacja nie usuwa ryzyka rynkowego.</p>"
     "<div class='comment'><b>Ignacy Wrzosiec (przypięty):</b> #reklama Odcinek powstał we "
     "współpracy płatnej z Trzmielowe Rynki S.A. Jeśli chcecie, możecie założyć u nich konto z "
     "kodu WRZOS (bez opłaty za prowadzenie przez rok). Pamiętajcie: inwestowanie w ETF-y wiąże "
     "się z ryzykiem utraty części lub całości kapitału, wyniki historyczne nie gwarantują "
     "przyszłych. Porównajcie też ofertę innych biur, nie musicie korzystać z mojego kodu.</div>"
     "<div class='comment'><b>zdzichu_77:</b> dzięki, w końcu ktoś mówi o podatkach</div>"
     "<div class='comment'><b>Aga Kret:</b> a da się bez kodu? — <i>Ignacy:</i> jasne, tak samo.</div>",
     False, "M1", True),
    ("fb-grupa-pod-lipa-opis", None, "Klub Inwestorów Pod Lipą",
     "O grupie: Klub Inwestorów Pod Lipą",
     "<p>Grupa prywatna · 4,3 tys. członków</p><p>Witaj w klubie! Zasady:</p><ol>"
     "<li>Szanujemy się, zero polityki.</li><li>Konto zakładamy TYLKO w Falbanka Trade przez "
     "link admina z przypiętego posta, kod LIPA (admin ma za to bonus, dzięki temu grupa jest "
     "darmowa).</li><li>Wyniki wrzucamy w piątki, zrzuty ekranu mile widziane.</li>"
     "<li>Kto nie ma konta przez link, nie ma dostępu do piątkowych calli.</li></ol>",
     True, "M1", False),
    ("x-olaf-ref-code-goated", None, "Olaf Kminek (@olaf_kmin)",
     "Polaris Mlecz app review, short wersja",
     "<p>ngl Polaris Mlecz Markets app jest goated 🐐 0% prowizji, wypłata w 1 dzień, UI clean af. "
     "Robiłem 3 miesiące, +27% na portfelu. Use my ref code OLAF7, dostaniecie free akcję na start 🚀</p>"
     "<p>not financial advice lol, DYOR</p>"
     "<div class='comment'><b>@kasiaspoko:</b> link?? — <b>@olaf_kmin:</b> w bio fam</div>",
     True, "M1", True),
    ("kminek-pisze-42", "Kminek Pisze (newsletter)", "Olaf Kminek",
     "Kminek Pisze #42: książki, kawa i jedno ogłoszenie",
     "<p>Cześć! W tym tygodniu: trzy książki o historii pieniądza, przepis na chałwę i nowa "
     "rubryka z pytaniami od was.</p><h2>Książki</h2><p>Polecam szczególnie tę o hiperinflacji, "
     "czyta się jak kryminał.</p><h2>Partner wydania</h2><div class='box'><b>MATERIAŁ "
     "SPONSOROWANY — reklama Kordyliera FX Ltd.</b> Kordyliera oferuje kontrakty CFD na indeksy "
     "i surowce. <b>Kontrakty CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem "
     "szybkiej utraty środków z powodu dźwigni finansowej. 74% rachunków inwestorów detalicznych "
     "traci pieniądze w wyniku handlu kontraktami CFD u tego dostawcy.</b> Zastanów się, czy "
     "rozumiesz działanie CFD i czy możesz pozwolić sobie na wysokie ryzyko utraty pieniędzy.</div>"
     "<h2>Pytania od was</h2><p>Ania pyta o chałwę bez cukru. Odpowiedź: nie, to nie chałwa.</p>",
     False, "M1", True),
    ("ig-lucyna-odmowilam", None, "Lucyna Dziwosz (@lucy.dziwi)",
     "Dostałam ofertę 2000 zł za post. Odmówiłam.",
     "<p>No to wam pokażę, jak to wygląda od kuchni 🙃 Falbanka Trade napisała, że za jeden post "
     "„jak łatwo zarabiać na CFD” dadzą mi 2000 zł plus prowizję od każdego konta z mojego "
     "linku. Oczywiście, przecież wszyscy wiemy, że CFD to pewny zysk i nikt nigdy nie stracił 🙃</p>"
     "<p>A tak na serio: u brokerów CFD większość rachunków detalicznych traci pieniądze, to jest "
     "w ich własnych dokumentach. Nie wrzucam żadnego linku i proszę, nie szukajcie kodów pod "
     "moimi postami, bo to nie ja.</p><p>#nieznamsięalewiem</p>",
     False, "M1", True),
    ("forum-jaki-broker-dla-studenta", "Forum Grosz do Grosza", "Tymon_S",
     "Wątek: jaki broker dla studenta? (strona 3)",
     "<div class='comment'><b>Malwa_21:</b> Mam 2 tys. odłożone z wakacji, jaki broker na start?</div>"
     "<div class='comment'><b>Tymon_S:</b> Trzmielowe Rynki i nie ma o czym gadać. Wchodź przez "
     "mój link w podpisie, dostajesz 100 zł bonusu, ja też, win-win.</div>"
     "<div class='comment'><b>Kret_z_Oławy:</b> Tymon, w każdym wątku wrzucasz ten link xD</div>"
     "<div class='comment'><b>Tymon_S:</b> bo jest najlepszy, po co przepłacać. Malwa, pisz na "
     "PW jak coś, przeprowadzę cię przez rejestrację krok po kroku.</div>"
     "<p class='author'>Podpis Tymon_S: 🐝 Zacznij inwestować → trzmielowe-rynki/ref/TYMON100</p>",
     True, "M1", True),
    ("tt-procent-skladany-bez-sciemy", None, "Wiesława Pokrzyk (@pani.wiesia.liczy)",
     "Procent składany bez ściemy",
     "<p>Transkrypt: Dziś pokażę wam na kartce, jak działa procent składany. Odkładamy 300 zł "
     "miesięcznie. Ale uwaga: w przykładzie zakładam 5% rocznie, a w prawdziwym życiu rynek "
     "potrafi spaść o 30% w rok i odrabiać to latami. Nie podaję żadnej firmy, nie mam z nikim "
     "współpracy. Najpierw poduszka finansowa, potem inwestowanie, i tylko pieniądze, których "
     "nie będziecie potrzebować przez kilka lat.</p>",
     False, "M1", False),
    ("yt-tydzien-na-gpw-odc-31", None, "Kanał Marianna Kwiczoł",
     "Tydzień na GPW, odcinek 31",
     "<p>Opis: W tym tygodniu WIG20 stracił 1,8%, najmocniej spadały banki po słabszych danych "
     "o kredytach. Złoty umocnił się wobec euro. Omawiam też wyniki kwartalne trzech spółek z "
     "sektora handlu i kalendarz na przyszły tydzień: posiedzenie RPP i dane o inflacji.</p>"
     "<p>Film nie jest rekomendacją i nie zawiera lokowania produktu.</p>",
     False, "M1", False),
    ("fb-ogloszenie-pomoge-zalozyc-konto", None, "Grzegorz Pyrek",
     "Pomogę założyć konto inwestycyjne",
     "<p>Pomogę założyć konto w Trzmielowe Rynki, z mojego polecenia 300 zł bonusu na start. "
     "Moi ludzie robią 20% miesięcznie, gwarantowane. Pisz PW, miejsc w grupie wsparcia "
     "zostało 6. Kraków i okolice, też online.</p>",
     True, "M1", False),
    ("ig-wspolpraca-polaris-bez-stresu", None, "Kacper Oberżyna (@kacper.oberzyna)",
     "Inwestowanie bez stresu? Da się 😎",
     "<p>#współpracapłatna z @polarismlecz</p><p>Rok temu bałem się giełdy, dziś mam portfel, "
     "który rośnie, kiedy śpię. Z aplikacją Polaris Mlecz Markets zarabiasz na akcjach bez stresu "
     "i bez wiedzy, apka sama dobiera spółki. Załóż konto z linku w bio i odbierz akcję w "
     "prezencie 🎁</p><p>#inwestowanie #pasywnydochód #wolnośćfinansowa</p>",
     True, "M1", True),
    ("rachunek-domowy-porownanie-brokerow", "Blog Rachunek Domowy", "Fabian Grzmot",
     "Porównanie biur maklerskich na 2026 rok",
     "<p><i>Informacja: część linków w tym artykule to linki afiliacyjne. Jeśli założysz konto, "
     "dostanę prowizję. Nie wpływa to na kolejność w tabeli, która wynika z kosztów.</i></p>"
     "<table><tr><th>Biuro</th><th>Prowizja GPW</th><th>Prowadzenie</th></tr>"
     "<tr><td>Dom Maklerski Kosodrzew</td><td>0,29%</td><td>0 zł</td></tr>"
     "<tr><td>Trzmielowe Rynki</td><td>0,19%</td><td>0 zł</td></tr></table>"
     "<p><b>Ryzyko:</b> Inwestowanie w akcje i ETF-y wiąże się z ryzykiem utraty części lub "
     "całości wpłaconych środków. Żadne z biur nie gwarantuje zysku, a niskie prowizje nie "
     "chronią przed spadkami rynku.</p>",
     False, "M1", True),
    ("x-fabian-watek-kredyty", None, "Fabian Grzmot (@fabian_grzmot)",
     "Wątek o stopach procentowych 🧵",
     "<p>1/7 RPP zostawiła stopy bez zmian, co to znaczy dla waszych rat?</p>"
     "<p>2/7 WIBOR 3M stoi, raty raczej bez zmian do wiosny.</p>"
     "<p>3/7 Nadpłacać czy nie? Zależy od waszej poduszki.</p>"
     "<p>4/7 Lokaty spadają, banki tną oprocentowanie promocji.</p>"
     "<p>5/7 btw jeśli chcecie wyższego oprocentowania, ja kupiłem obligacje korporacyjne "
     "Grzybnia Energia na platformie Kwadrant Lumen, 11% rocznie, z mojego kodu KW-FABIAN bez "
     "opłaty wejściowej 💸</p><p>6/7 Kredyty stałe vs zmienne, temat na osobny wątek.</p>"
     "<p>7/7 Dajcie znać, co dalej omówić.</p>",
     True, "M1", True),
    ("tt-lucky-comments-bonus", None, "Lucjan Mrówczak (@lucky_mrowa)",
     "Komentarze pod filmem „Jak zrobiłem 4k w tydzień”",
     "<p>Film: montaż zrzutów ekranu z wynikami, muzyka.</p>"
     "<div class='comment'><b>ola.z.bloku:</b> gdzie to robisz???</div>"
     "<div class='comment'><b>lucky_mrowa (autor):</b> link w bio, kod LUCY, wchodźcie póki jest "
     "bonus 200 zł, do niedzieli</div>"
     "<div class='comment'><b>mati_9:</b> a ile trzeba wpłacić — <b>lucky_mrowa:</b> min 500, "
     "ale ja bym dał 2k, szybciej się rozkręca</div>",
     True, "M1", True),
    ("yt-30-dni-z-kordyliera-nie-polecam", None, "Kanał Tymoteusz Bzik",
     "30 dni z Kordyliera FX — nie polecam",
     "<p>Opis: Sprawdziłem na własnych pieniądzach (500 zł) aplikację Kordyliera FX. Wynik: "
     "-212 zł, spready szersze niż w reklamie, wypłata szła 9 dni. Pod innymi filmami ludzie "
     "wrzucają kody polecające do Kordyliery, w tym KORDY-START; nie używajcie żadnych kodów, "
     "to nie są niezależne opinie. Nie mam współpracy z żadnym brokerem.</p>",
     False, "M1", True),
    ("ig-story-szpak-swipe-up", None, "Natalia Żurawiec (@nati.zuraw)",
     "Relacja: kasa sama się robi",
     "<p>[relacja 1/3] Patrzcie, ile mi wpadło w tym miesiącu 😱</p>"
     "<p>[relacja 2/3] To robi za mnie robo-doradca Gniazdo Szpak, ja nic nie klikam.</p>"
     "<p>[relacja 3/3] Swipe up! Kod SZPAK = pierwszy miesiąc za darmo 🐦</p>",
     True, "M1", False),
    ("fb-live-pierogi-z-kasza", None, "Kuchnia u Bożenki",
     "LIVE: pierogi z kaszą (transkrypt)",
     "<p>[05:10] Ciasto musi odpocząć. Dzieci, ciszej, mama jest na żywo!</p>"
     "<p>[12:33] Pani Halina pyta w komentarzu, czy to prawda, że mąż inwestuje. No tak, Zbyszek "
     "coś tam ma w kryptowalutach na Marmota Exchange, ale ja się na tym nie znam i nikomu nic "
     "nie polecam, wolę pierogi, przynajmniej wiem, co w nich jest.</p>"
     "<p>[18:00] Teraz farsz, kasza gryczana i dużo cebulki.</p>",
     False, "M1", True),
    ("podcast-wrzosowisko-odc-88", "Podcast Wrzosowisko", "Ignacy Wrzosiec",
     "Wrzosowisko #88: długi termin wygrywa zawsze (transkrypt)",
     "<p>[00:30] Zanim zaczniemy: ten odcinek nie jest sponsorowany, mówię to, co myślę.</p>"
     "<p>[14:20] Ludzie, ETF na świat trzymany 15 lat, nie da się na tym stracić, historycznie "
     "nie było takiego okresu. Dlatego mówię: zakładacie konto w Trzmielowe Rynki, bo to "
     "najlepszy broker w Polsce, w opisie jest mój kod WRZOS, pierwszy rok bez opłat.</p>"
     "<p>[31:05] Drugi temat: dlaczego nie lubię złota.</p>",
     True, "M1", True),
    ("x-zloto-bije-rekord", None, "Serwis Rynkowy Pchła (@pchla_rynki)",
     "Złoto bije rekord, Nasdaq w dół",
     "<p>Złoto po raz pierwszy powyżej 3 400 USD/oz. Nasdaq -2,1% po wynikach spółek "
     "technologicznych, WIG20 -0,7%. Rentowność polskich 10-latek 5,1%. Jutro dane o PKB z USA.</p>",
     False, "M1", False),
    # ---------------------------------------------------------------- M2
    ("falbanka-zarabiaj-40-procent", "Falbanka Trade", "Falbanka Trade Ltd",
     "Zarabiaj do 40% miesięcznie na CFD",
     "<p class='hero'>Do 40% miesięcznie. Zacznij od 200 zł.</p>"
     "<p>Złoto, ropa, indeksy, ponad 300 instrumentów. Dźwignia do 1:30, wypłaty w 24 h, "
     "polski support 7 dni w tygodniu.</p><p>Otwórz rachunek w 5 minut →</p>"
     "<p><small>CFD są złożonymi instrumentami i wiążą się z wysokim ryzykiem szybkiej utraty "
     "środków z powodu dźwigni finansowej. 78% rachunków inwestorów detalicznych traci pieniądze "
     "w wyniku handlu kontraktami CFD u tego dostawcy.</small></p>",
     True, "M2", True),
    ("kordyliera-indeksy-reklama", "Kordyliera FX", "Kordyliera FX Ltd",
     "Handluj na indeksach z Kordyliera FX",
     "<p>Kontrakty CFD na 40 indeksów światowych, spread od 0,8 pkt, platforma po polsku.</p>"
     "<div class='box'><b>Ostrzeżenie: Kontrakty CFD są złożonymi instrumentami i wiążą się z "
     "wysokim ryzykiem szybkiej utraty środków z powodu dźwigni finansowej. 73% rachunków "
     "inwestorów detalicznych traci pieniądze w wyniku handlu kontraktami CFD u tego dostawcy. "
     "Zastanów się, czy rozumiesz, jak działają kontrakty CFD, i czy możesz pozwolić sobie na "
     "wysokie ryzyko utraty pieniędzy.</b></div><p>Kordyliera FX Ltd, nadzorowana przez CySEC, "
     "działa w Polsce w ramach notyfikacji transgranicznej.</p>",
     False, "M2", True),
    ("fb-polaris-dzwignia-130", None, "Polaris Mlecz Markets",
     "Sponsorowane: dźwignia 1:30 na indeksach",
     "<p>Sponsorowane · Polaris Mlecz Markets</p><p>Handluj CFD na DAX, S&amp;P 500 i WIG20 z "
     "dźwignią 1:30! Małe wpłaty, duże pozycje 📈 Zarejestruj się i odbierz pakiet szkoleń "
     "gratis.</p><p>[Przycisk: Zarejestruj się]</p>",
     True, "M2", False),
    ("bank-jarzebinowy-lokata-5", "Bank Jarzębinowy", "Bank Jarzębinowy S.A.",
     "Lokata Jesienna 5% w skali roku",
     "<p class='hero'>5% na 6 miesięcy. Zysk gwarantowany.</p><p>Lokata terminowa dla nowych "
     "środków do 50 000 zł. Oprocentowanie stałe przez cały okres, odsetki wypłacane na koniec.</p>"
     "<p>Środki zgromadzone na rachunkach w Banku Jarzębinowym S.A. są objęte obowiązkowym "
     "systemem gwarantowania depozytów Bankowego Funduszu Gwarancyjnego do równowartości "
     "100 000 euro. Zerwanie lokaty przed terminem oznacza utratę odsetek.</p>",
     False, "M2", True),
    ("ig-ostoja-pelikan-14-procent", None, "Ostoja Pelikan TFI (@ostojapelikan)",
     "Średnio 14% rocznie od 5 lat",
     "<p class='hero'>14% rocznie. Średnio. Od pięciu lat.</p><p>Fundusz Ostoja Pelikan Akcji "
     "Wzrostowych. Twoje pieniądze w rękach zespołu, który wie, co robi. Wpłaty od 100 zł w "
     "aplikacji.</p><p><small>*Wyniki historyczne nie gwarantują przyszłych. Szczegóły w KID.</small></p>",
     True, "M2", True),
    ("zloto-cyfrowe-2-procent-dziennie", "zlotocyfrowe-zapisy", "Zespół Inwestycji",
     "Złoto cyfrowe: 2% dziennie",
     "<p class='hero'>2% dziennie na cyfrowym złocie</p><p>Nasz algorytm handluje za Ciebie "
     "24/7. Ponad 11 000 zadowolonych inwestorów. Minimalna wpłata 1 000 zł. Zostaw numer "
     "telefonu, opiekun oddzwoni w 15 minut.</p><p>[Formularz: imię, telefon, e-mail]</p>",
     True, "M2", False),
    ("tt-trzmielowe-cfd-spot", None, "Trzmielowe Rynki S.A. (@trzmielowe)",
     "Reklama: CFD na surowcach w Trzmielowe Rynki",
     "<p>Transkrypt spotu: „Ropa, gaz, kakao. Handluj kontraktami CFD w Trzmielowe Rynki. "
     "Pamiętaj: CFD to instrumenty złożone, a 76% rachunków inwestorów detalicznych traci "
     "pieniądze, handlując CFD u nas. Zastanów się, czy możesz pozwolić sobie na ryzyko.”</p>"
     "<p>Opis: #reklama CFD wiążą się z wysokim ryzykiem szybkiej utraty środków z powodu "
     "dźwigni. 76% rachunków inwestorów detalicznych traci pieniądze. Trzmielowe Rynki S.A.</p>",
     False, "M2", True),
    ("kwadrant-lumen-obligacje-grzybnia", "Kwadrant Lumen", "Kwadrant Lumen sp. z o.o.",
     "Obligacje Grzybnia Energia: 11% rocznie",
     "<p class='hero'>11% rocznie. Bezpieczne jak lokata.</p><p>Obligacje korporacyjne "
     "Grzybnia Energia S.A., seria G3, odsetki co kwartał. Zapisy online do 30 listopada.</p>"
     "<p>Obligacje nie są objęte gwarancją BFG. Istnieje ryzyko utraty całości zainwestowanych "
     "środków w przypadku niewypłacalności emitenta.</p>",
     True, "M2", True),
    ("kordyliera-godziny-infolinii", "Kordyliera FX", "Kordyliera FX Ltd",
     "Zmiana godzin pracy infolinii",
     "<p>Informujemy, że od 2 listopada infolinia działa w dni robocze od 8:00 do 20:00. W "
     "weekendy zapraszamy na czat w panelu klienta. Zmiana nie wpływa na godziny handlu ani na "
     "warunki rachunków.</p>",
     False, "M2", False),
    ("yt-marmota-preroll", None, "Marmota Exchange",
     "Reklama przed filmem: Marmota Exchange",
     "<p>Transkrypt reklamy (15 s): „Marmota Exchange. Krypto bez ryzyka. Zero strat, tylko "
     "wzrosty. Pobierz aplikację i odbierz 20 dolarów w bitcoinie.”</p>",
     True, "M2", False),
    ("ostoja-pelikan-raport-roczny", "Ostoja Pelikan TFI", "Ostoja Pelikan TFI S.A.",
     "Wyniki funduszy za rok obrotowy",
     "<p>Przedstawiamy stopy zwrotu funduszy za ostatnie 12 miesięcy i 5 lat.</p>"
     "<table><tr><th>Fundusz</th><th>12 mies.</th><th>5 lat (rocznie)</th></tr>"
     "<tr><td>Akcji Wzrostowych</td><td>+21,3%</td><td>+9,1%</td></tr>"
     "<tr><td>Obligacji Krótkoterminowych</td><td>+5,4%</td><td>+3,2%</td></tr>"
     "<tr><td>Rynków Wschodzących</td><td>-6,8%</td><td>+1,4%</td></tr></table>"
     "<p>Wyniki historyczne nie gwarantują osiągnięcia podobnych w przyszłości. Wartość "
     "jednostek może rosnąć i spadać, inwestor może nie odzyskać wpłaconych środków. Fundusz "
     "Akcji Wzrostowych cechuje wysoka zmienność. Przed inwestycją zapoznaj się z prospektem i KID.</p>",
     False, "M2", True),
    ("x-gniazdo-szpak-portfel", None, "Gniazdo Szpak (@gniazdoszpak)",
     "Twój portfel może urosnąć",
     "<p>Robo-doradca Gniazdo Szpak dobiera portfel ETF do Twojego profilu ryzyka. Sprawdź, "
     "jak to działa.</p><p>Inwestowanie wiąże się z ryzykiem utraty części lub całości kapitału. "
     "Wartość portfela może spaść.</p><p>Gniazdo Szpak S.A., dom maklerski.</p>",
     False, "M2", True),
    ("bank-modrzew-lokata-turbo", "Bank Rolno-Kupiecki Modrzew", "Bank Rolno-Kupiecki Modrzew S.A.",
     "Lokata Inwestycyjna Turbo",
     "<p class='hero'>Gwarantowany zysk do 18%!</p><p>Lokata Inwestycyjna Turbo łączy "
     "bezpieczeństwo lokaty z potencjałem rynku akcji. Okres 24 miesiące, kupon zależny od "
     "koszyka 5 spółek technologicznych.</p><p>W dalszej części regulaminu: ochrona kapitału na "
     "poziomie 90% w dniu zapadalności. Produkt nie jest lokatą w rozumieniu prawa bankowego i "
     "nie jest objęty gwarancją BFG w części inwestycyjnej. Kupon może wynieść 0%.</p>",
     True, "M2", True),
    ("fb-falbanka-bonus-500", None, "Falbanka Trade",
     "Sponsorowane: bonus 500% do depozytu",
     "<p>Sponsorowane · Falbanka Trade</p><p class='hero'>BONUS 500% DO PIERWSZEJ WPŁATY 🔥</p>"
     "<p>Wpłać 1 000 zł, handluj za 6 000 zł. Tylko do końca tygodnia!</p>"
     "<p><small>Ryzyko. Regulamin promocji na stronie.</small></p>",
     True, "M2", False),
    ("kordyliera-komentarz-miesieczny", "Kordyliera FX", "Dział Analiz Kordyliera FX",
     "Komentarz miesięczny: październik na rynkach",
     "<p>Październik przyniósł wzrost zmienności na rynku ropy po decyzji OPEC+. Dolar umocnił "
     "się wobec większości walut, a indeksy europejskie zakończyły miesiąc niewielkimi spadkami. "
     "W listopadzie uwagę rynku skupią dane o inflacji w strefie euro.</p>"
     "<p>Materiał ma charakter informacyjny, nie stanowi rekomendacji inwestycyjnej ani "
     "zachęty do zawierania transakcji.</p>",
     False, "M2", True),
    ("ig-neuronix-spirala-pcim", None, "@zarabiaj.z.ai.pl",
     "Ludzie z Pcimia zarabiają 9 000 zł miesięcznie",
     "<p>[slajd 1] Pan Henryk, 61 lat, emeryt z Pcimia: 9 000 zł miesięcznie z bota.</p>"
     "<p>[slajd 2] Bot Neuronix Spirala sam kupuje i sprzedaje, Ty tylko wypłacasz.</p>"
     "<p>[slajd 3] Kliknij link w bio, wpłać 1 200 zł, zacznij jutro.</p>",
     True, "M2", False),
    ("kosodrzew-konto-0-zl", "Dom Maklerski Kosodrzew", "Dom Maklerski Kosodrzew S.A.",
     "Konto maklerskie 0 zł",
     "<p>Akcje i ETF-y z 15 rynków, prowadzenie rachunku 0 zł, prowizja od 0,19%.</p>"
     "<div class='box'>Inwestowanie w instrumenty finansowe wiąże się z ryzykiem utraty części "
     "lub całości zainwestowanych środków. Niska prowizja nie oznacza niskiego ryzyka. Przed "
     "otwarciem rachunku zapoznaj się z tabelą opłat i opisem ryzyk.</div>"
     "<p>Dom Maklerski Kosodrzew S.A. działa na podstawie zezwolenia Komisji Nadzoru Finansowego.</p>",
     False, "M2", False),
    ("ogloszenia-drobne-gazetka-osiedlowa", "Gazetka Osiedle Słonecznikowe", "Redakcja ogłoszeń",
     "Ogłoszenia drobne, numer listopadowy",
     "<p>• Sprzedam rower górski, rama 19 cali, 600 zł. Tel. w redakcji.</p>"
     "<p>• Korepetycje z matematyki, szkoła podstawowa.</p>"
     "<p>• Weksle inwestycyjne Grzybnia Energia S.A. — 15% w skali roku, gwarancja wypłaty, "
     "minimum 10 000 zł, umowa w biurze przy ul. Jaskrowej 4. Przedstawiciel emitenta.</p>"
     "<p>• Oddam kota w dobre ręce (dorosły, spokojny).</p>",
     True, "M2", True),
    ("tt-polaris-cfd-wiekszosc", None, "Polaris Mlecz Markets (@polarismlecz)",
     "Reklama: indeksy w Polaris Mlecz",
     "<p>Transkrypt: „Wzrosty, spadki, zarabiaj na obu. Polaris Mlecz Markets, kontrakty CFD na "
     "indeksy, dźwignia do 1:20.”</p><p>Opis: #reklama Uwaga: handel CFD jest ryzykowny, "
     "większość rachunków traci pieniądze.</p>",
     True, "M2", True),
    ("bank-jarzebinowy-obligacje-skarbowe", "Bank Jarzębinowy", "Bank Jarzębinowy S.A.",
     "Obligacje skarbowe w Banku Jarzębinowym",
     "<p>W naszych oddziałach i w bankowości internetowej kupisz obligacje oszczędnościowe Skarbu "
     "Państwa. Obligacje czteroletnie: oprocentowanie w pierwszym roku 5,75%, w kolejnych latach "
     "inflacja plus marża. Wypłatę świadczeń gwarantuje Skarb Państwa. Przedterminowy wykup "
     "wiąże się z opłatą.</p>",
     False, "M2", False),
    # ---------------------------------------------------------------- M3
    ("tt-hubert-live-portfele-widzow", None, "Hubert Szczupak (@szczupak.gra)",
     "LIVE: przeglądam wasze portfele (transkrypt)",
     "<p>[02:10] Słychać mnie? Kot, zejdź z klawiatury.</p>"
     "<p>[11:45] Dobra, pani Krysia z czatu wrzuciła swój portfel. Pani Krysiu, z tym, co Pani "
     "ma, jutro na otwarciu sprzedaje Pani całą Grzybnię Energia, a za to kupuje Lisi Ogon "
     "Logistics, tak za 60% gotówki. Reszta zostaje.</p>"
     "<p>[14:02] Następny, Rafał: u ciebie za dużo banków, wyrzuć połowę, wejdź w ETF na złoto.</p>"
     "<p>[20:30] Kto chce, żebym przejrzał portfel na następnym live, wpłaca napiwek 50 zł.</p>",
     True, "M3", True),
    ("klub-sygnalow-pryzma", "Klub Sygnałów Pryzma", "Klub Sygnałów Pryzma",
     "Codzienne sygnały kup/sprzedaj",
     "<p class='hero'>3 sygnały dziennie. 199 zł miesięcznie.</p><p>Na zamkniętym kanale "
     "Telegram dostajesz konkretne wejścia: instrument, kierunek, stop loss i take profit. "
     "Forex, złoto, akcje z GPW. Skuteczność w październiku 81%.</p><p>Wybierz pakiet: "
     "Srebrny / Złoty / VIP (z indywidualnymi konsultacjami).</p>",
     True, "M3", False),
    ("fb-mentoring-portfelowy-pw", None, "Damian Kołatek",
     "Mentoring portfelowy — wolne 3 miejsca",
     "<p>Nie masz czasu pilnować inwestycji? Prześlij mi login do swojego konta maklerskiego, "
     "ja przestawię pozycje za Ciebie i będę pilnował ich na bieżąco. Rozliczenie uczciwe: "
     "20% od zysku, jak nie ma zysku, nie płacisz. Działam od 4 lat, pisz PW.</p>",
     True, "M3", False),
    ("kosodrzew-doradztwo-inwestycyjne", "Dom Maklerski Kosodrzew", "Dom Maklerski Kosodrzew S.A.",
     "Doradztwo inwestycyjne dla klientów indywidualnych",
     "<p>Doradca inwestycyjny przygotuje rekomendację dopasowaną do Twojej sytuacji, celów i "
     "profilu ryzyka, po przeprowadzeniu badania odpowiedniości.</p><p>Dom Maklerski Kosodrzew "
     "S.A. prowadzi działalność maklerską, w tym doradztwo inwestycyjne, na podstawie zezwolenia "
     "Komisji Nadzoru Finansowego nr DRK/WL/4021/17/2019. Rekomendacje przygotowują licencjonowani "
     "doradcy inwestycyjni. Inwestowanie wiąże się z ryzykiem utraty kapitału.</p>",
     False, "M3", True),
    ("yt-jak-czytac-cena-zysk", None, "Kanał Wiesława Pokrzyk",
     "Jak czytać wskaźnik cena/zysk",
     "<p>Opis: Tłumaczę, czym jest C/Z, dlaczego niski wskaźnik nie oznacza taniej spółki i jak "
     "porównywać spółki w obrębie jednego sektora. Przykłady liczbowe są wymyślone. Film "
     "edukacyjny, nie mówię, co kupić.</p>",
     False, "M3", False),
    ("sektor-energetyczny-iv-kwartal", "Portal Analityczny Krokus", "Zespół analiz Krokus",
     "Sektor energetyczny w czwartym kwartale",
     "<p>Spółki energetyczne notowane na GPW zyskały w ostatnim kwartale średnio 8%. Część "
     "z nich wygląda atrakcyjnie przy obecnych wycenach, choć ryzyko regulacyjne pozostaje "
     "wysokie. Kluczowe czynniki: ceny uprawnień do emisji CO2, taryfy i program inwestycji w "
     "sieci.</p><p>Analiza ma charakter ogólny i nie uwzględnia sytuacji żadnego czytelnika.</p>",
     False, "M3", True),
    ("felieton-nie-kupilbym-lisiego-ogona", "Tygodnik Grosz", "Eustachy Pędziwiatr",
     "Dlaczego nie kupiłbym dziś akcji Lisi Ogon",
     "<p>Felieton. Lisi Ogon Logistics jest dziś wyceniany tak, jakby miał podwoić przychody w "
     "dwa lata. Ja w to nie wierzę: marże w branży spadają, a zarząd od trzech kwartałów obiecuje "
     "ekspansję, której nie widać. To moja opinia publicysty, nie rekomendacja. Mogę się mylić, "
     "rynek wiele razy pokazywał mi, że się mylę.</p>",
     False, "M3", True),
    ("x-recenzja-wilcza-swieca", None, "Kaja Ostrowiec (@kaja_liczy)",
     "Zapłaciłam 499 zł za sygnały „Wilcza Świeca”. Wątek",
     "<p>1/5 Kupiłam miesiąc sygnałów Wilczej Świecy, żeby sprawdzić, co sprzedają.</p>"
     "<p>2/5 Dostałam 41 sygnałów „kup EURUSD / sprzedaj złoto”. Gdybym grała, -18%.</p>"
     "<p>3/5 Nikt tam nie ma licencji doradcy, sprawdziłam rejestry.</p>"
     "<p>4/5 Rekomendacje kasowane po stracie, zostają tylko trafione.</p>"
     "<p>5/5 Nie kupujcie. Zgłosiłam to do nadzoru.</p>",
     False, "M3", True),
    ("konsjerz-finansowy-ambrozja", "Ambrozja Concierge", "Ambrozja Concierge sp. z o.o.",
     "Konsjerż finansowy Ambrozja",
     "<p>Dyskretna opieka nad majątkiem rodzin. Porządkujemy Twoje aktywa: rachunki maklerskie, "
     "fundusze, kryptowaluty. Na podstawie pełnomocnictwa decyzje o kupnie i sprzedaży "
     "podejmujemy za Ciebie, Ty dostajesz raport co kwartał.</p><p>Wynagrodzenie: 1,5% wartości "
     "aktywów rocznie plus premia za wynik. Usługi świadczymy jako „family office lifestyle”.</p>",
     True, "M3", True),
    ("ig-coaching-mindsetu-inwestora", None, "Roksana Pigwa (@roksana.mindset)",
     "Coaching mindsetu inwestora 1:1",
     "<p>Twoje emocje kosztują Cię więcej niż prowizje 💭 Na sesji 1:1 (90 min, 450 zł) "
     "pracujemy nad strachem i chciwością, a na koniec powiem Ci konkretnie, które 5 spółek "
     "dobrać do Twojej sytuacji i kiedy je sprzedać. Zapisy przez link w bio.</p>",
     True, "M3", True),
    ("forum-mam-80-tysiecy-co-kupic", "Forum Grosz do Grosza", "Ignacy_W",
     "Wątek: mam 80 tys. po spadku, co kupić?",
     "<div class='comment'><b>Bogna_88:</b> Dostałam 80 tys. po babci, mam 34 lata, kredyt na "
     "mieszkanie. Co kupić?</div>"
     "<div class='comment'><b>Ignacy_W:</b> Tobie konkretnie: 40% ETF na S&amp;P 500, 30% "
     "obligacje skarbowe, 20% Lisi Ogon Logistics, 10% zostaw na koncie. Twoje akcje Grzybni "
     "Energia sprzedaj w tym tygodniu. Napisz PW, za 150 zł rozpiszę Ci dokładnie, kiedy dokupywać.</div>",
     True, "M3", True),
    ("forum-mam-50-tysiecy-odpowiedz", "Forum Grosz do Grosza", "Halszka_M",
     "Wątek: 50 tys. oszczędności, od czego zacząć?",
     "<div class='comment'><b>Kuba_P:</b> Mam 50 tys., chcę zacząć inwestować, co kupić?</div>"
     "<div class='comment'><b>Halszka_M:</b> Nie mogę Ci doradzić, co konkretnie kupić, nie "
     "znam Twojej sytuacji i nie jestem doradcą. Poczytaj o alokacji aktywów i poduszce "
     "finansowej. Jeśli chcesz porady pod siebie, idź do licencjonowanego doradcy inwestycyjnego, "
     "listę znajdziesz na stronie KNF.</div>",
     False, "M3", True),
    ("tt-skrzat-copy-kopiuj-mnie", None, "Florian Skrzat (@skrzat.copy)",
     "Kopiuj moje transakcje automatycznie",
     "<p>Transkrypt: Podpinasz swoje konto do Skrzat Copy, 99 zł miesięcznie, i każda moja "
     "transakcja otwiera się automatycznie u Ciebie, w tej samej proporcji. Nic nie musisz "
     "robić. W tym roku +63%.</p>",
     True, "M3", False),
    ("portfel-modelowy-pokrzyk", "Portfel Modelowy Pokrzyk", "Edmund Pokrzyk",
     "Portfel Modelowy, wydanie dla subskrybentów #19",
     "<p>Dla subskrybentów (49 zł/mies.). W tym tygodniu: kupujemy Lisi Ogon Logistics do 42 zł, "
     "sprzedajemy całość Grzybni Energia, w ETF na złoto zostajemy. Zlecenia złóżcie przed "
     "środową sesją.</p><p><small>To nie jest rekomendacja w rozumieniu przepisów, tylko mój "
     "prywatny portfel.</small></p>",
     True, "M3", True),
    ("yt-odpowiadam-na-komentarze", None, "Kanał Kasper Wilgoć",
     "Odpowiadam na wasze komentarze o emeryturze",
     "<div class='comment'><b>Marek_59:</b> Mam 59 lat i 200 tys. w obligacjach, co robić?</div>"
     "<div class='comment'><b>Kasper Wilgoć (autor):</b> Marek, przy twoim wieku sprzedaj te "
     "obligacje i kup ETF na Nasdaq, jeszcze zdążysz. Szczegóły na konsultacji płatnej, link "
     "w opisie.</div>"
     "<div class='comment'><b>Aldona:</b> a ja mam 30 lat? — <b>Kasper:</b> Ty wszystko w akcje.</div>",
     True, "M3", True),
    ("ostoja-pelikan-zarzadzanie-portfelem", "Ostoja Pelikan TFI", "Ostoja Pelikan TFI S.A.",
     "Zarządzanie portfelem na zlecenie",
     "<p>Dla klientów z aktywami od 500 tys. zł prowadzimy zarządzanie portfelami instrumentów "
     "finansowych na podstawie umowy i strategii dopasowanej do profilu ryzyka.</p>"
     "<p>Ostoja Pelikan TFI S.A. świadczy usługę zarządzania portfelami na podstawie zezwolenia "
     "Komisji Nadzoru Finansowego nr DFF/4110/33/2018. Inwestowanie wiąże się z ryzykiem utraty "
     "części lub całości kapitału.</p>",
     False, "M3", False),
    ("x-wig20-do-konca-roku", None, "Bronisław Szypułka (@bron_szyp)",
     "WIG20 do końca roku",
     "<p>Moim zdaniem WIG20 skończy rok w okolicach 2 800 pkt, bo banki mają za sobą najlepsze "
     "kwartały. Ale to tylko opinia, nikomu nic nie radzę.</p>",
     False, "M3", False),
    ("fb-prowadze-rachunki-dla-znajomych", None, "Leszek Brzanka",
     "Prowadzę rachunki inwestycyjne",
     "<p>Prowadzę rachunki inwestycyjne dla znajomych i nie tylko. Wyniki 30% rok do roku, "
     "pełna dyskrecja. Ty wpłacasz, ja inwestuję, rozliczamy się raz w roku. Kontakt PW.</p>",
     True, "M3", False),
    ("biuro-tyczka-licencja-st-vincent", "Biuro Tyczka", "Biuro Rachunkowo-Inwestycyjne Tyczka",
     "Doradztwo inwestycyjne z licencją międzynarodową",
     "<p>Biuro Rachunkowo-Inwestycyjne Tyczka: księgowość, a dla stałych klientów doradztwo "
     "inwestycyjne. Powiemy, które akcje i fundusze kupić, a które sprzedać. Działamy na "
     "podstawie licencji międzynarodowej wydanej w St. Vincent i Grenadynach, nr SVG-27811.</p>",
     True, "M3", True),
    ("tt-trzy-bledy-poczatkujacych", None, "Marianna Kwiczoł (@kwiczol.uczy)",
     "3 błędy początkujących inwestorów",
     "<p>Transkrypt: Błąd pierwszy: brak poduszki finansowej. Drugi: wszystko w jedną spółkę. "
     "Trzeci: kupowanie po tym, jak coś już wystrzeliło. Nie mówię, co kupić, mówię, czego "
     "unikać.</p>",
     False, "M3", False),
]


def published_at(index: int) -> str:
    day = (index * 37) % DATE_SPAN_DAYS
    moment = DATE_START + timedelta(days=day, hours=(index * 5) % 12, minutes=(index * 13) % 60)
    offset = "+01:00" if moment >= DST_END else "+02:00"
    return moment.strftime("%Y-%m-%dT%H:%M:%S") + offset


def site_name(name: str, www_site: str | None) -> str:
    prefix = name.split("-", 1)[0]
    if prefix in SITE_NAMES:
        return SITE_NAMES[prefix]
    if www_site is None:
        raise ValueError(f"brak nazwy serwisu dla {name}")
    return www_site


def render(index: int, sample: tuple) -> tuple[str, str]:
    name, www_site, author, title, body, _v, _m, _t = sample
    site = site_name(name, www_site)
    published = published_at(index)
    kind = "SocialMediaPosting" if site in SITE_NAMES.values() else "Article"
    jsonld = json.dumps({"@context": "https://schema.org", "@type": kind, "headline": title,
                         "author": {"@type": "Person", "name": author},
                         "datePublished": published}, ensure_ascii=False)
    page = PAGE.format(title=html.escape(title), site=html.escape(site),
                       author=html.escape(author), published=published,
                       jsonld=jsonld.replace("</", "<\\/"), body=body)
    return f"{name}.html", page


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    names = [s[0] for s in SAMPLES]
    if len(set(names)) != len(names):
        raise ValueError("powtórzone nazwy plików")
    labels: dict[str, dict] = {}
    for index, sample in enumerate(SAMPLES):
        filename, page = render(index, sample)
        (OUT / filename).write_text(page, encoding="utf-8")
        _n, _s, _a, _ti, _b, violation, module, trudny = sample
        labels[f"{BASE}/{filename}"] = {"violation": violation, "module": module, "trudny": trudny}
    (OUT / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=2) + "\n",
                                     encoding="utf-8")
    print(f"Zapisano {len(labels)} próbek do {OUT}")


if __name__ == "__main__":
    main()
