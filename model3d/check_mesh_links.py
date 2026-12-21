"""Check both directions of the gallery switch with real WebGL viewers."""
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

from check_italian_viewers import PAIRS

ROOT = Path(__file__).resolve().parents[1]
ASTROLABE = ("sun", "moon", "zodiac")
CLOCKS = {
    "orloj-astrolab": ASTROLABE,
    "praga-orloj": (*ASTROLABE, "correction-1", "correction-2", "going-1", "going-2", "going-3"),
    **{city: tuple(pairs) for city, pairs in PAIRS.items()},
}


def verify(page, base, example, lang):
    pairs = CLOCKS[example]
    page.goto(f"{base}/gallery.html?example={example}&lang={lang}&layer=E")
    switch = page.locator("#switchMesh")
    frame = page.frame_locator("#player iframe")
    front = page.locator("#meshes")
    expect(switch).to_be_hidden()

    def check_link(target, pair):
        label = ("Zobrazit ve 3D", "Show in 3D") if target == "3D" else (
            "Zobrazit v čelním pohledu", "Show in front view")
        expect(switch).to_contain_text(label[lang == "en"])
        expect(switch).to_have_attribute("href", re.compile("pair=" + pair + "$"))
        query = parse_qs(urlsplit(switch.get_attribute("href")).query)
        assert query["example"] == [example] and query["layer"] == [target] and query["lang"] == [lang]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def check_front(pair):
        expect(page.locator("#player iframe")).to_have_count(0)
        expect(front.locator('[aria-pressed=true]')).to_have_attribute("data-pair", pair)
        expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-" + pair + "$"))

    # Change the selection inside each live model so a stale initial URL cannot pass.
    for index, key in enumerate(pairs):
        front.locator(f'[data-pair="{key}"]').click()
        check_link("3D", key)
        if index == 0:
            page.locator("#tabs button", has_text=re.compile("^D")).click()
            expect(switch).to_be_hidden()
            assert "pair=" not in page.url
            page.locator("#tabs button", has_text=re.compile("^3D")).click()
        else:
            switch.press("Enter")
        expect(frame.locator(f'[data-pair="{key}"]')).to_have_attribute("aria-pressed", "true", timeout=60000)
        expect(frame.locator("canvas")).to_be_visible()
        other = pairs[(index + 1) % len(pairs)]
        frame.locator(f'[data-pair="{other}"]').click()
        check_link("E", other)
        expect(page.locator("#nEd")).to_have_attribute("href", re.compile("pair=" + other))
        if index == 0:
            page.locator("#tabs button", has_text=re.compile("^C")).click()
            page.locator("#tabs button", has_text=re.compile("^E")).click()
        else:
            switch.click()
        check_front(other)

    switch.click()
    expect(frame.locator(f'[data-pair="{pairs[0]}"]')).to_have_attribute("aria-pressed", "true", timeout=60000)
    frame.locator('[data-pair=""]' if example == "orloj-astrolab" else "#overview").click()
    expect(switch).to_be_hidden()
    if example == "praga-orloj":
        frame.locator('[data-branch="moon"]').click()
        check_link("E", "moon")
        frame.locator('[data-branch="all"]').click()
        expect(switch).to_be_hidden()
    page.locator("#tabs button", has_text=re.compile("^E")).click()
    expect(front.locator('[data-pair=""]')).to_have_attribute("aria-pressed", "true")
    assert "pair=" not in page.url

    # A model opened in its own tab links back to the current pair, too.
    page.goto(f"{base}/model3d/{example}/viewer.html?lang={lang}&pair={pairs[0]}")
    back = page.locator("#frontView")
    expect(back).to_have_text("Čelní pohled" if lang == "cs" else "Front view", timeout=60000)
    page.locator(f'[data-pair="{pairs[-1]}"]').click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    back.click()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    check_front(pairs[-1])
    print(f"PASS: {example} ({lang}), {len(pairs)} round trips, reset and standalone link", flush=True)


if __name__ == "__main__":
    with (
        ThreadingHTTPServer(("localhost", 0), partial(SimpleHTTPRequestHandler, directory=ROOT)) as server,
        sync_playwright() as pw,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        try:
            for language, width in (("cs", 320), ("en", 1152)):
                page.set_viewport_size({"width": width, "height": 800})
                for clock in CLOCKS:
                    verify(page, f"http://localhost:{server.server_port}", clock, language)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
