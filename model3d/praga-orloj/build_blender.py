"""Build the Prague astronomical train. XY is the dial, +Z points towards the square."""

import json
from math import acos, atan2, cos, pi, radians, sin, sqrt, tan
from pathlib import Path
import sys

import bpy
from mathutils import Matrix
from bpy_extras.anim_utils import action_get_channelbag_for_slot

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from parts import Geo, S, TAU, collection, empty, material, obj, planar_uv, reset, shift, spike

data = json.loads((HERE / "build/train.json").read_text())
scene = reset()
coll = collection("Prague")
gold = material("Gilding", (0.96, 0.57, 0.13), 0.7, 0.27)
iron = material("Wrought iron", (0.10, 0.13, 0.16), 0.65, 0.39)
steel = material("Steel", (0.39, 0.45, 0.5), 0.72, 0.29)
brass = material("Bronze", (0.6, 0.30, 0.087), 0.63, 0.34)
black = material("Black enamel", (0.009, 0.014, 0.024), 0.35, 0.39)
silver = material("Silver", (0.87, 0.90, 0.96), 0.52, 0.26)
tints = {
    "sun": gold,
    "moon": material("Verdigris", (0.085, 0.48, 0.46), 0.61, 0.32),
    "zodiac": material("Blue steel", (0.22, 0.32, 0.61), 0.59, 0.32),
    "release": steel,
}
# Illustrative locations in mm; the correction spindle is below the drive.
centres = {
    "drive": -611.5,
    "sleeve": -611.5,
    "idler": -870.5,
    "sun": 0,
    "moon": 0,
    "zodiac": 0,
    "crown": -224,
    "intermediate": 91,
    "fly": 424,
}
bores = {
    "drive": 13,
    "sleeve": 19,
    "idler": 14,
    "zodiac": 16,
    "sun": 28,
    "moon": 41,
    "crown": 10,
    "intermediate": 12,
    "fly": 11,
}
axes = {name: empty(name, coll, Matrix.Translation((0, y * S, 0))) for name, y in centres.items()}


def polar(r, a):
    return r * cos(a), r * sin(a)


def move(x, y, z):
    return Matrix.Translation((x * S, y * S, z * S))


def part(name, g, mat, group, branch="", parent=None, local=None):
    o = obj(name, g, mat, coll, parent, local)
    o["section"], o["branch"] = group, branch
    return o


def gear(n, r, inside, half, phase):
    # Faceted flanks instead of modern involutes. The three large blanks have
    # identical outside and root diameters despite different tooth pitches.
    tip, root = (580, 568) if n >= 365 else (r + min(4, r * 1.6 / n), r - min(7, r * 2.7 / n))
    if n == 24:
        tip, root = 41.5, 30
    path = [
        (phase + (i + a) * TAU / n, h)
        for i in range(n)
        for a, h in [(-0.39, root), (-0.055, tip), (0.055, tip), (0.39, root)]
    ]
    vertices = [
        (*polar(h if outer else inside, a), z)
        for z in (-half, half)
        for outer in (True, False)
        for a, h in path
    ]
    m = len(path)
    faces = [
        (a + i, a + (i + 1) % m, b + (i + 1) % m, b + i)
        for i in range(m)
        for a, b in [(0, 2 * m), (2 * m, 3 * m), (3 * m, m), (m, 0)]
    ]
    return Geo().add(vertices, faces)


