# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Shared building blocks of the 3D models: mesh data, wheels and Blender scene helpers.

Used by the build_blender.py of each model (run inside Blender). Lengths are in millimetres
and are scaled to metres when a mesh is created. Every arbor is an empty whose local Z is the
axis of rotation; the wheel builders return a mesh centred on that axis.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

S = 0.001                       # mm -> m
TAU = 2 * math.pi

# ----------------------------------------------------------------------------- mesh data


class Geo:
    """Accumulates vertices and faces of one mesh (lengths in mm)."""

    def __init__(self):
        self.v, self.f = [], []

    def add(self, verts, faces):
        o = len(self.v)
        self.v += verts
        self.f += [tuple(i + o for i in face) for face in faces]
        return self

    def cyl(self, r, z0, z1, n=40, bore=None, at=(0.0, 0.0)):
        cx, cy = at
        ring = lambda rr, z: [(cx + rr * math.cos(TAU * i / n), cy + rr * math.sin(TAU * i / n), z) for i in range(n)]
        if bore:
            v = ring(r, z0) + ring(r, z1) + ring(bore, z0) + ring(bore, z1)
            f = []
            for i in range(n):
                j = (i + 1) % n
                f += [(i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j),
                      (j, i, 2 * n + i, 2 * n + j), (n + i, n + j, 3 * n + j, 3 * n + i)]
        else:
            v = ring(r, z0) + ring(r, z1)
            f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        return self.add(v, f)

    def box(self, p0, p1, w, z0, z1):
        """Bar from point p0 to p1 in the XY plane, width w, between z0 and z1."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * w / 2, dx / ln * w / 2
        q = [(p0[0] + nx, p0[1] + ny), (p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny)]
        v = [(x, y, z0) for x, y in q] + [(x, y, z1) for x, y in q]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return self.add(v, f)

    def block(self, x0, x1, y0, y1, z0, z1):
        """Axis-aligned block."""
        return self.box((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), abs(y1 - y0), z0, z1)

    def bar(self, p, q, w, t, up=(0.0, 1.0, 0.0)):
        """Flat bar between two points in space: w across (square to `up`), t along `up`."""
        a, b = Vector(p), Vector(q)
        d = (b - a).normalized()
        u = d.cross(Vector(up))
        if u.length < 1e-6:
            u = d.cross(Vector((1.0, 0.0, 0.0)))
        u.normalize()
        n = d.cross(u)
        c = [(w / 2, t / 2), (-w / 2, t / 2), (-w / 2, -t / 2), (w / 2, -t / 2)]
        v = [tuple(a + u * i + n * j) for i, j in c] + [tuple(b + u * i + n * j) for i, j in c]
        return self.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def rod(self, p, q, r, n=10):
        """Round rod between two points in space."""
        a, b = Vector(p), Vector(q)
        d = (b - a).normalized()
        u = d.cross(Vector((0.0, 0.0, 1.0)))
        if u.length < 1e-6:
            u = d.cross(Vector((1.0, 0.0, 0.0)))
        u.normalize()
        w = d.cross(u)
        ring = lambda c: [tuple(c + (u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)) * r) for i in range(n)]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        return self.add(ring(a) + ring(b), f)

    def ball(self, c, r, n=12):
        rows = n // 2
        v = [(c[0] + r * math.sin(math.pi * i / rows) * math.cos(TAU * j / n),
              c[1] + r * math.sin(math.pi * i / rows) * math.sin(TAU * j / n),
              c[2] + r * math.cos(math.pi * i / rows)) for i in range(rows + 1) for j in range(n)]
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
             for i in range(rows) for j in range(n)]
        return self.add(v, f)

    def frustum(self, r0, r1, z0, z1, n=4, at=(0.0, 0.0), turn=math.pi / 4):
        cx, cy = at
        ring = lambda rr, z: [(cx + rr * math.cos(turn + TAU * i / n), cy + rr * math.sin(turn + TAU * i / n), z)
                              for i in range(n)]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        return self.add(ring(r0, z0) + ring(max(r1, 0.01), z1), f)

    def lathe(self, profile, n=160):
        """Closed profile of (radius, height) turned about Z."""
        m = len(profile)
        v = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), h) for i in range(n) for r, h in profile]
        f = []
        for i in range(n):
            j = (i + 1) % n
            for k in range(m):
                l = (k + 1) % m
                f.append((i * m + k, j * m + k, j * m + l, i * m + l))
        return self.add(v, f)


# tooth forms: (fraction of the pitch from the middle of the tooth, fraction of its height)
FORMS = {
    # Animated astronomical wheels. The pitch circle is at 0.45 of the nominal
    # height. Keep clearance at the tip and flanks through an entire pitch.
    "mesh": [(-0.33, 0), (-0.205, 0.45), (-0.09, 0.73), (0, 0.78),
             (0.09, 0.73), (0.205, 0.45), (0.33, 0)],
    "round": [(-0.5, 0), (-0.32, 0.55), (-0.2, 0.9), (0.0, 1.0), (0.2, 0.9), (0.32, 0.55)],   # hand-filed
    "square": [(-0.5, 0), (-0.27, 0), (-0.25, 1), (0.25, 1), (0.27, 0)],                    # castellated
    "saw": [(-0.5, 0), (-0.2, 0.34), (0.1, 0.68), (0.38, 1)],                               # count wheel
}


def toothed_rim(g, z, r, th, rot=0.0, rim=None, form="round", inner=None):
    """Flat rim with z teeth on the pitch radius r; returns the inner radius of the rim.

    `inner` may be a function of the angle that gives the inner radius (count wheel).
    """
    pitch = TAU * r / z
    h = {"square": 0.9, "saw": 0.55}.get(form, 0.7) * pitch
    r_root, r_tip = r - 0.45 * h, r + 0.55 * h
    r_in = r_root - (rim if rim else min(45.0, max(14.0, 0.06 * r)))
    prof = FORMS[form]
    n = len(prof) * z
    ang = [rot + TAU * (k + a) / z for k in range(z) for a, _ in prof]
    rad = [r_root + t * (r_tip - r_root) for _ in range(z) for _, t in prof]
    v = []
    for zz in (-th / 2, th / 2):
        v += [(rr * math.cos(a), rr * math.sin(a), zz) for a, rr in zip(ang, rad)]
        v += [((inner(a - rot) if inner else r_in) * math.cos(a), (inner(a - rot) if inner else r_in) * math.sin(a), zz)
              for a in ang]
    f = []
    for i in range(n):
        j = (i + 1) % n
        ob, ib, ot, it = i, n + i, 2 * n + i, 3 * n + i
        obj_, ibj, otj, itj = j, n + j, 2 * n + j, 3 * n + j
        f += [(ob, obj_, otj, ot), (ibj, ib, it, itj), (obj_, ob, ib, ibj), (ot, otj, itj, it)]
    g.add(v, f)
    return r_in


def flat(w, arbor_r):
    """Wheel cut from flat iron: wide band rim, flat spokes, as in the photographs."""
    g = Geo()
    z, r, th = w["z"], w["r"], w.get("th", 14.0)
    r_in = toothed_rim(g, z, r, th, w["rot"], w.get("rim"), w.get("form", "round"))
    hub = w.get("hub", min(80.0, max(arbor_r + 12.0, 0.08 * r)))
    g.cyl(hub, -th * 1.2, th * 1.2, 28, bore=arbor_r)
    n_sp = w.get("spokes", 4)
    sw = min(40.0, max(12.0, 0.05 * r))
    for k in range(n_sp):
        a = w["rot"] + TAU * k / n_sp + math.pi / n_sp
        g.box((hub * 0.9 * math.cos(a), hub * 0.9 * math.sin(a)),
              ((r_in + 3) * math.cos(a), (r_in + 3) * math.sin(a)), sw, -th * 0.35, th * 0.35)
    for k in range(w.get("pins", 0)):                       # lifting pins of the striking great wheel
        a = w["rot"] + TAU * k / w["pins"]
        g.cyl(10, th / 2, th / 2 + 42, 8, at=((r_in + 14) * math.cos(a), (r_in + 14) * math.sin(a)))
    return g


def count(w, arbor_r):
    """Count wheel: saw teeth outside, notches of growing spacing inside, four thin spokes."""
    g = Geo()
    r, th = w["r"], w.get("th", 10.0)
    pitch = TAU * r / w["z"]
    r_in0 = r - 0.25 * pitch - w["rim"]

    def inner(a):
        a %= TAU
        return r_in0 + w["notch"] if any((a - a0) % TAU < da for a0, da in w["zarezy"]) else r_in0

    toothed_rim(g, w["z"], r, th, w["rot"], form="saw", inner=inner)
    g.cyl(34, -th, th + 6, 24, bore=arbor_r)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        g.cyl(6, th + 6, th + 12, 6, at=(21 * math.cos(a), 21 * math.sin(a)))
    for k in range(4):
        a = w["rot"] + TAU * k / 4 + 0.42
        g.box((20 * math.cos(a + 1.2), 20 * math.sin(a + 1.2)),
              ((r_in0 + 4) * math.cos(a), (r_in0 + 4) * math.sin(a)), 24, th / 2, th / 2 + 7)
    return g


def lantern(w, arbor_r):
    g = Geo()
    z, r, ln = w["z"], w["r"], w.get("length", 70.0)
    pitch = TAU * r / z
    sd = min(16.0, 0.45 * pitch)
    for z0 in (-ln / 2 - 8, ln / 2):
        g.cyl(r + sd * 0.9, z0, z0 + 8, 36, bore=None)
    for k in range(z):
        a = w["rot"] + TAU * k / z
        g.cyl(sd / 2, -ln / 2, ln / 2, 10, at=(r * math.cos(a), r * math.sin(a)))
    return g


def pinwheel(w, arbor_r):
    g = Geo()
    z, r, ln = w["z"], w["r"], w.get("length", 45.0)
    g.cyl(r + 16, -6, 6, 36)
    for k in range(z):
        a = w["rot"] + TAU * k / z
        g.cyl(8, 6, 6 + ln, 10, at=(r * math.cos(a), r * math.sin(a)))
    return g


def pinface(w, arbor_r):
    """Escape wheel "a caviglie": a ring on four flat spokes with round pins on its face."""
    g = Geo()
    z, r, ln = w["z"], w["r"], w.get("length", 26.0)
    g.cyl(r + 13, -5, 5, 72, bore=r - 22)
    g.cyl(26, -14, 30, 24, bore=arbor_r)
    for k in range(4):
        a = w["rot"] + TAU * k / 4 + 0.3
        g.box((22 * math.cos(a), 22 * math.sin(a)), ((r - 18) * math.cos(a), (r - 18) * math.sin(a)), 26, -4, 4)
    for k in range(z):
        a = w["rot"] + TAU * k / z
        g.cyl(5.5, 5, 5 + ln, 8, at=(r * math.cos(a), r * math.sin(a)))
        g.cyl(7.5, 5, 9, 8, at=(r * math.cos(a), r * math.sin(a)))
    return g


def barrel(w, arbor_r):
    g = Geo()
    r, ln = w["r"], w["length"]
    g.cyl(r, -ln / 2, ln / 2, 36)
    for z0 in (-ln / 2 - 14, ln / 2):
        g.cyl(r + 24, z0, z0 + 14, 36)
    return g


def hoop(w, arbor_r):
    g = Geo()
    r = w["r"]
    g.cyl(r, -22, 22, 56, bore=r - 6)
    g.cyl(24, -10, 10, 20, bore=arbor_r)
    for k in range(3):
        a = TAU * k / 3
        g.box((20 * math.cos(a), 20 * math.sin(a)), ((r - 3) * math.cos(a), (r - 3) * math.sin(a)), 16, -4, 4)
    return g


def fly(w, arbor_r):
    g = Geo()
    r, ln = w["r"], w["length"]
    g.cyl(arbor_r + 8, -ln / 2, ln / 2, 16)
    for s in (1, -1):
        g.box((s * arbor_r, 0), (s * r, 0), 4, -ln / 2, ln / 2)
    return g


def worm(w, arbor_r):
    g = Geo()
    r, ln, lead = w["r"], w["length"], w["lead"]
    core, tip = r - 12, r + 10
    g.cyl(core, -ln / 2, ln / 2, 32)
    seg, turns = 36, ln / lead
    steps = int(seg * turns)
    v, f = [], []
    for i in range(steps + 1):
        # Positive rotation about X advances the thread towards +X,
        # matching the top of the clockwise Dragon wheel.
        zz = -ln / 2 + lead * i / seg
        t = w["rot"] - TAU * zz / lead
        c, s = math.cos(t), math.sin(t)
        v += [(core * c, core * s, zz - 0.28 * lead), (tip * c, tip * s, zz - 0.07 * lead),
              (tip * c, tip * s, zz + 0.07 * lead), (core * c, core * s, zz + 0.28 * lead)]
    for i in range(steps):
        a, b = 4 * i, 4 * i + 4
        f += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)]
    g.add(v, f)
    return g


def disc(w, arbor_r):
    """Small wheel cut from a solid blank: a toothed disc with a collar, no spokes."""
    g = Geo()
    z, r, th, form = w["z"], w["r"], w.get("th", 8.0), w.get("form", "round")
    h = {"square": 0.9, "saw": 0.55}.get(form, 0.7) * TAU * r / z
    toothed_rim(g, z, r, th, w["rot"], (r - 0.45 * h) - arbor_r, form)
    collar = w.get("hub", 0.0)
    if collar > arbor_r:
        g.cyl(collar, -th * 0.9, th * 0.9, 24, bore=arbor_r)
    return g


def cone(w, arbor_r):
    """Long conical leaf pinion: pitch radius r_dial at the end towards the dial, r_room at the other."""
    g = Geo()
    z, ln, prof = w["z"], w["length"], FORMS[w.get("form", "round")]
    n = len(prof) * z
    v = []
    for zz, r in ((-ln / 2, w["r_room"]), (ln / 2, w["r_dial"])):
        h = 0.7 * TAU * r / z
        r_root, r_tip = r - 0.45 * h, r + 0.55 * h
        v += [((r_root + t * (r_tip - r_root)) * math.cos(w["rot"] + TAU * (k + a) / z),
               (r_root + t * (r_tip - r_root)) * math.sin(w["rot"] + TAU * (k + a) / z), zz)
              for k in range(z) for a, t in prof]
    v += [(0.0, 0.0, -ln / 2), (0.0, 0.0, ln / 2)]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (j, i, 2 * n), (n + i, n + j, 2 * n + 1)]
    return g.add(v, f)


def inner(w, arbor_r):
    """Ring with saw teeth that point inwards, on two crossed flat bars (count wheel seen in Clusone)."""
    g = Geo()
    z, r, th = w["z"], w["r"], w.get("th", 10.0)
    h = 0.6 * TAU * r / z
    r_out = r + 0.5 * h + w.get("rim", 30.0)
    prof = [(-0.5, 0.0), (0.4, 1.0)]
    ang = [w["rot"] + TAU * (k + a) / z for k in range(z) for a, _ in prof]
    rad = [r + 0.5 * h - t * h for _ in range(z) for _, t in prof]
    n = len(ang)
    v = []
    for zz in (-th / 2, th / 2):
        v += [(r_out * math.cos(a), r_out * math.sin(a), zz) for a in ang]
        v += [(rr * math.cos(a), rr * math.sin(a), zz) for a, rr in zip(ang, rad)]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j),
              (j, i, n + i, n + j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)]
    g.add(v, f)
    for k in range(2):                                      # crossed bars on the face away from the dial
        a = w["rot"] + math.pi / 4 + k * math.pi / 2
        c, s_ = (r_out - 6) * math.cos(a), (r_out - 6) * math.sin(a)
        g.box((-c, -s_), (c, s_), 34, -th / 2 - 9, -th / 2)
    g.cyl(30, -th / 2 - 22, -th / 2, 20, bore=arbor_r)
    return g


BUILDERS = {"flat": flat, "lantern": lantern, "pin": pinwheel, "worm": worm, "count": count, "pinface": pinface,
            "barrel": barrel, "hoop": hoop, "fly": fly, "disc": disc, "cone": cone, "inner": inner}
SMOOTH = {"lantern", "pin", "worm", "pinface", "barrel", "hoop"}

# ----------------------------------------------------------------------------- scene helpers


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    return scene


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def material(name, colour, metallic=0.0, rough=0.6, image=None):
    """Principled material; `image` is the path of a texture for the base colour."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*colour, 1.0)
    if image:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(image)
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def obj(name, g, mat, coll, parent=None, local=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x * S, y * S, z * S) for x, y, z in g.v], [], g.f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
    o = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    coll.objects.link(o)
    if parent:
        o.parent = parent
    if local is not None:
        o.matrix_local = local
    return o


