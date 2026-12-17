#!/bin/bash
# Xcode signs the outer app after this phase. Never modify the source runtime.
set -euo pipefail
cd "${SRCROOT:?run from Xcode}"
if [[ ! -x build/python/bin/python3.12 ]]; then
    echo "error: run app/macos/scripts/prepare-python.sh first" >&2
    exit 1
fi
resources="$TARGET_BUILD_DIR/$UNLOCALIZED_RESOURCES_FOLDER_PATH"
runtime="$resources/python"
root="$resources/horonotace"
mkdir -p "$runtime" "$root"
rsync -a --delete build/python/ "$runtime/"
rsync -a --delete --include='*.yaml' --exclude='*' ../../examples/ "$root/examples/"
mkdir -p "$root"/{core,schema,tools}
cp core/*.py "$root/core/"
cp ../../schema/horonotace.schema.json "$root/schema/"
for tool in render_svg render_front render_dial render_prehled styly i18n symboly terse; do
    cp "../../tools/$tool.py" "$root/tools/"
done
cp ../../NOTICE ../../LICENSES/{EUPL-1.2,CC-BY-4.0}.txt "$root/"
git rev-parse --short HEAD > "$root/revision.txt" || echo unknown > "$root/revision.txt"
build/python/bin/python3.12 -IB -m compileall -q -s "$root" --invalidation-mode checked-hash "$root"

identity="${EXPANDED_CODE_SIGN_IDENTITY:--}"
options=(--force --sign "$identity" --options runtime)
find "$runtime" -type f \( -name '*.dylib' -o -name '*.so' \) -print0 |
    xargs -0 codesign "${options[@]}"
if [[ "$identity" == "-" ]]; then
    options+=(--entitlements scripts/python-adhoc.entitlements)
fi
codesign "${options[@]}" "$runtime/bin/python3.12"
"$runtime/bin/python3.12" -IB -c 'import jsonschema, rpds, yaml, ruamel.yaml'
