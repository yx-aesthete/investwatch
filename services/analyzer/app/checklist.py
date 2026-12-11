"""Silnik listy kontrolnej: każdy wymóg -> werdykt, cytat z treści (sprawdzony), podstawa."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

import yaml

from .evidence import quote_in_text
from .preprocess import fold, sentences

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"

SPELNIONY = "spełniony"
NIESPELNIONY = "niespełniony"
NIE_DOTYCZY = "nie dotyczy"


@dataclass(frozen=True)
class Verdict:
    id: str
    name: str
    status: str
    reason: str
    basis: str
    weight: float
    quote: Optional[str] = None
    metrics: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def load_rules(name: str) -> dict:
    with open(RULES_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _compile(patterns: list[str]) -> list[re.Pattern]:
    """Wzorce kompilowane po zdjęciu diakrytyków; dopasowujemy do złożonego tekstu (fold)."""
    return [re.compile(fold(p), re.IGNORECASE) for p in patterns]


def _mask(sent: str, negations: list[re.Pattern]) -> str:
    """Wycina zaprzeczone wzmianki o ryzyku („bez ryzyka”), żeby nie liczyły się jako ostrzeżenie."""
    for pat in negations:
        sent = pat.sub(" ", sent)
    return sent


def _first_sentence_matching(
    sents: list[str], patterns: list[re.Pattern], negations: Optional[list[re.Pattern]] = None
) -> Optional[str]:
    for sent in sents:
        probe = _mask(fold(sent), negations) if negations else fold(sent)
        if any(p.search(probe) for p in patterns):
            return sent
    return None


def _sentences_matching(
    sents: list[str], patterns: list[re.Pattern], negations: Optional[list[re.Pattern]] = None
) -> list[str]:
    return [s for s in sents if any(p.search(_mask(fold(s), negations) if negations else fold(s)) for p in patterns)]


def _verified(quote: Optional[str], text: str) -> Optional[str]:
    """Cytat zostaje tylko, jeśli dosłownie występuje w treści."""
    if quote and quote_in_text(quote, text):
        return quote
    return None


def proportion(
    sents: list[str], gain: list[re.Pattern], risk: list[re.Pattern], negations: list[re.Pattern]
) -> dict:
    """Ile tekstu mówi o zysku, a ile o ryzyku (w znakach). Zdanie z oboma liczy się do ryzyka."""
    risk_sents = _sentences_matching(sents, risk, negations)
    gain_sents = [s for s in _sentences_matching(sents, gain) if s not in risk_sents]
    gain_chars = sum(len(s) for s in gain_sents)
    risk_chars = sum(len(s) for s in risk_sents)
    ratio = round(risk_chars / gain_chars, 2) if gain_chars else None
    return {
        "gain_chars": gain_chars,
        "risk_chars": risk_chars,
        "gain_sentences": len(gain_sents),
        "risk_sentences": len(risk_sents),
        "ratio": ratio,
        "top_gain": gain_sents[0] if gain_sents else None,
    }


def _evaluate(req: dict, text: str, sents: list[str], active: dict, negations: list, prop: dict) -> Verdict:
    base = dict(id=req["id"], name=req["name"], basis=req["basis"], weight=float(req["weight"]))
    cond = req.get("applies_if", "always")
    if cond != "always" and not active.get(cond):
        return Verdict(status=NIE_DOTYCZY, reason=f"Brak sygnału „{cond}” w treści.", **base)

    trigger_quote = _verified(active.get(cond), text) if cond != "always" else None

    if req.get("check") == "proportion":
        ratio = prop["ratio"] or 0.0
        ok = ratio >= float(req["min_ratio"])
        reason = (
            f"Tekst o ryzyku to {ratio:.0%} tekstu o zyskach (próg {float(req['min_ratio']):.0%})."
            + ("" if ok else " " + req["fail_reason"])
        )
        return Verdict(
            status=SPELNIONY if ok else NIESPELNIONY,
            reason=reason,
            quote=_verified(prop["top_gain"], text),
            metrics={k: prop[k] for k in ("gain_chars", "risk_chars", "ratio")},
            **base,
        )

    if "forbid" in req:
        hit = _first_sentence_matching(sents, _compile(req["forbid"]))
        if hit:
            return Verdict(status=NIESPELNIONY, reason=req["fail_reason"], quote=_verified(hit, text), **base)
        return Verdict(status=SPELNIONY, reason="Nie znaleziono zakazanych sformułowań.", **base)

    hit = _first_sentence_matching(sents, _compile(req["require"]), negations)
    if hit:
        return Verdict(status=SPELNIONY, reason="Znaleziono wymagany element.", quote=_verified(hit, text), **base)
    return Verdict(status=NIESPELNIONY, reason=req["fail_reason"], quote=trigger_quote, **base)


def evaluate(text: str, rules_file: str = "m2_informacja_o_ryzyku.yaml") -> dict:
    rules = load_rules(rules_file)
    sents = sentences(text)
    signals = {name: _compile(pats) for name, pats in rules.get("signals", {}).items()}
    active = {name: _first_sentence_matching(sents, pats) for name, pats in signals.items()}
    negations = signals.pop("risk_negated", [])
    active = {name: hit for name, hit in active.items() if name != "risk_negated"}
    prop = proportion(sents, signals.get("gain_claims", []), signals.get("risk_language", []), negations)

    verdicts = [_evaluate(r, text, sents, active, negations, prop) for r in rules["requirements"]]
    applicable = [v for v in verdicts if v.status != NIE_DOTYCZY]
    total = sum(v.weight for v in applicable)
    failed = sum(v.weight for v in applicable if v.status == NIESPELNIONY)
    score = round(failed / total, 3) if total else 0.0
    return {
        "module": rules["module"],
        "rules_version": rules["version"],
        "score": score,
        "proportion": {k: prop[k] for k in ("gain_chars", "risk_chars", "gain_sentences", "risk_sentences", "ratio")},
        "checklist": [v.to_dict() for v in verdicts],
    }
