"""Build the three independent coaxial wheels and their shared input in Blender."""
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from parts import Geo, S, TAU, collection, empty, material, obj, reset, shift, spike

# Illustrative depths in mm, in the order of the three pinions in elevation.
DEPTH = {"sun": 48, "zodiac": 0, "moon": -48, "phase": -48}
BORE = {"sun": 12, "zodiac": 8, "moon": 4}
HAND = {"sun": 66, "zodiac": 78, "moon": 90}


def polar(radius, angle):
    return radius * math.cos(angle), radius * math.sin(angle)


def rim(teeth, diameter, half, inside, driven):
    """Sample a 20 degree involute on both flanks, with a little running clearance."""
    pitch = diameter / 2
    module = diameter / teeth
    base = pitch * math.cos(math.radians(20))
    root, tip = pitch - 1.25 * module, pitch + module

    def involute(r):
        angle = math.acos(base / r)
        return math.tan(angle) - angle

    step = TAU / teeth
    # The driver presents a tooth to the right, the driven wheel a space to the left.
    offset = step / 2 if driven and teeth % 2 == 0 else 0
    start = max(root, base)
    flank = []
    for i in range(5):
        r = start + (tip - start) * i / 4
        flank.append((step * .242 + involute(pitch) - involute(r), r))
    if root < base:
        flank.insert(0, (flank[0][0], root))
    profile = [(-a, r) for a, r in flank] + flank[::-1]
    outline = [(offset + i * step + a, r) for i in range(teeth) for a, r in profile]
    verts = [(*polar(r if outer else inside, a), z)
             for z in (-half, half) for outer in (True, False) for a, r in outline]
    n = len(outline)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for a, b in ((0, 2*n), (2*n, 3*n), (3*n, n), (n, 0)):
            faces.append((a+i, a+j, b+j, b+i))
    return Geo().add(verts, faces)


def wheel_details(radius, bore, angle):
    """Turned mouldings, tapered spokes, inlaid lines, rivets and an index mark."""
    body, trim, steel = Geo(), Geo(), Geo()
    body.lathe([(bore,-5), (21,-5), (25,-3), (25,3), (21,5), (bore,5)])
    trim.lathe([(bore,5), (18,5), (17,6.4), (bore,6.4)])
    for r in (radius-16, radius-6):
        trim.lathe([(r,3), (r+1.6,3), (r+1.2,3.55), (r+.4,3.55)], 240)
    for i in range(6):
        a = angle + i * TAU / 6
        x, y = polar(1, a)
        points = [(d*x-w*y, d*y+w*x) for d,w in
                  [(21,-11), (40,-7), (radius-32,-4), (radius-17,-9),
                   (radius-17,9), (radius-32,4), (40,7), (21,11)]]
        body.add([(u,v,z) for z in (-2.5,2.5) for u,v in points],
                 [tuple(reversed(range(8))), tuple(range(8,16))] +
                 [(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)])
        trim.box(polar(30,a), polar(radius-24,a), 1.7, 2.5, 2.95)
        for r, h in ((radius-11, 3), (30, 2.5)):
            steel.cyl(3.2, h, h+1, 24, at=polar(r,a))
            trim.cyl(1.7, h+1, h+1.45, 16, at=polar(r,a))
    for i in range(60):
        a = angle + (i+.5)*TAU/60
        steel.box(polar(radius-(13 if i%5==0 else 10),a), polar(radius-7,a), 1, 3, 3.2)
    spike(trim, (0,0), angle, radius-23, radius-13, 4, 3.55, 4.1)
    return body, trim, steel


