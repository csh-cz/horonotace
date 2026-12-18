"""Run the public site and the real Pyodide editor in headless Chromium."""
import re
import struct
import xml.etree.ElementTree as ET
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]


def check_downloads(page):
    button = page.get_by_role("button", name="Download")

    def download(extension):
        page.locator("#format").select_option(extension)
        with page.expect_download(timeout=60_000) as event:
            button.click()
        file = event.value
        if file.suggested_filename != f"vezni-jici-bici-C-en-web.{extension}":
            raise RuntimeError(f"Unexpected download name: {file.suggested_filename}")
        return file.path().read_bytes()

    svg = ET.fromstring(download("svg"))
    if (svg.tag != "{http://www.w3.org/2000/svg}svg" or svg.get("width") != "155.000mm"
            or "97" not in list(svg.itertext())):
        raise RuntimeError("The SVG must preserve the edited tooth count and physical size")
    png = download("png")
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(">I", png[16:20])[0] != 3508:
        raise RuntimeError("Invalid PNG export")
    pdf = download("pdf")
    if not pdf.startswith(b"%PDF-") or not pdf.rstrip().endswith(b"%%EOF") or b"/Image" not in pdf:
        raise RuntimeError("Missing or incomplete PDF diagram")

    model = page.locator("#ed")
    valid = model.input_value()
    model.fill("bad: [")
    expect(button).to_be_disabled()
    expect(page.locator("#chip.err")).to_be_visible()
    expect(button).to_be_disabled()
    model.fill(valid)
    expect(button).to_be_enabled()
    print("PASS: SVG, PNG, PDF and invalid input recovery")


def check_site(page, base):
    page.goto(base + "?lang=cs")
    expect(page.get_by_role("heading", level=1)).to_contain_text("hodinový stroj")
    page.get_by_role("link", name="Jak začít").click()
    expect(page.locator("#navod")).to_be_in_viewport()
    page.get_by_role("link", name="Porovnejte pohledy").click()
    expect(page.locator("#galerie")).to_be_in_viewport()
    view = page.locator("#view")

    def diagram(path):
        expect(view).to_have_attribute("src", "render/" + path)
        view.evaluate("img => img.decode()")

    diagram("cech-1525.svg")
    page.get_by_role("button", name="E · čelní pohled").click()
    diagram("cech-1525-front.svg")
    page.get_by_role("button", name="D · číselník").click()
    diagram("cech-1525-cifernik.svg")
    page.get_by_role("button", name="English").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.get_by_role("button", name="print", exact=True).click()
    diagram("styly/tisk/cech-1525-cifernik-en.svg")
    page.get_by_role("link", name="Live editor").click()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    expect(page.locator("#tD")).to_have_class(re.compile(r"\bon\b"))
    expect(page.locator("#styl")).to_have_value("tisk")
    expect(page.locator("#ed")).to_have_value(re.compile("Jakuba Čecha"))
    page.locator("#nGal").click()
    diagram("styly/tisk/cech-1525-cifernik-en.svg")
    page.get_by_role("link", name="Home", exact=True).click()
    page.get_by_role("link", name="Table clock by Jakub Čech, 1525").click()
    diagram("cech-1525-cifernik-en.svg")

    page.get_by_role("link", name="First steps").click()
    # Follow the same edit described in the getting-started guide.
    page.get_by_role("link", name="Change a tooth count").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    model = page.locator("#ed")
    expect(page.locator("#bstr")).to_contain_text("96.hlavni")
    model.fill(model.input_value().replace("zuby: 96", "zuby: 97", 1))
    expect(page.locator("#bstr")).to_contain_text("97.hlavni")
    labels = page.locator('#stage svg text:not([aria-hidden="true"])')
    expect(labels.filter(has_text=re.compile("^97$"))).to_be_visible()
    check_downloads(page)
    page.locator("#nGal").click()
    expect(page.locator("#galerie")).to_be_in_viewport()
    diagram("vezni-jici-bici-en.svg")
    print("PASS: guide, gallery, language, editor and return to gallery")


def check_editor(page, base):
    page.goto(base + "app/macos/tests/web_editor.html", wait_until="domcontentloaded")
    result = page.locator("#result")
    expect(result).to_have_text(re.compile(r"^(PASS|FAIL\b)"), timeout=120_000)
    if result.inner_text() != "PASS":
        raise RuntimeError(result.inner_text())
    print("PASS: live preview, linear notation and YAML diagnostics")


def main():
    handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
    with ThreadingHTTPServer(("localhost", 0), handler) as server, sync_playwright() as pw:
        base = f"http://localhost:{server.server_port}/"
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            browser = pw.chromium.launch()
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("requestfailed", lambda request: print(request.url, request.failure))
            check_site(page, base)
            check_editor(page, base)
            if errors:
                raise RuntimeError("\n".join(errors))
            browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
