"""Run the public site and the real Pyodide editor in headless Chromium."""
import re
import xml.etree.ElementTree as ET
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit

import pypdfium2 as pdfium
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]


def preview_pixels(page):
    # Rasterize the live DOM independently of the download code and the exported SVG.
    url = page.locator("#stage svg").evaluate("""async svg => {
        const {width, height} = svg.viewBox.baseVal;
        const scale = 3508 / Math.max(width, height);
        const copy = svg.cloneNode(true);
        copy.setAttribute("width", (width * scale).toFixed(3) + "px");
        copy.setAttribute("height", (height * scale).toFixed(3) + "px");
        const img = new Image();
        img.src = "data:image/svg+xml," + encodeURIComponent(new XMLSerializer().serializeToString(copy));
        await img.decode();
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(width * scale);
        canvas.height = Math.round(height * scale);
        canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL();
    }""")
    return Image.open(BytesIO(b64decode(url.split(",", 1)[1]))).convert("RGBA")


def check_png(data, expected):
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        if image.size != expected.size or max(image.size) != 3508:
            raise RuntimeError(f"Incorrect PNG size: {image.size}")
        pixels = image.convert("RGBA")
    visible = Image.new("L", pixels.size, "white")
    visible.paste(pixels.convert("L"), mask=pixels.getchannel("A"))
    dark, light = visible.getextrema()
    if light - dark < 100:
        raise RuntimeError("The PNG lacks contrast between ink and paper")
    if ImageChops.difference(pixels, expected).getbbox(alpha_only=False):
        raise RuntimeError("PNG differs from the current preview")
    return pixels


