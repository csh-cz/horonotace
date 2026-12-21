"""Check the animated GLB, including full revolutions lost by endpoint-only tests."""
import json
import math
from pathlib import Path
import struct

# Signed local turns per day from Margotti's published train. Positive about
# local Z is anticlockwise on the dial. Blender exports local Z as glTF Y.
EXPECTED = {
    "vstup-astraria": 24, "h-stroj": 24, "h-cas": -1, "h-vlozena": 1,
    "h-predloha": -40 / 37, "h-mesic": 80 / 2183, "h-30d": -1 / 30,
    "h-slunce": 1 / 365, "h-pricna": -1 / 30, "h-sroub": 1 / 40, "h-drak": -1 / 7200,
}


def check():
    data = Path(__file__).with_name("cremona-torrazzo.glb").read_bytes()
    size, = struct.unpack_from("<I", data, 12)
    model = json.loads(data[20:20 + size])

    def samples(index, fmt):
        acc = model["accessors"][index]
        view = model["bufferViews"][acc["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        step = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, data, start + i * step) for i in range(acc["count"])]

    clip, = model["animations"]
    seen = set()
    for channel in clip["channels"]:
        node = model["nodes"][channel["target"]["node"]]
        name = node["name"]
        assert channel["target"]["path"] == "rotation" and name not in seen
        seen.add(name)
        rate = EXPECTED[name]
        assert math.isclose(node["extras"]["turns_per_day"], rate)
        sampler = clip["samplers"][channel["sampler"]]
        times = samples(sampler["input"], "<f")
        rotations = samples(sampler["output"], "<4f")
        assert times[0] == (0,) and times[-1] == (48,) and len(times) == len(rotations)
        assert sampler["interpolation"] == "LINEAR"
        last = 0
        for i, ((t,), (x, y, z, w)) in enumerate(zip(times, rotations)):
            assert i == 0 or 0 < (t - last) * abs(rate) / 48 < 0.5
            last = t
            angle = math.pi * rate * t / 48
            error = math.remainder(math.atan2(y, w) - angle, math.pi)
            assert max(abs(x), abs(z), abs(error)) < 0.00002, (name, t, error)
        print(f"{name:18s} {rate:+.9f} turns/day, {len(times)} samples")
    assert seen == EXPECTED.keys()


if __name__ == "__main__":
    check()
