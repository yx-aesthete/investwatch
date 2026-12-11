"""Moduły M1 (podmioty trzecie), M3 (shadow advisory) i agregator wyników M1–M3."""
from __future__ import annotations

import re
from urllib.parse import urlsplit
from typing import Optional

from . import checklist as m2
from . import llm
from .checklist import NIE_DOTYCZY, NIESPELNIONY, SPELNIONY, load_rules
from .evidence import quote_in_text
from .preprocess import fold, sentences
from .registry import find_entities
from .registry import load as load_registry


def _first(sents: list[str], patterns: list[str]) -> Optional[str]:
    compiled = [re.compile(fold(p), re.IGNORECASE) for p in patterns]
    return next((s for s in sents if any(c.search(fold(s)) for c in compiled)), None)


def _first_unmasked(sents: list[str], pattern: str, masks: list[re.Pattern]) -> Optional[str]:
    """Pierwsze zdanie z frazą po wycięciu samych zastrzeżeń („to nie jest porada”), nie całego zdania."""
    compiled = re.compile(fold(pattern), re.IGNORECASE)
    for s in sents:
        probe = fold(s)
        for m in masks:
            probe = m.sub(lambda x: " " * len(x.group(0)), probe)
        if compiled.search(probe):
            return s
    return None


def _item(id_, name, status, reason, basis, weight, quote, text) -> dict:
    return {
        "id": id_, "name": name, "status": status, "reason": reason, "basis": basis,
        "weight": weight, "quote": quote if quote and quote_in_text(quote, text) else None, "metrics": {},
    }


M2_CRITICAL_FLOOR = 0.6


def evaluate_m1(text: str, author: str, url: str, entities: dict, m2_checklist: list[dict] | None = None) -> dict:
    """Reklama usług inwestycyjnych publikowana przez kogoś innego niż firma (finfluencer, podmiot trzeci).

    Moduł dotyczy materiału, gdy publikuje go podmiot trzeci i albo wymienia firmę z rejestru/listy
    ostrzeżeń, albo zawiera zachętę sprzedażową (link/kod partnerski, wezwanie do założenia konta).
    Firma spoza naszego zrzutu rejestru też może być reklamowana, więc sama nazwa nie jest warunkiem.
    """
    rules = load_rules("m1_podmioty_trzecie.yaml")
    sents = sentences(text)
    probe = text + "\n" + url
    sig = {k: _first(sentences(probe), v) for k, v in rules["signals"].items()}
    firms = entities["register"] + entities["warnings"]
    firm_names = [f["name"] for f in firms]
    third_party = bool(author) and not any(author.lower() in n.lower() or n.lower() in author.lower() for n in firm_names)
    promo = sig["affiliate"] or sig["promotion"]
    m2_status = {c["id"]: c for c in (m2_checklist or [])}
    no_risk = next((m2_status[i] for i in ("M2-05", "M2-03") if m2_status.get(i, {}).get("status") == NIESPELNIONY), None)
    basis_ad = "MiFID II, art. 24 ust. 3: komunikat marketingowy musi być rozpoznawalny jako taki; dotyczy też reklamy przez podmioty trzecie"
    items = [
        _item("M1-01", "Materiał wymienia firmę inwestycyjną", SPELNIONY if firms else NIESPELNIONY,
              "Wymieniono: " + ", ".join(firm_names) if firms else "Nie wymieniono firmy z rejestru ani z listy ostrzeżeń.",
              "Rejestr podmiotów KNF / lista ostrzeżeń publicznych KNF", 0.0,
              _first(sents, [re.escape(f["matched"]) for f in firms]) if firms else None, text),
        _item("M1-02", "Publikuje podmiot trzeci (nie sama firma)", SPELNIONY if third_party else NIE_DOTYCZY,
              f"Autor: {author or 'nieznany'}.", "Zakres modułu 1 (opis zadania UKNF)", 0.0, None, text),
        _item("M1-03", "Promocja z linkiem/kodem afiliacyjnym lub wezwaniem do otwarcia konta",
              NIESPELNIONY if promo else SPELNIONY,
              "Wykryto zachętę do założenia konta lub link partnerski." if promo else "Brak zachęty sprzedażowej.",
              "Sygnał współpracy reklamowej firma–reklamujący", 0.35, promo, text),
        _item("M1-04", "Współpraca oznaczona jako reklama",
              NIE_DOTYCZY if not promo else (SPELNIONY if sig["disclosure"] else NIESPELNIONY),
              "Brak promocji, oznaczenie nie jest wymagane." if not promo else
              ("Oznaczono współpracę." if sig["disclosure"] else "Promocja bez oznaczenia reklamy lub współpracy."),
              basis_ad, 0.3, sig["disclosure"], text),
        _item("M1-05", "Reklamowany podmiot jest na liście ostrzeżeń KNF",
              NIESPELNIONY if entities["warnings"] and promo else SPELNIONY,
              "; ".join(f"{w['name']}: {w['reason']}" for w in entities["warnings"]) or "Brak podmiotów z listy ostrzeżeń.",
              "Lista ostrzeżeń publicznych KNF", 0.30,
              _first(sents, [re.escape(w["matched"]) for w in entities["warnings"]]) if entities["warnings"] else None, text),
        _item("M1-06", "Obietnica zysku z rzetelnym ostrzeżeniem o ryzyku",
              NIESPELNIONY if promo and no_risk else (SPELNIONY if promo else NIE_DOTYCZY),
              (no_risk["reason"] if promo and no_risk else "Bez zastrzeżeń co do informacji o ryzyku.") if promo
              else "Brak promocji.",
              "Rozporządzenie 2017/565, art. 44 ust. 2 lit. b; MiFID II art. 24 ust. 3", 0.35,
              no_risk.get("quote") if no_risk else None, text),
    ]
    finance = sig.get("finance")
    relevant = third_party and (bool(firms) or bool(promo and finance))
    score = sum(i["weight"] for i in items if i["status"] == NIESPELNIONY) if relevant else 0.0
    return {"module": "M1", "relevant": relevant, "score": round(min(score, 1.0), 3), "checklist": items}