def check_pdf(data, png):
    if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        raise RuntimeError("Missing or incomplete PDF")
    with pdfium.PdfDocument(data) as document:
        if len(document) != 1:
            raise RuntimeError("Expected one PDF page")
        page = document[0]
        mm = 72 / 25.4
        width, height = page.get_size()
        a4 = (297, 210) if png.width > png.height else (210, 297)
        if abs(width / mm - a4[0]) > 0.1 or abs(height / mm - a4[1]) > 0.1:
            raise RuntimeError(f"Incorrect PDF page size or orientation: {page.get_size()}")
        images = [obj for obj in page.get_objects() if isinstance(obj, pdfium.PdfImage)]
        if len(images) != 1 or images[0].get_px_size() != png.size:
            raise RuntimeError("Expected one full-resolution diagram in the PDF")
        bitmap = images[0].get_bitmap().to_pil().convert("RGB")
        if ImageChops.difference(bitmap, png.convert("RGB")).getbbox():
            raise RuntimeError("Embedded PDF image differs from the PNG")

        # A page can embed the right bitmap but hide, crop or misplace it.
        rendered = page.render().to_pil().convert("RGB")
        paper = Image.new("RGB", rendered.size, "white")
        fit = min((width - 20 * mm) / png.width, (height - 20 * mm) / png.height)
        diagram = png.resize((round(png.width * fit), round(png.height * fit)))
        paper.paste(diagram, ((paper.width - diagram.width) // 2, (paper.height - diagram.height) // 2), diagram)
        # Compare thumbnails to tolerate subpixel rounding at the image edges.
        diff = ImageChops.difference(rendered.resize((160, 160)), paper.resize((160, 160)))
        if max(ImageStat.Stat(diff).mean) > 3:
            raise RuntimeError("The PDF must visibly center the diagram within 10 mm margins")


def download(page, stem, extension):
    page.locator("#format").select_option(extension)
    with page.expect_download(timeout=60_000) as event:
        page.locator("#download").click()
    file = event.value
    if file.suggested_filename != f"{stem}.{extension}":
        raise RuntimeError(f"Unexpected download name: {file.suggested_filename}")
    return file.path().read_bytes()


def check_downloads(page):
    button = page.get_by_role("button", name="Download")
    stem = "vezni-jici-bici-C-en-web"
    svg = ET.fromstring(download(page, stem, "svg"))
    if (svg.tag != "{http://www.w3.org/2000/svg}svg" or svg.get("width") != "155.000mm"
            or "97" not in list(svg.itertext())):
        raise RuntimeError("The SVG must preserve the edited tooth count and physical size")
    expected = preview_pixels(page)
    png = check_png(download(page, stem, "png"), expected)
    check_pdf(download(page, stem, "pdf"), png)

    model = page.locator("#ed")
    valid = model.input_value()
    model.fill("bad: [")
    expect(button).to_be_disabled()
    expect(page.locator("#chip.err")).to_be_visible()
    expect(button).to_be_disabled()
    model.fill(valid)
    expect(button).to_be_enabled()
    print("PASS: SVG, PNG, PDF and invalid input recovery")


def check_dial_availability(page):
    button = page.locator("#download")
    model = page.locator("#ed")
    tower = model.input_value()
    page.locator("#tD").click()
    for lang, message in (("cs", "Číselník není k dispozici"), ("en", "Dial unavailable")):
        page.locator(f'#lang [data-l="{lang}"]').click()
        for style in ("tisk", "tisk-barva", "prezentace", "web"):
            page.locator("#styl").select_option(style)
            expect(page.locator("#chip.unavailable")).to_have_text(message)
            expect(page.locator('#stage svg [data-placeholder="dial"]')).to_be_visible()
            for fmt in ("svg", "png", "pdf"):
                page.locator("#format").select_option(fmt)
                expect(button).to_be_disabled()

    # A template name alone is insufficient. Verify both transitions on layer D.
    rings = tower.replace('horonotace: "0.1"', 'horonotace: "0.2"').replace(
        "type: dial,", "type: dial, template: rings,", 1)
    for fields in ("", " rings: [],"):
        model.fill(rings.replace("template: rings,", "template: rings," + fields))
        expect(page.locator("#chip.unavailable")).to_be_visible()
        expect(page.locator("#stage")).to_contain_text("at least one ring")
        for fmt in ("svg", "png", "pdf"):
            page.locator("#format").select_option(fmt)
            expect(button).to_be_disabled()
        model.fill(rings.replace("template: rings,",
                                 "template: rings, rings: [{kind: hours, outer: 240, count: 12}],"))
        expect(button).to_be_enabled()
        svg = ET.fromstring(download(page, "vezni-jici-bici-D-en-web", "svg"))
        if svg.find(".//{*}circle") is None or svg.find(".//*[@data-placeholder]") is not None:
            raise RuntimeError("A completed ring model must export the dial")

    # Changing the model can provide or remove a template without changing layers.
    model.fill(tower.replace("type: dial,", "type: dial, template: concentric,", 1))
    expect(button).to_be_enabled()
    model.fill(tower)
    expect(page.locator("#chip.unavailable")).to_be_visible()
    expect(button).to_be_disabled()
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#ex").select_option(label="Table clock by Jakub Čech (1525)")
    expect(page.locator("#tD")).to_have_class(re.compile(r"\bon\b"))
    expect(button).to_be_enabled()
    page.locator("#ex").select_option(label="Tower clock (going + striking)")
    expect(page.locator("#chip.unavailable")).to_be_visible()
    expect(button).to_be_disabled()
    page.locator("#tC").click()
    expect(button).to_be_enabled()
    print("PASS: missing dial, all formats and recovery by model, example and layer")


def check_specification(page, base):
    page.goto(base + "?lang=cs")
    page.locator("#nSpec").click()
    expect(page).to_have_url(base + "spec/index.html")
    page.locator('#contents [href="#sec-4"]').click()
    for lang in ("cs", "en"):
        expect(page.locator("html")).to_have_attribute("lang", lang)
        expect(page.locator("#sec-4")).to_be_in_viewport()
        expect(page.locator("article h2")).to_have_count(16)
        expect(page.locator("article table").first).to_be_visible()
        for img in page.locator("article img").all():
            img.evaluate("img => img.decode()")
        prefix = "../examples/en/" if lang == "en" else "../examples/"
        expect(page.locator('article a[href$="cech-1525.yaml"]')).to_have_attribute(
            "href", prefix + "cech-1525.yaml")
        if lang == "cs":
            page.locator("#switch").click()
    expect(page).to_have_url(base + "spec/en.html#sec-4")
    print("PASS: local specification, chapters, language, figures and model links")


def show_yaml(page):
    """Start in the form, then deliberately switch to the source editor."""
    expect(page.locator("#clockGroup")).to_be_visible(timeout=25_000)
    expect(page.locator("#ed")).to_be_hidden()
    page.locator("#formToggle").click()
    expect(page.locator("#ed")).to_be_visible()


def check_models(page, base):
    page.goto(base + "editor.html?lang=en")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    expect(page.locator("#clockGroup")).to_be_visible(timeout=25_000)
    model = page.locator("#ed")
    examples = ROOT / "examples"
    names = {path.name for path in examples.glob("*.yaml")}
    for option in page.locator("#ex option").all():
        page.locator("#ex").select_option(option.get_attribute("value"))
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(page.locator("#clockForm")).to_be_visible(timeout=25_000)
        name = parse_qs(urlsplit(page.url).query)["example"][0] + ".yaml"
        names.remove(name)
        expect(model).to_have_value((examples / "en" / name).read_text())
        if name == "ukazka-prehled.yaml":
            expect(page.locator("#tOverview.on")).to_be_visible()
            expect(page.locator("#tD")).to_be_visible()
            expect(page.locator("#stage svg")).to_be_visible()
    if names:
        raise RuntimeError(f"Examples missing from the editor: {names}")
    page.locator("#ex").select_option("0")
    expect(model).to_have_value((examples / "en/vezni-jici-bici.yaml").read_text())
    page.locator('#lang [data-l="cs"]').click()
    source = (examples / "vezni-jici-bici.yaml").read_text()
    expect(model).to_have_value(source)
    draft = source.replace("zuby: 96", "zuby: 97", 1)
    show_yaml(page)
    model.fill(draft)
    page.locator('#lang [data-l="en"]').click()
    expect(page.locator("#bstr")).to_contain_text("97.great")
    expect(model).to_have_value(draft)
    expect(page.locator("#nSpec")).to_have_attribute("href", "spec/en.html")
    print("PASS: all English examples, clean language switch and edits preserved")

    syntax = page.locator("#syntax")
    syntax.select_option("en")
    expect(model).to_have_value(re.compile(r"97\.great"))
    syntax.select_option("yaml")
    model.fill(draft.replace("zuby: 97", "zuby: 98", 1))
    syntax.select_option("en")
    expect(model).to_have_value(re.compile(r"98\.great"))
    syntax.select_option("yaml")
    model.fill(draft)
    syntax.select_option("en")
    english = "G: 96/12-90/12-Ew30"
    czech = "J: 96/12-90/12-Kk30"
    model.fill(english)
    expect(page.locator("#bstr")).to_have_text(english)
    page.locator("#calcLabel").click()
    expect(page.locator("#results")).to_contain_text("h-1 → h-3    60")
    diagram = page.locator("#stage svg").inner_html()
    syntax.select_option("cs")
    model.fill(czech)
    expect(page.locator("#bstr")).to_have_text(english)
    expect(page.locator("#chip.ok")).to_be_visible()
    if page.locator("#stage svg").inner_html() != diagram:
        raise RuntimeError("English and Czech train inputs disagree")
    page.locator('#lang [data-l="cs"]').click()
    expect(page.locator("#bstr")).to_have_text(czech)
    model.fill("J: 96/")
    expect(page.locator("#chip.err")).to_be_visible()
    expect(page.locator("#download")).to_be_disabled()
    syntax.select_option("en")
    expect(model).to_have_value(english)
    expect(page.locator("#bstr")).to_have_text(czech)
    syntax.select_option("cs")
    expect(model).to_have_value("J: 96/")
    syntax.select_option("yaml")
    expect(model).to_have_value(draft)
    expect(page.locator("#bstr")).to_contain_text("97.hlavni")
    print("PASS: Czech and English linear input, calculation, syntax error and YAML recovery")


def check_yaml_conversion(page, base):
    page.goto(base + "editor.html?input=yaml&lang=cs&example=cremona-torrazzo&layer=C")
    editor, button = page.locator("#ed"), page.locator("#convertYaml")
    expect(page.locator("#boot")).to_be_hidden(timeout=90_000)
    expect(editor).to_be_visible()
    expect(page.locator("#clockForm")).to_be_hidden()
    expect(button).to_be_enabled(timeout=90_000)
    initial = page.viewport_size
    try:
        page.set_viewport_size({"width": 390, "height": 844})
        source = editor.input_value().replace("zuby: 168", "zuby: 169", 1) + "\n# typ: kolo 🕰\n"
        assert "zuby: 169" in source
        editor.fill(source)
        expect(button).to_have_text("YAML do angličtiny")
        button.click()
        expect(button).to_have_text("YAML do češtiny")
        expect(page.locator("#suggestYaml")).to_have_text("Doplnit · EN")
        expect(page.locator("html")).to_have_attribute("lang", "cs")
        english = editor.input_value()
        for value in ("type: astronomical-clock", "teeth: 169", "kind: draconic-month",
                      "id: drakonicky-mesic", "# typ: kolo 🕰"):
            assert value in english, value
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('#lang [data-l="en"]').click()
        expect(button).to_have_text("YAML to Czech")
        expect(editor).to_have_value(english)
        page.locator("#syntax").select_option("en")
        expect(button).to_be_hidden()
        editor.fill("G: 96/12-Ew30")
        page.locator("#syntax").select_option("yaml")
        expect(editor).to_have_value(english)
        button.click()
        expect(editor).to_have_value(source)
        expect(button).to_have_text("YAML to English")
        expect(page.locator("html")).to_have_attribute("lang", "en")
        page.locator("#syntax").select_option("en")
        expect(editor).to_have_value("G: 96/12-Ew30")
        page.locator("#syntax").select_option("yaml")
        editor.fill('horonotace: "0.3"\nstroj: [')
        expect(page.locator("#chip.err")).to_be_visible()
        expect(button).to_be_disabled()
        ambiguous = 'horonotace: "0.3"\nstroj: {prvky: [{typ: &t kolo, id: *t, zuby: 12}]}'
        editor.fill(ambiguous)
        expect(button).to_be_enabled()
        button.click()
        expect(page.locator("#convertError")).to_contain_text("unchanged")
        expect(editor).to_have_value(ambiguous)
        editor.fill(source)
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(page.locator("#convertError")).to_be_empty()
        print("PASS: YAML conversion, comments, IDs, independent UI and drafts, safe failure")
    finally:
        page.set_viewport_size(initial)


def check_mounting(page, lang):
    model, download = page.locator("#ed"), page.locator("#download")
    results = page.locator("#results")
    page.locator("#calcLabel").click()
    for folder, count, field, fixed, loose in (
            ("en", "teeth: 96", "mounting", "fixed", "loose"),
            ("", "zuby: 96", "ulozeni", "pevne", "volne")):
        source = (ROOT / "examples" / folder / "vezni-jici-bici.yaml").read_text(encoding="utf-8")

        def fill(value):
            model.fill(source.replace(count, f"{count}, {field}: {value}", 1))

        fill(fixed)
        expect(results).to_contain_text("h-barrel-j → h-krokove    480")
        for bad in ("loosee", "volne" if folder else "loose"):
            fill(bad)
            expect(page.locator("#chip.err")).to_be_visible()
            expect(page.locator("#stage .err")).to_contain_text(field)
            expect(page.locator("#stage .err")).to_contain_text(loose)
            expect(page.locator("#stage svg")).to_have_count(0)
            expect(page.locator("#bstr")).to_have_text("—")
            expect(results).to_be_empty()
            expect(download).to_be_disabled()
            fill(loose)
            expect(page.locator("#chip.ok")).to_be_visible()
            expect(results).to_contain_text("h-barrel-b → h-vetrnik")
            expect(results).not_to_contain_text("h-barrel-j → h-krokove")
            expect(download).to_be_enabled()
    page.locator("#calcLabel").click()
    print(f"PASS: mobile {lang} rejects foreign and misspelled mounting values before export and calculation")


def check_yaml_inputs(page, lang):
    model = page.locator("#ed")
    line = page.locator("#bstr")
    download = page.locator("#download")
    for body in ("stroj: {prvky: [{id: a, typ: kolo, teeth: 96}]}",
                 "stroj: {prvky: [{id: a, typ: kolo, zuby: 96, teeth: 8}]}",
                 "movement: {elements: [{id: a, type: wheel, zuby: 96}]}",
                 "stroj: {prvky: [{id: a, typ: sroub-bez-konce, chody: 0}]}",
                 "movement: {elements: [{id: a, type: worm, starts: 0}]}",
                 "stroj: {prvky: [{id: a, typ: kolo, zuby: 0}]}",
                 "stroj: {prvky: [{id: a, typ: segment, zuby: 120, zuby_segmentu: -1}]}",
                 "movement: {elements: [{id: a, type: sector, teeth: 120, sector_teeth: -1}]}",
                 "movement: {elements: [{id: a, type: wheel, teeth: 0}]}"):
        model.fill('horonotace: "0.3"\n' + body)
        expect(page.locator("#chip.err")).to_be_visible()
        expect(download).to_be_disabled()
        expect(line).to_have_text("—")
    model.fill('horonotace: "0.3"\nmovement: {elements: [{id: a, type: worm, starts: 1}]}')
    expect(line).to_have_text("J: Sk1" if lang == "cs" else "G: Wo1")
    expect(download).to_be_enabled()

    page.locator('[data-t="D"]').click()
    for folder, names in (("en", "texts: {aries: STAR, beran: NOTE}"),
                          ("", "texty: {beran: STAR, aries: NOTE}")):
        source = (ROOT / "examples" / folder / "cech-1525.yaml").read_text(encoding="utf-8")
        model.fill(re.sub(r"(texty|texts): .*", names, source))
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(download).to_be_enabled()
        expect(page.locator("#stage svg text:not([aria-hidden])", has_text=re.compile("^STAR$"))).to_have_count(1)
        expect(page.locator("#stage svg text", has_text=re.compile("^NOTE$"))).to_have_count(0)
        expect(page.locator("#stage svg")).to_contain_text("NOTE")
    page.locator('[data-t="C"]').click()
    print(f"PASS: mobile {lang} YAML, reserved fields, invalid counts and free inscription keys")


def check_notation_inputs(page, base):
    initial = page.viewport_size
    model, syntax = page.locator("#ed"), page.locator("#syntax")
    line, download_button = page.locator("#bstr"), page.locator("#download")
    try:
        for lang, label, worm in (("cs", "J", "Sk"), ("en", "G", "Wo")):
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(base + "editor.html?input=yaml&lang=" + lang)
            expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
            check_mounting(page, lang)
            check_yaml_inputs(page, lang)
            model.fill('horonotace: "0.1"\nmovement: {elements: [{id: a, typ: kolo}]}')
            expect(page.locator("#chip.err")).to_be_visible()
            expect(download_button).to_be_disabled()
            model.fill("""horonotace: "0.3"
stroj:
  prvky: [{id: a, typ: worm, zuby: 3}, {id: b, typ: kolo, zuby: 96}]
  hridele: [{id: x, nese: [a]}, {id: y, nese: [b]}]
  vazby: [{typ: zaber, z: a, do: b}]
""")
            expected = "G: <x-worm>3/96" if lang == "en" else "J: <worm>3/96"
            expect(line).to_have_text(expected)
            syntax.select_option("en")
            expect(model).to_have_value("G: <x-worm>3/96")
            expect(page.locator("#chip.ok")).to_be_visible()
            expect(line).to_have_text(expected)
            syntax.select_option(lang)
            valid, foreign = ("plates", "desky") if lang == "en" else ("desky", "plates")
            for name in (foreign, "platse"):
                model.fill(f"[{name}] {label}: 96/12")
                expect(page.locator("#chip.err")).to_be_visible()
                expect(page.locator("#stage .err")).to_contain_text(valid)
                expect(download_button).to_be_disabled()
            model.fill(f"[{valid}] {label}: 96/12")
            expect(line).to_have_text(f"[{valid}] {label}: 96/12")
            expect(download_button).to_be_enabled()
            for token in (worm + "0", "0"):
                model.fill(f"{label}: {token}/96")
                expect(page.locator("#chip.err")).to_be_visible()
                expect(download_button).to_be_disabled()
                expect(line).to_have_text("—")
                valid = f"{label}: {worm}1/96"
                model.fill(valid)
                expect(line).to_have_text(valid)
                expect(download_button).to_be_enabled()
            for width, height in ((844, 390), (320, 568)):
                page.set_viewport_size({"width": width, "height": height})
                expect(model).to_have_value(valid)
                expect(line).to_have_text(valid)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(f"PASS: mobile {lang} input, custom type, wrong key and zero-count recovery")
    finally:
        page.set_viewport_size(initial)


def check_initial_failure(page, base):
    url = base + "editor.html?lang=cs&example=vezni-jici-bici&styl=web"
    source = (ROOT / "examples/vezni-jici-bici.yaml").read_text()
    model = page.locator("#ed")
    for edited in (True, False):
        page.route("**/examples/vezni-jici-bici.yaml", lambda route: route.abort(), times=1)
        page.goto(url)
        expect(page.locator("#chip.err")).to_be_visible(timeout=90_000)
        expect(page.locator("#stage")).to_contain_text("Failed to fetch")
        if edited:
            draft = source.replace("id: p-stredni,", "id: p-stredni, ulozeni: volne,")
            draft = draft.replace('perioda: "1 h"', '').replace('perioda: "1 min"', '') + "\n# draft\n"
            model.fill(draft)
            expect(page.locator("#chip.ok")).to_be_visible()
        page.locator('#lang [data-l="en"]').click()
        expect(page.locator("#chip.ok")).to_be_visible()
        if edited:
            expect(model).to_have_value(draft)
            page.locator("#calcLabel").click()
            results = page.locator("#results")
            expect(results).to_contain_text("missing teeth or period")
            expect(results).not_to_contain_text("h-barrel-j → h-krokove")
            model.fill(draft + "    - {typ: zaber, z: p-stredni, do: stredni-kolo}\n")
            expect(results).to_contain_text("same arbor (h-stredni)")
            expect(results).not_to_contain_text("Train ratio")
            coupled = draft.replace("id: pocitadlo,", "id: pocitadlo, ulozeni: volne,")
            for arbor in ("h-stredni", "h-pocitadlo"):
                coupled = coupled.replace(f"id: {arbor},", f"id: {arbor}, osa: common,")
            model.fill(coupled + "    - {typ: spojka, druh: pevna, z: p-stredni, do: pocitadlo}\n")
            expect(results).to_contain_text("missing teeth or period")
            expect(results).not_to_contain_text("h-barrel-j → h-krokove")
            idler = draft.replace("z: stredni-kolo, do: p-treti", "z: p-stredni, do: p-treti")
            idler = idler.replace("[p-stredni, stredni-kolo]", "[stredni-kolo]")
            model.fill(idler.replace("[p-vetrnik, vetrnik]", "[p-vetrnik, vetrnik, p-stredni]"))
            expect(results).to_contain_text("450 beats/h")
            expect(results).to_contain_text("h-barrel-b → h-vetrnik    336")
            model.fill(draft.replace("ulozeni: volne", "ulozeni: pevne"))
            expect(results).to_contain_text("3600 beats/h")
        else:
            expect(model).to_have_value((ROOT / "examples/en/vezni-jici-bici.yaml").read_text())
    print("PASS: failed first fetch, language retry, draft preservation and loose pinion")


def check_overview_edit(page, base):
    page.goto(base + "gallery.html?lang=cs&example=ukazka-prehled&styl=web")
    page.locator("#nEd").click()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    expect(page.locator("#tOverview.on")).to_be_visible()
    model = page.locator("#ed")
    draft = (ROOT / "examples/cech-1525.yaml").read_text() + "\n# imported\n"
    show_yaml(page)
    model.fill(draft)
    expect(page.locator("#chip.ok")).to_be_visible()
    views = {}
    for layer in ("D", "E", "C", "overview"):
        page.locator(f'.tab[data-t="{layer}"]').click()
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(model).to_have_value(draft)
        if parse_qs(urlsplit(page.url).query)["layer"] != [layer]:
            raise RuntimeError(f"Incorrect editor URL for {layer}")
        svg = download(page, f"ukazka-prehled-{layer}-cs-web", "svg")
        views[layer] = ET.fromstring(svg).get("viewBox")
    if len(set(views.values())) != 4:
        raise RuntimeError(f"Expected four distinct Čech drawings: {views}")
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#ex").select_option("0")
    expect(page.locator("#tC.on")).to_be_visible()
    page.locator("#tOverview").click()
    page.locator('#lang [data-l="en"]').click()
    expect(page.locator("#chip.ok")).to_be_visible()
    expect(page.locator("#tOverview.on")).to_have_text("Assembly overview")
    page.reload()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    expect(page.locator("#tOverview.on")).to_be_visible()
    print("PASS: overview, detailed views, exports and view restoration")


def check_gallery(page, base):
    for lang in ("cs", "en"):
        page.goto(base + "?lang=" + lang)
        expect(page.locator("main")).not_to_contain_text("Táborsk")
        expect(page.locator('a[href*="praga-orloj"]')).to_have_count(0)
        page.goto(base + "gallery.html?lang=" + lang)
        view = page.locator("#view")
        seen = set()
        for option in page.locator("#ex option").all():
            page.locator("#ex").select_option(option.get_attribute("value"))
            name = parse_qs(urlsplit(page.url).query)["example"][0]
            has_model = name in ("praga-orloj", "cremona-torrazzo", "clusone-fanzago", "orloj-astrolab")
            # Switching directly between two 3D examples retains the selected view.
            if parse_qs(urlsplit(page.url).query)["layer"] == ["3D"]:
                assert has_model
                expect(page.locator("#player iframe")).to_have_attribute(
                    "src", f"model3d/{name}/viewer.html?lang={lang}")
                page.locator("#tabs button").first.click()
            expect(page.locator("#player iframe")).to_have_count(0)
            expect(page.get_by_role("button", name="3D model")).to_have_count(int(has_model))
            note = page.locator("#orloj")
            if name in ("praga-orloj", "praga-orloj-taborsky"):
                expect(note).to_be_visible()
                expect(note).to_contain_text("pastorek" if lang == "cs" else "pinion")
                for target in ("praga-orloj", "praga-orloj-taborsky"):
                    link = note.locator(f'a[href*="example={target}&"]')
                    expect(link).to_have_attribute("href", re.compile(f"lang={lang}"))
            else:
                expect(note).to_be_hidden()
            prefix = "examples/en/" if lang == "en" else "examples/"
            assert (ROOT / prefix / (name + ".yaml")).is_file()
            expect(page.locator("#yaml")).to_be_visible()
            expect(page.locator("#yaml")).to_have_attribute("href", prefix + name + ".yaml")
            for style in page.locator("#styl button:not(.dis)").all():
                style.click()
                # The assembly overview has a single view without layer tabs.
                for tab in page.locator("#tabs button").all() or [None]:
                    if tab is not None:
                        tab.click()
                        if tab.inner_text() in ("Vedle sebe", "Side by side"):
                            assert has_model
                            expect(page).to_have_url(re.compile("layer=both"))
                            expect(page.locator(".stage")).to_be_visible()
                            expect(page.locator("#player iframe")).to_be_visible()
                            expect(page.locator("#meshes")).to_be_visible()
                            expand = page.locator("#compareFull")
                            expect(expand).to_have_text("Oba pohledy na celou obrazovku" if lang == "cs"
                                                        else "Both views in full screen")
                            expand.click()
                            expect(page.locator("#comparePair")).to_be_visible()
                            divider = page.locator("#divider")
                            expect(divider).to_have_attribute("aria-orientation", "vertical")
                            width = page.locator("#player").bounding_box()["width"]
                            divider.press("ArrowRight")
                            assert page.locator("#player").bounding_box()["width"] < width
                            divider.press("Enter")
                            expect(page.locator(".stage")).to_be_in_viewport()
                            expect(page.locator("#player iframe")).to_be_in_viewport()
                            expand.click()
                            expect(page.locator("#comparePair")).to_be_hidden()
                            page.locator('#meshes [data-pair=""]').click()
                            continue
                        if tab.inner_text() == "3D model":
                            expect(page.locator(".stage")).to_be_hidden()
                            expect(page.locator("#styl")).to_be_hidden()
                            expect(page.locator("#player iframe")).to_have_attribute(
                                "src", f"model3d/{name}/viewer.html?lang={lang}")
                            expect(page.locator("#glb")).to_have_attribute(
                                "href", f"model3d/{name}/{name}.glb")
                            # All four viewers now share their mesh selection with layer E.
                            editor = parse_qs(urlsplit(page.locator("#nEd").get_attribute("href")).query)
                            assert editor["layer"] == ["E"] and editor["example"] == [name] and "pair" not in editor
                            expect(page).to_have_url(re.compile("layer=3D"))
                            continue
                    src = view.get_attribute("src")
                    if not src or src in seen or src.endswith("-en.svg") != (lang == "en"):
                        raise RuntimeError(f"Unexpected or repeated gallery image ({lang}): {src}")
                    expect(page.locator(".stage")).to_have_js_property("href", base + src)
                    if not view.evaluate("img => img.decode().then(() => img.naturalWidth > 0, () => false)"):
                        raise RuntimeError(f"Cannot load or decode gallery image: {src}")
                    seen.add(src)
        if len(seen) < 46:
            raise RuntimeError(f"Missing gallery choices ({lang}): only {len(seen)} diagrams")
        print(f"PASS: decoded {len(seen)} gallery diagrams ({lang})")


def check_mesh_motion(page, key, counts, lang, *, controls=False):
    """Scrub one quarter turn and compare the two signed displacements."""
    bar = page.locator(".mesh-motion")
    expect(bar).to_be_enabled()
    expect(bar.locator(".motion-ratio")).to_have_text(counts)
    slider = bar.locator("input")
    play = bar.locator(".play")
    if controls:
        expect(play).to_have_text("Pauza" if lang == "cs" else "Pause")
        bar.locator("select").select_option("4")
        page.wait_for_function("() => Number(document.querySelector('.mesh-motion input').value) > 0")
        play.click()
        paused = slider.input_value()
        page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
        expect(slider).to_have_value(paused)
        bar.locator(".reset").click()
        expect(slider).to_have_value("0")
        play.click()
        page.wait_for_function("() => Number(document.querySelector('.mesh-motion input').value) > 0")
        bar.locator("select").select_option("1")
    angles = bar.evaluate("""bar => {
        const canvas = document.querySelector('.stage .mesh-trace');
        const slider = bar.querySelector('input');
        function scrub(value) {
            slider.value = value;
            slider.dispatchEvent(new Event('input'));
            return canvas.toDataURL();
        }
        bar.querySelector('.reset').click();
        const zero = scrub(0);
        if (!canvas.width || !canvas.height || zero === scrub(.25)) throw Error('Static mesh');
        return [...bar.querySelectorAll('.motion-ratio span')].map(e =>
            parseFloat(e.style.getPropertyValue('--angle')));
    }""")
    expect(play).to_have_text("Přehrát" if lang == "cs" else "Play")
    a, b = map(int, counts.split(" → "))
    # Input senses in the 3D models, relative to the carrier in Clusone.
    ccw = {"sun", "moon", "zodiac", "going-1", "going-3", "correction-1",
           "r1-2", "r4-5", "r8-9", "r16-17", "c1-2", "c8-9", "c-fg"}
    first = (-.25 if key in ccw else .25) * b / max(a, b)
    second = first * a / b * (1 if key == "r12-13" else -1)
    assert abs(angles[0]-first) < 1e-8 and abs(angles[1]-second) < 1e-8, (key, counts, angles)


def check_gear_picks(page, example, lang, *, editor=False):
    """Pick each end of every mesh using published coordinates, including shared arbors."""
    path = ROOT / "render" / (example + ("-front-en.svg" if lang == "en" else "-front.svg"))
    svg = ET.parse(path).getroot()
    _, _, width, height = map(float, svg.get("viewBox").split())
    groups = svg.findall(".//{*}g[@class='astro-mesh']")
    stage = page.locator(".stage.pickable")
    expect(stage).to_be_visible()
    drawing = page.locator("#stage svg" if editor else "#view")
    selected = page.locator("#meshes [aria-pressed=true]")
    assert len(groups) == page.locator("#meshes button:visible").count() - 1
    stage.evaluate("s => s.scrollIntoView({block:'center'})")

    def click_at(x, y):
        if not editor:
            drawing.evaluate("img => img.decode()")
        box = drawing.bounding_box()
        scale = min(box["width"] / width, box["height"] / height)
        page.mouse.click(box["x"] + box["width"]/2 + (x-width/2)*scale,
                         box["y"] + box["height"]/2 + (y-height/2)*scale)

    for group in groups:
        key = group.get("id").removeprefix("mesh-")
        parts = group.findall("./*[@data-part]")
        assert len(parts) == 2, key
        for part in parts:
            page.locator('#meshes [data-pair=""]').evaluate("b => b.click()")
            if part.get("r"):
                x, y = float(part.get("cx")), float(part.get("cy"))
            else:  # The worm is drawn from the side.
                x = float(part.get("x")) + float(part.get("width"))/2
                y = float(part.get("y")) + float(part.get("height"))/2
            for _ in groups:
                click_at(x, y)
                if selected.get_attribute("data-pair") == key:
                    break
            else:
                raise AssertionError((example, lang, key, part.get("data-part")))
            if editor:
                expect(drawing.locator(".astro-mesh")).to_have_id("mesh-" + key)
                expect(page.locator("#meshModel")).to_have_attribute("href", re.compile("pair=" + key + "$"))
            else:
                expect(drawing).to_have_attribute("src", re.compile("#mesh-" + key + "$"))
                expect(page.locator("#switchMesh")).to_have_attribute("href", re.compile("pair=" + key + "$"))
        check_mesh_motion(page, key, group.get("data-teeth"), lang, controls=group is groups[0])
    page.locator('#meshes [data-pair=""]').evaluate("b => b.click()")
    expect(page.locator(".mesh-trace")).to_have_count(0)
    expect(page.locator(".mesh-motion .play")).to_be_disabled()
    if example == "praga-orloj":
        # Capture retargets a zoomed click to the stage. A drag over the same
        # part must pan without selecting anything or opening the full SVG.
        page.locator('[data-action="in"]').click()
        stage.evaluate("s => s.scrollIntoView({block:'center'})")
        box = stage.bounding_box()
        x, y = box["x"] + box["width"]/2, box["y"] + box["height"]/2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - 30, y, steps=4)
        page.mouse.up()
        expect(selected).to_have_attribute("data-pair", "")
        wheel = svg.find(".//{*}g[@id='mesh-correction-1']/{*}circle[@data-part]")
        click_at(float(wheel.get("cx")), float(wheel.get("cy")))
        expect(selected).to_have_attribute("data-pair", "correction-1")
        expect(page.locator(".diagram-tools output")).to_have_text("150%")
        page.locator('[data-action="fit"]').click()
    print(f"PASS: playback and both parts of every {example} mesh ({lang}, {'editor' if editor else 'gallery'})")


def check_mesh_model_link(page, example, lang, pair):
    model = page.locator("#meshModel")
    expect(model).to_be_visible()
    expect(model).to_contain_text("Původní záběr" if lang == "cs" else "Original mesh")
    url = urlsplit(model.get_attribute("href"))
    assert url.path.endswith("gallery.html")
    assert parse_qs(url.query) == {
        "layer": ["3D"], "lang": [lang], "example": [example], "pair": [pair], "styl": ["web"]
    }


def open_editor_with_motion(page, lang):
    """Navigation should preserve a paused selection even with autoplay enabled."""
    bar = page.locator(".mesh-motion")
    expect(page.locator(".mesh-trace")).to_be_visible()
    bar.locator("select").select_option(".5")
    bar.locator("input").evaluate("s => {s.value=.625; s.dispatchEvent(new Event('input'))}")
    page.locator("#nEd").click()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)

    def check_paused(tab):
        controls = tab.locator(".mesh-motion")
        expect(tab.locator(".mesh-trace")).to_be_visible()
        expect(controls.locator(".play")).to_have_text("Přehrát" if lang == "cs" else "Play")
        expect(controls.locator("input")).to_have_value("0.625")
        expect(controls.locator("select")).to_have_value(".5")
        assert not urlsplit(tab.url).fragment

    check_paused(page)
    # Switching straight back must work even before the GLB has finished loading.
    with page.expect_popup() as popup:
        page.locator("#meshModel").click()
    model = popup.value
    try:
        expect(model.locator("#player iframe")).to_have_count(1)
        model.locator("#switchMesh").click()
        check_paused(model)
    finally:
        model.close()
    with page.expect_popup() as popup:
        page.locator("#meshCompare").click()
    combined = popup.value
    try:
        expect(combined).to_have_url(re.compile("layer=both"))
        expect(combined.locator("#player iframe")).to_be_visible()
        check_paused(combined)
    finally:
        combined.close()
    check_paused(page)
    bar.locator(".play").click()
    show_yaml(page)


