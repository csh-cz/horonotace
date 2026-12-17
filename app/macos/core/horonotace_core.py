#!/usr/bin/env python3
"""Horonotace core: the helper process behind the macOS app (phase-0 prototype).

Reads one JSON request per line on stdin and answers with one JSON line on stdout.
Requests are handled one after another, because the renderers keep language and
style in module globals.

    {"id": 1, "op": "render", "layer": "C", "lang": "cs", "styl": "web", "text": "<yaml>"}
        -> {"id": 1, "ok": true, "svg": "<svg …>", "ms": 12.3}
    {"id": 2, "op": "validate", "text": "<yaml>"}
        -> {"id": 2, "ok": true, "errors": ["…"], "validator": "jsonschema 4.26.0", "ms": 3.1}
    {"id": 3, "op": "terse", "text": "<yaml>"}
        -> {"id": 3, "ok": true, "terse": "…", "ms": 0.4}
    {"id": 4, "op": "info"}
        -> {"id": 4, "ok": true, "python": "3.12.11", "root": "/…", …}

A failed request answers {"id": …, "ok": false, "error": "<last line of the traceback>"}.
On start the process prints {"ready": true, "import_ms": …} once.
"""
import json
import os
import sys
import time

T0 = time.perf_counter()
HERE = os.path.dirname(os.path.abspath(__file__))


def find_root():
    for cand in (os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..")):
        if os.path.isfile(os.path.join(cand, "tools", "render_svg.py")):
            return os.path.abspath(cand)
    raise SystemExit("horonotace_core: tools/ not found")


ROOT = find_root()
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)

# The protocol owns the real stdout; anything the tools print goes to stderr.
PROTO = sys.stdout
sys.stdout = sys.stderr

from model_yaml import load_model  # noqa: E402
import i18n  # noqa: E402
import styly  # noqa: E402
import render_svg  # noqa: E402
import render_prehled  # noqa: E402
import render_front  # noqa: E402
import render_dial  # noqa: E402
import symboly  # noqa: E402
import terse  # noqa: E402

_validator = None
_validator_name = None


def validator():
    """Schema validator, created on first use (importing jsonschema costs time)."""
    global _validator, _validator_name
    if _validator is None:
        with open(os.path.join(ROOT, "schema", "horonotace.schema.json"), encoding="utf-8") as f:
            schema = json.load(f)
        import jsonschema
        from importlib.metadata import version
        _validator = jsonschema.Draft202012Validator(schema)
        _validator_name = "jsonschema " + version("jsonschema")
    return _validator


def render(text, layer, lang="cs", styl="web"):
    """Same code path as the live editor (editor.html) and the command line tools."""
    render_svg.LANG = render_front.LANG = render_dial.LANG = symboly.LANG = lang
    if layer == "overview":
        render_prehled.LANG = lang
        styly.use(styl, "C")
        return styly.finish(render_prehled.render(load_model(text)))
    styly.use(styl, layer)
    if layer == "S":
        return styly.finish(symboly.sheet())
    doc = load_model(text)
    if layer == "C":
        return styly.finish(i18n.localize(render_svg.render(render_svg.build(doc)), lang))
    if layer == "E":
        return styly.finish(i18n.localize(render_front.front(render_svg.build(doc)), lang))
    if layer == "D":
        return styly.finish(i18n.localize(render_dial.render(doc), lang))
    raise ValueError(f"unknown layer {layer!r}")


def handle(req):
    op = req.get("op")
    text = req.get("text", "")
    if op == "render":
        return {"svg": render(text, req.get("layer", "C"), req.get("lang", "cs"), req.get("styl", "web"))}
    if op == "validate":
        v = validator()
        errs = sorted(v.iter_errors(load_model(text)), key=lambda e: list(e.absolute_path))
        return {"errors": [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in errs],
                "validator": _validator_name}
    if op == "terse":
        return {"terse": terse.to_terse(load_model(text), lines=True)}
    if op == "info":
        return {"python": sys.version.split()[0], "executable": sys.executable, "root": ROOT,
                "dont_write_bytecode": sys.dont_write_bytecode}
    raise ValueError(f"unknown op {op!r}")


def main():
    PROTO.write(json.dumps({"ready": True, "import_ms": round((time.perf_counter() - T0) * 1000, 1)}) + "\n")
    PROTO.flush()
    for line in sys.stdin:
        if not line.strip():
            continue
        t = time.perf_counter()
        try:
            req = json.loads(line)
            if not isinstance(req, dict):
                raise ValueError("expected an object")
        except ValueError as e:
            req, resp = {}, {"ok": False, "error": f"bad request: {e}"}
        else:
            try:
                resp = {"ok": True, **handle(req)}
            except Exception as e:  # report, keep serving
                resp = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        resp["id"] = req.get("id")
        resp["ms"] = round((time.perf_counter() - t) * 1000, 2)
        try:
            payload = json.dumps(resp, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError, RecursionError):
            payload = json.dumps({"ok": False, "error": "Invalid response data",
                                  "id": resp["id"], "ms": resp["ms"]}).encode("ascii")
        PROTO.buffer.write(payload + b"\n")
        PROTO.flush()


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass  # The window closed during a render.
