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


# Faster arbor turns per day from the GLBs. Clusone's planet and phase
# speeds are relative to the Sun and Moon carriers respectively.
FAST = {
    "orloj-astrolab": dict.fromkeys(ASTROLABE, 366/24),
    "praga-orloj": {
        "sun": 366/24, "zodiac": 366/24, "moon": 366/24 * 157/26 * 28/169,
        "correction-1": 366/24 * 157/26, "correction-2": 366/24 * 157/26,
        "going-1": 244, "going-2": 1464, "going-3": 1464,
    },
    "cremona-torrazzo": {
        "r1-2": 24, "r3-4": 1, "r4-5": 40/37, "r6-7": 40/37, "r8-9": 1,
        "r10-11": 1/30, "r12-13": 1/30, "r14-15": 1/30, "r16-17": 1/40,
    },
    "clusone-fanzago": {
        "c1-2": 12, "c3-5": 3, "c3-4": 3, "c6-7": 2/59,
        "c8-9": 1/59, "c10-11": 5/708, "c-fg": 2/59,
    },
}


def scrub(slider, fraction):
    slider.evaluate("""(s,f) => {s.value=f; s.dispatchEvent(new Event('input'))}""", fraction)


def check_pose(page, example, lang, key):
    """Use the actual controls and angles, not the transferred state object."""
    bar = page.locator(".mesh-motion")
    frame = page.frame_locator("#player iframe")
    switch = page.locator("#switchMesh")
    start = "Play" if lang == "en" else "Přehrát"
    pause = "Pause" if lang == "en" else "Pauza"
    fast = FAST[example][key] / (1440 if example == "praga-orloj" else 1)
    expect(page.locator(".mesh-trace")).to_be_visible()
    bar.locator(".reset").click()
    bar.locator("select").select_option(".5")
    scrub(bar.locator("input"), .625)
    switch.click()
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    expect(frame.locator("#play")).to_have_text(start)
    interval = float(frame.locator("#speed").input_value())
    fraction = float(frame.locator("input").input_value())
    assert abs(interval * fast - 3) < 1e-8, (example, key, interval)
    assert abs(fraction * interval * fast - .625) < 1e-8, (example, key, fraction)
    # Pass two full turns. Retaining only a slider fraction loses the
    # position of the slower wheel. Exercise the tab as well as the link.
    scrub(frame.locator("input"), .875)
    page.locator("#tabs button", has_text=re.compile("^E")).click()
    expect(page.locator(".mesh-trace")).to_be_visible()
    expect(bar.locator(".play")).to_have_text(start)
    expect(bar.locator("input")).to_have_value("0.625")
    assert float(bar.locator("select").input_value()) == .5
    turns = bar.locator(".motion-ratio span").evaluate_all(
        "labels => labels.map(e => Math.abs(parseFloat(e.style.getPropertyValue('--angle'))))")
    n, m = map(int, bar.locator(".motion-ratio span").all_text_contents())
    assert abs(max(turns)-2.625) < 1e-8 and abs(turns[0]*n-turns[1]*m) < 1e-7, (key, turns)
    if key != CLOCKS[example][0]:
        return
    # Take a native 3D interval back to E and resume on both sides.
    page.locator("#tabs button", has_text=re.compile("^3D")).click()
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    assert abs(float(frame.locator("input").input_value())-.875) < 1e-8
    frame.locator("#speed").select_option(index=0)
    native = float(frame.locator("#speed").input_value())
    frame.locator("#reset").click()
    scrub(frame.locator("input"), .4)
    switch.click()
    expect(page.locator(".mesh-trace")).to_be_visible()
    expect(bar.locator(".play")).to_have_text(start)
    assert abs(float(bar.locator("select").input_value()) - native*fast/6) < 1e-8
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert bar.locator("input").bounding_box()["width"] > 0
    bar.locator("select").select_option("1")
    bar.locator(".play").click()
    switch.click()
    expect(frame.locator("#play")).to_have_text(pause, timeout=60000)
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    before = frame.locator("input").input_value()
    expect(frame.locator("input")).not_to_have_value(before)
    switch.click()
    expect(page.locator(".mesh-trace")).to_be_visible()
    expect(bar.locator(".play")).to_have_text(pause)
    expect(bar.locator("input")).not_to_have_value(bar.locator("input").input_value())
    bar.locator(".play").click()
    assert float(bar.locator("select").input_value()) == 1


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
        check_pose(page, example, lang, key)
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
    scrub(page.locator("input"), .48)
    speed = float(page.locator("#speed").input_value())
    back.click()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    check_front(pairs[-1])
    expect(page.locator(".mesh-trace")).to_be_visible()
    fast = FAST[example][pairs[-1]] / (1440 if example == "praga-orloj" else 1)
    assert abs(float(page.locator(".mesh-motion select").input_value()) - speed*fast/6) < 1e-8
    assert not urlsplit(page.url).fragment
    print(f"PASS: {example} ({lang}), {len(pairs)} playback round trips, reset and standalone link", flush=True)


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