def build():
    scene = reset()
    params = json.loads((HERE / "build/params.json").read_text())
    coll = collection("Astrolabe")
    gold = material("Polished brass", (.94,.60,.21), .76, .23)
    steel = material("Blued steel", (.058,.09,.13), .7, .29)
    silver = material("Nickel", (.56,.64,.69), .77, .24)
    colors = {role: material(role, rgb, .64, .31) for role, rgb in {
        "sun": (.87,.42,.085), "zodiac": (.32,.25,.58),
        "moon": (.045,.47,.44), "phase": (.38,.45,.5)}.items()}
    axes = {}
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0, 1440
    for name, info in params["arbors"].items():
        x,y = info["xy"]
        axis = axes[name] = empty(name, coll, Matrix.Translation((x*S, y*S, 0)))
        axis["turns_per_day"] = rate = info["rate"]
        for frame, angle in ((0, 0), (scene.frame_end, TAU * rate)):
            axis.rotation_euler.z = angle
            axis.keyframe_insert("rotation_euler", index=2, frame=frame)
        ad = axis.animation_data
        for k in action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves[0].keyframe_points:
            k.interpolation = "LINEAR"
    scene.frame_set(0)
    drive = axes["h-pohon"]
    obj("drive", Geo().cyl(4.5,-66,66,48), silver, coll, drive)
    for name, gear in params["gears"].items():
        role = gear["pair"]
        axis = axes[gear["arbor"]]
        z, radius = DEPTH[role], gear["diameter"]/2
        pinion = axis == drive
        inside = 4.5 if pinion else (radius-18 if role!="phase" else 23)
        teeth = rim(gear["teeth"], gear["diameter"], 4 if pinion else 3, inside, not pinion)
        wheel = obj(name, teeth, colors[role], coll, axis, shift(z))
        wheel["pair"] = role
        wheel["teeth"] = gear["teeth"]
        wheel["pitch_mm"] = gear["diameter"]
        wheel["pinion"] = pinion
        if pinion:
            boss = Geo().cyl(8, 4, 7, 64, bore=4.5).cyl(8, -7, -4, 64, bore=4.5)
            obj(name+"-boss", boss, steel, coll, wheel)
            marker = Geo().cyl(7.5,7,7.6,48,bore=6.9).cyl(1,7,7.8,20,at=(0,5.8))
            marker.box((0,8.1), (0,10), 1.15, 4, 4.25)
            obj(name+"-index", marker, gold, coll, wheel)
        elif role == "phase":
            web = Geo().cyl(6,-6,6,bore=3).cyl(3,-12,12)
            for i in range(5):
                a = TAU*i/5
                web.box(polar(5,a), polar(23.5,a), 3, -2, 2)
            obj("phase-web", web, silver, coll, wheel)
        else:
            bore = BORE[role]
            angle = {"sun": .17, "zodiac": .54, "moon": .89}[role]
            body, trim, rivets = wheel_details(radius, bore, angle)
            obj(name+"-web", body, colors[role], coll, wheel)
            obj(name+"-inlay", trim, gold, coll, wheel)
            obj(name+"-rivets", rivets, steel, coll, wheel)
            # Each smaller tube runs through the larger ones, to a higher hand.
            h = HAND[role]-z
            obj(name+"-tube", Geo().cyl(bore,-7,h+2,64,bore=bore-3), silver, coll, wheel)
            a = {"sun": 1.06, "zodiac": 2.18, "moon": 4.95}[role]
            length = {"sun": 145, "zodiac": 128, "moon": 110}[role]
            pointer = Geo().cyl(bore+4,-2,2,64,bore=bore)
            pointer.box(polar(bore+2,a), polar(length-5,a), 4, -1.5,1.5)
            pointer.cyl(10,-1.5,1.5,48,at=polar(length,a))
            hand = obj(name+"-hand", pointer, colors[role], coll, wheel, shift(h))
            face = Geo().cyl(9,1.5,2,48,bore=7.6,at=polar(length,a))
            face.box(polar(bore+5,a), polar(length-11,a), 1,1.5,2)
            if role == "sun":
                face.cyl(4,1.5,2,36,at=polar(length,a))
                for i in range(12):
                    spike(face, polar(length,a), i*TAU/12, 4, 7, .88, 1.5, 2)
            elif role == "zodiac":
                for i in range(8):
                    spike(face, polar(length,a), i*TAU/8, 0, 7 if i%2==0 else 4.5, 1.4, 1.5, 2)
            else:
                face.cyl(5.5,1.5,2,48,at=polar(length,a))
                obj("lunar-shadow",Geo().cyl(5,2,2.2,48,at=polar(length+2,a)),colors[role],coll,hand)
            obj(name+"-badge",face,gold,coll,hand)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "build/orloj-astrolab.blend"))
    bpy.ops.export_scene.gltf(filepath=str(HERE / "orloj-astrolab.glb"), export_format="GLB",
                              export_animation_mode="SCENE", export_anim_scene_split_object=False,
                              export_frame_range=True, export_force_sampling=True, export_extras=True,
                              export_optimize_animation_size=False)


if __name__ == "__main__":
    build()
