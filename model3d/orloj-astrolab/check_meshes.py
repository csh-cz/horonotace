"""Re-import the GLB in a fresh Blender process and sample one pitch per mesh."""
import math
from pathlib import Path

import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

SAMPLES = 24


def tree(gear, fraction):
    # Blender's importer has converted the glTF Y axes back to local Z.
    angle = math.tau * fraction / gear["teeth"]
    transform = Matrix.Translation(gear.matrix_world.translation) @ Matrix.Rotation(angle, 4, "Z")
    return BVHTree.FromPolygons([transform @ v.co for v in gear.data.vertices],
                                [p.vertices[:] for p in gear.data.polygons], all_triangles=True)


def check():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(__file__).with_name("orloj-astrolab.glb")), merge_vertices=True)
    for a, b in (("p-slunce", "kolo-slunce"), ("p-hvezd", "kolo-hvezd"),
                 ("p-mesic", "kolo-mesic"), ("kolo-mesic", "kolo-faze")):
        driver, wheel = bpy.data.objects[a], bpy.data.objects[b]
        u, v = driver.matrix_world.translation, wheel.matrix_world.translation
        assert u.z == v.z and u.y == v.y
        assert abs(v.x - u.x - (driver["pitch_mm"] + wheel["pitch_mm"])/2000) < 1e-6
        for i in range(SAMPLES):
            clash = tree(driver, i/SAMPLES).overlap(tree(wheel, -i/SAMPLES))
            assert not clash, (a, b, i, len(clash))
        print(f"PASS: {a} and {b}, no tooth intersections in {SAMPLES} samples per pitch")


if __name__ == "__main__":
    check()
