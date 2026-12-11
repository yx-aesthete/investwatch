"""Wykrywanie kampanii: ten sam scenariusz reklamowy u wielu autorów (ADR-006).

Dwa materiały łączy krawędź, gdy:
  * mają wspólny link partnerski (ta sama ścieżka afiliacyjna), albo
  * ich treść pokrywa się w zbiorze n-gramów słów (Jaccard >= JACCARD_MIN), albo
  * wskazują ten sam podmiot i pokrywają się choć częściowo (Jaccard >= JACCARD_ENTITY_MIN).
Kampania to spójna składowa grafu z co najmniej dwoma różnymi autorami.
Wspólne frazy są wycinane z oryginalnego tekstu pierwszego materiału, więc każdy cytat da się odnaleźć w źródle.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Iterable

SHINGLE = 4                 # długość n-gramu słów
JACCARD_MIN = 0.30          # pokrycie treści, które samo wystarcza
JACCARD_ENTITY_MIN = 0.12   # pokrycie wystarczające przy tym samym podmiocie
PHRASE_MIN_WORDS = 5        # najkrótsza fraza pokazywana jako wspólna
MAX_PHRASES = 3
COMMON_SHINGLE_MAX = 50    # n-gram w większej liczbie materiałów pomijamy przy szukaniu par

_WORD = re.compile(r"\w+", re.UNICODE)


def _fold(word: str) -> str:
    base = unicodedata.normalize("NFKD", word.lower())
    return "".join(ch for ch in base if not unicodedata.combining(ch)).replace("ł", "l")


def _tokens(text: str) -> list[tuple[str, int, int]]:
    """Słowa znormalizowane z pozycją w oryginale (do wycinania cytatów)."""
    return [(_fold(m.group()), m.start(), m.end()) for m in _WORD.finditer(text or "")]


def _shingles(words: list[str]) -> set[tuple[str, ...]]:
    return {tuple(words[i:i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / (len(a) + len(b) - inter)


def _entity_key(rec: dict) -> str:
    ent = rec.get("entity") or {}
    return _fold(ent.get("name") or "").strip()


def _affiliate(rec: dict) -> set[str]:
    links = ((rec.get("signals") or {}).get("affiliate_links")) or []
    # Kod polecający (ref=kasia) różni się u każdego autora; wspólny jest adres docelowy bez parametrów.
    # Wymagamy hosta i ścieżki: sama domena brokera albo pusty link nie łączą autorów.
    out = set()
    for link in links:
        if not isinstance(link, str):
            continue
        key = re.sub(r"^https?://(www\.)?", "", link.strip().lower()).split("?", 1)[0].split("#", 1)[0].rstrip("/")
        host, _, path = key.partition("/")
        if "." in host and path:
            out.add(key)
    return out


def _author_key(rec: dict) -> str:
    author = (rec.get("author") or "").strip().lower().lstrip("@")
    if author:
        return author
    host = re.sub(r"^\w+://", "", rec.get("url") or "").split("/", 1)[0]
    return host or f"(nieznany, materiał {rec.get('id')})"


class _UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a: int, b: int) -> None:
        self.parent[self.find(a)] = self.find(b)


def _shared_phrases(members: list[dict], prepared: list[dict]) -> list[str]:
    """Najdłuższe ciągi słów obecne w co najmniej dwóch materiałach kampanii, cytowane z oryginału."""
    counts: Counter = Counter()
    for p in prepared:
        counts.update(p["shingles"])
    common = {s for s, c in counts.items() if c >= 2}
    if not common:
        return []
    first = max(prepared, key=lambda p: len(p["shingles"] & common))
    words, toks, text = first["words"], first["tokens"], first["text"]
    covered = [False] * len(words)
    for i in range(len(words) - SHINGLE + 1):
        if tuple(words[i:i + SHINGLE]) in common:
            for j in range(i, i + SHINGLE):
                covered[j] = True
    runs, start = [], None
    for i, flag in enumerate(covered + [False]):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            if i - start >= PHRASE_MIN_WORDS:
                runs.append((start, i - 1))
            start = None
    runs.sort(key=lambda r: r[1] - r[0], reverse=True)
    phrases: list[str] = []
    for a, b in runs:
        phrase = text[toks[a][1]:toks[b][2]]
        key = _fold(phrase)
        if not any(key in _fold(p) for p in phrases):  # tytuł często powtarza początek treści
            phrases.append(phrase)
        if len(phrases) == MAX_PHRASES:
            break
    return phrases


def _reasons(members: list[dict], prepared: list[dict]) -> list[str]:
    out = []
    links = [p["affiliate"] for p in prepared]
    shared_links = set.intersection(*links) if all(links) else set()
    if not shared_links:
        counts = Counter(l for ls in links for l in ls)
        shared_links = {l for l, c in counts.items() if c >= 2}
    if shared_links:
        out.append("wspólny link partnerski: " + ", ".join(sorted(shared_links)[:2]))
    entities = {p["entity"] for p in prepared}
    if len(entities) == 1 and all(entities):
        name = next(m["entity"]["name"] for m in members if m.get("entity"))
        out.append(f"ten sam podmiot: {name}")
    if any(p["shingles"] for p in prepared):
        best = max((_jaccard(a["shingles"], b["shingles"]) for i, a in enumerate(prepared)
                    for b in prepared[i + 1:]), default=0.0)
        if best >= JACCARD_ENTITY_MIN:
            out.append(f"pokrycie treści do {round(best * 100)}%")
    return out


def _candidate_pairs(prepared: list[dict]) -> set[tuple[int, int]]:
    """Pary z choć jednym wspólnym n-gramem lub linkiem (odwrócony indeks zamiast porównania wszystkich par)."""
    index: dict = {}
    for i, p in enumerate(prepared):
        for key in p["shingles"] | {("link", l) for l in p["affiliate"]}:
            index.setdefault(key, []).append(i)
    pairs: set[tuple[int, int]] = set()
    for ids in index.values():
        if key[0] != "link" and len(ids) > COMMON_SHINGLE_MAX:  # formułka obecna wszędzie nie świadczy o kampanii
            continue
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                pairs.add((ids[x], ids[y]))
    return pairs


def find_campaigns(records: Iterable[dict], min_authors: int = 2) -> list[dict]:
    """Grupuje materiały w kampanie. Rekord: id, url, author, source, text, entity, signals, score, seen_at."""
    recs = [r for r in records if (r.get("text") or "").strip()]
    prepared = []
    for r in recs:
        toks = _tokens(r["text"])
        words = [t[0] for t in toks]
        prepared.append({"text": r["text"], "tokens": toks, "words": words, "shingles": _shingles(words),
                         "entity": _entity_key(r), "affiliate": _affiliate(r)})
    uf = _UnionFind(len(recs))
    for i, j in _candidate_pairs(prepared):
        a, b = prepared[i], prepared[j]
        jac = _jaccard(a["shingles"], b["shingles"])
        same_entity = a["entity"] and a["entity"] == b["entity"]
        if (a["affiliate"] & b["affiliate"]) or jac >= JACCARD_MIN or (same_entity and jac >= JACCARD_ENTITY_MIN):
            uf.union(i, j)
    groups: dict[int, list[int]] = {}
    for i in range(len(recs)):
        groups.setdefault(uf.find(i), []).append(i)
    out = []
    for idx in groups.values():
        members = [recs[i] for i in idx]
        authors = sorted({_author_key(m) for m in members})
        if len(authors) < min_authors:
            continue
        prep = [prepared[i] for i in idx]
        seen = sorted(str(m["seen_at"]) for m in members if m.get("seen_at")) or [""]
        out.append({
            "size": len(members),
            "authors": authors,
            "sources": sorted({m.get("source") or "www" for m in members}),
            "entity": next((m["entity"] for m in members if m.get("entity")), None),
            "max_score": max(float(m.get("score") or 0) for m in members),
            "first_seen": seen[0] or None,
            "last_seen": seen[-1] or None,
            "reasons": _reasons(members, prep),
            "shared_phrases": _shared_phrases(members, prep),
            "records": [{"id": m["id"], "author": m.get("author") or "", "source": m.get("source") or "www",
                         "title": m.get("title") or "", "score": float(m.get("score") or 0)}
                        for m in sorted(members, key=lambda m: str(m.get("seen_at") or ""))],
        })
    out.sort(key=lambda c: (len(c["authors"]), c["max_score"]), reverse=True)
    return [{"id": n + 1, **c} for n, c in enumerate(out)]


NEAR_DUPLICATE_MIN = 0.80   # podobieństwo Jaccarda 4-gramów słów, od którego materiał jest prawie duplikatem


def near_duplicate(text: str, candidates: Iterable[dict], threshold: float = NEAR_DUPLICATE_MIN) -> dict | None:
    """Najbardziej podobny wcześniejszy materiał (id, similarity), gdy podobieństwo Jaccarda >= progu; inaczej None."""
    mine = _shingles([t[0] for t in _tokens(text)])
    if not mine:
        return None
    best: dict | None = None
    for cand in candidates:
        sim = _jaccard(mine, _shingles([t[0] for t in _tokens(cand.get("text") or "")]))
        if sim >= threshold and (best is None or sim > best["similarity"]):
            best = {"id": cand["id"], "similarity": round(sim, 3)}
    return best
