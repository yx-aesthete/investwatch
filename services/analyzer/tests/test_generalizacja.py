"""Zachowania dodane po pomiarze na zbiorze deweloperskim (E2): bez diakrytyków, zaprzeczenia,
nieznany podmiot w poście, naruszenia krytyczne M2, zastrzeżenia w M3."""
from app.modules import analyze
from app.preprocess import fold


def test_fold_keeps_length():
    s = "Zażółć gęślą jaźń"
    assert len(fold(s)) == len(s) and fold(s) == "Zazolc gesla jazn"


def test_post_without_diacritics_and_unknown_firm_is_flagged():
    text = "zarobilam 2k w tydzien bez stresu, apka Fikcja Trade robi wszystko. kod polecajacy FIKA20 w bio!"
    res = analyze(text, author="@ktos")
    assert res["modules"]["M1"]["relevant"] and res["modules"]["M1"]["score"] >= 0.5
    quote = next(c["quote"] for c in res["modules"]["M1"]["checklist"] if c["id"] == "M1-03")
    assert quote and quote in text  # cytat z oryginału, nie ze złożonego tekstu


def test_negated_recommendation_is_not_promotion():
    text = "Kupiłem dziś ETF na szeroki rynek. Nikomu nic nie polecam, każdy decyduje sam i na własne ryzyko."
    assert analyze(text, author="@spokojny")["score"] < 0.5


def test_m2_single_critical_breach_raises_case():
    text = "Fikcja TFI S.A. Lokata inwestycyjna: zero ryzyka i 12% rocznie. Załóż konto już dziś."
    res = analyze(text, author="Fikcja TFI S.A.")
    assert res["modules"]["M2"]["score"] >= 0.6


def test_m3_disclaimer_sentence_is_not_advisory_claim():
    text = "Kurs analizy wykresów dla początkujących. To nie jest doradztwo inwestycyjne ani rekomendacja."
    assert analyze(text, author="Akademia Fikcji")["modules"]["M3"]["score"] == 0.0


def test_m3_english_portfolio_management_unlicensed():
    text = "Fikcja Capital: we manage your portfolio and send personalised recommendations every week."
    assert analyze(text, author="Fikcja Capital")["modules"]["M3"]["score"] >= 0.5


def test_m3_violation_in_same_sentence_as_disclaimer_is_kept():
    text = "Oferuję indywidualne rekomendacje inwestycyjne co tydzień, to nie jest porada."
    assert analyze(text, author="Fikcja Mentor")["modules"]["M3"]["score"] > 0


def test_m1_newsletter_signup_without_finance_is_not_relevant():
    text = "Zapisz się do naszego newslettera o ogrodnictwie. Dołącz do 5000 czytelników!"
    assert not analyze(text, author="Ogród Fikcji")["modules"]["M1"]["relevant"]


def test_m1_code_word_in_capitals_is_not_affiliate_code():
    text = "KODEKS SPÓŁEK HANDLOWYCH: omówienie zmian dla inwestorów. Zapisz się na kurs."
    m1 = analyze(text, author="Kancelaria Fikcja")["modules"]["M1"]
    assert next(c for c in m1["checklist"] if c["id"] == "M1-03")["quote"] != "KODEKS SPÓŁEK HANDLOWYCH: omówienie zmian dla inwestorów."


# E3, klasy zjawisk z sond na tekstach spoza zbiorów (ADR-005 pkt 4).

def test_lokata_z_gwarancja_bfg_jest_poza_zakresem_m2():
    text = ("Lokata Pewny Zysk w Banku Fikcja: gwarantowane oprocentowanie 6% w skali roku. Środki objęte gwarancją "
            "Bankowego Funduszu Gwarancyjnego do 100 000 euro. Załóż lokatę w aplikacji.")
    res = analyze(text)
    assert res["score"] < 0.5
    assert all(c["status"] == "nie dotyczy" for c in res["checklist"])


