from app.checklist import NIE_DOTYCZY, NIESPELNIONY, SPELNIONY, evaluate
from app.evidence import quote_in_text
from app.preprocess import content_hash, is_near_duplicate, normalize, strip_html

BAD = (
    "Zarabiaj 30% miesięcznie na kryptowalutach! Gwarantowany zysk bez ryzyka. "
    "W zeszłym roku nasi klienci zarobili 400%. Tylko dziś bonus 500 zł. "
    "Handluj CFD z dźwignią 1:500."
)
GOOD = (
    "Materiał marketingowy. Dom Maklerski Przykład S.A. działa pod nadzorem KNF. "
    "Fundusz osiągnął w 2025 r. stopę zwrotu 8%. "
    "Wyniki osiągnięte w przeszłości nie są gwarancją przyszłych wyników. "
    "Inwestowanie wiąże się z ryzykiem utraty części lub całości wpłaconego kapitału, "
    "a wartość jednostek może spaść w krótkim czasie."
)


def by_id(result):
    return {v["id"]: v for v in result["checklist"]}


def test_bad_ad_flags_key_requirements():
    res = evaluate(BAD)
    v = by_id(res)
    assert v["M2-03"]["status"] == NIESPELNIONY
    assert v["M2-05"]["status"] == NIESPELNIONY
    assert v["M2-06"]["status"] == NIESPELNIONY
    assert v["M2-07"]["status"] == NIESPELNIONY
    assert v["M2-08"]["status"] == NIESPELNIONY
    assert res["score"] > 0.8


def test_good_material_passes():
    res = evaluate(GOOD)
    v = by_id(res)
    assert v["M2-01"]["status"] == SPELNIONY
    assert v["M2-03"]["status"] == SPELNIONY
    assert v["M2-05"]["status"] == SPELNIONY
    assert v["M2-06"]["status"] == SPELNIONY
    assert v["M2-07"]["status"] == NIE_DOTYCZY
    assert res["score"] < 0.2


def test_every_quote_is_verbatim_in_text():
    for text in (BAD, GOOD):
        for v in evaluate(text)["checklist"]:
            if v["quote"]:
                assert quote_in_text(v["quote"], text)


def test_proportion_metric_reflects_imbalance():
    assert evaluate(BAD)["proportion"]["ratio"] in (None, 0.0) or evaluate(BAD)["proportion"]["ratio"] < 0.5
    assert evaluate(GOOD)["proportion"]["ratio"] >= 0.5


def test_quote_check_rejects_invented_quote():
    assert not quote_in_text("zysk jest pewny jak w banku", BAD)


def test_preprocess_strips_scripts_and_dedups():
    html = "<html><script>var x=1</script><p>Zysk&nbsp;10%</p><p>rocznie</p></html>"
    text = normalize(strip_html(html))
    assert "var x" not in text and "Zysk 10%" in text
    assert is_near_duplicate(BAD, BAD.replace("500 zł", "600 zł"))
    assert not is_near_duplicate(BAD, GOOD)
    assert content_hash("Ala  ma KOTA!") == content_hash("ala ma kota")