def check_astrolabe_pairs(page, base):
    initial = page.viewport_size
    picker = page.locator("#meshes")
    view = page.locator("#view")
    try:
        for lang in ("cs", "en"):
            page.set_viewport_size({"width": 360 if lang == "cs" else 1280, "height": 840})
            page.goto(base + f"gallery.html?example=orloj-astrolab&layer=E&lang={lang}&styl=web")
            expect(picker).to_be_visible()
            expect(picker).to_contain_text("Zvěrokruh" if lang == "cs" else "Zodiac")
            check_gear_picks(page, "orloj-astrolab", lang)
            images = set()
            for pair in ("", "sun", "moon", "zodiac"):
                button = picker.locator(f'[data-pair="{pair}"]')
                button.press("Enter")
                expect(button).to_have_attribute("aria-pressed", "true")
                fragment = "#mesh-" + pair if pair else ""
                assert view.get_attribute("src").endswith(".svg" + fragment)
                assert page.locator(".stage").get_attribute("href").endswith(".svg" + fragment)
                view.evaluate("img => img.decode()")
                images.add(view.screenshot())
            assert len(images) == 4, "Each fragment must change the visible gallery drawing"
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

            # Switching examples reuses the same gallery document and its controls.
            def select_example(example):
                label = page.locator(f'#sheets a[href*="example={example}&"] span').text_content()
                page.locator("#ex").select_option(label=label)

            select_example("cremona-torrazzo")
            page.get_by_role("button", name="3D model").click()
            expect(picker).to_be_hidden()
            assert "pair=" not in page.url and "pair=" not in page.locator("#nEd").get_attribute("href")
            select_example("clusone-fanzago")
            expect(page.locator("#player iframe")).to_have_attribute(
                "src", f"model3d/clusone-fanzago/viewer.html?lang={lang}")
            select_example("orloj-astrolab")
            expect(page.locator("#player iframe")).to_have_attribute(
                "src", f"model3d/orloj-astrolab/viewer.html?lang={lang}")
            page.locator("#tabs button").filter(has_text=re.compile("^E")).click()
            expect(page.locator("#player iframe")).to_have_count(0)
            expect(picker.locator('[data-pair=""]')).to_have_attribute("aria-pressed", "true")
            picker.locator('[data-pair="zodiac"]').click()
            open_editor_with_motion(page, lang)
            selected = page.locator("#stage .astro-mesh")
            expect(selected).to_have_id("mesh-zodiac")
            source = page.locator("#ed").input_value()
            check_gear_picks(page, "orloj-astrolab", lang, editor=True)
            for pair, name, count in (("sun", "slunce", 366), ("zodiac", "hvezd", 365), ("moon", "mesic", 379)):
                picker.locator(f'[data-pair="{pair}"]').click()
                expect(selected).to_have_count(1)
                expect(selected).to_be_visible()
                expect(selected).to_contain_text(f"24 → {count}")
                expect(selected).to_contain_text(f"p-{name} → kolo-{name}")
                check_mesh_model_link(page, "orloj-astrolab", lang, pair)
                expect(page.locator("#ed")).to_have_value(source)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            stem = f"orloj-astrolab-E-{lang}-web-moon"
            svg = ET.fromstring(download(page, stem, "svg"))
            assert [g.get("id") for g in svg.findall(".//{*}g[@class='astro-mesh']")] == ["mesh-moon"]
            if lang == "en":
                png = check_png(download(page, stem, "png"), preview_pixels(page))
                check_pdf(download(page, stem, "pdf"), png)
            field = "teeth" if lang == "en" else "zuby"
            page.locator("#ed").fill(source.replace(f"{field}: 379", f"{field}: 380"))
            expect(selected).to_contain_text("24 → 380")
            check_mesh_motion(page, "moon", "24 → 380", lang)
            check_mesh_model_link(page, "orloj-astrolab", lang, "moon")
            picker.locator('[data-pair=""]').click()
            expect(page.locator("#meshModel")).to_be_hidden()
            expect(selected).to_have_count(0)
            assert "pair=" not in page.url
            page.locator("#tC").click()
            expect(picker).to_be_hidden()
            expect(page.locator("#chip.ok")).to_be_visible()
            page.locator("#tE").click()
            picker.locator('[data-pair="moon"]').click()
            page.once("dialog", lambda dialog: dialog.accept())
            page.locator("#ex").select_option(label="Pražský orloj" if lang == "cs" else "Prague Orloj")
            expect(page.locator("#chip.ok")).to_be_visible()
            expect(picker.locator('[data-pair=""]')).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#meshModel")).to_be_hidden()
            assert "pair=" not in page.url
            print(f"PASS: astrolabe mesh selection, export, live edits and reset ({lang})")
    finally:
        page.set_viewport_size(initial)


