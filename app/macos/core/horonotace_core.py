#!/usr/bin/env python3
"""Horonotace core: the helper process behind the macOS app.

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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# The protocol owns the real stdout; anything the tools print goes to stderr.
PROTO = sys.stdout
sys.stdout = sys.stderr

from model_yaml import ROOT  # noqa: E402
import api  # noqa: E402


def handle(req):
    op = req.get("op")
    text = req.get("text", "")
    if op == "render":
        regions = []
        svg = api.render(text, req.get("layer", "C"), req.get("lang", "cs"), req.get("styl", "web"),
                         regions=regions)
        # An invalid YAML ID may be a number. Keep diagnostics and the
        # drawing available even when it cannot identify a form row.
        return {"svg": svg, "regions": [r for r in regions if isinstance(r["id"], str)]}
    if op == "validate":
        issues, name = api.validate_text(text, req.get("lang", "en"))
        return {"errors": [f"{i['path']}: {i['message']}" for i in issues], "validator": name}
    if op == "convert":
        from yaml_source import convert_yaml
        return {"text": convert_yaml(text, req["target"])}
    if op == "terse":
        return {"terse": api.to_linear(text, lang=None)}
    if op in ("inspect", "edit"):
        from form import handle_form
        return handle_form(req)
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
