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
    expect(page.locator("#compareFull")).to_be_hidden()
    expect(page.locator("#divider")).to_be_hidden()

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


def drag_divider(page, delta, *, touch=False):
    """Cross the iframe boundary in a single movement, then check both panes."""
    divider = page.locator("#divider")
    stacked = divider.get_attribute("aria-orientation") == "horizontal"
    dimension = "height" if stacked else "width"
    panes = [page.locator(s) for s in (".diagram-view", "#player")]
    before = [pane.bounding_box()[dimension] for pane in panes]
    divider.evaluate("d => d.scrollIntoView({block:'center'})")
    box = divider.bounding_box()
    x, y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
    end_x, end_y = (x, y+delta) if stacked else (x+delta, y)
    if touch:
        session = page.context.new_cdp_session(page)
        try:
            for kind, points in [("touchStart", [{"x": x, "y": y}]),
                                 ("touchMove", [{"x": end_x, "y": end_y}]), ("touchEnd", [])]:
                session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
        finally:
            session.detach()
    else:
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(end_x, end_y)
        page.mouse.up()
    expect(divider).not_to_have_class(re.compile("dragging"))
    after = [pane.bounding_box()[dimension] for pane in panes]
    assert abs(after[0]-before[0]-delta) < 1 and abs(after[1]-before[1]+delta) < 1, (before, after)
    return divider.get_attribute("aria-valuenow")


def verify_fullscreen(page, example, lang):
    """Expand both panes in place, then exercise the viewport fallback."""
    keys = CLOCKS[example]
    frame = page.frame_locator("#player iframe")
    bar = page.locator(".mesh-motion")
    toggle = page.locator("#compareFull")
    picker = page.locator("#comparePair")
    box = page.locator("#comparison")
    expect(toggle).to_have_text("Oba pohledy na celou obrazovku" if lang == "cs"
                                else "Both views in full screen")
    expect(picker).to_be_hidden()
    divider = page.get_by_role("separator", name="Změnit velikost čelního pohledu" if lang == "cs"
                               else "Resize front view")
    narrow = page.viewport_size["width"] < 600
    expect(divider).to_have_attribute("aria-orientation", "horizontal" if narrow else "vertical")
    initial = divider.get_attribute("aria-valuenow")
    chosen = drag_divider(page, 60, touch=narrow)
    toggle.click()
    expect(toggle).to_have_attribute("aria-pressed", "true")
    assert box.evaluate("e => document.fullscreenElement === e")
    expect(divider).to_have_attribute("aria-valuenow", chosen)
    chosen = drag_divider(page, 42, touch=narrow)
    expect(toggle).to_have_text("Zavřít" if lang == "cs" else "Exit full screen")
    expect(page.locator('[data-action="fullscreen"]')).to_be_hidden()
    expect(picker).to_have_value(keys[0])
    expect(picker.locator("option").first).to_have_text("Všechny" if lang == "cs" else "All")
    assert box.evaluate("""e => e.clientWidth === innerWidth && e.clientHeight === innerHeight &&
        e.scrollHeight <= innerHeight && e.scrollWidth <= innerWidth""")
    for pane in (page.locator(".stage"), frame.locator("canvas")):
        expect(pane).to_be_in_viewport(ratio=.99)
        assert pane.bounding_box()["height"] > 120
    expect(bar.locator("input")).to_have_value("0.625")
    assert float(bar.locator("select").input_value()) == .5
    page.locator('[data-action="in"]').click()
    expect(page.locator(".diagram-tools output")).to_have_text("150%")
    for key in keys:
        picker.select_option(key)
        expect(frame.locator(f'[data-pair="{key}"]')).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-" + key + "$"))
    if frame.locator(f'[data-pair="{keys[0]}"]').is_visible():
        frame.locator(f'[data-pair="{keys[0]}"]').click()
    else:
        picker.select_option(keys[0])
    expect(picker).to_have_value(keys[0])
    expect(divider).to_have_attribute("aria-valuenow", chosen)
    bar.locator(".reset").click()
    bar.locator("select").select_option(".5")
    scrub(bar.locator("input"), .375)
    toggle.click()
    expect(toggle).to_have_attribute("aria-pressed", "false")
    expect(toggle).to_be_focused()
    expect(divider).to_have_attribute("aria-valuenow", chosen)
    divider.press("ArrowUp" if narrow else "ArrowLeft")
    expect(divider).to_have_attribute("aria-valuenow", str(int(chosen)-5))
    divider.dblclick()
    expect(divider).to_have_attribute("aria-valuenow", initial)
    expect(page.locator(".diagram-tools output")).to_have_text("150%")
    page.locator('[data-action="fit"]').click()
    expect(bar.locator("input")).to_have_value("0.375")
    assert abs(float(frame.locator("input").input_value()) - .125) < 1e-8

    # A browser can deny fullscreen even when the API is present.
    box.evaluate("e => e.requestFullscreen = () => Promise.reject(new TypeError())")
    bar.locator(".play").click()
    toggle.click()
    expect(picker).to_be_visible()
    assert page.evaluate("!document.fullscreenElement && document.querySelector('header').inert")
    expect(frame.locator("input")).not_to_have_value(frame.locator("input").input_value())
    chosen = drag_divider(page, -35)
    if narrow:
        portrait = page.viewport_size
        page.set_viewport_size({"width": 568, "height": 320})
        expect(divider).to_have_attribute("aria-orientation", "vertical")
        assert page.locator(".stage").bounding_box()["height"] > 100
        assert frame.locator("canvas").bounding_box()["height"] > 100
        assert frame.locator("body").evaluate("e => e.scrollWidth <= innerWidth && e.scrollHeight <= innerHeight")
        page.set_viewport_size(portrait)
        expect(divider).to_have_attribute("aria-orientation", "horizontal")
        expect(divider).to_have_attribute("aria-valuenow", chosen)
        expect(picker).to_have_value(keys[0])
    frame.locator("#play").press("Escape")
    expect(picker).to_be_hidden()
    expect(toggle).to_be_focused()
    assert page.evaluate("!document.querySelector('header').inert")
    divider.press("Enter")
    expect(divider).to_have_attribute("aria-valuenow", initial)
    box.evaluate("e => delete e.requestFullscreen")
    expect(bar.locator("input")).not_to_have_value(bar.locator("input").input_value())
    bar.locator(".play").click()
    expect(frame.locator("canvas")).to_have_attribute("data-live", "yes")
    print(f"PASS: {example} ({lang}), splitter, fullscreen, all meshes and fallback", flush=True)


