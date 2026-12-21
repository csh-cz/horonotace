"""Exercise the actual WebGL model in Chromium with the web test dependencies."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread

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
    page.locator("#tabs button").first.click()
    expect(page.locator("#player iframe")).to_have_count(0)
    print(f"PASS: Prague {lang}, seven views, isolation, lunar correction, fly and time controls")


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
                verify(page, f"http://localhost:{server.server_port}/", language)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
