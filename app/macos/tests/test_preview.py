"""Exercise the production Swift actor and WebKit view in a logged-in macOS session."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_bundle import APP, RES

# The first process stalls. A replacement using the very same pipes would never reply.
HELPER = """
import sys, time
from pathlib import Path

root = Path(__file__).parents[2]
marker = root / 'started'
if marker.exists():
    print('{"ready":true}')
    for line in sys.stdin:
        print('{"ok":true,"ms":0}')
else:
    if root.name != 'start':
        print('{"ready":true}')
    if root.name in ('read', 'cancel'):
        sys.stdin.readline()
        print('{"partial":', end='')
    marker.touch()
    time.sleep(60)
"""


# Stall or fail the first conversion. The marker lets a retry complete,
# even if the helper was restarted after cancellation.
LINEAR_HELPER = """
import json, sys, time
from pathlib import Path
marker = Path(__file__).parents[2] / 'converting'
print('{"ready":true}')
for request in sys.stdin:
    op = json.loads(request)["op"]
    if op == "terse" and not marker.exists():
        marker.touch()
        if marker.parent.name == "linear-error":
            print(json.dumps({"ok": False, "ms": 0, "error": "conversion failed"}))
            continue
        time.sleep(60)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
           '<circle cx="5" cy="5" r="3"/></svg>')
    payload = {"render": {"svg": svg},
               "validate": {"errors": []}, "terse": {"terse": "96/12"}}
    print(json.dumps({"ok": True, "ms": 0, **payload[op]}))
"""


def main():
    with tempfile.TemporaryDirectory() as tmp:
        fixtures = Path(tmp)
        for mode in ("start", "read", "write", "cancel", "linear", "linear-error"):
            directory = fixtures / mode
            core = directory / "horonotace/core"
            core.mkdir(parents=True)
            (directory / "python").symlink_to(RES / "python")
            (core / "horonotace_core.py").write_text(LINEAR_HELPER if mode.startswith("linear") else HELPER)
        executable = fixtures / "PreviewTests"
        subprocess.run(["xcrun", "swiftc", "-parse-as-library", "Horonotace/PythonCore.swift",
                        "Horonotace/Preview.swift", "Horonotace/DiagramExport.swift",
                        "Horonotace/ClockDocument.swift", "tests/DocumentTests.swift",
                        "tests/PreviewTests.swift", "-o", executable],
                       check=True, cwd=APP, timeout=90)
        subprocess.run([executable, RES, fixtures], check=True, timeout=60)


if __name__ == "__main__":
    main()
