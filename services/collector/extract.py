"""Ekstrakcja HTML -> JSON: tytuł, autor, treść; parsery dla stron WWW i zapisanych postów social."""
from __future__ import annotations

import json
import html as html_lib
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlsplit


class _Meta(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.title = ""
        self.jsonld: list[str] = []
        self._in_title = False
        self._in_jsonld = False
        self._buf: list[str] = []
        self.times: list[str] = []
        self._article_depth = 0
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = a.get("property") or a.get("name")
            if key and a.get("content"):
                self.meta[key.lower()] = a["content"]
        elif tag == "title":
            self._in_title = True
        elif tag == "article":
            self._article_depth += 1
        elif tag == "time" and a.get("datetime"):
            # data publikacji, nie dowolna data ze strony (wydarzenie, komentarz)
            marked = "pubdate" in a or a.get("itemprop") in ("datePublished", "uploadDate")
            if marked or self._article_depth:
                self.times.append(a["datetime"])
        elif tag == "a" and (a.get("href") or "").startswith(("http://", "https://")):
            self.links.append(a["href"])
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld, self._buf = True, []

    def handle_endtag(self, tag):
        if tag == "article" and self._article_depth:
            self._article_depth -= 1
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append("".join(self._buf))

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._buf.append(data)


def _jsonld_author(blocks: list[str]) -> str:
    for raw in blocks:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            author = item.get("author") if isinstance(item, dict) else None
            if isinstance(author, dict) and author.get("name"):
                return author["name"]
            if isinstance(author, str):
                return author
    return ""


_DATE_META = ("article:published_time", "og:published_time", "datepublished", "date",
              "dc.date", "publish-date", "video:release_date")


def _jsonld_field(blocks: list[str], field: str) -> str:
    for raw in blocks:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and isinstance(item.get(field), str):
                return item[field]
    return ""


def parse_published(value: str) -> str | None:
    """Normalizuje datę publikacji do ISO 8601; nieczytelna lub z przyszłości → None."""
    if not value:
        return None
    raw = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        try:
            dt = datetime.fromtimestamp(int(raw), tz=timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt > datetime.now(timezone.utc):
        return None
    return dt.isoformat()


def published_at(meta: dict, jsonld: list[str], times: list[str]) -> str | None:
    candidates = [meta.get(k, "") for k in _DATE_META]
    candidates += [_jsonld_field(jsonld, "datePublished"), _jsonld_field(jsonld, "uploadDate")]
    candidates += times[:1]
    for c in candidates:
        parsed = parse_published(c)
        if parsed:
            return parsed
    return None


_HASHTAG = re.compile(r"(?<![\w&])#(\w{2,40})")


def _visible_text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html)
    return re.sub(r"<[^>]+>", " ", html)


def social_signals(text: str, links: list[str]) -> dict:
    """Sygnały typowe dla postów social: hasztagi, linki wychodzące (w tym partnerskie)."""
    tags = sorted({t.lower() for t in _HASHTAG.findall(text)})
    affiliate = [u for u in links if re.search(r"[?&](ref|aff|affiliate|utm_source|promo|code)=", u, re.I)]
    return {"hashtags": tags[:30], "links": links[:30], "affiliate_links": affiliate[:30]}


def detect_source(url: str, meta: dict) -> str:
    host = url_host(url)
    site = meta.get("og:site_name", "").lower()
    for name in ("facebook", "instagram", "tiktok", "youtube"):
        if name in host or name in site:
            return name
    return "www"


def url_host(url: str) -> str:
    """Host z adresu przez parser URL (odporny na ?, #, dane logowania i port), bez „www.”."""
    try:
        host = urlsplit(url if "://" in (url or "") else f"http://{url}").hostname or ""
    except ValueError:
        return ""
    return host.lower().removeprefix("www.")


def _on(host: str, domains: tuple[str, ...]) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


_host = url_host


def _external(links: list[str], page_url: str) -> list[str]:
    """Linki wychodzące: bez nawigacji własnej domeny strony (np. linki YouTube z utm_source w stopce)."""
    own = _host(page_url)
    if not own or "." not in own:
        return links
    return [l for l in links if not (_host(l) == own or _host(l).endswith("." + own))]


def extract(html: str, url: str) -> dict:
    """Zwraca obiekt JSON z metadanymi; treść czyści analyzer (preprocessing w jednym miejscu)."""
    parser = _Meta()
    parser.feed(html)
    meta = parser.meta
    author = (
        meta.get("author") or meta.get("article:author") or meta.get("og:author")
        or _jsonld_author(parser.jsonld) or meta.get("twitter:creator", "")
    )
    return {
        "url": url,
        "title": (meta.get("og:title") or parser.title).strip()[:300],
        "author": author.strip()[:300],
        "source": detect_source(url, meta),
        "description": meta.get("og:description", "")[:2000],
        "published_at": published_at(meta, parser.jsonld, parser.times),
        "signals": social_signals(_visible_text(html), _external(parser.links, url)),
        "html": html,
    }


# Platformy społecznościowe bez logowania często zwracają ścianę logowania albo zachętę do aplikacji
# zamiast posta. Takiej strony nie analizujemy: to nie jest treść reklamującego.
WALL_HOSTS = ("instagram.com", "tiktok.com", "facebook.com", "fb.com", "x.com", "twitter.com", "threads.net")
_WALL_MARKERS = re.compile(
    r"(zaloguj\s+się|log\s+in|sign\s+up\s+for|otwórz\s+aplikację|otwórz\s+tiktoka|open\s+app|obejrzyj\s+ten\s+film\s+na"
    r"|watch\s+this\s+video\s+on|see\s+more\s+on|w\s+pełni\s+korzystaj\s+z\s+aplikacji|create\s+new\s+account"
    r"|utwórz\s+nowe\s+konto)", re.I)
WALL_MAX_CHARS = 1500   # prawdziwy post z treścią i komentarzami jest dłuższy niż sama ściana


def platform_wall(html: str, url: str) -> str | None:
    """Powód, dla którego strona platformy nie zawiera treści posta (ściana logowania lub aplikacji); inaczej None."""
    text = " ".join(html_lib.unescape(_visible_text(html or "")).split())
    host = url_host(url)
    if not _on(host, WALL_HOSTS):
        return None
    body = text.strip()
    if len(body) < 200 or (len(body) < WALL_MAX_CHARS and _WALL_MARKERS.search(body)):
        return (f"{host}: treść posta niedostępna bez logowania (platforma zwróciła ścianę logowania lub aplikacji). "
                "Wklej treść albo transkrypt w panelu „Wklej treść lub transkrypt”.")
    return None


# YouTube: opis filmu (tam finfluencerzy dają linki i obietnice) i kanał są w danych strony, nie w widocznym tekście.
YOUTUBE_HOSTS = ("youtube.com", "youtu.be")
_YT_START = re.compile(r"ytInitialPlayerResponse\s*=\s*")


def _yt_player(html: str) -> dict:
    """Obiekt ytInitialPlayerResponse (tytuł, opis, kanał, data); pusty, gdy go nie ma albo jest uszkodzony."""
    match = _YT_START.search(html or "")
    if not match:
        return {}
    try:
        data, _end = json.JSONDecoder().raw_decode(html, match.end())
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def youtube_details(html: str, url: str) -> dict | None:
    """Tytuł, pełny opis, kanał i data filmu YouTube; None dla innych stron albo bez opisu."""
    if not _on(url_host(url), YOUTUBE_HOSTS):
        return None
    player = _yt_player(html)
    details = player.get("videoDetails") or {}
    micro = (player.get("microformat") or {}).get("playerMicroformatRenderer") or player.get("microformat") or {}
    description = details.get("shortDescription") or ""
    if not isinstance(description, str) or not description.strip():
        return None
    published = micro.get("publishDate") or micro.get("uploadDate") or ""
    return {"title": str(details.get("title") or ""), "description": description,
            "channel": str(details.get("author") or micro.get("ownerChannelName") or ""),
            "published_at": parse_published(published) if isinstance(published, str) else None}