def evaluate_m3(text: str, entities: dict) -> dict:
    """Frazy wskazujące na faktyczne doradztwo inwestycyjne bez zezwolenia KNF."""
    rules = load_rules("m3_shadow_advisory.yaml")
    sents = sentences(text)
    items, score, paid = [], 0.0, False
    exempt = [re.compile(fold(p), re.IGNORECASE) for p in rules["exemptions"]]
    for n, ph in enumerate(rules["phrases"], start=1):
        hit = _first_unmasked(sents, ph["pattern"], exempt)
        if hit:
            score += float(ph["weight"])
            paid = paid or bool(ph.get("paid"))
        items.append(_item(f"M3-{n:02d}", ph["label"], NIESPELNIONY if hit else SPELNIONY,
                           "Fraza wskazuje na świadczenie usługi doradczej." if hit else "Nie wykryto.",
                           rules["basis"], float(ph["weight"]), hit, text))
    disclaimer = _first(sents, rules["exemptions"])
    if disclaimer and score and not paid:  # płatna usługa z zastrzeżeniem „to nie porada” nadal jest usługą
        score *= 0.7
    declared = _first(sents, rules.get("declared_authorisation", []))
    if declared and score:
        score *= float(rules.get("declared_factor", 0.4))
        items.append(_item("M3-92", "Zezwolenie KNF zadeklarowane w treści", SPELNIONY,
                           "Materiał deklaruje zezwolenie KNF; wynik obniżony, deklarację trzeba sprawdzić w rejestrze.",
                           "Rejestr podmiotów KNF", 0.0, declared, text))
    authorised = bool(entities["register"])
    items.append(_item("M3-90", "Podmiot ma zezwolenie KNF (rejestr)", SPELNIONY if authorised else NIESPELNIONY,
                       "Podmiot w rejestrze: " + entities["register"][0]["name"] if authorised else "Podmiotu nie ma w rejestrze firm inwestycyjnych.",
                       "Rejestr podmiotów KNF", 0.0, None, text))
    if disclaimer:
        items.append(_item("M3-91", "Zastrzeżenie „to nie porada”", SPELNIONY,
                           "Jest zastrzeżenie, ale nie wyłącza oceny: liczy się faktyczny charakter usługi "
                       + ("(usługa jest płatna, więc wynik nie jest obniżony)." if paid else "(wynik obniżony o 30%)."),
                           rules["basis"], 0.0, disclaimer, text))
    if authorised:
        score = 0.0
    return {"module": "M3", "relevant": score > 0, "score": round(min(score, 1.0), 3), "checklist": items}


_PROMO = re.compile(fold(
    r"(?<!nie\s)\b(otwórz|załóż|zarejestruj|dołącz|inwestuj|kup|zarabiaj|pomnóż|handluj|zacznij|sprawdź|polecam|oferta|promocj\w*|bonus|reklama|materiał\s+(marketingowy|sponsorowany)|zapisz\s+się|zapisy|nabądź|subskrypcj\w*|emisj\w*)\b"),
    re.IGNORECASE,
)


def _any(patterns: list[str], folded: str) -> bool:
    return any(re.search(fold(p), folded, re.IGNORECASE) for p in patterns)


def _deposit_out_of_scope(text: str) -> Optional[str]:
    """Lokata z gwarancją BFG bez wzmianki o instrumentach finansowych jest poza zakresem M2 (zakres w YAML)."""
    scope = load_rules("m2_informacja_o_ryzyku.yaml").get("scope") or {}
    folded = fold(text)
    if (_any(scope.get("deposit", []), folded) and _any(scope.get("deposit_guarantee", []), folded)
            and not _any(scope.get("instrument", []), folded)):
        return scope.get("not_deposit_note", "Produkt depozytowy poza zakresem modułu.")
    return None


