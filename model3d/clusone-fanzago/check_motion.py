# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Check the animated GLB against the rates that follow from the tooth counts.

The expected turns are computed here from the documented teeth alone, not read from
tools/periody.py, so the two derivations check each other. Positive about local Z is
anticlockwise on the dial; Blender exports local Z as glTF Y. The rate of an arbor
carried by an arm is relative to that arm.
"""
from fractions import Fraction as F
import json
import math
from pathlib import Path
import struct

TIME = F(12)                      # the time arbor turns once in two hours, anticlockwise
A32 = -TIME * F(8, 32)            # pinion 8 -> wheel 32
SUN = -A32 * F(19, 57)            # conical pinion 19 -> Sun wheel 57: once a day
MOON = -A32 * F(19, 59)           # the same pinion -> Moon wheel 59
ARM_A = -(MOON - SUN) * F(20, 40)   # on the Sun wheel: pinion 20 of the Moon arbor -> wheel 40
ARM_B = -ARM_A * F(15, 36)        # pinion 15 -> wheel 36
ZODIAC = SUN - ARM_B * F(26, 67)  # pinion 26 -> wheel 67 of the zodiac disc
PHASE = -(SUN - MOON) * F(40, 40)   # on the Moon disc: wheel F of the Sun tube -> wheel G
EXPECTED = {"h-cas": TIME, "h-32": A32, "h-slunce": SUN, "h-mesic": MOON, "h-zverokruh": ZODIAC,
            "h-a": ARM_A, "h-b": ARM_B, "h-faze": PHASE}


def check():
    assert SUN == 1 and MOON == F(57, 59) and ZODIAC == F(23783, 23718)
    data = Path(__file__).with_name("clusone-fanzago.glb").read_bytes()
    size, = struct.unpack_from("<I", data, 12)
    model = json.loads(data[20:20 + size])

    def samples(index, fmt):
        acc = model["accessors"][index]
        view = model["bufferViews"][acc["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        step = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, data, start + i * step) for i in range(acc["count"])]

    parent = {c: i for i, n in enumerate(model["nodes"]) for c in n.get("children", [])}

    def carrier(index):
        """Name of the nearest animated ancestor, if any."""
        while index in parent:
            index = parent[index]
            if model["nodes"][index]["name"] in EXPECTED:
                return model["nodes"][index]["name"]
        return None

    clip, = model["animations"]
    seen = set()
    for channel in clip["channels"]:
        index = channel["target"]["node"]
        node = model["nodes"][index]
        name = node["name"]
        assert channel["target"]["path"] == "rotation" and name not in seen
        seen.add(name)
        rate = float(EXPECTED[name])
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
        print(f"{name:12s} {rate:+.9f} turns/day, {len(times)} samples, carried by {carrier(index) or '-'}")
    assert seen == EXPECTED.keys()
    assert {n: carrier(i) for i, n in ((i, n["name"]) for i, n in enumerate(model["nodes"])) if n in EXPECTED} == {
        "h-cas": None, "h-32": None, "h-slunce": None, "h-mesic": None, "h-zverokruh": None,
        "h-a": "h-slunce", "h-b": "h-slunce", "h-faze": "h-mesic"}


if __name__ == "__main__":
    check()