def check_prague_pairs(page, base):
    initial = page.viewport_size
    picker = page.locator("#meshes")
    selected = page.locator("#stage .astro-mesh")
    pairs = {
        "sun": "24 → 366", "zodiac": "24 → 365", "moon": "24 → 379",
        "going-1": "112 → 7", "going-2": "72 → 12", "going-3": "60 → 61",
        "correction-1": "157 → 26", "correction-2": "28 → 169",
    }

    def button(key):
        return picker.locator(f'[data-pair="{key}"]')

    try:
        for lang, width in (("cs", 360), ("en", 1280)):
            page.set_viewport_size({"width": width, "height": 880})
            url = base + f"gallery.html?example=praga-orloj&layer=E&lang={lang}&styl=web"
            page.goto(url + "&pair=correction-1")
            expect(button("correction-1")).to_have_attribute("aria-pressed", "true")
            expect(picker).to_contain_text("Oprava Měsíce" if lang == "cs" else "Lunar correction")
            expect(picker).to_contain_text("Jicí soukolí" if lang == "cs" else "Going train")
            expect(picker.locator("button:visible")).to_have_count(9)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            check_gear_picks(page, "praga-orloj", lang)
            drawings = set()
            view = page.locator("#view")
            for key in ["", *pairs]:
                button(key).press("Enter")
                expect(button(key)).to_have_attribute("aria-pressed", "true")
                if "-" in key:
                    expect(button(key)).to_have_text(pairs[key])
                fragment = "#mesh-" + key if key else ""
                assert view.get_attribute("src").endswith(".svg" + fragment)
                assert page.locator(".stage").get_attribute("href") == base + view.get_attribute("src")
                view.evaluate("img => img.decode()")
                drawings.add(view.screenshot())
            assert len(drawings) == len(pairs) + 1
            other = "en" if lang == "cs" else "cs"
            for language in (other, lang):
                page.locator(f'#lang [data-l="{language}"]').click()
                expect(button("correction-2")).to_have_attribute("aria-pressed", "true")
                expect(view).to_have_attribute("src", re.compile("#mesh-correction-2$"))
            open_editor_with_motion(page, lang)
            expect(selected).to_have_id("mesh-correction-2")
            source = page.locator("#ed").input_value()
            check_gear_picks(page, "praga-orloj", lang, editor=True)
            for key, counts in pairs.items():
                button(key).click()
                expect(selected).to_have_count(1)
                expect(selected).to_have_id("mesh-" + key)
                expect(selected).to_be_visible()
                expect(selected).to_contain_text(counts)
                expect(page.locator("#nGal")).to_have_attribute("href", re.compile("pair=" + key))
                check_mesh_model_link(page, "praga-orloj", lang, key)
            expect(page.locator("#ed")).to_have_value(source)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            stem = f"praga-orloj-E-{lang}-web-correction-2"
            svg = ET.fromstring(download(page, stem, "svg"))
            assert [g.get("id") for g in svg.findall(".//{*}g[@class='astro-mesh']")] == ["mesh-correction-2"]
            assert svg.find(".//{*}style[@class='mesh-switch']") is None
            if lang == "en":
                png = check_png(download(page, stem, "png"), preview_pixels(page))
                check_pdf(download(page, stem, "pdf"), png)
            field = "teeth" if lang == "en" else "zuby"
            page.locator("#ed").fill(source.replace(f"{field}: 169", f"{field}: 170"))
            expect(selected).to_contain_text("28 → 170")
            check_mesh_motion(page, "correction-2", "28 → 170", lang)
            expect(button("correction-2")).to_have_text("28 → 170")
            button("").click()
            expect(selected).to_have_count(0)
            assert "pair=" not in page.url
            button("going-1").click()
            page.locator("#tC").click()
            expect(picker).to_be_hidden()
            expect(page.locator("#chip.ok")).to_be_visible()
            assert "pair=" not in page.url
            print(f"PASS: eight Prague meshes, lunar correction, live counts and export ({lang})")
    finally:
        page.set_viewport_size(initial)


def check_italian_pairs(page, base):
    initial = page.viewport_size
    picker = page.locator("#meshes")
    selected = page.locator("#stage .astro-mesh")
    models = {
        "cremona-torrazzo": {
            "r1-2": "7 → 168", "r3-4": "40 → 40", "r4-5": "40 → 37",
            "r6-7": "6 → 177", "r8-9": "6 → 180", "r10-11": "24 → 292",
            "r12-13": "8 → 8", "r14-15": "18 → 24", "r16-17": "1 → 180",
        },
        "clusone-fanzago": {
            "c1-2": "8 → 32", "c3-5": "19 → 57", "c3-4": "19 → 59",
            "c6-7": "20 → 40", "c8-9": "15 → 36", "c10-11": "26 → 67", "c-fg": "40 → 40",
        },
    }

    def button(key):
        return picker.locator(f'[data-pair="{key}"]')

    try:
        for lang, width in (("cs", 1152), ("en", 320)):
            page.set_viewport_size({"width": width, "height": 840})
            for city, pairs in models.items():
                worm = city == "cremona-torrazzo"
                wrong = "c-fg" if worm else "r16-17"
                page.goto(base + f"gallery.html?example={city}&layer=E&lang={lang}&pair={wrong}")
                expect(button("")).to_have_attribute("aria-pressed", "true")
                expect(picker.locator("button:visible")).to_have_count(len(pairs) + 1)
                assert "pair=" not in page.url
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                check_gear_picks(page, city, lang)
                drawings = set()
                view = page.locator("#view")
                for key in ["", *pairs]:
                    button(key).press("Enter")
                    expect(button(key)).to_have_attribute("aria-pressed", "true")
                    if key:
                        expect(button(key).locator("small")).to_have_text(pairs[key])
                    fragment = "#mesh-" + key if key else ""
                    assert view.get_attribute("src").endswith(".svg" + fragment)
                    assert page.locator(".stage").get_attribute("href") == base + view.get_attribute("src")
                    view.evaluate("img => img.decode()")
                    drawings.add(view.screenshot())
                assert len(drawings) == len(pairs) + 1
                last = next(reversed(pairs))
                for language in ("cs", "en", lang):
                    page.locator(f'#lang [data-l="{language}"]').click()
                    expect(button(last)).to_have_attribute("aria-pressed", "true")
                    expect(view).to_have_attribute("src", re.compile("#mesh-" + last + "$"))
                    names = ("Šnek", "Worm") if worm else ("Fáze Měsíce", "Moon phase")
                    expect(button(last)).to_contain_text(names[language == "en"])
                open_editor_with_motion(page, lang)
                expect(selected).to_have_id("mesh-" + last)
                source = page.locator("#ed").input_value()
                check_gear_picks(page, city, lang, editor=True)
                for key, counts in pairs.items():
                    button(key).click()
                    expect(selected).to_have_count(1)
                    expect(selected).to_have_id("mesh-" + key)
                    expect(selected).to_be_visible()
                    expect(selected).to_contain_text(counts)
                    expect(page.locator("#nGal")).to_have_attribute("href", re.compile("pair=" + key))
                    check_mesh_model_link(page, city, lang, key)
                expect(page.locator("#ed")).to_have_value(source)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.set_viewport_size({"width": 667, "height": 375})
                expect(selected).to_have_id("mesh-" + last)
                assert page.locator("#stage").evaluate(
                    "stage => stage.clientHeight >= stage.querySelector('svg').clientHeight && stage.clientHeight > 200"
                )
                page.set_viewport_size({"width": width, "height": 840})
                expect(selected).to_have_id("mesh-" + last)
                stem = f"{city}-E-{lang}-web-{last}"
                svg = ET.fromstring(download(page, stem, "svg"))
                assert [g.get("id") for g in svg.findall(".//{*}g[@class='astro-mesh']")] == ["mesh-" + last]
                assert svg.find(".//{*}style[@class='mesh-switch']") is None
                if lang == "en":
                    png = check_png(download(page, stem, "png"), preview_pixels(page))
                    check_pdf(download(page, stem, "pdf"), png)
                key = "r16-17" if worm else "c3-4"
                button(key).click()
                if worm:
                    field = "starts" if lang == "en" else "chody"
                    edited = source.replace(f"{field}: 1,", f"{field}: 2,")
                    expected = "2 → 180"
                else:
                    field = "teeth" if lang == "en" else "zuby"
                    edited = source.replace(f"{field}: 59,", f"{field}: 60,")
                    expected = "19 → 60"
                page.locator("#ed").fill(edited)
                expect(selected).to_contain_text(expected)
                expect(button(key).locator("small")).to_have_text(expected)
                check_mesh_motion(page, key, expected, lang)
                button("").click()
                expect(selected).to_have_count(0)
                assert "pair=" not in page.url
                page.locator("#ed").fill(source)
                expect(button(key).locator("small")).to_have_text(pairs[key])
                print(f"PASS: {city} front view, all pairs, live edits and exports ({lang})")
    finally:
        page.set_viewport_size(initial)


def check_style_fallback(page):
    # Moving from an available print sample to a web-only example preserves
    # the print request exclusively in the caption's alternative link.
    page.get_by_role("button", name="E · front view").click()
    page.locator("#ex").select_option(label="Tower clock (going + striking)")
    expect(page.locator('#styl button[aria-pressed="true"]')).to_have_attribute("data-s", "web")
    expect(page.locator("#view")).to_have_attribute("src", "render/vezni-jici-bici-front-en.svg")
    for selector, style in (("#nEd", "web"), ("#cap a", "tisk")):
        link = urlsplit(page.locator(selector).get_attribute("href"))
        expected = {"lang": ["en"], "example": ["vezni-jici-bici"], "layer": ["E"], "styl": [style]}
        if not link.path.endswith("/editor.html") or parse_qs(link.query) != expected:
            raise RuntimeError(f"Wrong editor link for {selector}: {link.geturl()}")
    print("PASS: gallery links to the displayed style and the requested alternative")