def wheel(axis, n, r, z, phase, branch):
    name = axis + str(n) + (branch.title() if n == 24 else "")
    bore = bores[axis]
    section = "release" if branch == "release" else "train"
    if n in (7, 12):
        body = Geo()
        for h in [-22, 17]:
            body.cyl(r + 5, h, h + 5, 48, bore=bore)
        for i in range(n):
            body.cyl(3.2, -17, 17, 16, at=polar(r, phase + i * TAU / n))
    else:
        inner = 537 if n >= 365 else r - 18 if n > 28 else bore
        body = gear(n, r, inner, 9 if n > 28 else 13, phase)
    o = part(name, body, tints[branch], section, branch, axes[axis], shift(z))
    o["teeth"] = n
    if branch == "moon" and 24 < n < 379:
        o["stage"] = 1 if n in (157, 26) else 2
    hub, trim = Geo(), Geo()
    radius = bore + 17 if n > 28 else bore + 7
    hub.cyl(radius, -16, 16, 48, bore=bore)
    for sign in (-1, 1):
        trim.cyl(radius - 3, sign * 17 - 1, sign * 17 + 1, 48, bore=bore)
    if n > 28:
        count = 4 if n >= 365 else 6
        for i in range(count):
            angle = i * TAU / count + (0 if axis == "zodiac" else (n % 11) * 0.19)
            hub.box(polar(bore + 4, angle), polar(inner + 2, angle), 19 if n >= 365 else 13, -6, 6)
            if n >= 365:
                # The forked ends of the forged crosses support the narrow rim.
                def arc(t):
                    x, y = 527 - 104 * cos(t), 115 * sin(t)
                    return x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)

                for j in range(-14, 14):
                    hub.box(arc(j * pi / 28), arc((j + 1) * pi / 28), 12, -5, 5)
                for t in [-0.212, 0.212]:
                    trim.cyl(7, -11, 11, 16, at=polar(549, angle + t))
            trim.cyl(6, -11, 11, 16, at=polar(inner + 7, angle))
        for sign in (-1, 1):
            trim.cyl(inner + 4, 9 * sign - 0.7, 9 * sign + 0.7, 240, bore=inner + 1)
    if axis == "zodiac":
        weight = Geo().block(-72, 72, -525, -465, -30, 30)
        part("balance", weight, iron, section, branch, o)
        for x in (-52, 52):
            trim.cyl(10, -33, 33, 8, at=(x, -493))
    trim.cyl(3, -19, 19, 16, at=(0, bore + 3.5))
    part(name + "Web", hub, tints[branch] if n >= 365 else iron, section, branch, o)
    part(name + "Details", trim, brass if branch == "sun" else gold, section, branch, o)


def mechanism():
    for src, a, dst, b, z, role in data["pairs"]:
        d = centres[dst] - centres[src]
        ra = 37.5 if a == 24 else abs(d) * a / (a + b)
        facing = pi / 2 if d > 0 else -pi / 2
        wheel(src, a, ra, z, facing, role)
        wheel(dst, b, abs(d) - ra, z, facing + pi + pi / b, role)
    for key, start, end, hole in [
        ("zodiac", -1330, 257, None),
        ("sun", -1140, 187, 18),
        ("moon", -990, 95, 31),
        ("drive", -1630, -882, None),
        ("sleeve", -1064, -950, 14),
        ("idler", -1220, -1020, 8),
        ("crown", -1730, -1535, None),
        ("intermediate", -1830, -1635, None),
        ("fly", -2008, -1740, None),
    ]:
        role = "moon" if key in ("idler", "sleeve") else key
        section = "release" if key in ("crown", "intermediate", "fly") else "train"
        part(
            key + "Shaft",
            Geo().cyl(bores[key], start, end, 64, bore=hole),
            tints.get(role, steel),
            section,
            role,
            axes[key],
        )
    part(
        "fixedStud", Geo().cyl(7, -1235, -1000), steel, "train", "moon", None, move(0, centres["idler"], 0)
    )
    barrel = Geo().cyl(102, -1510, -1350, 96, bore=13)
    for h in (-1510, -1360):
        barrel.cyl(119, h, h + 10, 96, bore=13)
    for i in range(12):
        barrel.cyl(105, -1497 + i * 11, -1491 + i * 11, 96, bore=101)
    part("drum", barrel, brass, "release", "drive", axes["drive"])
    wings = Geo().cyl(25, -1940, -1880, bore=11)
    for i in range(4):
        a = i * pi / 2
        wings.box((0, 0), polar(174, a), 12, -1918, -1902)
        wings.box(polar(112, a), polar(245, a), 5, -1950, -1870)
    part("governor", wings, brass, "release", "release", axes["fly"])
    cage, rivets = Geo(), Geo()
    for x in (-647, 647):
        for z in (-1320, -905, -1610, -1710, -1810):
            cage.block(x - 14, x + 14, -947, 710, z - 13, z + 13)
        for z in (-2010, -810):
            cage.block(x - 23, x + 23, -1010, 774, z - 20, z + 20)
            for y in (-948, 710):
                cage.block(x - 34, x + 34, y - 35, y + 35, z - 31, z + 31)
                rivets.cyl(14, z - 40, z + 40, 8, at=(x, y))
                if x < 0:
                    cage.block(-645, 645, y - 22, y + 22, z - 19, z + 19)
                if z == -810:
                    cage.block(x - 19, x + 19, y - 22, y + 22, -2010, -810)
    # Bearing rails and collars. Their placement is schematic.
    for y, z, r in [
        (0, -810, 46),
        (0, -1320, 19),
        (-611.5, -905, 16),
        (-611.5, -1610, 16),
        (-224, -1710, 12),
        (91, -1810, 14),
        (424, -1985, 13),
    ]:
        for sign in (-1, 1):
            cage.box((sign * 647, y), (sign * (r + 4), y), 34, z - 12, z + 12)
        rivets.cyl(r + 16, z - 18, z + 18, 48, bore=r)
    part("frame", cage, iron, "frame")
    part("keys", rivets, brass, "frame")


