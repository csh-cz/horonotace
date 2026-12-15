#!/usr/bin/env python3
"""Build the Word copies of the specification and the article from the Markdown sources.

    python3 tools/spec_docx.py            # spec/specifikace.docx, spec/specification.en.docx,
                                          # docs/clanek/horonotace-zpravodaj.docx,
                                          # docs/clanek/horonotace-sbornik-tmb.docx

Needs pandoc and rsvg-convert (the proceedings article also Pillow).  The figures (SVG renders) become PNG 1700 px wide (symbols
inside table rows become small icons 12 mm wide), links to
files in the repository become plain text (the Word copy travels on its own), the language
switcher line is dropped and the specification gets a table of contents (levels 1–2).
The articles keep their own heading as the title and have no table of contents; the
proceedings article (sborník TMB) is laid out on an A4 manuscript page (2.5 cm margins,
11 pt) so its length in printed pages can be checked.
"""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = [
    ("spec/specifikace.md", "spec/specifikace.docx", "Horonotace — specifikace v0.1", "Obsah"),
    ("spec/specification.en.md", "spec/specification.en.docx", "Horonotace — Specification v0.1", "Contents"),
    ("docs/clanek/horonotace-zpravodaj.md", "docs/clanek/horonotace-zpravodaj.docx", None, None),
    ("docs/clanek/horonotace-sbornik-tmb.md", "docs/clanek/horonotace-sbornik-tmb.docx", None, None, "a4"),
]
WIDTH = 1700
WIDTH_PRINT = 4000                               # article for print: about 600 dpi at 16 cm


def trim(png):
    """Cut the empty white margin off a figure, so the drawing uses the whole printed width."""
    from PIL import Image, ImageChops
    im = Image.open(png).convert("L")
    x0, y0, x1, y1 = ImageChops.invert(im).point(lambda v: 255 if v > 8 else 0).getbbox()
    pad = im.width // 100
    im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad),
             min(im.height, y1 + pad))).save(png, optimize=True)


def a4_reference(path):
    """Pandoc's reference.docx set up as a manuscript page: A4, 2.5 cm margins, 11 pt Times, Czech."""
    import zipfile
    ref = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                         check=True, capture_output=True).stdout
    src = path + ".src"
    open(src, "wb").write(ref)
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = data.decode().replace(
                    "<w:sectPr>", '<w:sectPr><w:pgSz w:w="11906" w:h="16838" />'
                    '<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1418" '
                    'w:header="709" w:footer="709" w:gutter="0" />', 1).encode()
            elif item.filename == "word/styles.xml":
                data = data.decode()
                data = data.replace('<w:sz w:val="24" />\n        <w:szCs w:val="24" />',
                                    '<w:sz w:val="22" />\n        <w:szCs w:val="22" />', 1)
                data = data.replace('w:val="en-US" w:eastAsia', 'w:val="cs-CZ" w:eastAsia', 1)
                data = data.replace('<w:spacing w:before="180" w:after="180" />',
                                    '<w:spacing w:before="0" w:after="120" />', 1)
                # fixed common fonts, so the page breaks are the same in Word and in LibreOffice
                data = re.sub(r'<w:rFonts\s+w:asciiTheme="(?:minor|major)HAnsi"[^>]*/>',
                              '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
                              'w:cs="Times New Roman" />', data)
                data = data.replace('"Consolas"', '"Courier New"')

                def style(sid, *subs):           # edit one paragraph or character style
                    nonlocal data
                    m = re.search(rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>', data, re.S)
                    new = m.group(0)
                    for a, b in subs:
                        new, n = re.subn(a, b, new)
                        assert n, (sid, a)
                    data = data[:m.start()] + new + data[m.end():]
                black = (r'<w:color [^>]*/>', '<w:b />')
                style("Heading1", black, (r'w:val="40"', 'w:val="34"'), (r'w:before="360"', 'w:before="0"'))
                style("Heading2", black, (r'w:val="32"', 'w:val="26"'), (r'w:before="160"', 'w:before="200"'))
                style("VerbatimChar", (r'w:val="22"', 'w:val="19"'))
                # table cells use Compact: keep the rows of a table on one page
                style("Compact", (r'<w:pPr>', '<w:pPr><w:keepNext />'))
                data = data.encode()
            zout.writestr(item, data)
    os.remove(src)


def build(src, out, title, toc_title, page=None):
    md = open(os.path.join(ROOT, src), encoding="utf-8").read()
    md = re.sub(r"^\*(Čeština · \[English\]\([^)]+\)|\[Čeština\]\([^)]+\) · English)\*\n\n?", "", md, flags=re.M)
    with tempfile.TemporaryDirectory() as tmp:
        os.mkdir(os.path.join(tmp, "img"))

        def fig(m):                              # ![alt](../render/x.svg) → PNG beside the build
            alt, path = m.group(1), m.group(2)
            svg = os.path.normpath(os.path.join(ROOT, os.path.dirname(src), path))
            png = os.path.join("img", os.path.splitext(os.path.basename(svg))[0] + ".png")
            w = WIDTH_PRINT if page == "a4" else WIDTH
            subprocess.run(["rsvg-convert", "-w", str(w), svg, "-o", os.path.join(tmp, png)], check=True)
            if page == "a4":
                trim(os.path.join(tmp, png))
            return f"![{alt}]({png})"
        def icon(m):                             # a symbol inside a table row → small PNG, 12 mm wide
            alt, path = m.group(1), m.group(2)
            svg = os.path.normpath(os.path.join(ROOT, os.path.dirname(src), path))
            png = os.path.join("img", "ikona-" + os.path.splitext(os.path.basename(svg))[0] + ".png")
            subprocess.run(["rsvg-convert", "-w", "160", svg, "-o", os.path.join(tmp, png)], check=True)
            return f"![{alt}]({png}){{width=12mm}}"
        md = "\n".join(re.sub(r"!\[([^\]]*)\]\(([^)\s]+\.svg)\)", icon, ln) if ln.startswith("|") else ln
                       for ln in md.split("\n"))
        md = re.sub(r"!\[([^\]]*)\]\(([^)\s]+\.svg)\)", fig, md)
        # links to repository files → their text (absolute http(s) links stay)
        md = re.sub(r"(?<!!)\[([^\]]+)\]\((?!https?:|mailto:)[^)]+\)", r"\1", md)
        open(os.path.join(tmp, "spec.md"), "w", encoding="utf-8").write(md)
        args = ["pandoc", "spec.md", "-s",                # raster figures resolve beside the source
                "--resource-path", os.path.join(ROOT, os.path.dirname(src))]
        if title:
            args += ["-M", f"title={title}"]
        if page == "a4":
            a4_reference(os.path.join(tmp, "a4.docx"))
            args += ["--reference-doc", "a4.docx"]
        if toc_title:
            args += ["--toc", "--toc-depth=2", "-M", f"toc-title={toc_title}"]
        subprocess.run(args + ["-o", "spec.docx"], cwd=tmp, check=True)
        shutil.copyfile(os.path.join(tmp, "spec.docx"), os.path.join(ROOT, out))
    print("→", out)


def main():
    for tool in ("pandoc", "rsvg-convert"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found")
    for d in DOCS:
        build(*d)


if __name__ == "__main__":
    main()
