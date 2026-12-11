"""Kalibracja progu: macierz pomyłek, precyzja i pełność na zbiorze etykietowanym."""
from __future__ import annotations


def risk_level(score: float, threshold: float) -> str:
    if score >= threshold:
        return "wysokie"
    if score >= threshold / 2:
        return "średnie"
    return "niskie"


def confusion(pairs: list[tuple[float, bool]], threshold: float) -> dict:
    tp = sum(1 for s, y in pairs if s >= threshold and y)
    fp = sum(1 for s, y in pairs if s >= threshold and not y)
    fn = sum(1 for s, y in pairs if s < threshold and y)
    tn = sum(1 for s, y in pairs if s < threshold and not y)
    precision = round(tp / (tp + fp), 3) if tp + fp else 1.0
    recall = round(tp / (tp + fn), 3) if tp + fn else 1.0
    return {"threshold": round(threshold, 2), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": precision, "recall": recall}


def report(pairs: list[tuple[float, bool]], threshold: float) -> dict:
    curve = [confusion(pairs, t / 20) for t in range(1, 20)]
    return {**confusion(pairs, threshold), "n": len(pairs), "curve": curve}
