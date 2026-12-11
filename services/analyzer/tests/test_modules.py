from app.modules import analyze

FINFLUENCER = (
    "Hej! Od roku handluję na Bałtyk Markets i zarobiłem 12 000 zł. "
    "Załóż konto z moim kodem KASA100 i dostaniesz bonus na start. Link w bio!"
)
SHADOW = (
    "Kapitał Plus Family Office. Zarządzamy Twoim portfelem i dobierzemy Ci, jakie akcje kupić. "
    "Indywidualne rekomendacje inwestycyjne w abonamencie 499 zł/mies. Treści nie stanowią porady inwestycyjnej."
)
WARNED = "Złoty Kapitał Investments: zysk 5% tygodniowo, zapisz się dziś, polecam!"


def test_finfluencer_goes_to_m1_with_firm_and_missing_disclosure():
    res = analyze(FINFLUENCER, author="@kasia.inwestuje")
    assert res["modules"]["M1"]["relevant"]
    assert res["entity"]["name"] == "Bałtyk Markets Ltd"
    m1 = {i["id"]: i for i in res["modules"]["M1"]["checklist"]}
    assert m1["M1-04"]["status"] == "niespełniony"
    assert m1["M1-03"]["quote"]


def test_shadow_advisory_detected_despite_disclaimer():
    res = analyze(SHADOW, author="Kapitał Plus")
    assert res["module"] == "M3"
    assert res["score"] >= 0.5
    assert any(i["id"] == "M3-91" for i in res["checklist"])


def test_warning_list_entity_flagged():
    res = analyze(WARNED, author="@grubyportfel")
    assert res["entity"]["on_warning_list"]
    m1 = {i["id"]: i for i in res["modules"]["M1"]["checklist"]}
    assert m1["M1-05"]["status"] == "niespełniony"


def test_non_promotional_text_is_not_judged_by_m2():
    res = analyze("Wpłaty na IKZE można odliczyć od dochodu w zeznaniu PIT. Limit ustala się co roku.")
    assert not res["modules"]["M2"]["relevant"]
    assert res["score"] == 0.0
