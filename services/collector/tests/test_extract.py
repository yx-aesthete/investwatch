"""Ekstrakcja metadanych: data publikacji i sygnały social z zapisanych postów."""
from extract import extract, parse_published

POST = """<html><head>
<meta property="og:site_name" content="Instagram">
<meta property="article:published_time" content="2026-10-03T18:20:00+01:00">
<style>body{color:#ffffff}</style>
<script type="application/ld+json">{"@type":"SocialMediaPosting","author":{"name":"@grubyportfel"}}</script>
</head><body><p>Zysk 5% tygodniowo! #inwestycje #ZłotyKapitał #ad</p>
<a href="https://example.test/rejestracja?ref=GRUBY">link</a> <a href="/lokalny">x</a>
<script>var c = "#nietag";</script></body></html>"""


def test_published_from_meta():
    doc = extract(POST, "https://www.instagram.com/p/abc")
    assert doc["published_at"].startswith("2026-10-03T18:20")
    assert doc["source"] == "instagram"
    assert doc["author"] == "@grubyportfel"


def test_published_from_jsonld_and_time_tag():
    html = '<script type="application/ld+json">{"datePublished":"2026-09-15"}</script>'
    assert extract(html, "http://x")["published_at"].startswith("2026-09-15")
    html = '<body><article><time datetime="2026-11-01T10:00:00Z">1 lis</time></article></body>'
    assert extract(html, "http://x")["published_at"].startswith("2026-11-01T10:00")
    html = '<body><aside>Webinar <time datetime="2026-10-20">20.10</time></aside></body>'
    assert extract(html, "http://x")["published_at"] is None


def test_published_rejects_garbage_and_future():
    assert parse_published("wczoraj") is None
    assert parse_published("2099-01-01T00:00:00Z") is None
    assert extract("<p>bez daty</p>", "http://x")["published_at"] is None


def test_social_signals_hashtags_and_affiliate():
    sig = extract(POST, "https://www.instagram.com/p/abc")["signals"]
    assert sig["hashtags"] == ["ad", "inwestycje", "złotykapitał"]
    assert sig["affiliate_links"] == ["https://example.test/rejestracja?ref=GRUBY"]
    assert "ffffff" not in sig["hashtags"] and "nietag" not in sig["hashtags"]


def test_sciana_logowania_platformy_nie_jest_analizowana():
    from extract import platform_wall
    wall = ("<html><body><h1>TikTok - Make Your Day</h1><p>Otwórz aplikację</p><p>Obejrzyj ten film na TikToku</p>"
            "<p>Nie teraz</p></body></html>")
    assert "niedostępna bez logowania" in platform_wall(wall, "https://www.tiktok.com/@ktos/video/1")
    assert platform_wall("<html><body></body></html>", "https://www.instagram.com/p/abc/")


def test_prawdziwy_post_i_strony_spoza_platform_przechodza():
    from extract import platform_wall
    post = "<html><body><article>" + "Od roku inwestuję na platformie i zarabiam. " * 60 + "</article></body></html>"
    assert platform_wall(post, "https://www.facebook.com/ktos/posts/1") is None
    assert platform_wall("<p>Zaloguj się</p>", "http://samples/fb-kasia.html") is None


def test_youtube_opis_kanal_i_data_z_danych_strony():
    from extract import youtube_details
    page = ('<html><script>var ytInitialPlayerResponse = {"videoDetails":{"title":"Jak zarobić 10k",'
            '"shortDescription":"Mój broker: https://broker.example/?ref=ola \\nZysk 20% miesięcznie!",'
            '"author":"Ola Inwestuje"},"microformat":{"playerMicroformatRenderer":{"publishDate":"2026-10-01T10:00:00+02:00"}}};'
            '</script></html>')
    video = youtube_details(page, "https://www.youtube.com/watch?v=abc")
    assert video["channel"] == "Ola Inwestuje" and "ref=ola" in video["description"]
    assert video["published_at"].startswith("2026-10-01")
    assert youtube_details(page, "https://example.com/watch") is None


def test_linki_wlasnej_domeny_nie_sa_partnerskie():
    from extract import extract
    page = ('<html><body><a href="https://www.youtube.com/about?utm_source=ythp">O nas</a>'
            '<a href="https://broker.example/open?ref=ola">Konto</a></body></html>')
    links = extract(page, "https://www.youtube.com/watch?v=abc")["signals"]["affiliate_links"]
    assert links == ["https://broker.example/open?ref=ola"]


def test_youtube_bierze_tytul_z_odtwarzacza_a_nie_pierwszy_w_stronie():
    from extract import youtube_details
    page = ('<script>ytcfg.set({"title":"YouTube"});</script><script>var ytInitialPlayerResponse = '
            '{"videoDetails":{"title":"Właściwy film","shortDescription":"Opis","author":"Kanał"}};</script>'
            '<script>var ytInitialPlayerResponse = {zepsute</script>')
    assert youtube_details(page, "https://youtube.com/watch?v=1")["title"] == "Właściwy film"
    assert youtube_details("<script>var ytInitialPlayerResponse = {zepsute</script>", "https://youtube.com/w") is None


def test_host_odporny_na_zapytanie_fragment_i_login():
    from extract import url_host
    assert url_host("https://evil.com?a=.tiktok.com") == "evil.com"
    assert url_host("https://tiktok.com:x@evil.com/") == "evil.com"
