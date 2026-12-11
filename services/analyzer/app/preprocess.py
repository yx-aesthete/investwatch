"""Preprocessing: HTML -> czysty tekst, normalizacja, zdania, odciski do deduplikacji."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from html.parser import HTMLParser

_SKIP_TAGS = {"script", "style", "noscript", "template", "svg"}
_BLOCK_TAGS = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "tr", "footer", "header"}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip_depth:
            self.parts.append(data)


def strip_html(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    return "".join(parser.parts)


def normalize(text: str) -> str:
    """NFKC, jednolite spacje i cudzysłowy; zachowuje podział na akapity."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("„", '"').replace("”", '"').replace("“", '"')
    text = text.replace("’", "'").replace(" ", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT_SPLIT.split(text) if s and s.strip()]


def content_hash(text: str) -> str:
    """Odcisk dokładny po normalizacji (deduplikacja identycznych treści)."""
    canon = re.sub(r"\W+", " ", text.lower()).strip()
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def shingles(text: str, size: int = 2) -> frozenset:
    """Zbiór par słów (shingli) do porównywania prawie identycznych treści."""
    words = re.findall(r"\w+", text.lower())
    if len(words) < size:
        return frozenset(words)
    return frozenset(" ".join(words[i : i + size]) for i in range(len(words) - size + 1))


def jaccard(a: frozenset, b: frozenset) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def is_near_duplicate(a: str, b: str, threshold: float = 0.8) -> bool:
    """Ta sama reklama przeklejona z drobną zmianą (np. kwota bonusu, emoji) to duplikat."""
    return jaccard(shingles(a), shingles(b)) >= threshold


_FOLD = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def fold(text: str) -> str:
    """Zdejmuje polskie znaki diakrytyczne (1:1, długość bez zmian), bo posty często piszą bez nich.

    Dopasowanie odbywa się na tekście złożonym, a cytat zawsze pochodzi z oryginału.
    """
    return text.translate(_FOLD)
