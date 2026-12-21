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
    page.goto(base + f"gallery.html?example=orloj-astrolab&layer=E&lang={lang}&pair=zodiac")
    page.get_by_role("button", name="3D model").click()
    frame = page.frame_locator("#player iframe")
    clock, play = frame.locator("#time"), frame.locator("#play")
    canvas, view = frame.locator("canvas"), frame.locator("#view")
    expect(clock).to_contain_text("+0 d", timeout=60000)
    expect(play).to_have_text("Play" if lang == "en" else "Přehrát")
    expect(frame.locator('[data-pair="zodiac"]')).to_have_attribute("aria-pressed", "true")
    start = clock.inner_text()
    frames = set()
    for role, count in (("sun",366), ("zodiac",365), ("moon",379)):
        button = frame.locator(f'[data-pair="{role}"]')
        button.click()
        expect(button).to_contain_text(f"24 → {count}")
        expect(page).to_have_url(re.compile("pair="+role))
        for link in ("#nEd","#openModel"):
            expect(page.locator(link)).to_have_attribute("href", re.compile("pair="+role))
        assert frame.locator("body").evaluate("b=>b.scrollWidth<=innerWidth && b.scrollHeight<=innerHeight+1")
        frames.add(canvas.screenshot())
    assert len(frames) == 3
    view.select_option("mesh")
    expect(frame.locator("#speed")).to_have_js_property("selectedIndex", 0)
    initial = canvas.screenshot()
    frame.locator("input").press("End")
    expect(clock).to_contain_text("00∶05∶00")
    assert initial != canvas.screenshot()
    frame.locator('[data-pair="sun"]').click()
    expect(clock).to_contain_text("00∶05∶00")
    frame.locator('[data-pair=""]').click()
    expect(view).to_have_value("assembly")
    expect(page).not_to_have_url(re.compile("pair="))
    expect(frame.locator("#speed")).to_have_value("0.25")
    for mode in ("side", "drive", "front"):
        view.select_option(mode)
        frames.add(canvas.screenshot())
    assert len(frames) == 6
    frame.locator("#reset").click()
    expect(clock).to_have_text(start)
    # From the front, the gold wheel is closest. Tap its upper rim.
    size = canvas.bounding_box()
    w, h = size["width"], size["height"]
    scale = min(w/.475, h/.407)
    canvas.click(position={"x":w/2-.017*scale, "y":h/2-.174*scale})
    expect(page).to_have_url(re.compile("pair=sun"))
    play.click()
    expect(clock).not_to_have_text(start)
    play.click()
    paused = clock.inner_text()
    frame.locator('[data-pair="moon"]').click()
    expect(clock).to_have_text(paused)
    page.locator("#tabs button").filter(has_text=re.compile("^E")).click()
    expect(page.locator("#player iframe")).to_have_count(0)
    expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-moon$"))
    print(f"PASS: {lang} pair selection, views, time, picking and gallery round trip")


if __name__ == "__main__":
    with ThreadingHTTPServer(("localhost", 0),partial(SimpleHTTPRequestHandler,directory=ROOT)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        try:
            for language in ("cs","en"):
                verify(page, f"http://localhost:{server.server_port}/", language)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
