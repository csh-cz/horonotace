#!/usr/bin/env python3
"""Build the Word copies of the specification and the article from the Markdown sources.

    python3 tools/spec_docx.py            # spec/specifikace.docx, spec/specification.en.docx,
                                          # docs/clanek/horonotace-zpravodaj.docx

Needs pandoc and rsvg-convert.  The figures (SVG renders) become PNG 1700 px wide (symbols
inside table rows become small icons 12 mm wide), links to
files in the repository become plain text (the Word copy travels on its own), the language
switcher line is dropped and the specification gets a table of contents (levels 1–2).
The article keeps its own heading as the title and has no table of contents.
"""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = [
    ("spec/specifikace.md", "spec/specifikace.docx", "Horonotace — specifikace v0.1", "Obsah"),
    ("spec/specification.en.md", "spec/specification.en.docx", "Horonotace — Specification v0.1", "Contents"),
    ("docs/clanek/horonotace-zpravodaj.md", "docs/clanek/horonotace-zpravodaj.docx", None, None),
]
WIDTH = 1700


def build(src, out, title, toc_title):
    md = open(os.path.join(ROOT, src), encoding="utf-8").read()
    md = re.sub(r"^\*(Čeština · \[English\]\([^)]+\)|\[Čeština\]\([^)]+\) · English)\*\n\n?", "", md, flags=re.M)
    with tempfile.TemporaryDirectory() as tmp:
        os.mkdir(os.path.join(tmp, "img"))

        def fig(m):                              # ![alt](../render/x.svg) → PNG beside the build
            alt, path = m.group(1), m.group(2)
            svg = os.path.normpath(os.path.join(ROOT, os.path.dirname(src), path))
            png = os.path.join("img", os.path.splitext(os.path.basename(svg))[0] + ".png")
            subprocess.run(["rsvg-convert", "-w", str(WIDTH), svg, "-o", os.path.join(tmp, png)], check=True)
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
