"""Exercise the static bilingual guide, gallery and reference in Chromium."""

from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_width(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url


def check_guide(page, lang):
    page.goto((ROOT / "index.html").as_uri() + "?lang=" + lang)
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


def check_gallery(page, lang):
    page.goto((ROOT / "gallery.html").as_uri() + "?lang=" + lang)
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


def check_reference(page, lang):
    name = "en.html" if lang == "en" else "index.html"
    page.goto((ROOT / "spec" / name).as_uri())
    assert page.evaluate("""[...document.querySelectorAll('a[href^="#"]')].every(
        a => document.getElementById(decodeURIComponent(a.hash.slice(1))))""")
    expect(page.locator("#contents a")).to_have_count(26)
    if not page.locator("#contents").evaluate("details => details.open"):
        page.locator("#contents summary").click()
    page.locator('#contents a[href="#sec-8-6"]').click()
    expect(page.locator("#sec-8-6")).to_be_in_viewport()
    assert page.evaluate("""[...document.querySelectorAll('.scroll')].every(
        el => el.scrollWidth <= el.clientWidth)""")
    page.locator("#switch").click()
    expect(page.locator("html")).to_have_attribute("lang", "cs" if lang == "en" else "en")
    expect(page.locator("#sec-8-6")).to_be_in_viewport()
    check_width(page)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (320, 1280):
            for language in ("cs", "en"):
                tab = browser.new_page(viewport={"width": width, "height": 850})
                check_guide(tab, language)
                check_gallery(tab, language)
                check_reference(tab, language)
                tab.close()
                print(f"PASS: guide, gallery and specification ({language}, {width}px)")
        browser.close()
