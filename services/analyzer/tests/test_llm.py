from app import llm

TEXT = "Zarabiaj 10% miesięcznie. Ryzyko jest niewielkie."
CHECK = [
    {"id": "M2-05", "name": "Brak obietnic", "status": "spełniony", "reason": "", "basis": "", "weight": 0.2, "quote": None},
    {"id": "M2-03", "name": "Ryzyko", "status": "spełniony", "reason": "", "basis": "", "weight": 0.2, "quote": None},
]


def test_model_escalates_only_with_verified_quote(monkeypatch):
    monkeypatch.setattr(llm, "OLLAMA_URL", "http://fake")
    monkeypatch.setattr(llm, "_ask", lambda text, cl: [
        {"id": "M2-05", "status": "niespełniony", "quote": "Zarabiaj 10% miesięcznie."},
        {"id": "M2-03", "status": "niespełniony", "quote": "ryzyko zerowe, gwarancja banku"},
    ])
    out, summary = llm.review(TEXT, CHECK)
    by = {i["id"]: i for i in out}
    assert by["M2-05"]["status"] == "niespełniony" and by["M2-05"]["source"] == "model"
    assert by["M2-03"]["status"] == "spełniony" and by["M2-03"]["model"]["quote_rejected"]
    assert summary["escalated"] == 1 and summary["rejected_quotes"] == 1


def test_disabled_model_is_noop(monkeypatch):
    monkeypatch.setattr(llm, "OLLAMA_URL", "")
    out, summary = llm.review(TEXT, CHECK)
    assert out == CHECK and not summary["used"]
