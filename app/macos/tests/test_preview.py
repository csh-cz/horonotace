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


# Hold the first linear conversion until the host cancels it. After restart
# the marker allows the same request to finish without relying on timing.
LINEAR_HELPER = """
import json, sys, time
from pathlib import Path
marker = Path(__file__).parents[2] / 'converting'
print('{"ready":true}')
for request in sys.stdin:
    op = json.loads(request)["op"]
    if op == "terse" and not marker.exists():
        marker.touch()
        time.sleep(60)
    payload = {"render": {"svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"/>'},
               "validate": {"errors": []}, "terse": {"terse": "96/12"}}
    print(json.dumps({"ok": True, "ms": 0, **payload[op]}))
"""


def main():
    with tempfile.TemporaryDirectory() as tmp:
        fixtures = Path(tmp)
        for mode in ("start", "read", "write", "cancel", "linear"):
            directory = fixtures / mode
            core = directory / "horonotace/core"
            core.mkdir(parents=True)
            (directory / "python").symlink_to(RES / "python")
            (core / "horonotace_core.py").write_text(LINEAR_HELPER if mode == "linear" else HELPER)
        executable = fixtures / "PreviewTests"
        subprocess.run(["xcrun", "swiftc", "-parse-as-library", "Horonotace/PythonCore.swift",
                        "Horonotace/Preview.swift", "Horonotace/DiagramExport.swift",
                        "Horonotace/ClockDocument.swift", "tests/DocumentTests.swift",
                        "tests/PreviewTests.swift", "-o", executable],
                       check=True, cwd=APP, timeout=90)
        subprocess.run([executable, RES, fixtures], check=True, timeout=60)


if __name__ == "__main__":
    main()