offset = data["eccentricity"]
track = data["track"]
angles = {"sun": radians(120), "moon": radians(14), "zodiac": -35 * TAU / 365}
sliders = {}


def dial():
    for name, r, bore, y, z, axis in [
        ("sky", 1300, 48, 0, 0, None),
        ("hours", 1500, 1302, 0, 4, "sunset"),
        ("ecliptic", 900, 752, offset, 246, "zodiac"),
    ]:
        mat = material(name, (1, 1, 1), 0.18, 0.54, str(HERE / "build" / (name + ".png")))
        parent = axes.get(axis)
        role = "zodiac" if axis == "zodiac" else ""
        plate = part(name, Geo().cyl(r, -17, 0, 384, bore=bore), mat, "dial", role, parent, move(0, y, z))
        planar_uv(plate, r)
        if name == "sky":
            part("backplate", Geo().cyl(1300, -21, -17, 256, bore=48), iron, "dial")
        edge = Geo()
        for radius in (r - 4, bore + 4):
            edge.lathe(
                [(radius - 4, -16), (radius + 4, -16), (radius + 4, 2), (radius, 5), (radius - 4, 2)], 384
            )
        for i in range(72):
            edge.cyl(3.6, 1, 6, 8, at=polar(r - 6, i * TAU / 72))
        part(name + "Edge", edge, gold, "dial", role, plate)
    # Equinox bar, solstice bar, and a star at the vernal equinox.
    cross = Geo().cyl(76, 225, 250, 64, bore=16)
    cross.box((0, offset - 760), (0, offset + 760), 17, 233, 244)
    cross.box((-708, 0), (708, 0), 17, 233, 244)
    cross.box((680, 0), (1140, 0), 16, 250, 258)
    for i in range(8):
        spike(cross, (1110, 0), i * pi / 4, 0, 82 if i % 2 == 0 else 47, 14, 257, 269)
    part("equinox", cross, gold, "dial", "zodiac", axes["zodiac"])
    earth = Geo().cyl(158, 254, 265, 96)
    part("earth", earth, material("Ocean", (0.04, 0.22, 0.33), 0.4, 0.33), "dial")
    net = Geo().cyl(162, 262, 270, 120, bore=153)
    for i in [-2, -1, 0, 1, 2]:
        y = 52 * i
        w = sqrt(155**2 - y * y)
        net.box((-w, y), (w, y), 4, 265, 268)
        for j in range(24):

            def point(t):
                return i * 53 * sin(t), 155 * cos(t)

            net.box(point(j * pi / 24), point((j + 1) * pi / 24), 4, 265, 268)
    net.cyl(22, 265, 280, 48)
    part("grid", net, gold, "dial")
    for role, z, length in [("sun", 177, 1320), ("moon", 82, track + offset)]:
        arm = Geo().cyl(58, -11, 11, 48, bore=bores[role])
        arm.box((44, 0), (length, 0), 21, -7, 7)
        if role == "sun":
            arm.block(1260, 1325, -44, 44, -10, 10)
            arm.box((1315, 26), (1459, 26), 20, -9, 10)
            arm.box((1296, -18), (1347, -51), 19, -8, 8)
            for i in range(3):
                arm.box((1310, 5 - 16 * i), (1360 - 7 * i, 5 - 16 * i), 14, -8, 8)
        pointer = part(
            role + "Hand",
            arm,
            gold if role == "sun" else steel,
            "dial",
            role,
            axes[role],
            shift(z, angles[role]),
        )
        pointer["zero"] = angles[role]
        slider = sliders[role] = empty(role + "Slide", coll, Matrix.Identity(4))
        slider.parent = pointer
    rays = Geo().cyl(57, 4, 22, 64)
    for i in range(24):
        spike(rays, (0, 0), i * pi / 12, 49, 116 if i % 2 == 0 else 88, 9, 10, 19)
    rays.lathe([(0, 23), (56, 22), (49, 31), (33, 39), (12, 44), (0, 45)], 64)
    part("sunburst", rays, gold, "dial", "sun", sliders["sun"])
    globe = axes["globe"] = empty("globe", coll, Matrix.Identity(4))
    globe.parent = sliders["moon"]
    for sign, mat in [(1, silver), (-1, black)]:
        profile = [(65 * cos(i * pi / 40), sign * 65 * sin(i * pi / 40)) for i in range(21)]
        profile += [(0, 0)]
        part(
            "moonLight" if sign == 1 else "moonShadow", Geo().lathe(profile, 64), mat, "dial", "moon", globe
        )


