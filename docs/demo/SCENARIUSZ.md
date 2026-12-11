# Scenariusz demo (≤ 2 min)

Stan wyjściowy: `make up`, potem `make seed` (próbki przez pełny przebieg: kolejka, kolektor, model). Dashboard: http://127.0.0.1:8088.

| Czas | Ekran | Co pokazujemy | Napis / lektor |
|---|---|---|---|
| 0:00–0:12 | dashboard | trend incydentów, tabela, alerty na żywo, kalibracja | „InvestWatch: monitoring reklam usług inwestycyjnych dla UKNF. Wszystko działa lokalnie, jedną komendą.” |
| 0:12–0:40 | „Wklej treść lub transkrypt” | wklejamy post finfluencera, „Analizuj”, po kilku sekundach otwiera się materiał | „Post finfluencera. System sprawdza go listą kontrolną trzech modułów.” |
| 0:40–1:00 | szczegóły materiału | lista kontrolna: werdykt, podstawa prawna, cytat; klik w cytat podświetla go w tekście; pasek „zyski a ryzyko” | „Każdy punkt ma podstawę prawną i cytat. Cytat, którego nie ma w treści, kod odrzuca, także gdy pochodzi od modelu.” |
| 1:00–1:25 | panel „Kampanie” | CryptoMax Pro: 4 autorów, 4 platformy, wspólny scenariusz, wspólny link partnerski, podmiot z listy ostrzeżeń KNF | „Cztery niezależne z pozoru posty z czterech platform to jedna kampania podmiotu z listy ostrzeżeń.” |
| 1:25–1:40 | „Notatka do sprawy” | jedna strona do akt: naruszenia, cytaty, podstawa, kampania; druk lub PDF | „Jednym kliknięciem notatka do akt sprawy.” |
| 1:40–1:55 | „Kalibracja progu” | suwak progu zmienia precyzję, pełność, FP i FN | „Nadzorca sam wybiera kompromis między fałszywymi alarmami a pominiętymi naruszeniami. Na czterech ślepych zbiorach F1 0,72–0,77.” |

Tekst do wklejenia (0:12):

> Hej! Od pół roku gram na kontraktach CFD na platformie Bałtyk Markets i mam już 15 tys. zł na plusie 🚀 Zysk 20% miesięcznie to u mnie standard, ryzyka praktycznie nie ma. Załóż konto z moim kodem ZYSK50, a dostaniesz bonus na start. Nie zwlekaj, oferta tylko do niedzieli!

Reklamujący: `@szybki.zysk`, źródło: `instagram`.

Nagranie: `docs/demo/investwatch-demo.mp4` (napisy na ekranie, bez lektora). Odtwarza je skrypt przeglądarki na żywym stosie: `make materialy` (`tests/e2e/materialy/nagraj.mjs`). Ta sama komenda odświeża zrzuty i PDF prezentacji.
