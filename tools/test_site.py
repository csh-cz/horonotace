"""Exercise the static bilingual guide, gallery and reference in Chromium."""

import re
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
            hand = "Ha=minutes" if lang == "en" else "Ru=minuty"
            arbor = "carries:" if lang == "en" else "nese:"
            expect(page.locator("#excerpt")).to_contain_text(arbor if layer == "A" else hand)
            expect(page.locator('[data-i18n="oldCount"]')).to_have_text("teeth: 96" if lang == "en" else "zuby: 96")
            expect(page.locator('[data-i18n="train"]')).to_contain_text("Ew30" if lang == "en" else "Kk30")
        else:
            assert link.path.endswith("gallery.html") and parse_qs(link.query)["layer"] == [layer]
            page.locator("#sheet img").evaluate("img => img.decode()")
        check_width(page)


def check_guide_history(page, base, lang):
    page.goto(base + "index.html?lang=" + lang)
    page.locator('#layers [data-layer="B"]').click()

    def check_language(code, fragment):
        expect(page).to_have_url(base + "index.html?lang=" + code + fragment)
        expect(page.locator("html")).to_have_attribute("lang", code)
        expect(page.locator("#lang [aria-pressed=true]")).to_have_attribute("data-l", code)
        en = code == "en"
        expect(page.locator("#navod h2")).to_have_text("First steps" if en else "Jak začít")
        expect(page.locator("#excerpt")).to_contain_text("Ha=minutes" if en else "Ru=minuty")
        expect(page.locator(".detail img")).to_have_attribute(
            "src", "render/cech-1525-cifernik" + ("-en" if en else "") + ".svg")
        expect(page.locator("#nSpec")).to_have_attribute("href", "spec/en.html" if en else "spec/index.html")
        for selector in ("#sheet", "#nEd", ".dial"):
            href = page.locator(selector).get_attribute("href")
            assert parse_qs(urlsplit(href).query)["lang"] == [code], href

    check_language(lang, "")
    page.locator('a[href="#navod"]').click()
    other = "en" if lang == "cs" else "cs"
    page.locator(f'#lang [data-l="{other}"]').click()
    check_language(other, "#navod")
    page.go_back()
    check_language(lang, "")
    page.go_forward()
    check_language(other, "#navod")
    page.locator(".brand").click()
    check_language(other, "#top")


def check_gallery(page, base, lang):
    page.goto(base + "gallery.html?lang=" + lang)
    sheets = page.locator("#sheets a")
    examples = {f.stem for f in (ROOT / "examples").glob("*.yaml")}
    expect(page.locator("#ex option")).to_have_count(len(examples))
    expect(sheets).to_have_count(len(examples))
    assert {parse_qs(urlsplit(link.get_attribute("href")).query)["example"][0]
            for link in sheets.all()} == examples
    expect(page.locator("#howToRead")).to_have_attribute("href", re.compile(f"symbols.html[?]lang={lang}"))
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