def animate():
    # An hour over 48 s, 24 samples per turn of the fastest wheel.
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0, 1440
    speeds = data["rates"]
    initial = dict(angles)
    initial["globe"] = angles["moon"] - angles["sun"] + pi
    for name, rate in speeds.items():
        axis = axes[name]
        axis["turns_per_day"] = rate
        base = axis["initial"] = initial[name] if name in ("globe", "zodiac") else 0
        component = 0 if name == "globe" else 2
        for frame in (0, scene.frame_end):
            axis.rotation_euler[component] = base + TAU * rate * frame / (24 * scene.frame_end)
            axis.keyframe_insert("rotation_euler", index=component, frame=frame)
        ad = axis.animation_data
        for k in action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves[0].keyframe_points:
            k.interpolation = "LINEAR"
    sunset = axes["sunset"]
    for key in ("eccentricity", "track", "equator", "latitude", "inset"):
        sunset[key] = data[key]
    for frame in range(0, scene.frame_end + 1, 60):
        day = frame / (24 * scene.frame_end)
        for role, slider in sliders.items():
            a = angles[role] - angles["zodiac"] + TAU * (speeds[role] - speeds["zodiac"]) * day
            p = offset * sin(a)
            radius = p + sqrt(track**2 - offset**2 + p**2)
            slider.location.x = (radius - data["inset"]) * S
            slider.keyframe_insert("location", index=0, frame=frame)
            if role == "sun":
                dec = 2 * atan2(radius, data["equator"]) - pi / 2
                sunset.rotation_euler.z = pi / 2 - acos(-tan(data["latitude"]) * tan(dec))
                sunset.keyframe_insert("rotation_euler", index=2, frame=frame)
    scene.frame_set(0)


axes["sunset"] = empty("sunset", coll, Matrix.Identity(4))
mechanism()
dial()
animate()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "build/praga-orloj.blend"))
bpy.ops.export_scene.gltf(
    filepath=str(HERE / "praga-orloj.glb"),
    export_format="GLB",
    export_animation_mode="SCENE",
    export_anim_scene_split_object=False,
    export_frame_range=True,
    export_force_sampling=True,
    export_extras=True,
)