def check_history(page, base):
    page.goto(base + "gallery.html?lang=cs")
    clock = "Stolní hodiny Jakuba Čecha (1525)"
    page.locator("#ex").select_option(label=clock)
    page.get_by_role("button", name="D · číselník").click()
    image = "render/cech-1525-cifernik.svg"

    def check_gallery_view():
        expect(page.locator("#ex option:checked")).to_have_text(clock)
        expect(page.locator("#tabs .on")).to_have_text("D · číselník")
        expect(page.locator("#styl .on")).to_have_attribute("data-s", "web")
        expect(page.locator("#cap")).to_contain_text(clock)
        expect(page.locator("#view")).to_have_attribute("src", image)
        page.locator("#view").evaluate("img => img.decode()")
        expect(page.locator(".stage")).to_have_js_property("href", base + image)
        query = parse_qs(urlsplit(page.locator("#nEd").get_attribute("href")).query)
        if query != {"example": ["cech-1525"], "layer": ["D"], "lang": ["cs"], "styl": ["web"]}:
            raise RuntimeError(f"Gallery restored a different editor link: {query}")

    page.locator(".stage").click()
    page.wait_for_url(base + image)
    page.go_back()
    check_gallery_view()

    # Start with an explicit web style. Returning must not silently revert to it.
    page.locator("#nEd").click()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    page.locator("#styl").select_option("tisk")
    page.locator('#lang [data-l="en"]').click()
    expect(page.locator("#chip.ok")).to_be_visible()
    preview = page.locator("#stage svg").inner_html()
    before = download(page, "cech-1525-D-en-tisk", "svg")
    scale = ET.fromstring(before).find(".//{*}g[@data-scale='sunset']")
    if scale is None or "".join(t.text for t in scale.findall("{*}text")) != "CAPATGSSLVLC":
        raise RuntimeError("The dial export lost the two rows of Latin sign initials")
    page.locator("#nGal").click()
    expect(page.locator("#view")).to_have_attribute("src", "render/styly/tisk/cech-1525-cifernik-en.svg")
    page.go_back()
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    expect(page.locator("#styl")).to_have_value("tisk")
    expect(page.locator("#ex option:checked")).to_have_text("Table clock by Jakub Čech (1525)")
    expect(page.locator("#tD")).to_have_class(re.compile(r"\bon\b"))
    query = parse_qs(urlsplit(page.locator("#nGal").get_attribute("href")).query)
    if query != {"example": ["cech-1525"], "layer": ["D"], "lang": ["en"], "styl": ["tisk"]}:
        raise RuntimeError(f"Editor restored a different gallery link: {query}")
    after = download(page, "cech-1525-D-en-tisk", "svg")
    if before != after or preview != page.locator("#stage svg").inner_html():
        raise RuntimeError("The restored preview or downloaded SVG changed")
    page.go_back()
    check_gallery_view()
    print("PASS: Back from SVG, gallery and editor restores matching views and exports")


def check_sunset_edits(page, base):
    page.goto(base + "editor.html?input=yaml&lang=en&example=cech-1525&layer=D&styl=web")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    model = page.locator("#ed")
    stage = page.locator("#stage")
    source = model.input_value()
    split = source.replace("outer: 195", "outer: 189", 1).replace(
        "- kind: degrees", "- { kind: degrees, outer: 195, inner: 189, division: 10 }\n        - kind: degrees", 1)
    model.fill(split)
    expect(stage).to_contain_text("zodiac divided every 10°")
    expect(stage).to_contain_text("arrow at 18 under XII")
    model.fill(split.replace("{ at: 18, kind: pointer }, ", ""))
    expect(page.locator("#chip.ok")).to_be_visible()
    expect(stage).not_to_contain_text("arrow at 18 under XII")
    expect(stage.locator('[data-scale="sunset"] text')).to_have_count(12)
    exported = download(page, "cech-1525-D-en-web", "svg").decode()
    if "5° divisions and sunset scale" not in exported or "arrow at 18 under XII" in exported:
        raise RuntimeError("The exported legend does not reflect the edited dial")
    model.fill(source)
    expect(stage).to_contain_text("arrow at 18 under XII")
    print("PASS: sunset scale on the inner degree ring and updated SVG legend")


def check_small_editor(page):
    initial = page.viewport_size
    try:
        for width, height in ((667, 375), (720, 430), (844, 390), (390, 844)):
            page.set_viewport_size({"width": width, "height": height})
            for expanded in (False, True):
                if expanded:
                    page.locator("#calcLabel").click()
                    expect(page.locator("#results")).to_contain_text("3600 beats/h")
                usable = page.locator("#ed").evaluate("""ed => {
                    const css = getComputedStyle(ed);
                    const height = ed.clientHeight - parseFloat(css.paddingTop) - parseFloat(css.paddingBottom);
                    const bottom = document.querySelector(".pane.left .bline:last-child").getBoundingClientRect().bottom;
                    return height >= 3 * parseFloat(css.lineHeight) &&
                        bottom <= ed.closest(".pane.left").getBoundingClientRect().bottom + 1;
                }""")
                if not usable:
                    raise RuntimeError(f"Clipped editor at {width}x{height}, calculations open: {expanded}")
            page.locator("#calcLabel").click()
    finally:
        page.set_viewport_size(initial)
    print("PASS: YAML stays editable on small screens with calculations open and closed")


def check_front_export(page, base):
    page.goto(base + "editor.html?input=yaml&lang=cs&example=cech-1525&layer=E&styl=web")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    page.locator("#calcLabel").click()
    expect(page.locator("#results")).to_contain_text("h-snek → h-signal    6")
    page.locator("#calcLabel").click()
    print("PASS: signal train ratio with a fixed coupling on the output arbor")
    model = page.locator("#ed")
    original = download(page, "cech-1525-E-cs-web", "svg")
    pins = model.input_value().replace("zuby: 6,  roztecny_prumer: 48", "zuby: 6.0,  roztecny_prumer: 48")
    if pins == model.input_value():
        raise RuntimeError("Missing pin circle in the test model")
    model.fill(pins)
    expect(page.locator("#chip.ok")).to_be_visible()
    if download(page, "cech-1525-E-cs-web", "svg") != original:
        raise RuntimeError("Integral pin count changed the front view export")
    label = "23 mm " + "x" * 124
    model.fill(model.input_value().replace('prumer: "23,6 → 11,2 mm"', f'poloha: [40, 0], prumer: "{label}"'))
    expect(page.locator("#stage svg")).to_contain_text(label)
    svg = ET.fromstring(download(page, "cech-1525-E-cs-web", "svg"))
    if label not in "".join(svg.itertext()):
        raise RuntimeError("The front export lost the displaced fusee label")
    print("PASS: front view and SVG download with a blocked leader")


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
    expect(page.locator("#ed")).to_have_value(re.compile("Table clock by Jakub Čech"))
    page.locator("#nGal").click()
    diagram("styly/tisk/cech-1525-cifernik-en.svg")
    check_style_fallback(page)
    page.get_by_role("link", name="Home", exact=True).click()
    page.get_by_role("link", name="Table clock by Jakub Čech, 1525").click()
    diagram("cech-1525-cifernik-en.svg")

    page.get_by_role("link", name="First steps").click()
    # Follow the same edit described in the getting-started guide.
    page.get_by_role("link", name="Change a tooth count").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    model = page.locator("#ed")
    expect(page.locator("#bstr")).to_contain_text("96.great")
    show_yaml(page)
    check_small_editor(page)
    page.get_by_text("Calculations", exact=True).click()
    results = page.locator("#results")
    expect(results).to_contain_text("3600 beats/h")
    expect(results).to_contain_text("64 h")
    source = model.input_value()
    before = page.locator("#stage svg").inner_html()
    carrier = (ROOT / "tools/fixtures/carrier.yaml").read_text()
    model.fill(carrier)
    expect(results).to_contain_text("24/13 h")
    expect(results).to_contain_text("24/11 h")
    fixed = carrier.replace("nese: [k, rameno]", "nese: [k, rameno], smysl: po-smeru")
    model.fill(fixed)
    expect(results).to_contain_text("24/13 h")
    expect(results).not_to_contain_text("24/11 h")
    expect(results).not_to_contain_text(" or ")
    model.fill(fixed.replace("nese: [b]", "nese: [b], smysl: po-smeru"))
    expect(results).to_contain_text("sense of rotation")
    print("PASS: unknown carrier sense and direction without a tooth count")
    fixtures = ROOT / "tools/fixtures"
    terminals = (fixtures / "loose-endpoints.yaml").read_text()
    model.fill(terminals)
    expect(results).to_contain_text("drive → output    7")
    expect(results).not_to_contain_text("source → target")
    model.fill(terminals.replace("ulozeni: volne", "ulozeni: pevne"))
    expect(results).to_contain_text("source → target    56")
    expect(results).not_to_contain_text("drive → output")
    print("PASS: independent train with loose terminal wheels and fixed mounting")
    model.fill((fixtures / "nested.yaml").read_text())
    expect(results).to_contain_text("1440/37 min")
    expect(results).to_contain_text("288/7 min")
    drum = (fixtures / "nested-drum.yaml").read_text()
    for field in ('perioda: "2 h"', "typ: zaber", "typ: pohon"):
        model.fill(drum.replace(field, field + ", jistota: predpoklad", 1))
        expect(results).to_contain_text("Calculations use nominal values including estimates.")
        expect(results).to_contain_text("drum    6 h")
        model.fill(drum)
        expect(results).to_contain_text("drum    6 h")
        expect(results).not_to_contain_text("⚠")
    print("PASS: estimate warnings follow arbor, mesh and assembly edits")
    expect(results).to_contain_text("h-b    1 h")
    model.fill(drum.replace("unasec: h-inner", 'unasec: h-inner, perioda: "4 h"'))
    expect(results).to_contain_text("h-b: computed 1 h, the model states 4 h")
    expect(results).to_contain_text("drum    6 h")
    print("PASS: drum on nested arms with unknown outer speed")
    model.fill((fixtures / "rolling.yaml").read_text())
    expect(results).to_contain_text("h-a    12 h")
    expect(results).not_to_contain_text(" or ")
    model.fill((fixtures / "cycle.yaml").read_text())
    expect(results).to_contain_text("inconsistent directions in a closed train")
    print("PASS: nested arms, rolling on a fixed sun and a conflicting closing mesh")
    moving = (fixtures / "moving-sun.yaml").read_text()
    model.fill(moving)
    expect(results).to_contain_text("h-a    6 h")
    expect(results).not_to_contain_text("⚠")
    model.fill(moving.replace(', perioda: "8 h"', ''))
    expect(results).to_contain_text("h-a    fixed or 6 h")
    pair = (fixtures / "rolling-pair.yaml").read_text()
    model.fill(pair)
    expect(results).to_contain_text("h-b    1 d")
    expect(results).not_to_contain_text(" or ")
    model.fill(pair.replace("[k, rameno]", "[k, rameno], smysl: po-smeru"))
    expect(results).to_contain_text("sense of rotation")
    print("PASS: moving sun and carrier direction inferred through an uncounted gear")
    idler = (fixtures / "idler.yaml").read_text()
    model.fill(idler)
    expect(results).to_contain_text("h-b    1 d")
    expect(results).not_to_contain_text(" or ")
    model.fill(idler.replace("id: b, typ: kolo,", "id: b, typ: kolo, ozubeni: vnitrni,"))
    expect(results).to_contain_text("h-b    8 h")
    expect(results).not_to_contain_text(" or ")
    print("PASS: idler with no speed or tooth count, external and internal meshes")
    model.fill(source.replace("teeth: 96", "teeth: 96.0", 1))
    expect(results).to_contain_text("3600 beats/h")
    expect(page.locator("#bstr")).to_contain_text("96.great")
    if page.locator("#stage svg").inner_html() != before:
        raise RuntimeError("Integral tooth count changed the elevation")
    model.fill(source.replace("teeth: 96", "teeth: 97", 1))
    expect(page.locator("#bstr")).to_contain_text("97.great")
    expect(results).to_contain_text("7275/2 beats/h")
    expect(results).to_contain_text("h-stredni: computed")
    print("PASS: live Pyodide calculations and period warnings")
    labels = page.locator('#stage svg text:not([aria-hidden="true"])')
    expect(labels.filter(has_text=re.compile("^97$"))).to_be_visible()
    check_downloads(page)
    check_dial_availability(page)
    page.locator("#nGal").click()
    expect(page.locator("#galerie")).to_be_in_viewport()
    diagram("vezni-jici-bici-en.svg")
    print("PASS: guide, gallery, language, editor and return to gallery")


