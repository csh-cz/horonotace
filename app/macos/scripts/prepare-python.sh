#!/bin/bash
# Prepare a relocatable Apple silicon runtime outside the Xcode build.
set -euo pipefail
cd "$(dirname "$0")/.."
UV=${UV:-uv}
version=3.12.11
"$UV" python install "$version"
exe=$("$UV" python find --python-preference only-managed "$version")
src=$(cd "$(dirname "$exe")/.." && pwd -P)
mkdir -p build
out=$(mktemp -d build/python.XXXXXXXX)
trap 'rm -rf "$out"' EXIT
lib=lib/python3.12
mkdir -p "$out/bin" "$out/$lib/site-packages"
cp "$src/bin/python3.12" "$out/bin/"
cp "$src/lib/libpython3.12.dylib" "$out/lib/"
rsync -a --exclude '__pycache__' --exclude 'site-packages/' --exclude 'config-*-darwin/' \
    --exclude 'test/' --exclude 'tests/' --exclude 'idlelib/' --exclude 'tkinter/' \
    --exclude 'turtledemo/' --exclude 'turtle.py' --exclude 'ensurepip/' --exclude 'lib2to3/' \
    --exclude 'pydoc_data/' --exclude 'venv/' --exclude 'EXTERNALLY-MANAGED' \
    --exclude 'lib-dynload/_tkinter*' --exclude 'lib-dynload/_test*' \
    --exclude 'lib-dynload/_ctypes_test*' --exclude 'lib-dynload/xxlimited*' \
    "$src/$lib/" "$out/$lib/"
"$UV" pip install --python "$out/bin/python3.12" --target "$out/$lib/site-packages" \
    --only-binary :all: --link-mode copy -r requirements.txt
# Use the original interpreter while changing the staged library's install name.
"$exe" -IB scripts/relocate-python.py "$out"
# Compile once, with relative filenames. The signed bundle is read-only at runtime.
"$out/bin/python3.12" -IB -m compileall -q -s "$out" --invalidation-mode checked-hash "$out/$lib"
"$out/bin/python3.12" -IB -c 'import platform, rpds, yaml, ruamel.yaml, jsonschema
assert platform.machine() == "arm64" and platform.python_version() == "3.12.11"'
mkdir -p build/python
rsync -a --delete --checksum "$out/" build/python/
chmod -R a+rX,go-w build/python
du -sh build/python