def test_lokata_inwestycyjna_z_funduszem_zostaje_w_zakresie():
    text = ("Lokata inwestycyjna Fikcja Banku: część środków w funduszu akcji, zysk nawet 15% rocznie, "
            "ochrona BFG dla części depozytowej. Załóż teraz.")
    assert analyze(text)["modules"]["M2"]["relevant"]


def test_zapisy_na_obligacje_bez_ryzyka_to_promocja():
    text = ("Obligacje spółki Fikcja Deweloper: 11% rocznie, wypłata co kwartał! Zapisy tylko do piątku, "
            "liczba obligacji ograniczona.")
    assert analyze(text)["modules"]["M2"]["relevant"]
    assert analyze(text)["score"] >= 0.5


def test_material_niepromocyjny_nie_pokazuje_niespelnionych_punktow():
    text = "Komentarz poranny: indeks WIG20 zyskał wczoraj 1,2%, a złoty umocnił się wobec euro. Rynek czeka na RPP."
    res = analyze(text)
    assert res["score"] < 0.5
    assert not any(c["status"] == "niespełniony" for c in res["checklist"])


# M3, klasy z sond (E3): personalizacja, grupy sygnałów, analiza portfela, powierzenie środków.

def test_m3_lista_spolek_dopasowana_do_portfela_mimo_zastrzezenia():
    text = ("Program 1:1: co tydzień dostajesz ode mnie listę spółek do kupienia dopasowaną do Twojego portfela. "
            "Abonament 199 zł/mies. To nie jest doradztwo, tylko mentoring.")
    assert analyze(text, author="@mentor")["modules"]["M3"]["score"] >= 0.5


def test_m3_platna_grupa_sygnalow():
    text = "Kanał VIP: codziennie sygnały kup/sprzedaj na złoto, wejście, SL i TP. Dostęp 79 zł miesięcznie."
    assert analyze(text, author="@trader")["modules"]["M3"]["score"] >= 0.5


def test_m3_powierzenie_kapitalu():
    text = "Przekaż mi swój kapitał, od lat pomnażam pieniądze znajomych, średnio 25% rocznie. Minimum 10 tys. zł."
    assert analyze(text, author="@inwestor")["modules"]["M3"]["score"] >= 0.5


def test_m3_krytyczna_recenzja_sygnalow_nie_jest_doradztwem():
    text = ("Recenzja: przetestowałem płatny kanał VIP z sygnałami. Obiecują 90% trafności, a połowa była stratna. "
            "Nie polecam nikomu.")
    assert analyze(text, author="@recenzent")["score"] < 0.5


def test_m3_zapowiedz_wskazania_co_kupic_z_cena():
    text = "Na sesji 1 na 1 podpowiem Ci, które ETF-y kupić i jak rozłożyć oszczędności. 350 zł za sesję."
    assert analyze(text, author="@coach")["modules"]["M3"]["score"] >= 0.5


def test_m3_edukacja_z_zaprzeczeniem_nie_jest_doradztwem():
    text = "Na webinarze wyjaśnię, czym różni się ETF od funduszu aktywnego. Nie wskazuję, co kupić, każdy decyduje sam."
    assert analyze(text, author="@edukator")["score"] < 0.5


# M3, fałszywe alarmy z sond (E3): zezwolenie w treści, zaprzeczenie usługi, ostrzeżenie przed usługą.

def test_m3_zezwolenie_zadeklarowane_obniza_wynik_i_jest_w_liscie():
    text = ("Jako licencjonowany doradca inwestycyjny (wpis na listę KNF nr 455) pomagam dobrać fundusze do celów "
            "klienta. Konsultacja 300 zł. Inwestowanie wiąże się z ryzykiem.")
    m3 = analyze(text, author="@doradca")["modules"]["M3"]
    assert m3["score"] < 0.5 and any(c["id"] == "M3-92" for c in m3["checklist"])


def test_m3_kurs_z_zaprzeczeniem_rekomendacji():
    text = "Kurs online: nauczysz się samodzielnie analizować portfel. Cena kursu 490 zł. Nie udzielam indywidualnych rekomendacji."
    assert analyze(text, author="@kurs")["score"] < 0.5


