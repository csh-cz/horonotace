#!/bin/bash
# Xcode signs the outer app after this phase. Never modify the source runtime.
set -euo pipefail
cd "${SRCROOT:?run from Xcode}"
if [[ ! -x build/python/bin/python3.12 ]]; then
    echo "error: run app/macos/scripts/prepare-python.sh first" >&2
    exit 1
fi
destination=${SCRIPT_OUTPUT_FILE_0:?missing notation output}
runtime=${SCRIPT_OUTPUT_FILE_1:?missing runtime output}
mkdir -p "$runtime" "$destination"
rsync -a --delete --checksum build/python/ "$runtime/"
# Also handle runtimes cached before relocation and permission cleanup.
build/python/bin/python3.12 -IB scripts/relocate-python.py "$runtime"
chmod -R a+rX,go-w "$runtime"

# Stage only current files. Removed modules and their bytecode must disappear too.
root=$(mktemp -d "$DERIVED_FILE_DIR/notation.XXXXXXXX")
trap 'rm -rf "$root"' EXIT
mkdir -p "$root"/{core,schema,tools,examples}
cp ../../examples/*.yaml "$root/examples/"
cp core/*.py "$root/core/"
cp ../../schema/horonotace{,.en}.schema.json "$root/schema/"
for tool in render_svg render_front render_dial render_prehled styly i18n symboly terse notation yaml_merge yaml_source gear_counts periody vypocty api; do
    cp "../../tools/$tool.py" "$root/tools/"
done
cp ../../spec/slovnik-typu.md "$root/"
cp ../../NOTICE ../../LICENSES/{EUPL-1.2,CC-BY-4.0}.txt "$root/"
git rev-parse --short HEAD > "$root/revision.txt" 2>/dev/null || echo unknown > "$root/revision.txt"
build/python/bin/python3.12 -IB -m compileall -q -s "$root" --invalidation-mode checked-hash "$root"
rsync -a --delete --checksum "$root/" "$destination/"
chmod -R a+rX,go-w "$destination"

identity="${EXPANDED_CODE_SIGN_IDENTITY:--}"
options=(--force --sign "$identity" --options runtime)
find "$runtime" -type f \( -name '*.dylib' -o -name '*.so' \) -print0 |
    xargs -0 codesign "${options[@]}"
if [[ "$identity" == "-" ]]; then
    options+=(--entitlements scripts/python-adhoc.entitlements)
fi
codesign "${options[@]}" "$runtime/bin/python3.12"
"$runtime/bin/python3.12" -IB -c 'import jsonschema, rpds, yaml, ruamel.yaml'
