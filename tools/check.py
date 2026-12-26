#!/usr/bin/env python3
"""Horonotace — regression check of examples and renders.

1. Validates every examples/*.yaml against schema/horonotace.schema.json.
2. Re-renders every committed render (layers C, D, E and the symbol sheet × cs, en)
   into a temporary directory and compares it byte for byte with the file in render/
   (or in the directory given by --baseline).  A difference means the render in
   render/ is stale, or a renderer change altered an older example.
3. Does the same for the style samples in render/styly/<style>/ (tisk, tisk-barva, clanek, prezentace):
   each file there is rendered again with --styl=<style> and compared.
4. Lists contradictions between tooth counts and stated periods, and broken links between
   files (tools/periody.py).  This is a warning: it does not change the exit code.

    python3 tools/check.py                    # compare with render/
    python3 tools/check.py --baseline=DIR     # compare with DIR (a copy of render/)
    python3 tools/check.py --keep=DIR         # keep the fresh renders in DIR
    python3 tools/check.py --skip=cech-1525   # leave out examples (comma separated)
    python3 tools/check.py --styles=no        # leave out the style samples (render/styly/)

Exit code 0 = no schema errors and no differing renders.
"""
import filecmp
import glob
import json
import os
import subprocess
import sys
import tempfile

import jsonschema

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import periody
from yaml_merge import load_model_file

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = (("render_svg", ""), ("render_dial", "-cifernik"), ("render_front", "-front"),
         ("render_prehled", "-ustroji"))
LANGS = (("cs", ""), ("en", "-en"))
STYLES_DIR = os.path.join("render", "styly")


def opt(name, default=None):
    for a in sys.argv[1:]:
        if a.startswith(f"--{name}="):
            return a.split("=", 1)[1]
    return default


def main():
    os.chdir(ROOT)
    base = os.path.abspath(opt("baseline", "render"))
    skip = set(filter(None, opt("skip", "").split(",")))
    keep = opt("keep")
    out = os.path.abspath(keep) if keep else tempfile.mkdtemp(prefix="horonotace-check-")
    os.makedirs(out, exist_ok=True)

    validator = jsonschema.Draft202012Validator(json.load(open("schema/horonotace.schema.json")))
    examples = sorted(glob.glob("examples/*.yaml"))
    bad = 0
    for f in examples:
        model = load_model_file(f, cli=True)
        errs = list(validator.iter_errors(model))
        bad += len(errs)
        if errs:
            print("SCHEMA", f, [e.message[:100] for e in errs[:4]])
    print(f"schema errors total: {bad} ({len(examples)} examples)")
    warn = [f"{os.path.basename(f)}: {p}" for f in examples for p in periody.problems(f, cli=True)]
    for w in warn:
        print("WARNING", w)
    print(f"period and link warnings: {len(warn)}")

    differ, failed, compared = [], [], 0

    def compare(cmd, ref, fname, styl):
        nonlocal compared
        fresh = os.path.join(out, styl, fname) if styl else os.path.join(out, fname)
        os.makedirs(os.path.dirname(fresh), exist_ok=True)
        args = [a.replace("{out}", fresh) for a in cmd] + ([f"--styl={styl}"] if styl else [])
        r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
        label = f"{styl}/{fname}" if styl else fname
        if r.returncode:
            print("FAIL", label, r.stderr[-300:])
            failed.append(label)
            return
        compared += 1
        if not filecmp.cmp(fresh, ref, shallow=False):
            differ.append(label)

    catalogue = os.path.join(base, "symbols.js")
    if os.path.exists(catalogue):
        compare(["tools/symboly.py", "--catalogue", "{out}"], catalogue, "symbols.js", None)
    targets = [(None, base)]                       # (style, directory with the committed renders)
    if opt("styles", "yes") != "no" and os.path.isdir(STYLES_DIR):
        targets += [(st, os.path.join(STYLES_DIR, st)) for st in sorted(os.listdir(STYLES_DIR))
                    if os.path.isdir(os.path.join(STYLES_DIR, st))]
    for styl, d in targets:
        for f in examples:
            name = os.path.basename(f)[:-5]
            if name in skip:
                continue
            for tool, suf in VIEWS:
                for lang, ls in LANGS:
                    fname = f"{name}{suf}{ls}.svg"
                    ref = os.path.join(d, fname)
                    if os.path.exists(ref):        # this view is published for the example
                        compare([f"tools/{tool}.py", f, "{out}", f"--lang={lang}"], ref, fname, styl)
        for lang, ls in LANGS:                     # symbol sheet
            ref = os.path.join(d, f"symboly{ls}.svg")
            if os.path.exists(ref):
                compare(["tools/symboly.py", f"--lang={lang}", "--sheet", "{out}"], ref, f"symboly{ls}.svg", styl)
    print(f"renders compared: {compared}; differing from {os.path.relpath(base)}: {differ or 'none'}")
    if failed:
        print("renders failed:", failed)
    if keep:
        print("fresh renders kept in", out)
    sys.exit(1 if bad or differ or failed else 0)


if __name__ == "__main__":
    main()
