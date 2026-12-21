"""Reimport both Italian trains and sample tooth clearance in the carrier frame."""
import math
from pathlib import Path

import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

TRAIN = {
    "cremona-torrazzo": [
        ("p-stroj", "kolo-zeme"), ("kolo-hnaci", "kolo-vlozene"),
        ("kolo-vlozene", "kolo-mesic-37"), ("p-mesic", "kolo-mesic"),
        ("p-vlozeny", "kolo-30d"), ("p-slunce", "kolo-slunce"),
        ("p-drak-a", "p-drak-b"), ("p-drak-18", "kolo-drak-24"),
        ("sroub-drak", "kolo-drak"),
    ],
    "clusone-fanzago": [
        ("p-cas", "kolo-32"), ("p-19", "kolo-slunce"), ("p-19", "kolo-mesic"),
        ("p-20", "kolo-40", "h-slunce"), ("p-15", "kolo-36", "h-slunce"),
        ("p-26", "kolo-67", "h-slunce"), ("kolo-f", "kolo-g", "h-mesic"),
    ]
}
SAMPLES = 24


def tree(gear, pitches):
    transform = gear.matrix_world @ Matrix.Rotation(math.tau * pitches / gear["zuby"], 4, "Z")
    return BVHTree.FromPolygons(
        [transform @ v.co for v in gear.data.vertices],
        [p.vertices[:] for p in gear.data.polygons],
        all_triangles=True,
    )


def rate(gear, carrier):
    axis = gear.parent
    value = axis["turns_per_day"]
    if carrier and axis.name in ("h-slunce", "h-mesic", "h-zverokruh"):
        value -= bpy.data.objects[carrier[0]]["turns_per_day"]
    return value * gear["zuby"]


failed = []
for name, pairs in TRAIN.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    file = Path(__file__).parent / name / (name + ".glb")
    bpy.ops.import_scene.gltf(filepath=str(file), merge_vertices=True)
    bpy.context.scene.frame_set(0)
    for driver, follower, *carrier in pairs:
        a, b = bpy.data.objects[driver], bpy.data.objects[follower]
        rate_a, rate_b = rate(a, carrier), rate(b, carrier)
        # The two perpendicular axes of the Dragon drive share the same local sign.
        expected = rate_b if driver == "p-drak-a" else -rate_b
        assert rate_a != 0 and math.isclose(rate_a, expected), (driver, rate_a, rate_b)
        clashes = []
        for i in range(SAMPLES):
            step = i / SAMPLES
            if tree(a, step).overlap(tree(b, step * rate_b / rate_a)):
                clashes.append(i)
        print(driver, follower, len(clashes), "collisions in", SAMPLES, "samples", flush=True)
        if clashes:
            failed.append((driver, follower, clashes))
assert not failed, failed
