"""Start a new GUI process per sample. Missing, partial or failed runs are errors."""
import argparse
import json
import statistics
import subprocess
import time
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
LAYERS = {("vezni-pocitadlo", "C"), ("vezni-pocitadlo", "E")}
LAYERS.update((name, layer) for name in ("praga-orloj", "cech-1525") for layer in "CDE")


def measure(executable, output):
    # Both files are unique to this run. A killed run cannot reuse an old result.
    subprocess.run([executable, "--benchmark", output, str(time.time())], check=True, timeout=30)
    run = json.loads(output.read_text())
    with output.with_suffix(".json.png").open("rb") as snapshot:
        if snapshot.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Invalid WebKit snapshot")
    layers = {(item["example"], item["layer"]): item["ms"] for item in run["layers"]}
    if set(layers) != LAYERS or len(run["layers"]) != len(LAYERS):
        raise ValueError("Unexpected benchmark coverage")
    # Older builds only timed the surrounding HTML document.
    return {"start": run["decoded_ms"], "helper": run["ready_ms"],
            **{f"{name} {layer}": layers[name, layer] for name, layer in sorted(LAYERS)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--app", type=Path,
                        default=APP / "build/DerivedData/Build/Products/Release/Horonotace.app")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    output = APP / "build" / f"benchmark-{time.time_ns()}"
    output.mkdir(parents=True)
    print("Measurements and snapshots:", output, flush=True)
    runs = [measure(args.app.resolve() / "Contents/MacOS/Horonotace", output / f"{i}.json")
            for i in range(args.runs)]
    print(f"{'milliseconds':22}  median      min      max")
    for key in runs[0]:
        samples = [run[key] for run in runs]
        print(f"{key:22} {statistics.median(samples):7.2f} {min(samples):8.2f} {max(samples):8.2f}")


if __name__ == "__main__":
    main()