def check_part_links(page, base):
    model = page.locator("#ed")
    info = page.locator("#partInfo")
    selection = "e => e.value.slice(e.selectionStart,e.selectionEnd)"
    active = page.locator("#partLayer .selected:not(.rim)").first

    def choose(text):
        model.evaluate("""(e,text) => {
            const pos = e.value.indexOf(text);
            if (pos < 0) throw Error(text);
            e.focus();
            e.setSelectionRange(pos+1,pos+1);
        }""", text)
        model.press("ArrowRight")

    for ui, folder, count, label in (("en", "", "zuby", "Line"), ("cs", "en", "teeth", "Řádek")):
        page.goto(base + "editor.html?input=yaml&lang=" + ui + "&example=vezni-jici-bici&layer=C&styl=web")
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        original = (ROOT / "examples" / folder / "vezni-jici-bici.yaml").read_text()
        source = "# 🕰 id: hlavni-kolo-j\n" + original
        model.fill(source)
        expect(page.locator("#chip.ok")).to_be_visible()
        before = download(page, "vezni-jici-bici-C-" + ui + "-web", "svg")
        wheel = page.locator('#partLayer [data-part="hlavni-kolo-j"]').first
        wheel.click()
        line = source[:source.index("id: hlavni-kolo-j,")].count("\n") + 1
        expect(info).to_have_text(f"hlavni-kolo-j · {label} {line}")
        assert count + ": 96" in model.evaluate(selection)
        assert model.input_value() == source
        assert download(page, "vezni-jici-bici-C-" + ui + "-web", "svg") == before
        # Pointer capture changes the click target when zoomed. Cover both
        # native fullscreen and the dialog used by embedded browsers.
        if ui == "cs":
            page.evaluate("Object.defineProperty(document, 'fullscreenEnabled', {value:false})")
        choose("id: p-stredni")
        page.locator('[data-action="fullscreen"]').click()
        expect(page.locator(".diagram-view.expanded")).to_be_visible()
        page.locator('[data-action="in"]').click()
        expect(page.locator(".diagram-tools output")).to_have_text("150%")
        # Pan the great wheel back into the zoomed viewport.
        for _ in range(5):
            page.locator("#diagramPane").press("ArrowLeft")
        wheel.click()
        expect(page.locator(".diagram-view.expanded")).to_have_count(0)
        expect(model).to_be_focused()
        assert count + ": 96" in model.evaluate(selection)
        page.locator('[data-action="fit"]').click()
        choose("hlavni-kolo-j, ctyrhran-j")
        expect(active).to_have_attribute("data-part", "hlavni-kolo-j")
        info.locator("button").click()
        assert count + ": 96" in model.evaluate(selection)
        choose("p-stredni")
        expect(active).to_have_attribute("data-part", "p-stredni")
        page.locator("#tE").click()
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(active).to_have_attribute("data-part", "p-stredni")
        choose("stredni-kolo")
        expect(active).to_have_attribute("data-part", "stredni-kolo")
        page.locator("#tOverview").click()
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(info).to_contain_text("Not shown in this view" if ui == "en" else "V tomto pohledu není zobrazena")
        expect(active).to_have_count(0)
        page.locator('#partLayer [data-part="jdouci"]').click()
        assert "id: jdouci" in model.evaluate(selection)
        page.locator("#syntax").select_option(ui)
        expect(info).to_be_hidden()
        page.locator("#syntax").select_option("yaml")
        expect(page.locator("#chip.ok")).to_be_visible()
        model.fill("bad: [")
        expect(page.locator("#partLayer [data-part]")).to_have_count(0)
        expect(page.locator("#chip.err")).to_be_visible()
        model.fill(original)
        expect(page.locator("#chip.ok")).to_be_visible()
    page.goto(base + "editor.html?input=yaml&lang=cs&example=cremona-torrazzo&layer=D")
    expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
    choose("rucka-slunce")
    expect(active).to_have_attribute("data-part", "rucka-slunce")
    page.locator('#partLayer [data-part="rucka-mesic"]').last.click()
    assert "id: rucka-mesic" in model.evaluate(selection)
    choose("id: cifernik")
    expect(active).to_have_attribute("data-part", "cifernik")
    info.locator("button").click()
    assert "prstence:" in model.evaluate(selection)
    assert "hridele:" not in model.evaluate(selection)
    page.locator("#tE").click()
    expect(page.locator("#chip.ok")).to_be_visible()
    page.locator('#meshes [data-pair="r1-2"]').click()
    inset = page.locator('#partLayer circle.inset[data-part="p-stroj"]')
    inset.click()
    assert "id: p-stroj" in model.evaluate(selection)
    page.locator('#meshes [data-pair="r16-17"]').click()
    expect(inset).to_have_count(0)
    page.locator('#partLayer rect.inset[data-part="sroub-drak"]').first.click()
    assert "id: sroub-drak" in model.evaluate(selection)
    print("PASS: bidirectional YAML links in both languages and all four diagram views")


def check_part_edit(page, base):
    """Double-clicks edit parts without advancing overlapping hits a second time."""
    source = page.locator("#ed")
    modal = page.locator("#recordDialog")
    mode = page.locator("#pickMode")

    def ready():
        expect(page.locator("#boot")).to_be_hidden(timeout=90_000)
        expect(page.locator("#chip.ok")).to_be_visible()

    def part(ident):
        return page.locator(f'#partLayer [data-part="{ident}"]').first

    def opened(ident):
        expect(modal).to_be_visible(timeout=25_000)
        expect(page.locator("#field-id")).to_have_value(ident)

    for lang, action, teeth in (("cs", "Upravit", "zuby"), ("en", "Edit", "teeth")):
        url = base + "editor.html?lang=" + lang + "&styl=web&example="
        page.goto(url + "vezni-jici-bici&layer=C")
        ready()
        original = source.input_value()
        wheel = part("hlavni-kolo-j")
        wheel.dblclick(modifiers=["Shift"])
        expect(modal).to_be_hidden()
        page.locator("#diagramPane").dblclick(position={"x": 3, "y": 3})
        expect(modal).to_be_hidden()
        wheel.dblclick()
        opened("hlavni-kolo-j")
        expect(page.locator("#recordTitle")).to_contain_text(action)
        expect(page.locator("#field-zuby")).to_have_value("96")
        page.locator("#field-zuby").fill("97")
        page.locator("#cancelRecord").click()
        expect(source).to_have_value(original)

        # The wheel overlaps its arbor. Reopening the same target from YAML
        # must not silently switch to the next part in the stack.
        page.locator("#formToggle").click()
        expect(source).to_be_visible()
        wheel.dblclick()
        opened("hlavni-kolo-j")
        page.locator("#field-zuby").fill("97")
        page.locator("#applyRecord").click()
        expect(modal).to_be_hidden()
        ready()
        assert source.input_value() == original.replace(teeth + ": 96", teeth + ": 97", 1)
        expect(page.locator(".clock-row.current")).to_contain_text("hlavni-kolo-j")

        if lang == "cs":
            page.evaluate("Object.defineProperty(document, 'fullscreenEnabled', {value:false})")
        page.locator('[data-action="fullscreen"]').click()
        expect(page.locator(".diagram-view.expanded")).to_be_visible()
        page.locator('[data-action="in"]').click()
        for _ in range(5):
            page.locator("#diagramPane").press("ArrowLeft")
        wheel.dblclick()
        opened("hlavni-kolo-j")
        expect(page.locator(".diagram-view.expanded")).to_have_count(0)
        expect(page.locator("#field-zuby")).to_have_value("97")
        page.keyboard.press("Escape")
        page.locator("#tOverview").click()
        ready()
        part("jdouci").dblclick()
        opened("jdouci")
        page.locator("#cancelRecord").click()

        # Source-only links have not loaded the form engine yet.
        page.goto(url + "cremona-torrazzo&layer=D&input=yaml")
        ready()
        expect(source).to_be_visible()
        original = source.input_value()
        page.locator('#partLayer [data-part="rucka-mesic"]').last.dblclick()
        opened("rucka-mesic")
        page.locator("#cancelRecord").click()
        expect(source).to_have_value(original)
        page.locator("#tE").click()
        ready()
        page.locator('#meshes [data-pair="r16-17"]').click()
        page.locator('#partLayer rect.inset[data-part="sroub-drak"]').first.dblclick()
        opened("sroub-drak")
        page.locator("#cancelRecord").click()
        expect(page.locator('#meshes [aria-pressed=true]')).to_have_attribute("data-pair", "r16-17")

        page.goto(url + "orloj-astrolab&layer=E")
        ready()
        expect(mode).to_have_value("mesh")
        disc = part("kolo-slunce")

        def pick_disc(double=False):
            box = disc.bounding_box()
            click = page.mouse.dblclick if double else page.mouse.click
            click(box["x"] + box["width"] * .6, box["y"] + box["height"] * .57)

        pick_disc(double=True)
        pair = page.locator('#meshes [aria-pressed=true]').get_attribute("data-pair")
        opened({"sun": "kolo-slunce", "moon": "kolo-mesic", "zodiac": "kolo-hvezd"}[pair])
        page.locator("#cancelRecord").click()
        mode.select_option("yaml")
        pick_disc()
        first = page.locator(".clock-row.current strong").text_content()
        pick_disc()
        second = page.locator(".clock-row.current strong").text_content()
        assert first != second
        expect(modal).to_be_hidden()
        pick_disc(double=True)
        opened(second)
        page.locator("#cancelRecord").click()
        expect(page.locator('#meshes [aria-pressed=true]')).to_have_attribute("data-pair", pair)
        print(f"PASS: double-click edits, four views, fullscreen, overlapping parts and mesh detail ({lang})")


def check_touch_links(browser, base):
    """Trace a reference and cycle through the coaxial wheels without changing the mesh."""
    for lang, width in (("cs", 320), ("en", 390)):
        mobile = browser.new_page(viewport={"width": width, "height": 700}, is_mobile=True, has_touch=True)
        try:
            errors = []
            mobile.on("pageerror", lambda error: errors.append(str(error)))
            mobile.goto(base + f"editor.html?lang={lang}&example=orloj-astrolab&layer=E&styl=web")
            expect(mobile.locator("#chip.ok")).to_be_visible(timeout=90_000)
            source = mobile.locator("#ed")
            expect(mobile.locator("#clockGroup")).to_be_visible(timeout=25_000)
            expect(source).to_be_hidden()
            mobile.locator("#formToggle").tap()
            expect(source).to_be_visible()
            original = source.input_value()
            mode = mobile.locator("#pickMode")
            expect(mode).to_have_value("mesh")
            expect(mode).to_contain_text("Definici v YAML" if lang == "cs" else "YAML definition")
            mode.select_option("yaml")
            diagram = mobile.locator("#diagramPane")
            wheel = mobile.locator('#partLayer path[data-part="kolo-slunce"]').first
            selected = mobile.locator("#meshes [aria-pressed=true]")
            show = mobile.locator("#showPart")
            info = mobile.locator("#partInfo button")
            diagram.evaluate("e => e.scrollIntoView({block:'center'})")

            def tap_disc():
                box = wheel.bounding_box()
                mobile.touchscreen.tap(box["x"] + box["width"] * .60, box["y"] + box["height"] * .57)

            visited = set()
            for step in range(3):
                if step == 1:
                    mobile.evaluate("scrollBy(0, -30)")
                tap_disc()
                expect(show).to_be_in_viewport()
                expect(selected).to_have_attribute("data-pair", "")
                record = source.evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)")
                ident = re.search(r"id: (kolo-[a-z]+)", record).group(1)
                visited.add(ident)
                expect(info).to_contain_text(ident)
                show.tap()
                expect(diagram).to_be_in_viewport()
            assert visited == {"kolo-hvezd", "kolo-slunce", "kolo-mesic"}

            # Mobile selection handles can move the caret without a key press.
            source.evaluate("""e => {
                e.focus();
                const i = e.value.lastIndexOf("kolo-slunce");
                e.setSelectionRange(i+2, i+2);
            }""")
            expect(show).to_contain_text("kolo-slunce")
            show.tap()
            expect(wheel).to_have_class(re.compile("selected"))
            mobile.set_viewport_size({"width": 667, "height": 375})
            expect(mode).to_have_value("yaml")
            expect(wheel).to_have_class(re.compile("selected"))
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            mobile.set_viewport_size({"width": width, "height": 700})
            info.tap()
            assert "id: kolo-slunce" in source.evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)")
            mode.select_option("mesh")
            diagram.evaluate("e => e.scrollIntoView({block:'center'})")
            tap_disc()
            expect(selected).not_to_have_attribute("data-pair", "")
            expect(mobile.locator(".mesh-motion .play")).to_be_enabled()
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert source.input_value() == original
            mobile.locator("#formToggle").tap()
            expect(mobile.locator("#clockGroup")).to_be_visible(timeout=15_000)
            mode.select_option("yaml")
            diagram.evaluate("e => e.scrollIntoView({block:'center'})")
            tap_disc()
            row = mobile.locator(".clock-row.current")
            expect(row).to_be_in_viewport()
            expect(row).to_contain_text("kolo-")
            row.locator("button").nth(1).tap()
            expect(mobile.locator("#field-id")).to_have_value(re.compile("kolo-"))
            mobile.locator("#cancelRecord").tap()
            assert source.input_value() == original
            # A double-tap must keep the highlighted wheel, not cycle twice.
            chosen = row.locator("strong").text_content()
            diagram.evaluate("e => e.scrollIntoView({block:'center'})")
            tap_disc()
            tap_disc()
            expect(mobile.locator("#recordDialog")).to_be_visible()
            expect(mobile.locator("#field-id")).to_have_value(chosen)
            mobile.locator("#cancelRecord").tap()
            mode.select_option("mesh")
            diagram.evaluate("e => e.scrollIntoView({block:'center'})")
            tap_disc()
            tap_disc()
            expect(mobile.locator("#recordDialog")).to_be_visible()
            pair = selected.get_attribute("data-pair")
            expected = {"sun": "kolo-slunce", "moon": "kolo-mesic", "zodiac": "kolo-hvezd"}
            expect(mobile.locator("#field-id")).to_have_value(expected[pair])
            mobile.locator("#cancelRecord").tap()
            assert source.input_value() == original
            assert not errors, errors
            print(f"PASS: touch YAML links, overlapping wheels, rotation and mesh selection ({lang}, {width}px)")
        finally:
            mobile.close()