def check_symbols(page, base, lang):
    en = lang == "en"
    page.goto(base + "index.html?lang=" + lang)
    expect(page.locator('a[data-i18n="key"]')).to_have_attribute("href", re.compile(f"lang={lang}#catalogue"))
    page.locator('nav [data-i18n="symbols"]').click()
    expect(page.locator("h1")).to_have_text("How to read an elevation" if en else "Jak číst elevaci")
    expect(page.locator("#connections li svg")).to_have_count(6)
    expect(page.locator("#connections li p:not(:empty)")).to_have_count(6)
    suffix = "-en" if en else ""
    expect(page.locator("#elevation")).to_have_attribute("href", f"render/ukazka-jednoduchy{suffix}.svg")
    expect(page.locator("#counts text")).to_have_text(["96", "12", "90", "12", "80", "10", "30"])
    check_width(page)
    for i, button in enumerate(page.locator("#drawing button").all(), 1):
        button.click()
        expect(page.locator(f"#step-{i}")).to_be_visible()
        expect(page.locator(f"#step-{i}")).to_have_attribute("aria-pressed", "true")
        expect(page.locator(f"#highlight path:nth-child({i})")).to_be_visible()
    page.locator('a[data-i18n="jump"]').click()
    expect(page.locator("#catalogue h2")).to_be_in_viewport()
    expect(page.locator("#entries li:visible svg")).to_have_count(48)
    expect(page.locator("#entries li p:not(:empty)")).to_have_count(48)
    expect(page.locator("#entries h3")).to_have_count(8)
    links = page.locator("#entries li a")
    expect(links).to_have_count(48)
    assert links.evaluate_all("""(links, lang) => links.every((link, i) => {
        const url = new URL(link.href), item = symbolCatalogue[i], column = lang === "en" ? 1 : 0;
        return url.pathname.endsWith("/editor.html") && url.searchParams.get("lang") === lang &&
            url.searchParams.get("symbol") === item.type[column] &&
            link.getAttribute("aria-label").includes(item.name[column]) && link.querySelector("svg");
    })""", lang)
    check_width(page)
    if page.viewport_size["width"] not in (320, 1280):
        return
    page.locator("#find").fill("cevkovy")
    result = page.locator("#entries li:visible")
    expect(result).to_have_count(1)
    expect(result.locator("strong")).to_have_text("lantern pinion" if en else "cévkový pastorek")
    expect(result.locator("code")).to_have_text("type: lantern-pinion" if en else "typ: cevkovy-pastorek")
    page.locator("#group").select_option("Soukolí")
    other = "cs" if en else "en"
    page.locator(f'#lang [data-l="{other}"]').click()
    expect(result.locator("strong")).to_have_text("cévkový pastorek" if en else "lantern pinion")
    target = parse_qs(urlsplit(result.locator("a").get_attribute("href")).query)
    assert target == {"lang": [other], "symbol": ["cevkovy-pastorek" if en else "lantern-pinion"]}
    expect(page.locator("#group")).to_have_value("Soukolí")
    page.locator("#find").fill("lantern pinion")
    expect(result).to_have_count(1)
    page.locator("#find").fill("zzzz")
    expect(result).to_have_count(0)
    page.locator("#reset").click()
    expect(result).to_have_count(48)
    page.go_back()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    page.go_forward()
    expect(page.locator("html")).to_have_attribute("lang", other)
    page.goto(base + f"gallery.html?example=__sym&layer=S&lang={lang}&styl=tisk-barva")
    expect(page).to_have_url(re.compile("symbols.html[?].*#sheet-view$"))
    expect(page.locator("#sheet-view")).to_have_js_property("open", True)
    expect(page.locator("#style")).to_have_value("tisk-barva")
    for style in ("tisk-barva", "web", "tisk", "prezentace"):
        page.locator("#style").select_option(style)
        prefix = "render/" if style == "web" else f"render/styly/{style}/"
        path = prefix + ("symboly-en.svg" if en else "symboly.svg")
        expect(page.locator("#download")).to_have_attribute("href", path)
        expect(page.locator(".stage img")).to_have_attribute("src", path)
        page.locator(".stage img").evaluate("img => img.decode()")
        check_width(page)
    page.locator('[data-action="in"]').click()
    expect(page.locator(".diagram-tools output")).to_have_text("150%")
    page.locator('a[data-i18n="more"]').click()
    expect(page.locator("#sec-9")).to_be_in_viewport()
    expect(page.locator('nav a[href*="symbols.html"]')).to_have_attribute("href", "../symbols.html?lang="+lang)
    print(f"PASS: interactive elevation, bilingual symbol search and legacy sheets ({lang})")


def check_olomouc(page, base, lang):
    # Neither state has a dial or a 3D model; the 1811 one opens with its assembly overview.
    suffix = "-en" if lang == "en" else ""
    for example, person, views in (
        ("olomouc-orloj-1811", "Briegel", ["-ustroji", "", "-front"]),
        ("olomouc-orloj-1866", "Hollub", ["", "-front"]),
    ):
        page.goto(base + f"gallery.html?example={example}&layer=D&lang={lang}")
        tabs = page.locator("#tabs .tab")
        expect(tabs).to_have_count(len(views))
        expect(page.locator("#tabs .on")).to_have_text(tabs.first.text_content())
        expect(page.locator("#about")).to_contain_text(person)
        for index, name in enumerate(views):
            tabs.nth(index).click()
            view = page.locator("#view")
            expect(view).to_have_attribute("src", re.compile(re.escape(example + name + suffix + ".svg") + "$"))
            assert view.evaluate("img => img.decode().then(() => img.naturalWidth)") > 0
            layer = "overview" if name == "-ustroji" else "E" if name else "C"
            expect(page.locator("#nEd")).to_have_attribute("href", re.compile(f"layer={layer}(&|$)"))