def planar_uv(o, r_mm):
    uv = o.data.uv_layers.new(name="UVMap")
    for loop in o.data.loops:
        co = o.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (0.5 + co.x / (2 * r_mm * S), 0.5 + co.y / (2 * r_mm * S))


def shift(z_mm, rot=0.0):
    return Matrix.Translation((0, 0, z_mm * S)) @ Matrix.Rotation(rot, 4, "Z")


def empty(name, coll, world):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.15
    coll.objects.link(e)
    e.matrix_world = world
    return e


def text_into(g, s, size, m):
    """Adds a text set in Blender's built-in font to g, placed by the matrix m (mm)."""
    cu = bpy.data.curves.new("pismo", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = s, size, "CENTER", "CENTER"
    ob = bpy.data.objects.new("pismo", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    g.add([tuple(m @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    bpy.data.meshes.remove(me)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)


def spike(g, c, a, r0, r1, hw, z0, z1):
    """Pointed ray of the sunburst."""
    dx, dy = math.cos(a), math.sin(a)
    b = [(c[0] + r0 * dx - hw * dy, c[1] + r0 * dy + hw * dx), (c[0] + r0 * dx + hw * dy, c[1] + r0 * dy - hw * dx),
         (c[0] + r1 * dx, c[1] + r1 * dy)]
    g.add([(x, y, z0) for x, y in b] + [(x, y, z1) for x, y in b],
          [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])


def plate_hole(g, half, r, y0, y1, n=96):
    """Square slab in the XZ plane, 2 * half wide, between y0 and y1, with a round hole of radius r on the Y axis."""
    v = []
    for y in (y0, y1):
        for i in range(n):
            c, s_ = math.cos(TAU * i / n), math.sin(TAU * i / n)
            k = half / max(abs(c), abs(s_))
            v += [(r * c, y, r * s_), (k * c, y, k * s_)]
    f = []
    for i in range(n):
        a, b = 2 * i, 2 * ((i + 1) % n)
        c, d = a + 2 * n, b + 2 * n
        f += [(a, b, b + 1, a + 1), (c + 1, d + 1, d, c), (b, a, c, d), (a + 1, b + 1, d + 1, c + 1)]
    return g.add(v, f)


def holed_disc(g, r_out, at, r_hole, z0, z1, n=120):
    """Disc of radius r_out about the origin with a round window of radius r_hole centred on `at`."""
    cx, cy = at
    v = []
    for z in (z0, z1):
        for i in range(n):
            dx, dy = math.cos(TAU * i / n), math.sin(TAU * i / n)
            along = cx * dx + cy * dy
            t = -along + math.sqrt(along * along - cx * cx - cy * cy + r_out * r_out)
            v += [(cx + r_hole * dx, cy + r_hole * dy, z), (cx + t * dx, cy + t * dy, z)]
    f = []
    for i in range(n):
        a, b = 2 * i, 2 * ((i + 1) % n)
        c, d = a + 2 * n, b + 2 * n
        f += [(a, b, b + 1, a + 1), (c + 1, d + 1, d, c), (b, a, c, d), (a + 1, b + 1, d + 1, c + 1)]
    return g.add(v, f)


AXIS_Y = Matrix.Rotation(math.radians(90), 4, "X")      # local Z -> world -Y (towards the viewer)
AXIS_X = Matrix.Rotation(math.radians(90), 4, "Y")      # local Z -> world +X


def camera(name, loc, target, ortho=None, lens=35.0):
    cam = bpy.data.cameras.new(name)
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    else:
        cam.lens = lens
    cam.clip_start, cam.clip_end = 0.05, 200
    o = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
