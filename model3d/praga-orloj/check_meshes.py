"""Re-import the GLB in a fresh Blender process and sample one pitch per mesh."""

import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SAMPLES = 24


def tree(gear, fraction):
    # Blender's importer has converted the glTF Y axes back to local Z.
    angle = math.tau * fraction / gear["teeth"]
    transform = gear.matrix_world @ Matrix.Rotation(angle, 4, "Z")
    return BVHTree.FromPolygons(
        [transform @ v.co for v in gear.data.vertices],
        [p.vertices[:] for p in gear.data.polygons],
        all_triangles=True,
    )


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(__file__).with_name("praga-orloj.glb")), merge_vertices=True)
bpy.context.scene.frame_set(0)
objects = bpy.data.objects
# The Earth belongs to the sky texture. No fixed disc should cover the arbors.
assert "earth" not in objects and "grid" not in objects
assert objects["sky"].parent is None
front = max((objects["sky"].matrix_world @ v.co).z for v in objects["sky"].data.vertices)
for name in ("sunHand", "moonHand", "equinox"):
    obj = objects[name]
    assert min((obj.matrix_world @ v.co).z for v in obj.data.vertices) > front, name
print("PASS: fixed dial behind both hands and the zodiac cross")
gears = [o for o in objects if "teeth" in o]
assert len(gears) == 16
assert math.isclose(objects["fly"]["turns_per_day"], -1440)
assert math.isclose(objects["sun"]["turns_per_day"], -1)
assert abs(1 / (objects["moon"]["turns_per_day"] - objects["zodiac"]["turns_per_day"]) - 27.321685) < 1e-6
assert abs(1 / objects["globe"]["turns_per_day"] - 29.498868) < 1e-6
failed = []
for first, second, branch in [
    ("drive", "zodiac", "zodiac"),
    ("drive", "sun", "sun"),
    ("drive", "idler", "moon"),
    ("idler", "sleeve", "moon"),
    ("sleeve", "moon", "moon"),
    ("drive", "crown", "release"),
    ("crown", "intermediate", "release"),
    ("intermediate", "fly", "release"),
]:
    matches = [
        (u, v)
        for u in gears
        for v in gears
        if u.parent.name == first
        and v.parent.name == second
        and u["branch"] == v["branch"] == branch
        and u.matrix_world.translation.z == v.matrix_world.translation.z
    ]
    ((a, b),) = matches
    assert math.isclose(a.parent["turns_per_day"] * a["teeth"], -b.parent["turns_per_day"] * b["teeth"])
    for i in range(SAMPLES):
        clash = tree(a, i / SAMPLES).overlap(tree(b, -i / SAMPLES))
        if clash:
            failed.append((a.name, b.name, i, len(clash)))
            break
    else:
        print(f"PASS {first} → {second}, {SAMPLES} samples per pitch")
assert not failed, failed

# Read actual animation samples, independently of the browser's motion code.
scene = bpy.context.scene
for seconds in [0.2, 9.6, 48]:
    frame = seconds * scene.render.fps / scene.render.fps_base
    scene.frame_set(int(frame), subframe=frame - int(frame))
    for axis in objects:
        if "turns_per_day" not in axis:
            continue
        angle = axis["initial"] + math.tau * axis["turns_per_day"] * seconds / (48 * 24)
        direction = Vector((0, 1, 0) if axis.name == "globe" else (1, 0, 0))
        wanted = Matrix.Rotation(angle, 3, "X" if axis.name == "globe" else "Z") @ direction
        actual = axis.matrix_local.to_3x3() @ direction
        assert (actual - wanted).length < 0.001, (axis.name, seconds, actual, wanted)
print("PASS: GLB motion, including fly and lunar globe")