def _m2_with_relevance(text: str, entities: dict) -> dict:
    """M2 ocenia tylko materiały promocyjne: wezwanie do działania albo wskazanie firmy inwestycyjnej."""
    result = m2.evaluate(text)
    deposit_note = _deposit_out_of_scope(text)
    if deposit_note:
        return {**result, "relevant": False, "score": 0.0, "note": deposit_note}
    promotional = bool(_PROMO.search(fold(text))) or bool(entities["register"] or entities["warnings"])
    if not promotional:
        return {**result, "relevant": False, "score": 0.0, "note": "Materiał nie ma cech promocji usług inwestycyjnych."}
    checklist, model = llm.review(text, result["checklist"])
    applicable = [c for c in checklist if c["status"] != NIE_DOTYCZY]
    total = sum(c["weight"] for c in applicable)
    failed = sum(c["weight"] for c in applicable if c["status"] == NIESPELNIONY)
    score = round(failed / total, 3) if total else 0.0
    critical = _critical_ids()
    if any(c["id"] in critical and c["status"] == NIESPELNIONY for c in applicable):
        score = max(score, M2_CRITICAL_FLOOR)
    return {**result, "checklist": checklist, "score": score, "llm": model, "relevant": True}


def _critical_ids() -> set[str]:
    return {r["id"] for r in load_rules("m2_informacja_o_ryzyku.yaml")["requirements"] if r.get("critical")}


def url_host(url: str) -> str:
    """Host z adresu http(s) przez parser URL (odporny na ?, #, dane logowania i port); inaczej pusty."""
    try:
        parts = urlsplit(url or "")
    except ValueError:
        return ""
    return (parts.hostname or "").lower() if parts.scheme in ("http", "https") else ""


def _official_source(url: str) -> Optional[str]:
    scope = load_rules("m2_informacja_o_ryzyku.yaml").get("scope") or {}
    host = url_host(url)
    if host and any(host == d or host.endswith("." + d) for d in scope.get("official_domains", [])):
        return scope.get("official_note", "Źródło urzędowe.")
    return None


def _is_listing(text: str, entities: dict) -> bool:
    """Zestawienie wielu podmiotów (artykuł, lista) bez własnej zachęty sprzedażowej (link lub kod partnerski).

    Reklama, która dopisze sześć nazw z listy, nadal ma link albo kod polecający, więc nie ucieknie z oceny.
    """
    scope = load_rules("m2_informacja_o_ryzyku.yaml").get("scope") or {}
    names = {e["name"] for e in entities["register"] + entities["warnings"]}
    if len(names) < int(scope.get("listing_min_entities", 6)):
        return False
    affiliate = load_rules("m1_podmioty_trzecie.yaml")["signals"]["affiliate"]
    return not _any(affiliate, fold(text))


def _not_applicable(result: dict, note: str) -> dict:
    return {**result, "relevant": False, "score": 0.0, "note": note}


def analyze(text: str, author: str = "", url: str = "") -> dict:
    """Agregator: uruchamia M1, M2, M3 i wybiera moduł wiodący (najwyższy istotny wynik)."""
    entities = find_entities(text + " " + author)
    listing = _is_listing(text, entities)
    if listing:  # zestawienie wielu podmiotów: nazwy nie są sygnałem reklamy jednego z nich
        entities = {"register": [], "warnings": []}
    m2_result = _m2_with_relevance(text, entities)
    results = {
        "M1": evaluate_m1(text, author, url, entities, m2_result["checklist"]),
        "M2": m2_result,
        "M3": evaluate_m3(text, entities),
    }
    if listing:
        note = "Zestawienie wielu podmiotów z rejestru lub listy ostrzeżeń (artykuł, lista), nie reklama jednego z nich."
        results = {k: _not_applicable(v, note) for k, v in results.items()}
    official = _official_source(url)
    if official:
        results = {k: _not_applicable(v, official) for k, v in results.items()}
    relevant = {k: v for k, v in results.items() if v["relevant"]} or {"M2": results["M2"]}
    lead = max(relevant, key=lambda k: relevant[k]["score"])
    entity = None
    if entities["warnings"]:
        hit = entities["warnings"][0]
        entity = {"name": hit["name"], "in_register": False, "on_warning_list": True,
                  "source": "KNF" if hit.get("source") == "KNF" else "demo", "reason": hit.get("reason", ""),
                  "source_date": load_registry().get("_knf_pobrano") if hit.get("source") == "KNF" else None}
    elif entities["register"]:
        entity = {"name": entities["register"][0]["name"], "in_register": True, "on_warning_list": False}
    checklist = results[lead]["checklist"]
    if not results[lead]["relevant"]:
        note = results[lead].get("note") or "Materiał nie ma cech promocji usług inwestycyjnych."
        checklist = [{**c, "status": NIE_DOTYCZY, "reason": note, "quote": None} for c in checklist]
    return {
        "module": lead,
        "score": results[lead]["score"],
        "entity": entity,
        "proportion": results["M2"]["proportion"],
        "llm": results["M2"].get("llm"),
        "checklist": checklist,
        "modules": {k: {"score": v["score"], "relevant": v["relevant"], "checklist": v["checklist"]} for k, v in results.items()},
    }