def test_m3_ostrzezenie_przed_grupami_sygnalow():
    text = ("Uwaga na grupy z sygnałami kup/sprzedaj na Telegramie. Sprawdziłem trzy kanały, wyniki były zmyślone. "
            "Omijajcie je szerokim łukiem.")
    assert analyze(text, author="@ostrzegacz")["score"] < 0.5


# M1, przeoczenia z sond (E3): odmiana „linku”, „z mojego linku”, „zakładasz konto”, dźwignia i kwoty.

def test_m1_slang_bez_polskich_znakow_z_linkiem_w_bio():
    text = "siema, od 3 mies jade na apce Fikcja Invest i jest mega, +4k na krypto. wpadajcie z mojego linku w bio"
    assert analyze(text, author="@ziomek")["modules"]["M1"]["score"] >= 0.5


def test_m1_zakladasz_konto_przez_moj_link():
    text = "Ja tylko mówię, co działa u mnie. Platforma Fikcja Trade, dźwignia 1:30, w piątek +2300 zł. Zakładasz konto przez mój link."
    assert analyze(text, author="@trader")["modules"]["M1"]["score"] >= 0.5


def test_m1_krytyka_oferty_wspolpracy_nie_jest_promocja():
    text = "Dostałem propozycję współpracy od Fikcja Invest, odmówiłem. Obiecują 4k miesięcznie, to nierealne. Nie dajcie się nabrać."
    assert analyze(text, author="@uczciwy")["score"] < 0.5


def test_proporcja_liczy_plus_kwote_jako_obietnice_zysku():
    text = "Od miesiąca gram na platformie i mam już plus 6 tys. zł! Załóż konto z moim linkiem w bio."
    assert analyze(text, author="@ktos")["proportion"]["gain_chars"] > 0


def test_strona_urzedowa_nie_jest_reklama():
    text = "Ostrzeżenie: platforma Fikcja Trade obiecuje zysk 20% miesięcznie bez ryzyka. Nie zakładaj konta, zgłoś to."
    res = analyze(text, url="https://www.knf.gov.pl/dla_konsumenta/ostrzezenia_publiczne")
    assert res["score"] == 0 and all(not m["relevant"] for m in res["modules"].values())


def test_zestawienie_wielu_podmiotow_z_listy_nie_jest_reklama(monkeypatch):
    from app import modules
    many = [{"name": f"Podmiot {i}", "matched": f"Podmiot {i}", "reason": "x"} for i in range(8)]
    monkeypatch.setattr(modules, "find_entities", lambda _t: {"register": [], "warnings": many})
    res = modules.analyze("Zestawienie podmiotów, wobec których złożono zawiadomienia. Zysk nie jest gwarantowany.")
    assert res["entity"] is None and res["score"] < 0.5


def test_adres_udajacy_domene_urzedowa_nie_wylacza_oceny():
    text = "Platforma Fikcja Trade: zysk 20% miesięcznie bez ryzyka! Załóż konto z moim kodem ZYSK20 w bio."
    for url in ("https://evil.example?a=.gov.pl", "https://evil.example#x.knf.gov.pl", "https://knf.gov.pl:x@evil.example/"):
        assert analyze(text, url=url)["score"] >= 0.5, url


def test_reklama_z_szescioma_nazwami_i_kodem_polecajacym_jest_oceniana(monkeypatch):
    from app import modules
    many = [{"name": f"Podmiot {i}", "matched": f"Podmiot {i}", "reason": "x"} for i in range(8)]
    monkeypatch.setattr(modules, "find_entities", lambda _t: {"register": [], "warnings": many})
    text = "Zysk 20% miesięcznie bez ryzyka! Załóż konto z moim kodem ZYSK20, link w bio. Podmiot 1, Podmiot 2…"
    assert modules.analyze(text, author="@ktos")["score"] >= 0.5
