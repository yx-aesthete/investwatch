"""Import listy ostrzeżeń KNF (scripts/knf_lista_ostrzezen.py) i dopasowanie nazw w analizatorze."""
import importlib.util
import json
from pathlib import Path

from app import registry

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "knf_lista_ostrzezen.py"
spec = importlib.util.spec_from_file_location("knf", SCRIPT)
knf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(knf)

ROW = ('<tr><td>{lp}.</td><td><span>{name}</span></td><td><span>{ids}</span></td><td><span>Prokuratura Okręgowa '
       'w Warszawie</span></td><td><span>-</span></td><td><span>{info}</span></td></tr>')
PAGE = ('<table class="warning-list-table x"><thead><tr><th>Lp.</th></tr></thead><tbody>'
        + ROW.format(lp=1, name="1. Orbitex Capital Ltd. z siedzibą na Seszelach, administrator platformy www.orbitex-trade.com "
                     "2. Anna K", ids="brak danych", info="Zawiadomienie z art. 178 ustawy o obrocie.")
        + ROW.format(lp=2, name="Klub Inwestorów", ids="KRS 0000000001", info="-")
        + ROW.format(lp=3, name="Zefirion sp. z o.o. z siedzibą w Warszawie", ids="KRS 0000000002", info="Art. 171.")
        + "</tbody></table>")


def test_parser_wyciaga_nazwy_domeny_i_pomija_osoby_oraz_ogolne_nazwy():
    entries = {e["name"]: e for e in knf.parse(PAGE)}
    assert set(entries) == {"Orbitex Capital", "Zefirion"}
    assert entries["Orbitex Capital"]["aliases"] == ["orbitex-trade.com"]
    assert "178" in entries["Orbitex Capital"]["reason"] and entries["Zefirion"]["ids"] == "KRS 0000000002"


def test_analizator_laczy_liste_knf_i_dopasowuje_cale_slowa(tmp_path, monkeypatch):
    path = tmp_path / "knf.json"
    path.write_text(json.dumps({"_pobrano": "2026-11-21", "lista_ostrzezen": knf.parse(PAGE)}), encoding="utf-8")
    monkeypatch.setenv("REGISTRY_KNF_PATH", str(path))
    registry.load.cache_clear()
    try:
        hit = registry.find_entities("Zarabiam na platformie www.orbitex-trade.com, polecam!")["warnings"]
        assert [e["name"] for e in hit] == ["Orbitex Capital"] and hit[0]["source"] == "KNF"
        assert registry.find_entities("Firma Zefirionex nie ma związku z listą.")["warnings"] == []
    finally:
        registry.load.cache_clear()


def test_parser_pomija_nieustalone_osoby_i_usuwa_prefiksy():
    page = PAGE.replace("Klub Inwestorów", "1) Prime Oakmont Ltd. 2) niezidentyfikowane osoby posługujące się stroną")
    names = {e["name"] for e in knf.parse(page)}
    assert "Prime Oakmont" in names and not any("osob" in n for n in names)


def test_uszkodzony_plik_knf_nie_zatrzymuje_analizatora(tmp_path, monkeypatch):
    path = tmp_path / "knf.json"
    path.write_text("{ niepełny", encoding="utf-8")
    monkeypatch.setenv("REGISTRY_KNF_PATH", str(path))
    registry.load.cache_clear()
    try:
        assert registry.load()["lista_ostrzezen"]  # same dane demo
    finally:
        registry.load.cache_clear()


def test_dopasowanie_dlugiego_tekstu_jest_szybkie():
    import time
    text = "Zwykły tekst o rynku i inwestowaniu bez nazw z listy. " * 4000  # ok. 200 tys. znaków
    start = time.perf_counter()
    registry.find_entities(text)
    assert time.perf_counter() - start < 1.0


def test_endpoint_registry_podaje_liczby_i_date_importu():
    from app.main import registry_stats
    registry.load.cache_clear()
    body = registry_stats()
    assert body["warnings_demo"] >= 1 and body["register_demo"] >= 1
    assert body["warnings_knf"] == 0 or body["knf_fetched_at"]
