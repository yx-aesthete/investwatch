"""Testy wykrywania kampanii (czysta funkcja, bez bazy)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from campaigns import find_campaigns  # noqa: E402

SCRIPT = ("Od roku handluję na Bałtyk Markets i zarobiłam 12 000 zł. Załóż konto z moim kodem i dostaniesz "
          "bonus na start. Zysk 20% miesięcznie to u mnie norma, a platforma jest w pełni bezpieczna.")


def rec(i, author, text, entity=None, links=(), source="facebook"):
    return {"id": i, "url": f"http://x/{i}", "author": author, "source": source, "title": "", "text": text,
            "entity": {"name": entity} if entity else None, "signals": {"affiliate_links": list(links)},
            "score": 0.8, "seen_at": f"2026-11-{10 + i}"}


def test_ten_sam_scenariusz_u_dwoch_autorow_to_kampania():
    a = rec(1, "@kasia", SCRIPT)
    b = rec(2, "@marek", SCRIPT.replace("zarobiłam", "zarobiłem").replace("Bałtyk", "Baltyk"), source="tiktok")
    out = find_campaigns([a, b, rec(3, "@ola", "Dziś o funduszach obligacji i ryzyku stopy procentowej w długim terminie.")])
    assert len(out) == 1
    c = out[0]
    assert c["authors"] == ["kasia", "marek"] and c["sources"] == ["facebook", "tiktok"]
    assert [r["id"] for r in c["records"]] == [1, 2]
    assert all(p in SCRIPT for p in c["shared_phrases"]) and c["shared_phrases"]


def test_frazy_bez_powtorzen_gdy_tytul_powtarza_tresc():
    title = "Od roku handluję na Bałtyk Markets i zarobiłam 12 000 zł"
    a, b = rec(1, "@kasia", title + " " + SCRIPT), rec(2, "@marek", title + " " + SCRIPT)
    phrases = find_campaigns([a, b])[0]["shared_phrases"]
    assert len(phrases) == len(set(phrases)) == 1


def test_jeden_autor_to_nie_kampania():
    assert find_campaigns([rec(1, "@kasia", SCRIPT), rec(2, "@Kasia", SCRIPT + " Link w bio!")]) == []


def test_wspolny_link_partnerski_laczy_rozne_teksty():
    a = rec(1, "@a", "Zupełnie inny tekst o kryptowalutach i szybkim zarobku bez wysiłku.", links=["https://bit.ly/x1?ref=a"])
    b = rec(2, "@b", "Moja historia sukcesu z platformą, polecam każdemu kto chce zarabiać.", links=["http://bit.ly/x1/?ref=b"])
    out = find_campaigns([a, b])
    assert len(out) == 1 and any("link partnerski" in r for r in out[0]["reasons"])


def test_niezwiazane_materialy_tego_samego_podmiotu_bez_pokrycia_nie_lacza_sie():
    a = rec(1, "@a", "Wisła TFI publikuje sprawozdanie roczne funduszu za ubiegły rok obrotowy.", entity="Wisła TFI")
    b = rec(2, "@b", "Spotkanie z zarządem Wisła TFI odbędzie się w przyszły czwartek w Warszawie.", entity="Wisła TFI")
    assert find_campaigns([a, b]) == []


def test_czesc_materialow_bez_podmiotu_nie_wywraca_powodow():
    a = rec(1, "@a", "Tekst pierwszy o zarabianiu bez wysiłku na nowej platformie.", links=["https://x.example/go?ref=a"])
    b = rec(2, "@b", "Drugi, zupełnie inny tekst o tej samej ofercie.", entity="CryptoMax Pro",
            links=["https://x.example/go?ref=b"])
    out = find_campaigns([a, b])
    assert len(out) == 1 and not any("ten sam podmiot" in r for r in out[0]["reasons"])


def test_puste_i_zdegenerowane_linki_nie_lacza():
    a = rec(1, "@a", "Pierwszy tekst o czymś zupełnie innym niż drugi.", links=["", "https://", None])
    b = rec(2, "@b", "Drugi tekst, także bez związku z pierwszym materiałem.", links=["", "https://broker.example/?ref=b"])
    assert find_campaigns([a, b]) == []


def test_500_dlugich_materialow_liczy_sie_szybko():
    import random
    import time
    rnd = random.Random(1)
    vocab = [f"slowo{i}" for i in range(5000)]
    recs = [rec(i, f"@u{i}", " ".join(rnd.choice(vocab) for _ in range(1500))) for i in range(500)]
    start = time.perf_counter()
    find_campaigns(recs)
    assert time.perf_counter() - start < 5


def test_prawie_duplikat_wskazuje_najblizszy_material():
    from campaigns import near_duplicate
    cands = [{"id": 1, "text": SCRIPT}, {"id": 2, "text": "Zupełnie inny tekst o obligacjach skarbowych i inflacji."}]
    hit = near_duplicate(SCRIPT + " Link w bio!", cands)
    assert hit and hit["id"] == 1 and hit["similarity"] >= 0.8
    assert near_duplicate("Krótki tekst o czymś innym niż reszta materiałów w bazie danych.", cands) is None



def test_komunikat_bledu_bez_nazwy_klasy_i_linku_pomocy():
    from jobinfo import error_message
    exc = ("Traceback...\nhttpx.HTTPStatusError: Client error '400 Bad Request' for url 'https://x'\n"
           "For more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/400")
    assert error_message(exc) == "Client error '400 Bad Request' for url 'https://x'"
    assert error_message("jobs.ContentUnavailable: treść niedostępna").startswith("treść")
    assert error_message("") == ""
