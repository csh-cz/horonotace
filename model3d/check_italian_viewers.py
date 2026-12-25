"""Exercise the Italian 3D models in the gallery (Playwright Chromium and Pillow)."""
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# Driver teeth (or worm starts), driven teeth and period in the displayed frame.
PAIRS = {
    "cremona-torrazzo": {
        "r1-2": (7, 168, "1 d"), "r3-4": (40, 40, "1 d"), "r4-5": (40, 37, "22.2 h"),
        "r6-7": (6, 177, "27.29 d"), "r8-9": (6, 180, "30 d"), "r10-11": (24, 292, "365 d"),
        "r12-13": (8, 8, "30 d"), "r14-15": (18, 24, "40 d"), "r16-17": (1, 180, "7200 d"),
    },
    "clusone-fanzago": {
        "c1-2": (8, 32, "8 h"), "c3-5": (19, 57, "1 d"), "c3-4": (19, 59, "1.04 d"),
        "c6-7": (20, 40, "59 d"), "c8-9": (15, 36, "141.6 d"),
        "c10-11": (26, 67, "364.89 d"), "c-fg": (40, 40, "29.5 d"),
    },
}


def masks(canvas):
    red, green, blue = Image.open(BytesIO(canvas.screenshot())).convert("RGB").split()
    return [ImageChops.subtract(a, b).point(lambda v: 255 if v > 55 else 0)
            for a, b in [(red, blue), (green, red)]]


def verify(page, base, city, lang, width):
    en = lang == "en"
    page.set_viewport_size({"width": width, "height": 800})
    url = f"{base}/gallery.html?example={city}&layer=3D&lang={lang}"
    page.goto(url + "&pair=unknown")
    frame = page.frame_locator("#player iframe")
    canvas, clock, play = [frame.locator(s) for s in ("canvas", "#time", "#play")]
    speed, view = frame.locator("#speed"), frame.locator("#view")
    expect(clock).to_contain_text("+0 d", timeout=60000)
    expect(page).not_to_have_url(re.compile("pair="))
    speed.select_option(index=2)
    original = speed.input_value()
    expect(frame.locator("#openMeshes")).to_have_text("Select a mesh" if en else "Vybrat záběr")
    frame.locator("#openMeshes").click()
    pairs = PAIRS[city]
    expect(frame.locator("[data-pair]:visible")).to_have_count(len(pairs))
    expect(view).to_have_value("mesh")
    for key, (driver, driven, period) in pairs.items():
        button = frame.locator(f'[data-pair="{key}"]')
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(button).to_contain_text(f"{driver} → {driven}")
        detail = frame.locator("#detail").inner_text()
        assert detail.replace(",", "." if not en else "").replace("\xa0", "").endswith(period), (key, detail)
        expect(page).to_have_url(re.compile("pair=" + key))
        expect(page.locator("#openModel")).to_have_attribute("href", re.compile("pair=" + key))
        expect(page.locator("#nEd")).to_have_attribute("href", re.compile("pair=" + key))
        expect(page.locator("#nEd")).to_have_attribute("href", re.compile("layer=E"))
        assert frame.locator("body").evaluate(
            "b=>b.scrollWidth<=innerWidth && b.scrollHeight<=innerHeight+1 && b.querySelector('canvas').clientHeight>=180"
        ), (key, lang, width)
        frame.locator("#reset").click()
        expect(clock).to_have_text("+0 d 00∶00∶00")
        initial = masks(canvas)
        if width == 320:
            frame.locator("input").evaluate("s=>{s.value=.37;s.dispatchEvent(new Event('input'))}")
        else:
            play.click()
            expect(clock).not_to_have_text("+0 d 00∶00∶00")
            play.click()
        expect(clock).not_to_have_text("+0 d 00∶00∶00")
        expect(play).to_have_text("Play" if en else "Přehrát")
        paused = clock.inner_text()
        later = masks(canvas)
        for before, after in zip(initial, later):
            assert before.getbbox() and after.getbbox(), (lang, key, "missing gear")
            assert ImageChops.difference(before, after).getbbox(), (lang, key, "stationary gear")
        frame.locator("#zoom").click()
        expect(frame.locator("#zoom")).to_have_text("Tooth detail" if en else "Detail zubů")
        for full, close in zip(masks(canvas), later):
            assert full.getbbox() and ImageChops.difference(full, close).getbbox(), (key, "whole pair")
        frame.locator("#zoom").click()
        expect(clock).to_have_text(paused)
        print("PASS", lang, width, key, period, flush=True)

    speed.select_option(index=0)
    frame.locator("#overview").click()
    expect(speed).to_have_value(original)
    expect(page).not_to_have_url(re.compile("pair="))
    expect(frame.locator("#meshPanel")).to_be_hidden()
    view.select_option(index=0)
    expect(frame.locator("#focus")).not_to_be_empty()
    if city == "clusone-fanzago":
        expect(frame.locator("#mark")).to_be_visible()
    view.select_option("mesh")
    last = next(reversed(pairs))
    selected = frame.locator(f'[data-pair="{last}"]')
    selected.press("Enter")
    expect(page).to_have_url(re.compile("pair=" + last))
    other = "cs" if en else "en"
    page.locator(f'[data-l="{other}"]').click()
    expect(frame.locator("html")).to_have_attribute("lang", other)
    expect(selected).to_have_attribute("aria-pressed", "true", timeout=60000)
    expect(page).to_have_url(re.compile("pair=" + last))

    page.locator("#tabs button").filter(has_text=re.compile("^E")).click()
    expect(page.locator("#view")).to_have_attribute("src", re.compile("#mesh-" + last + "$"))
    first = next(iter(pairs))
    page.locator(f'#meshes [data-pair="{first}"]').click()
    page.get_by_role("button", name="3D model").click()
    expect(frame.locator(f'[data-pair="{first}"]')).to_have_attribute("aria-pressed", "true", timeout=60000)
    selected.click()
    expect(page.locator("#openModel")).to_have_attribute("href", re.compile("pair=" + last))

    if width == 320:
        # Open the shared link outside the gallery, then rotate a small phone.
        page.goto(page.locator("#openModel").get_attribute("href"))
        expect(page.locator(f'[data-pair="{last}"]')).to_have_attribute("aria-pressed", "true", timeout=60000)
        page.set_viewport_size({"width": 568, "height": 320})
        assert page.locator("canvas").evaluate("c=>c.clientHeight>=180 && c.clientWidth>=250")
        assert all(mask.getbbox() for mask in masks(page.locator("canvas")))
        page.set_viewport_size({"width": 1100, "height": 720})
        page.locator("#overview").click()
        page.locator("#reset").click()
        expect(page.locator("#time")).to_have_text("+0 d 00∶00∶00")
        page.locator("canvas").click()
        expect(page.locator("#meshPanel")).to_be_visible()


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
            for width in (320, 1152):
                for lang in ("cs", "en"):
                    for city in PAIRS:
                        verify(page, f"http://localhost:{server.server_port}", city, lang, width)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
