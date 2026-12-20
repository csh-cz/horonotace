"""Exercise the static bilingual guide, gallery and reference in Chromium."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class SiteHandler(SimpleHTTPRequestHandler):
    def log_request(self, code="-", size="-"):
        if code not in (200, 304):
            super().log_request(code, size)


def check_width(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url


def check_guide(page, base, lang):
    page.goto(base + "index.html?lang=" + lang)
    for layer in "ABCDE":
        page.locator(f'#layers [data-layer="{layer}"]').click()
        expect(page.locator('#layers [aria-pressed=true]')).to_have_attribute("data-layer", layer)
        link = urlsplit(page.locator("#sheet").get_attribute("href"))
        assert parse_qs(link.query)["lang"] == [lang]
        assert parse_qs(link.query)["example"] == ["italske-vezni"]
        if layer in "AB":
            assert link.path.endswith("editor.html")
            hand = "minutes" if lang == "en" else "minuty"
            expect(page.locator("#excerpt")).to_contain_text("h-barrel" if layer == "A" else "Ru=" + hand)
        else:
            assert link.path.endswith("gallery.html") and parse_qs(link.query)["layer"] == [layer]
            page.locator("#sheet img").evaluate("img => img.decode()")
        check_width(page)


def check_gallery(page, base, lang):
    page.goto(base + "gallery.html?lang=" + lang)
    sheets = page.locator("#sheets a")
    expect(sheets).to_have_count(12)
    page.locator("#prev").click()
    expect(sheets.last).to_have_attribute("aria-current", "true")
    page.locator("#next").click()
    expect(sheets.first).to_have_attribute("aria-current", "true")
    for sheet in sheets.all():
        sheet.scroll_into_view_if_needed()
        sheet.locator("img").evaluate("img => img.decode()")
        assert parse_qs(urlsplit(sheet.get_attribute("href")).query)["lang"] == [lang]
    sheets.nth(1).click()
    expect(page.locator("#tabs .on")).to_contain_text("D")
    expect(page.locator("#about")).not_to_be_empty()
    check_width(page)


def check_history(page, base, lang):
    # A fragment creates a second history entry within the same document.
    page.goto(base + "gallery.html?lang=" + lang)

    def view():
        return {
            "url": page.url,
            "lang": page.locator("html").get_attribute("lang"),
            "example": page.locator("#ex").input_value(),
            "layer": page.locator("#tabs .on").inner_text(),
            "style": page.locator("#styl .on").get_attribute("data-s"),
            "svg": page.locator("#view").get_attribute("src"),
            "caption": page.locator("#cap").inner_text(),
            **{link: page.locator(link).get_attribute("href")
               for link in (".stage", "#yaml", "#nEd", "#related", "#sheets [aria-current]")},
        }

    before = view()
    page.locator('.picker a[href="#collection"]').click()
    expect(page.locator("#collection")).to_be_in_viewport()
    page.locator("#ex").select_option(label="Stolní hodiny Jakuba Čecha (1525)" if lang == "cs"
                                      else "Table clock by Jakub Čech (1525)")
    page.locator("#tabs button", has_text="D ·").click()
    page.locator('#styl [data-s="tisk"]').click()
    other = "en" if lang == "cs" else "cs"
    page.locator(f'#lang [data-l="{other}"]').click()
    after = view()
    assert not urlsplit(after["url"]).fragment, "The selected drawing still points to the index"
    assert parse_qs(urlsplit(after["url"]).query) == {
        "example": ["cech-1525"], "layer": ["D"], "styl": ["tisk"], "lang": [other]}
    page.go_back()
    expect(page).to_have_url(before["url"])
    assert view() == before, "Back restored a URL that does not match the gallery"
    page.go_forward()
    expect(page).to_have_url(after["url"])
    assert view() == after, "Forward restored a URL that does not match the gallery"
    page.goto("about:blank")
    page.goto(after["url"])
    assert view() == after, "The shared URL opens a different gallery view"
    expect(page.locator("#ex")).to_be_in_viewport()
    page.goto(base + "gallery.html?lang=" + lang + "#collection")
    expect(page.locator("#collection")).to_be_in_viewport()


def check_count_wheel(page, base, lang):
    page.goto(base + "gallery.html?example=vezni-pocitadlo&layer=C&lang=" + lang)
    labels = ("počitadlo", "kladivo", "cimbál") if lang == "cs" else ("count wheel", "hammer", "bell")
    description = page.locator("#about").inner_text().lower()
    drawing = (ROOT / page.locator("#view").get_attribute("src")).read_text(encoding="utf-8")
    for label in labels:
        assert label in description and f">{label}<" in drawing, label


def check_reference(page, base, lang):
    name = "en.html" if lang == "en" else "index.html"
    page.goto(base + "spec/" + name)
    assert page.evaluate("""[...document.querySelectorAll('a[href^="#"]')].every(
        a => document.getElementById(decodeURIComponent(a.hash.slice(1))))""")
    expect(page.locator("#contents a")).to_have_count(26)
    if not page.locator("#contents").evaluate("details => details.open"):
        page.locator("#contents summary").click()
    page.locator('#contents a[href="#sec-8-6"]').click()
    expect(page.locator("#sec-8-6")).to_be_in_viewport()
    overflow = page.locator(".scroll").evaluate_all("""tables => tables
        .filter(el => el.scrollWidth > el.clientWidth)
        .map(el => [el.previousElementSibling.innerText, el.scrollWidth - el.clientWidth])""")
    assert not overflow, (page.url, page.viewport_size, overflow)
    page.locator("#switch").click()
    expect(page.locator("html")).to_have_attribute("lang", "cs" if lang == "en" else "en")
    expect(page.locator("#sec-8-6")).to_be_in_viewport()
    check_width(page)


def main():
    handler = partial(SiteHandler, directory=ROOT)
    with ThreadingHTTPServer(("localhost", 0), handler) as server, sync_playwright() as playwright:
        base = f"http://localhost:{server.server_port}/"
        browser = playwright.chromium.launch()
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for width, height in ((320, 640), (390, 844), (667, 375), (768, 1024),
                                  (781, 900), (1024, 840), (1280, 850), (1440, 940)):
                for lang in ("cs", "en"):
                    tab = browser.new_page(viewport={"width": width, "height": height})
                    errors = []
                    tab.on("pageerror", lambda error: errors.append(str(error)))
                    check_guide(tab, base, lang)
                    check_gallery(tab, base, lang)
                    check_history(tab, base, lang)
                    check_count_wheel(tab, base, lang)
                    check_reference(tab, base, lang)
                    assert not errors, errors
                    tab.close()
                    print(f"PASS: guide, gallery and specification ({lang}, {width}x{height})")
        finally:
            server.shutdown()
            thread.join()
            browser.close()


if __name__ == "__main__":
    main()