def verify_combined(page, base, example, lang):
    """Drive both views from either pane without replacing the live WebGL scene."""
    keys = CLOCKS[example]
    page.goto(f"{base}/gallery.html?example={example}&lang={lang}&layer=E&pair={keys[0]}")
    bar = page.locator(".mesh-motion")
    front = page.locator("#meshes")
    frame = page.frame_locator("#player iframe")
    play = "Play" if lang == "en" else "Přehrát"
    pause = "Pause" if lang == "en" else "Pauza"
    expect(page.locator(".mesh-trace")).to_be_visible()
    bar.locator("select").select_option(".5")
    scrub(bar.locator("input"), .625)
    page.get_by_role("button", name="Vedle sebe" if lang == "cs" else "Side by side").click()
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    expect(frame.locator("#play")).to_have_text(play)
    expect(bar.locator("input")).to_have_value("0.625")
    expect(page.locator("#switchMesh")).to_be_hidden()
    frame.locator("canvas").evaluate("c => c.dataset.live='yes'")
    left, right = (page.locator(selector).bounding_box() for selector in (".diagram-view", "#player"))
    if page.viewport_size["width"] >= 880:
        assert left["x"]+left["width"] <= right["x"] and abs(left["y"]-right["y"]) < 1
    else:
        assert left["y"]+left["height"] <= right["y"]
    verify_fullscreen(page, example, lang)
    for i, key in enumerate(keys):
        front.locator(f'[data-pair="{key}"]').click()
        expect(frame.locator(f'[data-pair="{key}"]')).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-" + key + "$"))
        expect(bar.locator(".play")).to_have_text(play)
        fast = FAST[example][key] / (1440 if example == "praga-orloj" else 1)
        bar.locator(".reset").click()
        bar.locator("select").select_option(".5")
        scrub(bar.locator("input"), .375)
        page.wait_for_function("""() => {
            const d = document.querySelector('#player iframe').contentDocument;
            return Math.abs(Number(d.querySelector('input').value)-.125) < 1e-8
        }""")
        assert abs(float(frame.locator("#speed").input_value())*fast-3) < 1e-8
        scrub(frame.locator("input"), .875)
        expect(bar.locator("input")).to_have_value("0.625")
        turns = bar.locator(".motion-ratio span").evaluate_all(
            "labels => labels.map(e => Math.abs(parseFloat(e.style.getPropertyValue('--angle'))))")
        n, m = map(int, bar.locator(".motion-ratio span").all_text_contents())
        assert abs(max(turns)-2.625)<1e-8 and abs(turns[0]*n-turns[1]*m)<1e-7, (key, turns)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        other = keys[(i + 1) % len(keys)]
        frame.locator(f'[data-pair="{other}"]').click()
        expect(front.locator(f'[data-pair="{other}"]')).to_have_attribute("aria-pressed","true")
        for selector in ("#nEd", "#openModel"):
            assert parse_qs(urlsplit(page.locator(selector).get_attribute("href")).query)["pair"] == [other]
        assert parse_qs(urlsplit(page.url).query)["pair"] == [other]

    # Sample multiple rendered frames while both views are running.
    angles = bar.locator(".motion-ratio span")
    frame.locator("#reset").click()
    expect(bar.locator("input")).to_have_value("0")
    assert angles.evaluate_all("els=>els.every(e=>parseFloat(e.style.getPropertyValue('--angle'))===0)")
    bar.locator("select").select_option("1")
    bar.locator(".play").click()
    expect(frame.locator("#play")).to_have_text(pause)
    page.wait_for_function("() => Number(document.querySelector('.mesh-motion input').value) > .01")
    samples = page.evaluate("""async () => {
        const d = document.querySelector('#player iframe').contentDocument;
        const samples = [];
        for (let i=0; i<10; i++) {
            await new Promise(requestAnimationFrame);
            const angles = [...document.querySelectorAll('.motion-ratio span')].map(e =>
                Math.abs(parseFloat(e.style.getPropertyValue('--angle'))));
            samples.push([Math.max(...angles), Number(d.querySelector('input').value)*6]);
        }
        return samples;
    }""")
    assert samples[-1][0] > samples[0][0] and all(abs(a-b)<1e-7 for a,b in samples), samples
    frame.locator("#play").click()
    expect(bar.locator(".play")).to_have_text(play)
    frame.locator("#speed").select_option(index=0)
    native = float(frame.locator("#speed").input_value())
    fast = FAST[example][keys[0]] / (1440 if example == "praga-orloj" else 1)
    page.wait_for_function("v => Math.abs(Number(document.querySelector('.mesh-motion select').value)-v)<1e-9",
                           arg=native*fast/6)
    frame.locator("#play").click()
    expect(bar.locator(".play")).to_have_text(pause)
    bar.locator(".play").click()
    expect(frame.locator("#play")).to_have_text(play)
    front.locator('[data-pair=""]').click()
    expect(page.locator(".mesh-trace")).to_have_count(0)
    # The overview includes extra controls and text in the Italian viewers.
    divider = page.locator("#divider")
    for key, limit in (("End", "aria-valuemax"), ("Home", "aria-valuemin")):
        divider.press(key)
        expect(divider).to_have_attribute("aria-valuenow", divider.get_attribute(limit))
        assert frame.locator("body").evaluate("e => e.scrollWidth <= innerWidth && e.scrollHeight <= innerHeight")
        assert frame.locator("canvas").bounding_box()["height"] > 0
    divider.press("Enter")
    if page.viewport_size["width"] == 320:
        portrait = page.viewport_size
        page.set_viewport_size({"width": 320, "height": 568})
        toggle = page.locator("#compareFull")
        toggle.click()
        expect(toggle).to_have_attribute("aria-pressed", "true")
        divider.press("End")
        assert frame.locator("canvas").bounding_box()["height"] >= 70
        assert frame.locator("body").evaluate("e => e.scrollHeight <= innerHeight")
        divider.press("Enter")
        toggle.click()
        expect(toggle).to_have_attribute("aria-pressed", "false")
        page.set_viewport_size(portrait)
    assert "pair=" not in page.url
    front.locator(f'[data-pair="{keys[-1]}"]').click()
    expect(frame.locator("canvas")).to_have_attribute("data-live", "yes")
    expect(frame.locator(f'[data-pair="{keys[-1]}"]')).to_have_attribute("aria-pressed", "true")
    bar.locator(".reset").click()
    if example == "praga-orloj":
        frame.locator("#speed").select_option("5")
        scrub(frame.locator("input"), .1)
        expect(bar.locator("input")).to_have_value("0.1")
        assert angles.evaluate_all("els=>els.every(e=>parseFloat(e.style.getPropertyValue('--angle'))===0)")
        scrub(bar.locator("input"), .17)
        expect(frame.locator("#time")).to_have_text("+0 d 00∶00∶51")
        a, b = angles.evaluate_all("els=>els.map(e=>parseFloat(e.style.getPropertyValue('--angle')))")
        assert abs(a + .5*61/60) < 1e-8 and abs(b - .5) < 1e-8, (a, b)
    bar.locator("select").select_option("1")
    scrub(bar.locator("input"), .25)
    page.locator("#tabs button", has_text=re.compile("^3D")).click()
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    expect(frame.locator("#play")).to_have_text(play)
    assert abs(float(frame.locator("input").input_value()) - .25/6) < 1e-8
    page.get_by_role("button", name="Vedle sebe" if lang == "cs" else "Side by side").click()
    expect(frame.locator("#time")).to_contain_text("+", timeout=60000)
    expect(bar.locator("input")).to_have_value("0.25")
    expect(bar.locator(".play")).to_have_text(play)
    page.locator("#tabs button", has_text=re.compile("^E")).click()
    expect(page.locator("#player iframe")).to_have_count(0)
    expect(bar.locator("input")).to_have_value("0.25")
    bar.locator(".play").click()
    expect(bar.locator("input")).not_to_have_value("0.25")
    print(f"PASS: {example} ({lang}), {len(keys)} side-by-side meshes and shared playback", flush=True)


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
                    base = f"http://localhost:{server.server_port}"
                    verify(page, base, clock, language)
                    verify_combined(page, base, clock, language)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