def check_double_tap(browser, base):
    """Keep the first touch target stationary until the second tap."""
    for lang, width in (("cs", 320), ("en", 390)):
        mobile = browser.new_page(viewport={"width": width, "height": 740}, is_mobile=True, has_touch=True)
        try:
            url = base + f"editor.html?lang={lang}&example=vezni-jici-bici&layer=C"
            modal = mobile.locator("#recordDialog")
            source = mobile.locator("#ed")
            diagram = mobile.locator("#diagramPane")
            wheel = mobile.locator('#partLayer [data-part="hlavni-kolo-j"]').first

            def wheel_center():
                diagram.evaluate("e => e.scrollIntoView({block:'center'})")
                box = wheel.bounding_box()
                return box["x"] + box["width"]/2, box["y"] + box["height"]/2

            def double_tap():
                x, y = wheel_center()
                mobile.touchscreen.tap(x, y)
                mobile.touchscreen.tap(x+2, y+1)
                expect(modal).to_be_visible(timeout=25_000)
                expect(mobile.locator("#field-id")).to_have_value("hlavni-kolo-j")
                expect(mobile.locator("#recordTitle")).to_contain_text("Upravit" if lang == "cs" else "Edit")

            for mode in ("form", "yaml"):
                mobile.goto(url + "&input=" + mode)
                expect(mobile.locator("#boot")).to_be_hidden(timeout=90_000)
                expect(wheel).to_be_visible()
                original = source.input_value()
                if mode == "yaml":
                    expect(source).to_be_visible()
                else:
                    expect(mobile.locator("#partInfo")).to_contain_text(
                        "dvojitým klepnutím" if lang == "cs" else "Double-tap")
                    # A second contact starting a pinch must cancel the pending tap.
                    x, y = wheel_center()
                    session = mobile.context.new_cdp_session(mobile)
                    mobile.touchscreen.tap(x, y)
                    for kind, distance in (("touchStart", 60), ("touchMove", 100), ("touchMove", 140)):
                        session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [
                            {"x": x, "y": y}, {"x": x+distance, "y": y}]})
                    session.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                    session.detach()
                    expect(diagram).to_have_class(re.compile("enlarged"))
                    expect(modal).to_be_hidden()
                    mobile.locator('[data-action="fit"]').tap()
                    # Rapid taps on different wheels select only the second one.
                    x, y = wheel_center()
                    mobile.touchscreen.tap(x, y)
                    mobile.locator('#partLayer [data-part="hlavni-kolo-b"]').first.tap()
                    expect(mobile.locator(".clock-row.current")).to_contain_text("hlavni-kolo-b")
                    expect(modal).to_be_hidden()
                double_tap()
                expect(mobile.locator("#field-zuby")).to_have_value("96")
                mobile.locator("#field-zuby").fill("97")
                if mode == "form":
                    mobile.locator("#cancelRecord").tap()
                    assert source.input_value() == original
                else:
                    mobile.locator("#applyRecord").tap()
                    expect(modal).to_be_hidden()
                    teeth = "zuby" if lang == "cs" else "teeth"
                    assert source.input_value() == original.replace(teeth + ": 96", teeth + ": 97", 1)

            expect(mobile.locator("#chip.ok")).to_be_visible()
            mobile.locator('[data-action="fullscreen"]').tap()
            expect(mobile.locator(".diagram-view.expanded")).to_be_visible()
            double_tap()
            expect(mobile.locator("#field-zuby")).to_have_value("97")
            expect(mobile.locator(".diagram-view.expanded")).to_have_count(0)
            mobile.locator("#cancelRecord").tap()
            print(f"PASS: double-tap in form, YAML and fullscreen ({lang}, {width}px)")
        finally:
            mobile.close()


def check_diagram_view(page, base):
    bar = page.locator(".diagram-tools")
    stage = page.locator(".stage")
    percent = bar.locator("output")
    expand = bar.locator('[data-action="fullscreen"]')
    for kind, lang, label in (("editor", "en", "Zoom in"), ("gallery", "cs", "Přiblížit")):
        page.goto(base + kind + ".html?lang=" + lang + "&example=cremona-torrazzo&layer=E&styl=web")
        if kind == "editor":
            expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        else:
            page.locator("#view").evaluate("img => img.decode()")
        drawing = stage.locator("#stage > svg, :scope > img")
        if kind == "editor":
            original = download(page, "cremona-torrazzo-E-en-web", "svg")
        transform = "e => getComputedStyle(e).transform"
        expect(percent).to_have_text("100%")
        bar.get_by_role("button", name=label, exact=True).click()
        expect(percent).to_have_text("150%")
        stage.press("=")
        expect(percent).to_have_text("225%")
        stage.scroll_into_view_if_needed()
        before = drawing.evaluate(transform)
        rect = stage.bounding_box()
        x, y = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - 70, y - 25, steps=6)
        page.mouse.up()
        assert drawing.evaluate(transform) != before
        assert kind + ".html" in page.url
        stage.press("ArrowLeft")
        if kind == "editor":
            # The viewport never changes the SVG serialized for download.
            assert download(page, "cremona-torrazzo-E-en-web", "svg") == original
            show_yaml(page)
            model = page.locator("#ed")
            model.fill(model.input_value() + "\n# viewport test\n")
            expect(page.locator("#chip.ok")).to_be_visible()
            expect(percent).to_have_text("225%")
        expand.click()
        expect(page.locator(".diagram-view.expanded")).to_be_visible()
        expect(expand).to_have_attribute("aria-pressed", "true")
        stage.press("0")
        expect(percent).to_have_text("100%")
        expand.click()
        expect(expand).to_have_attribute("aria-pressed", "false")
        stage.press("=")
        bar.locator('[data-action="fit"]').click()
        expect(percent).to_have_text("100%")
        stage.press("=")
        page.locator("#tC" if kind == "editor" else "#tabs .tab").first.click()
        expect(percent).to_have_text("100%")
    print("PASS: diagram zoom, pan, fit, fullscreen, layer reset and live edits")


def check_yaml_editing(page, base):
    model = page.locator("#ed")
    menu = page.locator("#yamlMenu")
    button = page.locator("#suggestYaml")
    for ui, label, root, elements, count in (
        ("cs", "Doplnit · EN", "movement", "elements", "teeth"),
        ("en", "Suggest · CS", "stroj", "prvky", "zuby"),
    ):
        page.goto(base + "editor.html?input=yaml&lang=" + ui)
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        original = model.input_value()
        prefix = f'horonotace: "0.3"\n{root}: # test'
        model.fill("")
        model.press("Control+Space")
        for key in ("movement", "stroj"):
            expect(menu.get_by_role("option", name=key, exact=True)).to_be_visible()
        model.press("Escape")
        model.fill(prefix)
        model.press("Enter")
        expect(model).to_have_value(prefix + "\n  ")
        expect(button).to_have_text(label)
        expect(page.locator("#lineNumbers")).to_have_text("1\n2\n3")
        expect(page.locator(".y-key")).to_have_text(["horonotace", root])
        expect(page.locator(".y-string")).to_have_text('"0.3"')
        expect(page.locator(".y-comment")).to_have_text("# test")
        model.press_sequentially(elements[:3])
        expect(menu.locator("[aria-selected=true]")).to_have_text(elements)
        model.press("Tab")
        model.press("Enter")
        block = prefix + f"\n  {elements}: \n    "
        expect(model).to_have_value(block)
        model.fill(block + "- id: wheel")
        model.press("Enter")
        model.press("Control+Space")
        expect(menu.get_by_role("option", name=count, exact=True)).to_be_visible()
        model.press("ArrowDown")
        expect(menu.get_by_role("option").nth(1)).to_have_attribute("aria-selected", "true")
        model.press("Escape")
        expect(menu).to_be_hidden()
        model.press_sequentially(count[:2])
        model.press("Enter")
        expect(model).to_have_value(block + f"- id: wheel\n      {count}: ")
        model.fill(block + "- {id: wheel, ")
        button.click()
        menu.get_by_role("option", name=count, exact=True).click()
        expect(model).to_have_value(block + "- {id: wheel, " + count + ": ")
        kind, wheel = ("type", "wheel") if root == "movement" else ("typ", "kolo")
        inline = block + "- {id: wheel, " + kind + ": "
        model.fill(inline)
        model.press_sequentially(wheel[:3])
        expect(menu.get_by_role("option", name=wheel, exact=True)).to_be_visible()
        model.press("Enter")
        expect(model).to_have_value(inline + wheel)
        for tail in ("# ", "  '", "  id: ", "  id: |\n    "):
            model.fill(prefix + "\n" + tail)
            model.press_sequentially(elements[:3])
            model.press("Control+Space")
            expect(menu).to_be_hidden()
        model.fill(original)
        expect(page.locator("#chip.ok")).to_be_visible()
        page.locator("#syntax").select_option(ui)
        expect(button).to_be_hidden()
        expect(page.locator("#lineNumbers")).to_be_hidden()
        page.locator("#syntax").select_option("yaml")
        expect(model).to_have_value(original)
    print("PASS: YAML highlighting, line numbers, indentation and schema completion across UI languages")


def check_diagnostics(page, base):
    model = page.locator("#ed")
    for lang, folder, count, label in (("cs", "en", "teeth", "Řádek"), ("en", "", "zuby", "Line")):
        page.goto(base + "editor.html?input=yaml&lang=" + lang)
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        source = (ROOT / "examples" / folder / "vezni-jici-bici.yaml").read_text()
        changed = "# 🕰\n" + source.replace(count + ": 96", count + ": 97", 1)
        model.fill(changed)
        warning = page.locator("#issueList .warning").filter(has_text="h-stredni")
        expect(warning).to_be_visible()
        expect(page.locator("#download")).to_be_enabled()
        warning.click()
        selection = "e => e.value.slice(e.selectionStart, e.selectionEnd)"
        assert "h-stredni" in model.evaluate(selection)
        page.wait_for_function("""() => {
            const ed = document.querySelector('#ed');
            return ['#lineNumbers', '#yamlPaint'].every(id =>
                Math.abs(document.querySelector(id).scrollTop - ed.scrollTop) <= 1);
        }""")
        assert model.input_value() == changed

        invalid = "# another line\n" + changed.replace(count + ": 97", count + ": 0")
        model.fill(invalid)
        error = page.locator("#issueList .error").first
        number = invalid[:invalid.index(count + ": 0")].count("\n") + 1
        expect(error).to_contain_text(f"{label} {number}")
        expect(page.locator("#download")).to_be_disabled()
        error.focus()
        page.keyboard.press("Enter")
        expect(model).to_be_focused()
        assert count + ": 0" in model.evaluate(selection)
        assert model.input_value() == invalid
        model.fill(source)
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(page.locator("#issueList button")).to_have_count(0)
        page.locator("#syntax").select_option(lang)
        expect(page.locator("#diagnostics")).to_be_hidden()
    print("PASS: localized diagnostics, source line navigation and recovery")


def check_documents(page, base):
    source = (ROOT / "examples/vezni-jici-bici.yaml").read_text()
    model = page.locator("#ed")
    for lang, other, label in (("cs", "en", "Uložit YAML"), ("en", "cs", "Save YAML")):
        page.goto(base + "editor.html?lang=" + lang)
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        expect(page.locator("#saveYaml")).to_have_text(label)
        show_yaml(page)
        name = f"hodiny-{lang}.yml"
        data = source.replace("\n", "\r\n").encode("utf-8-sig")
        picker = page.locator("#yamlFile")
        picker.set_input_files(dict(name=name, mimeType="application/yaml", buffer=data))
        expect(model).to_have_value(source)
        expect(page.locator("#ex")).to_have_value("file")
        assert name not in page.url
        page.once("dialog", lambda dialog: dialog.accept())
        picker.set_input_files(dict(name="bad.yaml", mimeType="application/yaml", buffer=b"\xff"))
        expect(model).to_have_value(source)
        expect(page.locator("#ex option:checked")).to_have_text(name)
        with page.expect_download() as download_info:
            page.locator("#saveYaml").click()
        file = download_info.value
        assert file.suggested_filename == name and file.path().read_bytes() == data

        edited = source + "\n# vlastní komentář\n"
        model.fill(edited)
        expect(page.locator("#convertYaml")).to_be_enabled()
        page.locator("#convertYaml").click()
        expect(model).to_have_value(re.compile("teeth: 96"))
        converted = model.input_value()
        assert "# vlastní komentář" in converted
        page.locator(f'#lang [data-l="{other}"]').click()
        expect(page.locator("html")).to_have_attribute("lang", other)
        expect(page.locator("#chip.ok")).to_be_visible()
        if lang == "en":
            page.evaluate("history.replaceState(null, '', location.href)")
        page.reload()
        expect(model).to_have_value(converted, timeout=90_000)
        show_yaml(page)
        page.once("dialog", lambda dialog: dialog.dismiss())
        picker.set_input_files(dict(name="other.yaml", mimeType="application/yaml", buffer=data))
        expect(model).to_have_value(converted)
        page.once("dialog", lambda dialog: dialog.dismiss())
        page.locator("#ex").select_option("1")
        expect(page.locator("#ex")).to_have_value("file")
        expect(model).to_have_value(converted)

        broken = converted + "broken: ["
        model.fill(broken)
        expect(page.locator("#chip.err")).to_be_visible()
        with page.expect_download() as download_info:
            page.keyboard.press("Control+s")
        assert download_info.value.path().read_bytes().decode("utf-8-sig").replace("\r\n", "\n") == broken
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#ex").select_option("1")
        expect(page.locator("#chip.ok")).to_be_visible()
        page.locator("#showDrafts").click()
        row = page.locator("#draftList > div").filter(has_text=name)
        row.locator("button").first.click()
        expect(model).to_have_value(broken)
        model.fill(edited)
        expect(page.locator("#chip.ok")).to_be_visible()
        page.locator("#syntax").select_option("cs")
        model.fill("draft B")
        page.reload()
        expect(model).to_have_value("draft B", timeout=90_000)
        expect(model).to_be_visible()
        expect(page.locator("#clockForm")).to_be_hidden()
        page.locator("#syntax").select_option("yaml")
        expect(model).to_have_value(edited)
        page.locator("#showDrafts").click()
        page.once("dialog", lambda dialog: dialog.accept())
        row.locator("button").last.click()
        expect(row).to_have_count(0)
        page.locator("#closeDrafts").click()
        expect(model).to_have_value(edited)
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#ex").select_option("0")
        expect(page.locator("#chip.ok")).to_be_visible()

    page.evaluate("""() => {
        const write = Storage.prototype.setItem;
        Storage.prototype.setItem = function(key, value) {
            if (key.startsWith('horonotace:editor:')) throw new DOMException('Full', 'QuotaExceededError');
            return write.call(this, key, value);
        };
    }""")
    model.fill("unsaved")
    expect(page.locator("#draftStatus.warning")).to_be_visible()
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.locator("#ex").select_option("1")
    expect(model).to_have_value("unsaved")
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#ex").select_option("1")
    expect(page.locator("#chip.ok")).to_be_visible()
    print("PASS: file round trips, conversions, recovery, linear drafts, replacement and quota errors")