def check_mesh_switch(page, base, lang):
    # Check navigation separately from the WebGL rendering in model3d/check_mesh_links.py.
    page.emulate_media(reduced_motion="reduce")
    page.goto(base + "gallery.html?example=praga-orloj&layer=E&pair=moon&lang=" + lang)
    motion = page.locator(".mesh-motion")
    expect(motion.locator(".play")).to_have_text("Přehrát" if lang == "cs" else "Play")
    expect(motion.locator("input")).to_have_value("0")
    expect(page.locator(".mesh-trace")).to_be_visible()
    # Resume at the end of one pinion turn. The Moon wheel must keep the
    # 24 teeth it has already advanced as the slider wraps back to zero.
    motion.locator("input").press("End")
    motion.locator(".play").click()
    page.wait_for_function("() => Number(document.querySelector('.mesh-motion input').value) < 1")
    motion.locator(".play").click()
    turns = motion.locator(".motion-ratio span").last.evaluate(
        "e => parseFloat(e.style.getPropertyValue('--angle'))")
    assert turns >= 24/379, turns
    motion.locator(".reset").click()
    expect(motion.locator("input")).to_have_value("0")
    check_width(page)
    switch = page.locator("#switchMesh")
    expect(switch).to_contain_text("Měsíc" if lang == "cs" else "Moon")
    switch.click()
    expect(motion).to_be_hidden()
    expect(page.locator(".mesh-trace")).to_have_count(0)
    expect(page.locator("#player iframe")).to_have_attribute(
        "src", f"model3d/praga-orloj/viewer.html?lang={lang}&pair=moon")
    expect(switch).to_contain_text("čelním pohledu" if lang == "cs" else "front view")
    assert parse_qs(urlsplit(page.locator("#today").get_attribute("href")).query)["pair"] == ["moon"]
    page.locator("#tabs button").first.click()
    expect(switch).to_be_hidden()
    assert "pair=" not in page.url
    page.locator('#tabs button', has_text="E ·").click()
    expect(page.locator(".stage")).to_have_js_property("hash", "#mesh-moon")
    # These two clocks share the same IDs, but the next clock starts with all gears.
    label = page.locator('#sheets a[href*="example=orloj-astrolab&"] span').text_content()
    page.locator("#ex").select_option(label=label)
    expect(switch).to_be_hidden()
    expect(page.locator('#meshes [data-pair=""]')).to_have_attribute("aria-pressed", "true")

    # All three astronomical wheels share the same centre. The fourth tap
    # restores the full train. No tap should follow the original SVG link.
    expect(page.locator(".stage.pickable")).to_be_visible()
    image = page.locator("#view")
    image.evaluate("img => img.decode()")
    image.evaluate("img => img.scrollIntoView({block:'center'})")
    box = image.bounding_box()
    press = page.touchscreen.tap if page.viewport_size["width"] == 320 else page.mouse.click
    picked = []
    for _ in range(4):
        press(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
        picked.append(page.locator("#meshes [aria-pressed=true]").get_attribute("data-pair"))
    assert set(picked[:3]) == {"sun", "moon", "zodiac"} and picked[-1] == "", picked
    expect(switch).to_be_hidden()
    expect(page.locator(".mesh-trace")).to_have_count(0)
    page.emulate_media(reduced_motion="no-preference")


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
    # A locator click can scroll an offscreen switch into view and follow its
    # old href before the scroll handler runs. A reader needs it in reach.
    switch = page.locator("#switch")
    expect(switch).to_be_in_viewport(ratio=1)
    target = base + "spec/" + ("en.html" if lang == "cs" else "index.html")
    expect(switch).to_have_js_property("href", target + "#sec-8-6")
    if page.viewport_size["height"] <= 500:
        switch.tap()
    else:
        switch.click()
    expect(page).to_have_url(target + "#sec-8-6")
    expect(page.locator("html")).to_have_attribute("lang", "cs" if lang == "en" else "en")
    expect(page.locator("#sec-8-6")).to_be_in_viewport()
    check_width(page)


def check_footer(page, base, lang, mobile):
    source = base + "spec/" + ("en.html" if lang == "en" else "index.html")
    page.goto(source + "#sec-14")
    contents = page.locator("#contents")
    summary = contents.locator("summary")
    first = contents.locator("a").first
    back = page.locator('footer a[href="#contents"]')

    # A sticky summary can be in the viewport even at the end of chapter 14.
    # Return twice: the second activation must work with #contents already set.
    for attempt in range(2):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        expect(page.locator("#switch")).to_have_js_property("hash", "#sec-14")
        if attempt:
            back.press("Enter")
        elif mobile:
            back.tap()
        else:
            back.click()
        expect(page).to_have_url(source + "#contents")
        expect(contents).to_have_js_property("open", True)
        expect(summary).to_be_focused()
        expect(first).to_be_in_viewport(ratio=1)
        expect(page.locator("#switch")).to_have_js_property("hash", "")
        assert page.evaluate("window.scrollY") == 0
        if not attempt:
            summary.press("Enter")
            expect(contents).to_have_js_property("open", False)

    page.keyboard.press("Tab")
    expect(first).to_be_focused()
    page.keyboard.press("Enter")
    expect(page).to_have_url(source + "#sec-0")
    expect(page.locator("#sec-0")).to_be_in_viewport()
    if page.viewport_size["width"] <= 780:
        expect(contents).to_have_js_property("open", False)

    page.go_back()
    expect(page).to_have_url(source + "#contents")
    expect(summary).to_be_focused()
    expect(first).to_be_in_viewport(ratio=1)
    page.go_forward()
    expect(page).to_have_url(source + "#sec-0")
    expect(page.locator("#switch")).to_have_js_property("hash", "#sec-0")
    if page.viewport_size["width"] <= 780:
        expect(contents).to_have_js_property("open", False)


def settle_layout(page):
    # Let the layout change and any resulting scroll event reach the page.
    page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")


def turn_phone(page):
    url, entries = page.url, page.evaluate("history.length")
    size = page.viewport_size
    page.set_viewport_size({"width": size["height"], "height": size["width"]})
    settle_layout(page)
    expect(page).to_have_url(url)
    assert page.evaluate("history.length") == entries


def check_contents_rotation(page, base, lang):
    source = base + "spec/" + ("en.html" if lang == "en" else "index.html")
    page.goto(source + "#sec-14")
    page.locator('footer a[href="#contents"]').tap()
    contents = page.locator("#contents")
    expect(contents.locator("summary")).to_be_focused()
    page.keyboard.press("Tab")

    # Check both ends of the list and an intermediate link after scrolling.
    for current, key, following in (("0", "Tab", "1"), ("14", "Shift+Tab", "13"), ("8-6", "Tab", "8-7")):
        link = contents.locator(f'a[href="#sec-{current}"]')
        if current != "0":
            link.focus()
        expect(link).to_be_focused()
        for _ in range(2):
            turn_phone(page)
            expect(contents).to_have_js_property("open", True)
            expect(link).to_be_focused()
            expect(link).to_be_in_viewport(ratio=1)
            assert page.evaluate("window.scrollY") == 0
        page.keyboard.press(key)
        expect(contents.locator(f'a[href="#sec-{following}"]')).to_be_focused()

    page.keyboard.press("Enter")
    expect(page).to_have_url(source + "#sec-8-7")
    expect(page.locator("#sec-8-7")).to_be_in_viewport()
    expect(contents).to_have_js_property("open", page.viewport_size["width"] > 780)


def check_reading_position(page, marker, section):
    expect(page.locator("#contents [aria-current]")).to_have_attribute("href", section)
    expect(page.locator("#switch")).to_have_js_property("hash", section)
    expect(marker).to_be_in_viewport()
    assert marker.evaluate("""el => {
        const r = el.getBoundingClientRect();
        return el.contains(document.elementFromPoint(r.left + r.width / 2, r.top + 4));
    }"""), f"Reading position obscured after rotation: {section}, {page.viewport_size}"
    check_width(page)


def check_closed_contents_rotation(page, base, lang, method, move_focus=None):
    source = base + "spec/" + ("en.html" if lang == "en" else "index.html")
    page.goto(source + "#sec-10")
    contents = page.locator("#contents")
    summary = contents.locator("summary")
    expect(page.locator("#switch")).to_have_js_property("hash", "#sec-10")
    if not contents.evaluate("el => el.open"):
        summary.tap()
    expect(contents).to_have_js_property("open", True)
    settle_layout(page)
    expect(contents.locator("[aria-current]")).to_have_attribute("href", "#sec-10")
    expect(page.locator("#switch")).to_have_js_property("hash", "#sec-10")
    if method == "Escape":
        page.keyboard.press("Tab")
        page.keyboard.press("Escape")
    else:
        summary.tap()
    expect(contents).to_have_js_property("open", False)
    expect(summary).to_be_focused()

    # Move focus outside the disclosure without changing the chapter.
    heading = page.locator("#sec-10")
    if move_focus == "article":
        heading.tap()
    elif move_focus == "keyboard":
        page.keyboard.press("Shift+Tab")
    if move_focus:
        expect(page.locator("#contents:focus-within")).to_have_count(0)

    for _ in range(2):
        turn_phone(page)
        expect(contents).to_have_js_property("open", False)
        if move_focus:
            expect(page.locator("#contents:focus-within")).to_have_count(0)
        else:
            expect(summary).to_be_focused()
        check_reading_position(page, heading, "#sec-10")

    if move_focus == "keyboard":
        page.locator('footer a[href="#contents"]').tap()
        expect(summary).to_be_focused()
    else:
        summary.press("Enter")
    expect(contents).to_have_js_property("open", True)
    page.keyboard.press("Tab")
    expect(contents.locator("a").first).to_be_focused()

    # Reopening clears the dismissal. Choosing a chapter should restore the
    # automatic sidebar on wide screens without covering narrow ones.
    if move_focus:
        page.keyboard.press("Enter")
        expect(page).to_have_url(source + "#sec-0")
        expect(page.locator("#switch")).to_have_js_property("hash", "#sec-0")
        for _ in range(2):
            turn_phone(page)
            expect(contents).to_have_js_property("open", page.viewport_size["width"] > 780)
            check_reading_position(page, page.locator("#sec-0"), "#sec-0")


def check_rotation(page, base, lang):
    source = base + "spec/" + ("en.html" if lang == "en" else "index.html")
    target = base + "spec/" + ("index.html" if lang == "en" else "en.html")
    page.goto(source)
    if not page.locator("#contents").evaluate("el => el.open"):
        page.locator("#contents summary").tap()
    page.locator('#contents a[href="#sec-10"]').tap()
    switch = page.locator("#switch")

    def rotate(marker, section, translation):
        expect(switch).to_have_js_property("href", translation + section)
        turn_phone(page)
        check_reading_position(page, marker, section)
        expect(switch).to_have_js_property("href", translation + section)
        switch.tap()
        expect(page).to_have_url(translation + section)
        expect(page.locator(section)).to_be_in_viewport()

    rotate(page.locator("#sec-10"), "#sec-10", target)
    # Scroll without changing the fragment. The actual row, not the old URL
    # or the start of this long vocabulary, must be visible after rotating back.
    row = page.locator("article tr").filter(has=page.get_by_text("kyvadlo", exact=True)).filter(
        has=page.get_by_text("Pd", exact=True))
    row.evaluate("""el => window.scrollBy(0, el.getBoundingClientRect().top -
        parseFloat(getComputedStyle(document.querySelector("#sec-8-6")).scrollMarginTop))""")
    expect(page).to_have_url(target + "#sec-10")
    rotate(row, "#sec-8-6", source)


def main():
    handler = partial(SiteHandler, directory=ROOT)
    with ThreadingHTTPServer(("localhost", 0), handler) as server, sync_playwright() as playwright:
        base = f"http://localhost:{server.server_port}/"
        browser = playwright.chromium.launch()
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for width, height in ((320, 640), (390, 844), (430, 932), (568, 320), (667, 375), (768, 1024),
                                  (781, 900), (844, 390), (1024, 840), (1280, 850), (1440, 940)):
                for lang in ("cs", "en"):
                    mobile = width <= 844
                    tab = browser.new_page(viewport={"width": width, "height": height},
                                           is_mobile=mobile, has_touch=mobile)
                    errors = []
                    tab.on("pageerror", lambda error: errors.append(str(error)))
                    check_guide(tab, base, lang)
                    check_guide_history(tab, base, lang)
                    if width == 1280:
                        check_guide_history(tab, ROOT.as_uri() + "/", lang)
                    check_gallery(tab, base, lang)
                    check_symbols(tab, base, lang)
                    check_olomouc(tab, base, lang)
                    if width in (320, 1280):
                        check_mesh_switch(tab, base, lang)
                    check_history(tab, base, lang)
                    check_count_wheel(tab, base, lang)
                    check_reference(tab, base, lang)
                    check_footer(tab, base, lang, mobile)
                    if width in (320, 390, 430, 768, 844):
                        for method in (("tap", "Escape") if width <= 780 else ("tap",)):
                            check_closed_contents_rotation(tab, base, lang, method)
                            print(f"PASS: contents closed by {method} ({lang}, starting at {width}x{height})")
                            if width in (390, 430, 844):
                                for destination in ("article", "keyboard"):
                                    check_closed_contents_rotation(tab, base, lang, method, destination)
                                    print(f"PASS: {method}, focus to {destination} ({lang}, {width}x{height})")
                    if width in (390, 568, 667, 844):
                        check_contents_rotation(tab, base, lang)
                        print(f"PASS: contents focus on rotation ({lang}, starting at {width}x{height})")
                    if width in (390, 667, 844):
                        check_rotation(tab, base, lang)
                        print(f"PASS: rotate and return ({lang}, starting at {width}x{height})")
                    assert not errors, errors
                    tab.close()
                    print(f"PASS: guide, gallery and specification ({lang}, {width}x{height})")
        finally:
            server.shutdown()
            thread.join()
            browser.close()


if __name__ == "__main__":
    main()
