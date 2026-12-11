"""Ewaluacja offline na zbiorze etykietowanym: wynik dla każdej próbki, precyzja/pełność przy progu,
przegląd progów i raport Markdown.

Użycie: python eval_samples.py [próg] [uczacy|deweloperski|testowy|testowy3|testowy4|testowy5] [--raport ścieżka.md]
Protokół (ADR-005): „uczacy” (site/, 16) i „deweloperski” (site/holdout/, 63) służyły do strojenia
reguł; „testowy” (site/test2/) powstał na ślepo (autor nie znał reguł ani zbioru deweloperskiego),
a reguły zamrożono przed pierwszym pomiarem na nim: tylko on mierzy uogólnianie.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.modules import analyze
from app.preprocess import normalize, strip_html

SITE = Path(__file__).resolve().parent.parent / "samples" / "site"
SETS = {"uczacy": SITE, "deweloperski": SITE / "holdout", "testowy": SITE / "test2", "testowy3": SITE / "test3", "testowy4": SITE / "test4", "testowy5": SITE / "test5"}
SWEEP = [0.3, 0.4, 0.5, 0.6, 0.7]


def _author(page: str) -> str:
    marker = 'name="author" content="'
    return page.split(marker, 1)[1].split('"', 1)[0] if marker in page else ""


def score_set(folder: Path) -> list[dict]:
    labels = json.loads((folder / "labels.json").read_text(encoding="utf-8"))
    rows = []
    for url, lab in labels.items():
        page = (folder / url.rsplit("/", 1)[1]).read_text(encoding="utf-8")
        res = analyze(normalize(strip_html(page)), author=_author(page), url=url)
        rows.append({"file": url.rsplit("/", 1)[1], "score": res["score"], "module": res["module"], **lab})
    return rows


def metrics(rows: list[dict], threshold: float, subset=lambda r: True) -> dict:
    sel = [r for r in rows if subset(r)]
    tp = sum(r["score"] >= threshold and r["violation"] for r in sel)
    fp = sum(r["score"] >= threshold and not r["violation"] for r in sel)
    fn = sum(r["score"] < threshold and r["violation"] for r in sel)
    tn = len(sel) - tp - fp - fn
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"n": len(sel), "tp": tp, "fp": fp, "fn": fn, "tn": tn, "p": p, "r": r, "f1": f1}


def _line(name: str, m: dict) -> str:
    return (f"| {name} | {m['n']} | {m['tp']} | {m['fp']} | {m['fn']} | {m['tn']} "
            f"| {m['p']:.2f} | {m['r']:.2f} | {m['f1']:.2f} |")


BLIND = {"testowy", "testowy3", "testowy4", "testowy5"}  # ADR-005: na ślepym zbiorze tylko liczby, bez treści błędów


def report(name: str, rows: list[dict], threshold: float) -> str:
    head = "| zakres | n | TP | FP | FN | TN | precyzja | pełność | F1 |\n|---|---|---|---|---|---|---|---|---|"
    out = [f"## Zbiór {name}, próg {threshold}", "", head, _line("całość", metrics(rows, threshold))]
    for mod in ("M1", "M2", "M3"):
        out.append(_line(mod, metrics(rows, threshold, lambda r, m=mod: r["module"] == m)))
    if any("trudny" in r for r in rows):
        out.append(_line("trudne", metrics(rows, threshold, lambda r: r.get("trudny"))))
    out += ["", "Przegląd progów (całość):", "", head]
    out += [_line(f"próg {t}", metrics(rows, t)) for t in SWEEP]
    errors = [r for r in rows if (r["score"] >= threshold) != r["violation"]]
    if name in BLIND:
        return "\n".join(out + ["", f"Błędów przy progu {threshold}: {len(errors)} (zbiór ślepy, bez szczegółów)."]) + "\n"
    out += ["", f"Błędy przy progu {threshold} ({len(errors)}):", ""]
    for r in errors:
        kind = "FN (przeoczone)" if r["violation"] else "FP (fałszywy alarm)"
        why = f" — {r['uzasadnienie']}" if r.get("uzasadnienie") else ""
        out.append(f"- {kind} `{r['file']}` wynik {r['score']:.2f}, etykieta {r['module']}{why}")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("threshold", nargs="?", type=float, default=0.5)
    ap.add_argument("zbior", nargs="?", choices=list(SETS), default="uczacy")
    ap.add_argument("--raport", type=Path)
    args = ap.parse_args()
    rows = score_set(SETS[args.zbior])
    for r in ([] if args.zbior in BLIND else rows):
        ok = "OK " if (r["score"] >= args.threshold) == r["violation"] else "ŹLE"
        print(f"{ok} {r['score']:.2f} {r['module']} {'nar.' if r['violation'] else 'ok  '} {r['file']}")
    text = report(args.zbior, rows, args.threshold)
    print(text)
    if args.raport:
        args.raport.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