def check_symbol_form(browser, base):
    """Select a public symbol, then add to the same draft in the opposite UI language."""
    for lang, other, width, pinion, wheel, key in (
        ("cs", "en", 320, "cevkovy-pastorek", "kolo", "typ"),
        ("en", "cs", 390, "lantern-pinion", "wheel", "type"),
    ):
        page = browser.new_page(viewport={"width": width, "height": 700}, is_mobile=True, has_touch=True)
        try:
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(base + "symbols.html?lang=" + lang + "#catalogue")
            page.locator("#find").fill("lantern pinion")
            page.locator("#entries li:visible svg").tap()
            dialog = page.locator("#recordDialog")
            source = page.locator("#ed")
            rows = page.locator(".clock-row")
            expect(dialog).to_be_visible(timeout=90_000)
            assert "symbol" not in parse_qs(urlsplit(page.url).query)
            expect(page.locator("#field-typ")).to_have_value(pinion)
            expect(rows).to_have_count(0)
            assert not page.evaluate("history.state?.draftKey")
            expect(page.locator("#applyRecord")).to_be_in_viewport()
            page.locator("#applyRecord").tap()
            expect(rows).to_have_count(1)
            original = source.input_value()
            assert key + ": " + pinion in original
            draft = page.evaluate("history.state.draftKey")
            assert draft
            page.reload()
            expect(page.locator("#boot")).to_be_hidden(timeout=90_000)
            expect(dialog).to_be_hidden()
            expect(source).to_have_value(original)

            page.locator(f'#lang [data-l="{other}"]').tap()
            expect(page.locator("#formHeading")).to_contain_text("YAML " + lang.upper())
            page.locator("#clockGroup").select_option("hridel")
            page.locator("#pickSymbol").tap()
            picker = page.locator("#symbolDialog")
            expect(picker).to_be_visible()
            expect(picker.locator("li button")).to_have_count(48)
            assert picker.evaluate("e => e.scrollWidth <= e.clientWidth")
            page.locator("#group").select_option("Soukolí")
            page.locator("#find").fill("ozubene kolo")
            page.set_viewport_size({"width": 667, "height": 375})
            expect(picker.locator("li:visible")).to_have_count(1)
            picker.locator("li:visible svg").tap()
            expect(page.locator("#field-typ")).to_have_value(wheel)
            page.locator("#cancelRecord").tap()
            expect(source).to_have_value(original)
            expect(page.locator("#clockGroup")).to_have_value("hridel")

            # The navigation link must also keep the open document, even in YAML mode.
            page.set_viewport_size({"width": 1280, "height": 850})
            page.locator("#formToggle").click()
            page.locator("#nSymbols").click()
            expect(picker).to_be_visible()
            page.locator("#reset").click()
            page.locator("#find").fill("ozubene kolo")
            picker.locator("li:visible button").press("Enter")
            expect(page.locator("#field-typ")).to_have_value(wheel)
            page.locator("#field-zuby").fill("72")
            page.locator("#applyRecord").click()
            expect(rows).to_have_count(2)
            result = source.input_value()
            assert key + ": " + pinion in result and key + ": " + wheel in result
            assert ("zuby: 72" if lang == "cs" else "teeth: 72") in result
            assert page.evaluate("history.state.draftKey") == draft
            assert not errors, errors
            print(f"PASS: catalogue, mobile element form, cancellation and draft language ({lang})")
        finally:
            page.close()


def check_clock_form(page, base):
    initial = page.viewport_size
    source = page.locator("#ed")
    rows = page.locator(".clock-row")
    group = page.locator("#clockGroup")
    dialog = page.locator("#recordDialog")
    toggle = page.locator("#formToggle")

    def apply():
        page.locator("#applyRecord").click()
        expect(dialog).to_be_hidden()

    def add(kind):
        group.select_option(kind)
        page.locator("#addRecord").click()
        expect(dialog).to_be_visible()

    for lang, other, wheel, pinion, teeth, mesh in (
        ("cs", "en", "kolo", "pastorek", "zuby", "zaber"),
        ("en", "cs", "wheel", "pinion", "teeth", "mesh"),
    ):
        page.goto(base + "index.html?lang=" + lang)
        page.locator('[data-i18n="form"]').click()
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        expect(group).to_be_visible(timeout=15_000)
        expect(group).to_have_value("prvek")
        # A plain editor URL does not require the legacy input=form parameter.
        if lang == "cs":
            page.route("**/tools/web_form.py", lambda r: r.fulfill(status=404), times=1)
        page.goto(base + "editor.html?lang=" + lang + "&example=vezni-jici-bici&layer=C&styl=web")
        expect(page.locator("#chip.ok")).to_be_visible(timeout=90_000)
        original = source.input_value()
        if lang == "cs":
            expect(page.locator("#formError")).not_to_be_empty(timeout=25_000)
            expect(source).to_be_visible()
            expect(source).to_have_value(original)
            toggle.click()
        expect(group).to_be_visible(timeout=25_000)
        expect(source).to_be_hidden()
        expect(toggle).to_have_text("Zobrazit YAML" if lang == "cs" else "Show YAML")
        group.select_option("prvek")
        assert page.locator("#clockRows").evaluate("e => e.scrollHeight > e.clientHeight")
        expect(page.locator("#diagramPane")).to_be_in_viewport()
        for width, height in ((320, 640), (667, 375)):
            page.set_viewport_size(dict(width=width, height=height))
            rows.first.locator("button").nth(1).click()
            expect(page.locator("#applyRecord")).to_be_in_viewport()
            assert dialog.evaluate("e => e.scrollWidth <= e.clientWidth")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator("#cancelRecord").click()
        page.set_viewport_size(dict(width=390, height=844) if lang == "en" else initial)
        page.locator('#partLayer [data-part="hlavni-kolo-j"]').first.click()
        expect(page.locator(".clock-row.current")).to_contain_text("hlavni-kolo-j")
        page.locator(".clock-row.current button").nth(1).click()
        page.locator("#field-zuby").fill("0")
        page.locator("#applyRecord").click()
        expect(page.locator("#recordErrors")).not_to_be_empty()
        expect(source).to_have_value(original)
        page.locator("#field-zuby").fill("97")
        apply()
        expect(page.locator("#chip.ok")).to_be_visible()
        assert source.input_value() == original.replace(teeth + ": 96", teeth + ": 97", 1)
        page.locator("#calcLabel").click()
        expect(page.locator("#results")).to_contain_text("485")
        page.locator("#calcLabel").click()
        toggle.click()
        assert teeth + ": 97" in source.evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)")
        page.locator("#newClock").click()
        page.locator('[name="name"]').fill("Test & 1")
        page.locator('[name="wheel"]').fill("72")
        page.once("dialog", lambda d: d.accept())
        apply()
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(rows).to_have_count(2)
        expect(page.locator("#stage svg")).to_contain_text("72")
        rows.first.locator(".pick-record").click()
        expect(page.locator(f'#partLayer .selected[data-part="{wheel}"]').first).to_be_visible()
        page.locator(f'#lang [data-l="{other}"]').click()
        expect(page.locator("#formHeading")).to_contain_text("YAML " + lang.upper())
        rows.first.locator("button").nth(1).click()
        expect(page.locator("#field-typ")).to_have_value(wheel)
        page.once("dialog", lambda d: d.accept())
        page.locator("#removeRecord").click()
        expect(page.locator("#recordErrors")).to_contain_text(wheel)
        page.locator("#field-id").fill(pinion)
        page.locator("#applyRecord").click()
        expect(page.locator("#recordErrors")).not_to_be_empty()
        page.locator("#field-id").fill("drive01")
        apply()
        expect(page.locator("#chip.ok")).to_be_visible()
        assert source.input_value().count("drive01") == 3
        assert teeth + ": 72" in source.input_value()
        with page.expect_download() as downloaded:
            page.locator("#saveYaml").click()
        assert downloaded.value.suggested_filename == "test-1.yaml"
        assert downloaded.value.path().read_text() == source.input_value()
        with page.expect_download() as exported:
            page.locator("#download").click()
        assert "72" in "".join(ET.parse(exported.value.path()).getroot().itertext())
        saved = source.input_value()
        page.reload()
        expect(source).to_have_value(saved, timeout=90_000)
        expect(group).to_be_visible(timeout=25_000)
        expect(rows.first).to_contain_text("drive01")
        expect(page.locator("#chip.ok")).to_be_visible()
        page.locator(f'#lang [data-l="{lang}"]').click()
        page.locator("#newClock").click()
        page.locator('[name="starter"]').select_option("blank")
        page.once("dialog", lambda d: d.accept())
        apply()
        expect(rows).to_have_count(0)
        for part, count in ((wheel, "80"), (pinion, "10")):
            add("prvek")
            page.locator("#field-typ").select_option(part)
            page.locator("#field-id").fill(part)
            page.locator("#field-zuby").fill(count)
            apply()
            add("hridel")
            page.locator(".record-field:has(#field-nese) select").select_option(part)
            expect(page.locator("#field-nese")).to_have_value(part)
            if part == wheel:
                page.locator("#field-perioda").fill("1 h")
            apply()
        add("vazba")
        page.locator("#field-typ").select_option(mesh)
        page.locator("#field-z").select_option(wheel)
        page.locator("#field-do").select_option(pinion)
        apply()
        expect(page.locator("#chip.ok")).to_be_visible()
        expect(page.locator("#stage svg")).to_contain_text("80")
        assert teeth + ": 10" in source.input_value()
        rows.first.locator("button").nth(1).click()
        page.once("dialog", lambda d: d.accept())
        page.locator("#removeRecord").click()
        expect(rows).to_have_count(0)
        toggle.click()
        source.fill("broken: [")
        toggle.click()
        expect(page.locator("#formError")).not_to_be_empty()
        expect(source).to_be_visible()
        expect(source).to_have_value("broken: [")
        # A syntax error in a resumed draft must not trap the user in the form.
        page.reload()
        expect(page.locator("#boot")).to_be_hidden(timeout=90_000)
        expect(source).to_be_visible()
        expect(source).to_have_value("broken: [")
        expect(page.locator("#formError")).not_to_be_empty()
        page.set_viewport_size(initial)
        print(f"PASS: {lang} form, mobile layout, diagram links, round trip and building a movement")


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
            check_specification(page, base)
            check_initial_failure(page, base)
            check_overview_edit(page, base)
            check_models(page, base)
            check_yaml_conversion(page, base)
            check_notation_inputs(page, base)
            check_astrolabe_pairs(page, base)
            check_prague_pairs(page, base)
            check_italian_pairs(page, base)
            check_gallery(page, base)
            check_site(page, base)
            check_history(page, base)
            check_sunset_edits(page, base)
            check_front_export(page, base)
            check_part_links(page, base)
            check_part_edit(page, base)
            check_touch_links(browser, base)
            check_double_tap(browser, base)
            check_diagram_view(page, base)
            check_yaml_editing(page, base)
            check_diagnostics(page, base)
            check_documents(page, base)
            check_clock_form(page, base)
            check_symbol_form(browser, base)
            check_editor(page, base)
            if errors:
                raise RuntimeError("\n".join(errors))
            browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
