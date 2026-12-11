"""Import listy ostrzeżeń publicznych KNF do formatu rejestru analizatora.

Pobiera stronę https://www.knf.gov.pl/dla_konsumenta/ostrzezenia_publiczne (albo czyta zapisany plik HTML),
wyciąga z tabel nazwy podmiotów, numery KRS/NIP/REGON, domeny platform i informacje o zawiadomieniu,
i zapisuje `services/analyzer/data/rejestr_knf.json`. Analizator łączy ten plik z danymi demonstracyjnymi.

Użycie: python3 scripts/knf_lista_ostrzezen.py [--plik zapisana_strona.html] [--wyjscie ścieżka.json]
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://www.knf.gov.pl/dla_konsumenta/ostrzezenia_publiczne"
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "services" / "analyzer" / "data" / "rejestr_knf.json"
USER_AGENT = "Mozilla/5.0 (compatible; InvestWatch-prototyp)"
MIN_NAME = 6            # krótsze nazwy dają fałszywe dopasowania
MAX_REASON = 300
MAX_BYTES = 20 * 1024 * 1024  # strona ma ok. 1 MB
MIN_KEEP = 0.7               # nowy import musi mieć co najmniej 70% pozycji poprzedniego

_TABLE = re.compile(r'<table class="warning-list-table.*?</table>', re.S)
_ROW = re.compile(r"<tr><td>.*?</tr>", re.S)
_CELL = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
_ENUM = re.compile(r"(?:^|\s)\d{1,2}[.)]\s+(?=\S)")
_DOMAIN = re.compile(r"\b(?:https?://)?(?:www\.)?((?:[a-z0-9-]+\.)+[a-z]{2,})(?:/[^\s,;)]*)?", re.I)
_QUOTED = re.compile(r"[„\"“]([^”\"“]{%d,80})[”\"“]" % MIN_NAME)
_CUT = re.compile(r",|\s+z\s+siedzibą|\s+prowadząc\w*|\s+administrator\w*|\s+\(|\s+[–-]\s+|\s+działając\w*|\s+oferując\w*"
                  r"|\s+działalnoś\w*|\s+posługując\w*|\s+wykorzystując\w*|\s+z\s+wykorzystaniem|\s+przy\s+użyciu"
                  r"|\s+za\s+pośrednictwem|\s+poprzez|\s+oraz\s", re.I)
_PREFIX = re.compile(r"^(\d{1,3}\)\s*|\{\d+\}\s*)+")
MAX_CORE_WORDS = 6
_LEGAL = re.compile(r"\s+(sp\.\s*z\s*o\.\s*o\.?|spółka\s+z\s+ograniczoną\s+odpowiedzialnością|s\.\s*a\.?|sp\.\s*k\.?|sp\.\s*j\.?|ltd\.?|llc|limited|inc\.?|gmbh|s\.r\.o\.?|plc|corp\.?|w\s+likwidacji)\s*$", re.I)
_SKIP_DOMAINS = {"knf.gov.pl", "gov.pl"}
# Osoby zanonimizowane („Anna J”) i zwykłe słowa dopasowałyby się do przypadkowych tekstów.
_PERSON_INITIAL = re.compile(r"^\S+\s+\S\.?$|^(nie(zidentyfikowan|ustalon)\w*|nieznan\w*)\s+osob", re.I)
_STOPWORDS = {"council", "handel", "imperium", "platforma", "podmiot", "supreme", "treasurer", "universe",
              "prometheus", "finance-invest"}
_URL_NAME = re.compile(r"^(?:https?://)?(?:www\.)?([^/\s]+)/?$", re.I)


# Nazwy złożone wyłącznie z ogólnych słów („Klub Inwestorów”) pojawiają się w zwykłych tekstach.
_GENERIC = {"klub", "inwestorów", "inwestora", "inwestor", "inwestycje", "inwestycji", "inwestycyjny", "inwestycyjna",
            "finanse", "finansowy", "finansowa", "finansowe", "kapitał", "grupa", "fundusz", "polska", "polski",
            "invest", "investment", "investments", "capital", "group", "finance", "financial", "trade", "trading",
            "market", "markets", "global", "international", "consulting", "doradztwo", "usługi", "biuro", "centrum",
            "bank", "broker", "forex", "crypto", "platforma", "akademia", "system", "systems", "solutions"}


def _usable(name: str) -> bool:
    words = [w.strip(".,-„”\"").lower() for w in name.split()]
    generic = all(w in _GENERIC for w in words if w)
    return (len(name) >= MIN_NAME and not _PERSON_INITIAL.match(name) and name.lower() not in _STOPWORDS
            and not generic)


def _text(cell: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", cell))).strip()


def _split_entities(cell: str) -> list[str]:
    parts = [p.strip() for p in _ENUM.split(" " + cell) if p.strip()]
    return parts or [cell]


def _core_name(part: str) -> str:
    name = _CUT.split(_PREFIX.sub("", part), 1)[0].strip(" .„”\"“")
    previous = None
    while previous != name:
        previous, name = name, _LEGAL.sub("", name).strip(" .,")
    return name


def _aliases(part: str, core: str) -> list[str]:
    found = {m.strip() for m in _QUOTED.findall(part)}
    found |= {d.lower() for d in _DOMAIN.findall(part) if d.lower() not in _SKIP_DOMAINS and "." in d}
    found.discard(core)
    return sorted(a for a in found if len(a) >= MIN_NAME)


def parse(page: str) -> list[dict]:
    entries: dict[str, dict] = {}
    for table in _TABLE.findall(page):
        for row in _ROW.findall(table):
            cells = [_text(c) for c in _CELL.findall(row)]
            if len(cells) < 6:
                continue
            _lp, names, ids, prosecutor, _rulings, info = cells[:6]
            for part in _split_entities(names):
                core = _core_name(part)
                url = _URL_NAME.match(core)
                if url and "." in url.group(1):
                    core = url.group(1).lower()
                aliases = [a for a in _aliases(part, core) if _usable(a)]
                if not _usable(core) and not aliases:
                    continue
                long_core = len(core.split()) > MAX_CORE_WORDS or core.lower().startswith(("platforma", "działalność", "podmiot", "strona", "serwis"))
                if long_core and aliases:
                    name = aliases[0]
                elif _usable(core) and not long_core:
                    name = core
                elif aliases:
                    name = aliases[0]
                else:
                    continue
                entry = entries.setdefault(name.lower(), {"name": name, "aliases": [], "reason": "", "ids": "",
                                                          "prosecutor": ""})
                entry["aliases"] = sorted(set(entry["aliases"]) | {a for a in aliases if a != name})
                entry["reason"] = entry["reason"] or (info[:MAX_REASON] if info and info != "-" else
                                                     "zawiadomienie KNF o podejrzeniu przestępstwa")
                entry["ids"] = entry["ids"] or (ids if ids != "brak danych" else "")
                entry["prosecutor"] = entry["prosecutor"] or prosecutor
    return sorted(entries.values(), key=lambda e: e["name"].lower())


def _previous_count(path: Path) -> int:
    try:
        return len(json.loads(path.read_text(encoding="utf-8")).get("lista_ostrzezen", []))
    except (OSError, ValueError):
        return 0


def fetch() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:  # adres stały, publiczna strona KNF
        return resp.read(MAX_BYTES).decode("utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plik", type=Path, help="zapisana strona HTML zamiast pobierania")
    ap.add_argument("--wyjscie", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    page = args.plik.read_text(encoding="utf-8", errors="replace") if args.plik else fetch()
    entries = parse(page)
    previous = _previous_count(args.wyjscie)
    if len(entries) < 50 or len(entries) < MIN_KEEP * previous:  # układ strony się zmienił: nie przycinamy danych
        print(f"za mało pozycji ({len(entries)}, poprzednio {previous}), układ strony KNF mógł się zmienić; "
              "plik bez zmian", file=sys.stderr)
        return 1
    out = {
        "_opis": "Lista ostrzeżeń publicznych KNF (dane publiczne), zaimportowana skryptem scripts/knf_lista_ostrzezen.py.",
        "_zrodla": [URL],
        "_pobrano": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lista_ostrzezen": entries,
    }
    tmp = args.wyjscie.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, args.wyjscie)  # zapis atomowy: analizator nigdy nie widzi połowy pliku
    print(f"zapisano {len(entries)} podmiotów z listy ostrzeżeń KNF do {args.wyjscie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
