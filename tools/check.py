#!/usr/bin/env python3
"""Horonotace — regression check of examples and renders.

1. Validates every examples/*.yaml against schema/horonotace.schema.json.
2. Re-renders every committed render (layers C, D, E × cs, en) into a temporary
   directory and compares it byte for byte with the file in render/ (or in the
   directory given by --baseline).  A difference means the render in render/ is
   stale, or a renderer change altered an older example.

    python3 tools/check.py                    # compare with render/
    python3 tools/check.py --baseline=DIR     # compare with DIR (a copy of render/)
    python3 tools/check.py --keep=DIR         # keep the fresh renders in DIR
    python3 tools/check.py --skip=cech-1525   # leave out examples (comma separated)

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
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = (("render_svg", ""), ("render_dial", "-cifernik"), ("render_front", "-front"))
LANGS = (("cs", ""), ("en", "-en"))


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
        errs = list(validator.iter_errors(yaml.safe_load(open(f))))
        bad += len(errs)
        if errs:
            print("SCHEMA", f, [e.message[:100] for e in errs[:4]])
    print(f"schema errors total: {bad} ({len(examples)} examples)")

    differ, failed, compared = [], [], 0
    for f in examples:
        name = os.path.basename(f)[:-5]
        if name in skip:
            continue
        for tool, suf in VIEWS:
            for lang, ls in LANGS:
                fname = f"{name}{suf}{ls}.svg"
                ref = os.path.join(base, fname)
                if not os.path.exists(ref):        # this view is not published for the example
                    continue
                fresh = os.path.join(out, fname)
                r = subprocess.run([sys.executable, f"tools/{tool}.py", f, fresh, f"--lang={lang}"],
                                   capture_output=True, text=True)
                if r.returncode:
                    print("FAIL", tool, name, lang, r.stderr[-300:])
                    failed.append(fname)
                    continue
                compared += 1
                if not filecmp.cmp(fresh, ref, shallow=False):
                    differ.append(fname)
    print(f"renders compared: {compared}; differing from {os.path.relpath(base)}: {differ or 'none'}")
    if failed:
        print("renders failed:", failed)
    if keep:
        print("fresh renders kept in", out)
    sys.exit(1 if bad or differ or failed else 0)


if __name__ == "__main__":
    main()
