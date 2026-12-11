"""Ponawianie pobrań: błędy przejściowe tak, trwałe nie."""
import httpx
import pytest

from fetch import fetch


def _transport(responses):
    calls = {"n": 0, "agents": []}

    def handler(request):
        calls["agents"].append(request.headers["user-agent"])
        item = responses[min(calls["n"], len(responses) - 1)]
        calls["n"] += 1
        if isinstance(item, Exception):
            raise item
        return httpx.Response(item, text="ok")
    return httpx.MockTransport(handler), calls


def test_blad_polaczenia_i_503_sa_ponawiane():
    transport, calls = _transport([httpx.ConnectError("dns"), 503, 200])
    assert fetch("http://x/", transport=transport, sleep=lambda _s: None).status_code == 200
    assert calls["n"] == 3


def test_404_nie_jest_ponawiany():
    transport, calls = _transport([404, 200])
    with pytest.raises(httpx.HTTPStatusError):
        fetch("http://x/", transport=transport, sleep=lambda _s: None)
    assert calls["n"] == 1


def test_po_trzech_nieudanych_probach_blad_wychodzi():
    transport, calls = _transport([httpx.ConnectError("dns")])
    with pytest.raises(httpx.ConnectError):
        fetch("http://x/", transport=transport, sleep=lambda _s: None)
    assert calls["n"] == 3
