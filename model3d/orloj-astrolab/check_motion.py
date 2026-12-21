"""Check the exported GLB, including the actual teeth and all animation samples."""
import json
import math
from pathlib import Path
import struct

from prepare import parameters

EXPECTED = {"h-pohon": 366/24, "h-slunce": -1, "h-hvezd": -366/365,
            "h-mesic": -366/379, "h-faze": 366/59}


def check():
    source = parameters()
    data = Path(__file__).with_name("orloj-astrolab.glb").read_bytes()
    assert data[:4] == b"glTF"
    size, = struct.unpack_from("<I", data, 12)
    model = json.loads(data[20:20+size])
    nodes = model["nodes"]
    by_name = {n["name"]: n for n in nodes}

    def samples(index, fmt):
        accessor = model["accessors"][index]
        view = model["bufferViews"][accessor["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        step = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, data, start + i*step) for i in range(accessor["count"])]

    clip, = model["animations"]
    animated = set()
    for channel in clip["channels"]:
        node = nodes[channel["target"]["node"]]
        name = node["name"]
        assert channel["target"]["path"] == "rotation" and name not in animated
        animated.add(name)
        rate = EXPECTED[name]
        assert math.isclose(node["extras"]["turns_per_day"], rate)
        x, y, z = node.get("translation", [0,0,0])
        assert math.dist((1000*x, -1000*z), source["arbors"][name]["xy"]) < .0001 and y == 0
        sampler = clip["samplers"][channel["sampler"]]
        times = samples(sampler["input"], "<f")
        rotations = samples(sampler["output"], "<4f")
        assert times[0] == (0,) and times[-1] == (48,) and len(times) == len(rotations)
        assert sampler["interpolation"] == "LINEAR"
        last = 0
        for i, ((t,), (x,y,z,w)) in enumerate(zip(times, rotations)):
            assert i == 0 or 0 < (t-last)*abs(rate)/48 < .5
            error = math.remainder(math.atan2(y,w) - math.pi*rate*t/48, math.pi)
            assert max(abs(x), abs(z), abs(error)) < .00002, (name, t, error)
            last = t
        print(f"{name}: {rate:+.9f} turns/day, {len(times)} samples")
    assert animated == EXPECTED.keys()
    levels = {}
    for key, gear in source["gears"].items():
        node = by_name[key]
        owner = by_name[gear["arbor"]]
        assert node in [nodes[i] for i in owner["children"]]
        x, depth, z = node.get("translation", [0,0,0])
        assert x == z == 0
        levels[key] = depth
        meta = node["extras"]
        assert meta["pair"] == gear["pair"] and meta["teeth"] == gear["teeth"]
        assert meta["pinion"] == (gear["arbor"] == "h-pohon")
        assert math.isclose(meta["pitch_mm"], gear["diameter"])
        # Each tooth has two outermost corners. Count unique angles on the
        # actual exported rim, including the phase relative to the line of centers.
        primitive, = model["meshes"][node["mesh"]]["primitives"]
        positions = samples(primitive["attributes"]["POSITION"], "<3f")
        tip = gear["diameter"] * (.5 + 1/gear["teeth"])
        corners = {(x,z) for x,_,z in positions if abs(math.hypot(x,z)*1000-tip) < .0001}
        assert len(corners) == 2*gear["teeth"], (key, len(corners))
        offset = .5 if "driver" in gear and gear["teeth"] % 2 == 0 else 0
        for x,z in corners:
            phase = math.atan2(-z,x)*gear["teeth"]/math.tau - offset
            assert 0 < abs(math.remainder(phase, 1)) < .24, (key, phase)
        print(f"{key}: {len(corners)//2} teeth at {depth*1000:.0f} mm")
    assert levels["p-slunce"] > levels["p-hvezd"] > levels["p-mesic"]
    for key, gear in source["gears"].items():
        if "driver" in gear:
            assert levels[key] == levels[gear["driver"]]


if __name__ == "__main__":
    check()
