"""Exercise the actual WebGL model in Chromium with the web test dependencies."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
import re
from threading import Thread

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def verify(page, base, lang):
    page.set_viewport_size({"width": 360 if lang == "en" else 1152, "height": 780})
    page.goto(base + f"gallery.html?example=praga-orloj&layer=3D&lang={lang}")
    frame = page.frame_locator("#player iframe")
    clock, play = frame.locator("#time"), frame.locator("#play")
    canvas, view = frame.locator("canvas"), frame.locator("#view")
    slider, speed = frame.locator("input"), frame.locator("#speed")
    expect(clock).to_contain_text("+0 d", timeout=60000)
    expect(play).to_have_text("Play" if lang == "en" else "Přehrát")
    expect(frame.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("#glb")).to_have_attribute("href", re.compile("/praga-orloj.glb$"))

    def snapshot():
        assert frame.locator("body").evaluate(
            "b=>b.scrollWidth<=innerWidth && b.scrollHeight<=innerHeight+1"
        )
        return canvas.screenshot()

    images = set()
    for mode in ("dial", "assembly", "shafts", "train", "mesh"):
        view.select_option(mode)
        for role, period in (("sun", "24∶00∶00"), ("zodiac", "23∶56∶04"), ("moon", "24∶50∶28")):
            button = frame.locator(f'[data-branch="{role}"]')
            button.click()
            expect(button).to_have_attribute("aria-pressed", "true")
            expect(frame.locator("#detail")).to_contain_text(period)
            images.add(snapshot())
    assert len(images) == 15
    slider.press("End")
    expect(clock).to_have_text("+0 d 00∶05∶00")
    assert snapshot() not in images
    view.select_option("correction")
    expect(frame.locator("#detail")).to_contain_text("157 → 26")
    expect(frame.locator("#detail")).to_contain_text("28 → 169")
    # Tap the copper rim above its arbor, then return to the two-stage view.
    size = canvas.bounding_box()
    w, h = size["width"], size["height"]
    scale = min(w, h)
    canvas.click(position={"x": w/2 + .055*scale, "y": h/2 - .36*scale})
    expect(page).to_have_url(re.compile("pair=correction-1"))
    expect(frame.locator('[data-pair="correction-1"]')).to_have_attribute("aria-pressed", "true")
    view.select_option("correction")
    expect(page).not_to_have_url(re.compile("pair="))
    initial = snapshot()
    slider.press("End")
    assert initial != snapshot()
    view.select_option("release")
    expect(speed).to_have_value("1")
    speed.select_option("5")
    start = snapshot()
    slider.evaluate("""s=>{s.value=.1;s.dispatchEvent(new Event('input'))}""")
    expect(clock).to_have_text("+0 d 00∶10∶30")
    assert snapshot() == start
    slider.press("End")
    assert snapshot() != start
    view.select_option("dial")
    frame.locator("#reset").click()
    start = snapshot()
    speed.select_option("43200")
    slider.press("End")
    expect(clock).to_have_text("+30 d 00∶00∶00")
    assert snapshot() != start
    speed.select_option("525600")
    slider.press("End")
    expect(clock).to_have_text("+395 d 00∶00∶00")
    view.select_option("train")
    expect(speed).to_have_value("360")
    frame.locator("#reset").click()
    play.click()
    expect(clock).not_to_have_text("+0 d 00∶00∶00")
    play.click()
    frame.locator("#openMeshes").click()
    expect(view).to_have_value("mesh")
    expect(frame.locator('[data-pair="sun"]')).to_be_focused()
    frame.locator("#overview").click()
    expect(view).to_have_value("assembly")
    expect(page).not_to_have_url(re.compile("pair="))
    page.locator("#tabs button").first.click()
    expect(page.locator("#player iframe")).to_have_count(0)
    print(f"PASS: Prague {lang}, seven views, isolation, lunar correction, fly and time controls")


def gear_masks(png):
    # Compare each coloured rim independently, ignoring the background and dark spokes.
    red, green, blue = Image.open(BytesIO(png)).convert("RGB").split()
    return [ImageChops.subtract(a, b).point(lambda v: 255 if v > 55 else 0)
            for a, b in ((red, blue), (green, red))]


def verify_meshes(page, base, lang):
    pairs = {
        "sun": (24, 366, "24∶00∶00"),
        "zodiac": (24, 365, "23∶56∶04"),
        "moon": (24, 379, "24∶50∶28"),
        "correction-1": (157, 26, "00∶15∶38"),
        "correction-2": (28, 169, "01∶34∶23"),
        "going-1": (112, 7, "00∶05∶54"),
        "going-2": (72, 12, "00∶00∶59"),
        "going-3": (60, 61, "00∶01∶00"),
    }
    page.set_viewport_size({"width": 320 if lang == "cs" else 1152, "height": 700})
    page.goto(base + f"gallery.html?example=praga-orloj&layer=E&lang={lang}&pair=correction-2")
    page.get_by_role("button", name="3D model").click()
    frame = page.frame_locator("#player iframe")
    canvas, clock = frame.locator("canvas"), frame.locator("#time")
    play, speed, slider = frame.locator("#play"), frame.locator("#speed"), frame.locator("input")
    expect(clock).to_contain_text("+0 d", timeout=60000)
    expect(frame.locator('[data-pair="correction-2"]')).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#meshes")).to_be_hidden()
    expect(frame.locator("[data-pair]:visible")).to_have_count(8)
    expect(frame.locator("#zoom")).to_have_text("Whole pair" if lang == "en" else "Celá dvojice")
    images = set()
    for key, (a, b, period) in pairs.items():
        button = frame.locator(f'[data-pair="{key}"]')
        button.press("Enter")
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(button).to_contain_text(f"{a} → {b}")
        expect(frame.locator("#detail")).to_contain_text(period)
        expect(speed).to_have_value("1" if key.startswith("going") else "5")
        expect(page).to_have_url(re.compile("pair=" + key))
        for link in ("#openModel", "#nEd"):
            expect(page.locator(link)).to_have_attribute("href", re.compile("pair=" + key))
        expect(page.locator("#nEd")).to_have_attribute("href", re.compile("layer=E"))
        assert frame.locator("body").evaluate(
            "b=>b.scrollWidth<=innerWidth && b.scrollHeight<=innerHeight+1 && b.querySelector('canvas').clientHeight>=200"
        )
        frame.locator("#reset").click()
        initial = canvas.screenshot()
        images.add(initial)
        slider.evaluate("""s=>{s.value=.43;s.dispatchEvent(new Event('input'))}""")
        later = canvas.screenshot()
        for before, after in zip(gear_masks(initial), gear_masks(later)):
            assert before.getbbox() and after.getbbox(), (lang, key, "missing gear")
            assert ImageChops.difference(before, after).getbbox(), (lang, key, "stationary gear")
        paused = clock.inner_text()
        frame.locator("#zoom").click()
        assert canvas.screenshot() != later
        expect(clock).to_have_text(paused)
        frame.locator("#zoom").click()
        expect(clock).to_have_text(paused)
    assert len(images) == 8
    speed.select_option("5")
    frame.locator("#reset").click()
    start = canvas.screenshot()
    slider.evaluate("""s=>{s.value=.1;s.dispatchEvent(new Event('input'))}""")
    expect(clock).to_have_text("+0 d 00∶00∶30")
    assert canvas.screenshot() == start
    # The first half-minute lies inside the dwell, not at half a turn.
    switch = page.locator("#switchMesh")
    switch.click()
    expect(page.locator(".mesh-trace")).to_be_visible()
    bar = page.locator(".mesh-motion")
    expect(bar.locator("input")).to_have_value("0.1")
    angles = bar.locator(".motion-ratio span")
    read = "labels => labels.map(e => parseFloat(e.style.getPropertyValue('--angle')))"
    assert angles.evaluate_all(read) == [0, 0]
    # At .85 minutes the release is halfway through a 60:61 engagement.
    bar.locator("input").evaluate("s=>{s.value=.17;s.dispatchEvent(new Event('input'))}")
    a, b = angles.evaluate_all(read)
    assert abs(a + .5*61/60) < 1e-8 and abs(b - .5) < 1e-8, (a, b)
    switch.click()
    expect(clock).to_have_text("+0 d 00∶00∶51", timeout=60000)
    expect(speed).to_have_value("5")
    expect(play).to_have_text("Play" if lang == "en" else "Přehrát")
    slider.press("End")
    assert canvas.screenshot() != start
    play.click()
    expect(clock).not_to_have_text("+0 d 00∶05∶00")
    frame.locator('[data-pair="going-2"]').click()
    expect(speed).to_have_value("5")
    expect(play).to_have_text("Pause" if lang == "en" else "Pauza")
    play.click()
    page.locator("#tabs button").filter(has_text=re.compile("^E")).click()
    expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-going-2$"))
    print(f"PASS: Prague {lang}, eight pairs, both gears moving, close-ups, steps and gallery round trip")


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
            for language in ("cs", "en"):
                base = f"http://localhost:{server.server_port}/"
                verify(page, base, language)
                verify_meshes(page, base, language)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
