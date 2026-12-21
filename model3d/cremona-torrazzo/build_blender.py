# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Build the 3D model of the Torrazzo clock in Blender from build/params.json.

    python3 prepare.py
    blender -b -P build_blender.py -- [--no-render] [--no-export] [--views=astrario,krok]

Writes build/cremona-torrazzo.blend, cremona-torrazzo.glb and the previews in nahledy/.

Axes: the dial lies in the XZ plane and faces -Y; the central axis is Y, the inside of the
tower is +Y. Every arbor is an empty whose local Z is the axis of rotation, so turning the
empty about its local Z turns the arbor with everything on it.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
P = json.load(open(os.path.join(BUILD, "params.json"), encoding="utf-8"))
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


BUILDERS = {"flat": flat, "lantern": lantern, "pin": pinwheel, "worm": worm, "count": count, "pinface": pinface,
            "barrel": barrel, "hoop": hoop, "fly": fly}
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
        tex.image = bpy.data.images.load(os.path.join(BUILD, image))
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


def on_rim(alpha, rho, zf):
    """Places a glyph on the room side of a wheel: top outwards, read from inside the tower."""
    c, s = math.cos(alpha), math.sin(alpha)
    return Matrix(((-s, c, 0, rho * c), (c, s, 0, rho * s), (0, 0, -1, zf), (0, 0, 0, 1)))


def word_on_rim(g, word, alpha, rho, size, zf):
    step = 0.82 * size / rho
    for i, ch in enumerate(word):
        text_into(g, ch, size, on_rim(alpha + (i - (len(word) - 1) / 2) * step, rho, zf))


def spike(g, c, a, r0, r1, hw, z0, z1):
    """Pointed ray of the sunburst."""
    dx, dy = math.cos(a), math.sin(a)
    b = [(c[0] + r0 * dx - hw * dy, c[1] + r0 * dy + hw * dx), (c[0] + r0 * dx + hw * dy, c[1] + r0 * dy - hw * dx),
         (c[0] + r1 * dx, c[1] + r1 * dy)]
    g.add([(x, y, z0) for x, y in b] + [(x, y, z1) for x, y in b],
          [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])


def wavy(g, r0, r1, w0, w1, z0, z1, amp=60.0, waves=2.5, n=48):
    """Waving blade along the Y axis from r0 to r1, tapering from w0 to w1 (body of the Dragon)."""
    v = []
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        x = amp * math.sin(TAU * waves * t) * (1 - 0.5 * t)
        w = (w0 + (w1 - w0) * t) / 2
        v += [(x - w, r, z0), (x + w, r, z0), (x + w, r, z1), (x - w, r, z1)]
    f = [(0, 1, 2, 3), tuple(4 * n + k for k in (3, 2, 1, 0))]
    for i in range(n):
        a, b = 4 * i, 4 * i + 4
        f += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
    g.add(v, f)


def wall_geo(xmax=None):
    """Tower wall with the vaulted recess of the astrario; xmax cuts it for the sectional view."""
    half, t, nd = P["zed"]["rozmer"] / 2, P["zed"]["tloustka"], P["zed"]["vyklenek"]
    back, fz = t - nd, P["podlaha"]["z"]
    vk = P["astrario"]["vyklenek"]
    nw, sp, cr = vk["pul_sirka"], vk["pata"], vk["vrchol"]
    xr = half if xmax is None else xmax
    g = Geo().block(-half, xr, 0, back, -half, half)

    def slab(x0, x1, z0, z1):
        x1 = min(x1, xr)
        if x1 > x0:
            g.block(x0, x1, back, t, z0, z1)

    slab(-half, -nw, -half, half)
    slab(nw, half, -half, half)
    slab(-nw, nw, cr, half)
    slab(-nw, nw, -half, fz)
    n = 28
    arch = lambda x: sp + (cr - sp) * math.sqrt(max(0.0, 1 - (x / nw) ** 2))
    for i in range(n):
        x0, x1 = -nw + 2 * nw * i / n, -nw + 2 * nw * (i + 1) / n
        if x0 >= xr:
            break
        v = [(x0, back, arch(x0)), (x1, back, arch(x1)), (x1, back, cr), (x0, back, cr),
             (x0, t, arch(x0)), (x1, t, arch(x1)), (x1, t, cr), (x0, t, cr)]
        g.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    return g


AXIS_Y = Matrix.Rotation(math.radians(90), 4, "X")      # local Z -> world -Y (towards the viewer)
AXIS_X = Matrix.Rotation(math.radians(90), 4, "Y")      # local Z -> world +X

# ----------------------------------------------------------------------------- model


def build():
    scene = reset()
    C = {n: collection(n) for n in ("cifernik", "rucky-a-kotouce", "astrario", "astrario-konstrukce", "stroj",
                                    "stroj-ram", "skrin-a-podstavec", "lana-a-zavazi", "zed-a-podlaha")}

    m_black = material("zelezo-cerny-nater", (0.022, 0.022, 0.026), 0.25, 0.5)
    m_iron = material("zelezo-kovane", (0.33, 0.31, 0.28), 0.8, 0.48)
    m_wood = material("drevo", (0.36, 0.23, 0.13), 0.0, 0.8)
    m_oak = material("drevo-tmave", (0.17, 0.12, 0.08), 0.0, 0.85)
    m_brass = material("mosaz", (0.62, 0.48, 0.22), 0.85, 0.4)
    m_bronze = material("bronz", (0.30, 0.25, 0.15), 0.8, 0.45)
    m_rope = material("lano", (0.58, 0.50, 0.36), 0.0, 0.9)
    m_paint = material("napisy", (0.93, 0.90, 0.74), 0.0, 0.7)
    m_sheet = material("plech-nytovany", (0.40, 0.33, 0.17), 0.6, 0.55)
    m_stone = material("zavazi", (0.46, 0.45, 0.43), 0.0, 0.9)
    m_brick = material("zdivo", (0.42, 0.20, 0.13), 0.0, 0.9)
    m_tile = material("dlazba", (0.45, 0.27, 0.19), 0.0, 0.9)
    m_copper = material("ram-med", (0.16, 0.33, 0.30), 0.6, 0.55)
    m_dark = material("rucka", (0.05, 0.05, 0.055), 0.6, 0.45)
    m_dial = material("cifernik", (1, 1, 1), 0.0, 0.85, "dial.png")
    m_sun = material("slunecni-kotouc", (1, 1, 1), 0.3, 0.6, "sun-disc.png")
    m_moon = material("mesicni-kotouc", (1, 1, 1), 0.3, 0.6, "moon-disc.png")
    mats = {"cerne": m_black, "zelezo": m_iron, "drevo": m_wood, "mosaz": m_brass}

    st, dial, A, M = P["stav"], P["dial"], P["astrario"], P["stroj"]
    wall_t, fz = P["zed"]["tloustka"], P["podlaha"]["z"]
    spin = {"h-cas": -math.radians(st["hodiny"]), "h-mesic": -math.radians(st["mesic"]),
            "h-slunce": -math.radians(st["slunce"]), "h-drak": -math.radians(st["drak"])}
    by_id = {a["id"]: a for a in P["arbors"]}

    # --- arbors ---
    arb, arb_r = {}, {}
    for a in P["arbors"]:
        coll = C[a.get("coll", "astrario")]
        if a["axis"] == "y":
            world = (Matrix.Translation((a.get("x", 0.0) * S, 0, a["z"] * S)) @ AXIS_Y
                     @ Matrix.Rotation(spin.get(a["id"], 0.0), 4, "Z"))
            z0, z1 = -a["span"][1], -a["span"][0]
        else:
            world = Matrix.Translation((0, a["y"] * S, a["z"] * S)) @ AXIS_X
            z0, z1 = a["span"]
        e = empty(a["id"], coll, world)
        e["hridel"] = a["label"]
        arb[a["id"]] = e
        arb_r[a["id"]] = a["d"] / 2
        obj(a["id"] + "-hridel", Geo().cyl(a["d"] / 2, z0, z1, 24, bore=a.get("bore", 0) / 2 or None),
            m_iron if coll is C["stroj"] else m_black, coll, e)

    # --- wheels ---
    for w in P["wheels"]:
        a = by_id[w["arbor"]]
        coll = C[a.get("coll", "astrario")]
        g = BUILDERS[w["kind"]](dict(w, rot=w["rot"] - spin.get(w["arbor"], 0.0)), arb_r[w["arbor"]])
        zl = -w["at"] if a["axis"] == "y" else w["at"]
        o = obj(w["id"], g, mats[w["mat"]], coll, arb[w["arbor"]], shift(zl), smooth=w["kind"] in SMOOTH)
        o["zuby"], o["oznaceni"] = w["z"], w["name"]
        if w["kind"] == "barrel":
            ln = w["length"]
            obj(w["id"] + "-navin", Geo().cyl(w["r"] + 11, -0.38 * ln, 0.28 * ln, 36), m_rope, coll,
                arb[w["arbor"]], shift(zl))

    # --- painted labels on the room side of the astrario wheels ---
    wh = {w["id"]: w for w in P["wheels"]}

    def label(wid, text, world_deg, size=44):
        w = wh[wid]
        pitch = TAU * w["r"] / w["z"]
        rho = w["r"] - 0.32 * pitch - w["rim"] / 2
        g = Geo()
        word_on_rim(g, text, math.radians(world_deg) - spin[w["arbor"]], rho, size, -w["th"] / 2 - 1.2)
        obj(wid + "-napis", g, m_paint, C["astrario"], arb[w["arbor"]], shift(-w["at"]), smooth=False)

    w = wh["kolo-zeme"]
    pitch = TAU * w["r"] / w["z"]
    r_out, r_in = w["r"] - 0.5 * pitch, w["r"] - 0.32 * pitch - w["rim"]
    zf = -w["th"] / 2 - 1.2
    g = Geo()
    for h in range(1, 25):                              # the hour under the fixed index at the top
        al = math.pi / 2 + math.radians((h - 12) * 15)
        g.box(((r_in + 12) * math.cos(al), (r_in + 12) * math.sin(al)),
              ((r_out - 6) * math.cos(al), (r_out - 6) * math.sin(al)), 7, zf, zf + 1.0)
        text_into(g, str(h), 50, on_rim(al + (0.050 if h < 10 else 0.068), (r_in + r_out) / 2, zf))
    word_on_rim(g, "TERRA", math.pi / 2 + math.radians((19.68 - 12) * 15), (r_in + r_out) / 2 - 4, 30, zf)
    obj("kolo-zeme-napis", g, m_paint, C["astrario"], arb["h-cas"], shift(-w["at"]), smooth=False)
    label("kolo-mesic", "LUNA", 238)
    label("kolo-slunce", "SOLE", 128)
    label("kolo-drak", "DRAGO", 52)

    # --- rope drum of the astrario's own weight, on the hour arbor in front of TERRA ---
    b = A["buben"]
    e, yb = arb["h-cas"], b["y"]
    g = Geo().cyl(b["r"], -yb - b["sirka"] / 2, -yb + b["sirka"] / 2, 48)
    for z0 in (-yb - b["sirka"] / 2 - 10, -yb + b["sirka"] / 2):
        g.cyl(b["r"] + 22, z0, z0 + 10, 48)
    obj("buben-astraria", g, m_wood, C["astrario"], e)
    zc = -yb - b["sirka"] / 2 - 10
    g = Geo().box((-b["r"] * 1.28, 0), (b["r"] * 1.28, 0), 42, zc - 8, zc)
    g.box((0, -b["r"] * 0.8), (0, b["r"] * 0.8), 42, zc - 8, zc).cyl(34, zc - 26, zc - 8, 6)
    obj("buben-astraria-kovani", g, m_black, C["astrario"], e)
    obj("buben-astraria-navin", Geo().cyl(b["r"] + 6, -yb - 30, -yb + 30, 48), m_rope, C["astrario"], e)

    # --- fixed dial and its copper frame ---
    fixed = empty("cifernik-pevny", C["cifernik"], AXIS_Y)
    rp = dial["r_paint"]
    d = obj("cifernik-malba", Geo().cyl(rp, 0, 6, 192), m_dial, C["cifernik"], fixed)
    planar_uv(d, rp)
    fr = dial["frame"]
    prof = [(rp, 0), (rp, 110), (rp + 130, fr["depth"]), (fr["r_out"] - 170, fr["depth"]),
            (fr["r_out"], 90), (fr["r_out"], 0)]
    obj("cifernik-ram", Geo().lathe(prof), m_copper, C["cifernik"], fixed)

    tip = dial["hand_tip"]
    # --- Dragon: two thin rods through the centre, a waving body with the head and a tail ---
    e, y = arb["h-drak"], 95.0
    g = Geo().cyl(150, y - 8, y + 8, 48, bore=76)
    for sx in (-15, 15):
        g.box((sx, -tip), (sx, tip), 10, y - 5, y + 5)
    wavy(g, 1180, 2380, 130, 60, y - 9, y + 9)
    spike(g, (0, 2380), math.pi / 2, 0, 260, 85, y - 9, y + 9)
    wavy(g, -1180, -2250, 70, 16, y - 9, y + 9, amp=75, waves=3.0)
    spike(g, (0, -2250), -math.pi / 2, 0, 150, 45, y - 9, y + 9)
    obj("rucka-drak", g, m_dark, C["rucky-a-kotouce"], e)
    # --- Sun: disc with the lunation scale, black sunburst, two thin rods ---
    e, sd = arb["h-slunce"], dial["sun_disc"]
    y = -sd["y"]
    o = obj("slunecni-kotouc", Geo().cyl(sd["r"], y, y + 12, 128), m_sun, C["rucky-a-kotouce"], e)
    planar_uv(o, sd["r"])
    c = (0, sd["r"] + 150)
    g = Geo().cyl(92, y + 12, y + 46, 28, at=c).box((0, sd["r"] - 60), c, 46, y + 12, y + 30)
    for k in range(24):
        spike(g, c, TAU * k / 24, 80, 250 if k % 2 == 0 else 175, 24, y + 18, y + 38)
    for sx in (-12, 12):
        g.box((sx, c[1] + 80), (sx, tip), 9, y + 20, y + 30)
    obj("rucka-slunce", g, m_dark, C["rucky-a-kotouce"], e)
    # --- Moon: disc with the opening, medallion with a face on a short stem, thin rod ---
    e, md = arb["h-mesic"], dial["moon_disc"]
    y, n = -md["y"], 96
    v, f = [], []
    for zz in (y, y + 10):
        v += [(md["r"] * math.cos(TAU * i / n), md["r"] * math.sin(TAU * i / n), zz) for i in range(n)]
        v += [(md["hole_r"] * math.cos(TAU * i / n), md["hole_at"] + md["hole_r"] * math.sin(TAU * i / n), zz)
              for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        f += [(j, i, n + i, n + j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i),
              (i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j)]
    o = obj("mesicni-kotouc", Geo().add(v, f), m_moon, C["rucky-a-kotouce"], e)
    planar_uv(o, md["r"])
    cy = md["r"] + 80
    g = Geo().cyl(185, y + 10, y + 34, 40, at=(0, cy)).cyl(150, y + 34, y + 48, 40, at=(0, cy))
    g.ball((-58, cy + 42, y + 48), 22).ball((58, cy + 42, y + 48), 22)
    g.box((0, cy + 30), (0, cy - 38), 26, y + 46, y + 66).box((-48, cy - 84), (48, cy - 84), 16, y + 46, y + 56)
    g.box((0, md["hole_at"] + md["hole_r"]), (0, cy - 150), 70, y + 10, y + 26)
    obj("rucka-mesic-medailon", g, m_bronze, C["rucky-a-kotouce"], e)
    obj("rucka-mesic", Geo().box((0, cy + 170), (0, 3650), 12, y + 14, y + 26), m_dark, C["rucky-a-kotouce"], e)
    # --- Earth: bronze globe in the centre and the thin hour hand ---
    e, ea = arb["h-cas"], dial["earth"]
    y = -ea["y"]
    base, rise = y - 30, 0.85 * ea["r"]
    prof = [(0.001, base)]
    prof += [(ea["r"] * math.cos(math.radians(k * 7.5)), base + rise * math.sin(math.radians(k * 7.5)))
             for k in range(12)]
    prof += [(0.001, base + rise)]
    obj("zemekoule", Geo().lathe(prof, 64), m_bronze, C["rucky-a-kotouce"], e)
    obj("rucka-hodin", Geo().box((0, 0), (0, tip), 18, y - 58, y - 44), m_dark, C["rucky-a-kotouce"], e)

    # --- wall with the vaulted recess, sheet-metal back of the recess, floor ---
    obj("zed", wall_geo(), m_brick, C["zed-a-podlaha"], smooth=False)
    obj("podlaha", Geo().block(-2800, 3400, wall_t, 7700, fz - 60, fz), m_tile, C["zed-a-podlaha"], smooth=False)
    vk, back = A["vyklenek"], A["zada"]
    g = Geo().block(-vk["pul_sirka"], vk["pul_sirka"], back, back + 6, fz, vk["vrchol"])
    for xs in (-600, 0, 600):
        for k in range(int((vk["vrchol"] - fz) // 60)):
            g.block(xs - 5, xs + 5, back + 6, back + 11, fz + 30 + 60 * k - 5, fz + 30 + 60 * k + 5)
    for zs in (-700, -100, 500, 1100):
        for k in range(int(2 * vk["pul_sirka"] // 60)):
            g.block(-vk["pul_sirka"] + 30 + 60 * k - 5, -vk["pul_sirka"] + 30 + 60 * k + 5, back + 6, back + 11,
                    zs - 5, zs + 5)
    obj("plech-za-soukolim", g, m_sheet, C["astrario-konstrukce"], smooth=False)

    # --- wooden enclosure and iron bars of the astrario ---
    sl, tr = A["sloupky"], A["tram"]
    half_o, pw = sl["svetlost"] / 2, sl["sirka"]
    ys0, ys1 = sl["y"]
    side = vk["pul_sirka"]
    g = Geo()
    for sx in (-1, 1):
        g.block(sx * half_o, sx * (half_o + pw), ys0, ys1, fz, sl["vrch"])
        g.block(sx * side, sx * (side + 40), wall_t, ys1, fz, sl["vrch"])
    g.block(-half_o, half_o, ys0, ys1, tr["z"][0], tr["z"][1])
    obj("astrario-drevena-konstrukce", g, m_oak, C["astrario-konstrukce"], smooth=False)

    pz = A["pasy_z"]
    c1, c3, c6 = A["c1"], A["c3"], A["c6"]
    g = Geo()
    for yb_ in A["pasy_y"]:
        g.block(-side, side, yb_ - 6, yb_ + 6, pz - 35, pz + 35)
    y_a, y_b, y_f = A["pasy_y"][0], A["pasy_y"][1], A["pasy_y"][2]
    for xs in (-520, -160, 380):                                # clamps that tie the doubled front bars
        g.block(xs - 22, xs + 22, y_f - 10, A["pasy_y"][3] + 10, pz - 42, pz + 42)
    hx = (c3[0] + c6[0]) / 2
    for yh in (y_a + 10, y_b - 10):                             # hangers of arbors 3 and 6
        g.block(hx - 30, hx + 30, yh - 4, yh + 4, c3[1] - 32, pz - 30)
    g.block(c1[0] - 20, c1[0] + 20, y_f - 14, y_f - 6, c1[1] - 42, pz - 30)      # hanger of R1
    g.rod((c1[0], y_f - 10, c1[1]), (c1[0], y_f + 44, c1[1]), 24, 12)
    g.block(-300, 300, ys0 + 14, ys0 + 66, tr["z"][1], tr["z"][1] + 12)           # strap on the beam
    g.block(-46, 46, ys0 + 22, ys0 + 58, tr["z"][1] + 12, 42)                    # bearing of the hour arbor
    # carrier of the Dragon branch: a bar across the recess and three hanging plates
    y8, y9, h9, h4 = A["y8"], A["y9"], A["h9"], A["h4"]
    ymid = (y8 + y9) / 2
    g.block(-side, side, ymid - 7, ymid + 7, 960, 1010)
    for xs in (-150.0, 120.0, A["xd"] + 80):
        g.block(xs - 7, xs + 7, y9 - 50, y8 + 50, h9 - 22, 1010)
    obj("astrario-zelezne-pasy", g, m_black, C["astrario-konstrukce"], smooth=False)
    # white index at the top of TERRA: the hour is read under it
    yi = A["stanice"]["zeme"] + 13
    zi = wh["kolo-zeme"]["r"] + 16
    g = Geo().add([(-30, yi, zi + 72), (30, yi, zi + 72), (0, yi, zi), (-30, yi + 3, zi + 72), (30, yi + 3, zi + 72),
                   (0, yi + 3, zi)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    g.block(-4, 4, yi, y_f, zi + 60, zi + 72)
    obj("ukazatel-hodiny", g, m_paint, C["astrario-konstrukce"], smooth=False)

    # --- the long inclined time arbor from the movement to R1 ---
    gb, xm, y0 = by_id["j-buben"], M["x"], M["y0"]
    p_hi = (c1[0], by_id["h-stroj"]["span"][1] + 30, c1[1])
    p_lo = (xm, gb["span"][0] - 30, gb["z"])
    g = Geo().bar(p_hi, p_lo, 46, 30, up=(0.0, 0.0, 1.0)).ball(p_hi, 34).ball(p_lo, 34)
    # The long input shaft points from the cage towards R1.
    axis = Vector(p_hi) - Vector(p_lo)
    mount = Matrix.Translation(Vector(p_lo) * S) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    shaft = empty("vstup-astraria", C["astrario"], mount)
    obj("hridel-casu", g, m_black, C["astrario"], shaft, mount.inverted())

    # --- iron cage of the movement ---
    W, L = M["sirka"], M["delka"]
    y1, ym = y0 + L, y0 + L / 2
    zr0, zr1, zb = M["zr0"], M["zr1"], M["podstavec"]
    px = W / 2 - 32
    g = Geo()
    for sx in (-1, 1):
        for yc in (y0 + 14, y1 - 14):
            xc = xm + sx * px
            g.block(xc - 32, xc + 32, yc - 14, yc + 14, zb, zr1 + 45)
            g.frustum(48, 48, zr1 + 45, zr1 + 58, 4, (xc, yc))
            g.frustum(26, 38, zr1 + 58, zr1 + 100, 4, (xc, yc))
            g.frustum(38, 0, zr1 + 100, zr1 + 200, 4, (xc, yc))
            g.bar((xc, yc, zr1 + 20), (xm + sx * (px + 300), yc, zr1 + 480), 38, 12)      # stay to the cabinet
    g.block(xm - 32, xm + 32, y0, y0 + 28, zb, 690)             # going end: carries anchor and pendulum
    g.block(xm - 32, xm + 32, y1 - 28, y1, zb, zr1 + 30)
    g.block(xm - 30, xm + 30, ym - 14, ym + 14, zr0, zr1)
    for z0, z1 in ((zr0, zr0 + 60), (zr1 - 70, zr1)):
        for yc in (y0 + 14, ym, y1 - 14):
            g.block(xm - W / 2 + 5, xm + W / 2 - 5, yc - 11, yc + 11, z0, z1)
        for sx in (-1, 1):
            xc = xm + sx * (W / 2 - 16)
            g.block(xc - 11, xc + 11, y0, y1, z0, z1)
    for sx in (-1, 1):
        xc = xm + sx * (W / 2 - 16)
        g.block(xc - 11, xc + 11, y0, y1, -40, 10)                                # middle rails of the long sides
        for yc in (y0 + 14, y1 - 14):
            g.block(xm + sx * (W / 2 - 150), xm + sx * (W / 2 - 5), yc - 9, yc + 9, -34, 4)
            for zc in (zr0 + 30, -15, zr1 - 35):                                   # cotters
                g.block(xm + sx * (W / 2 + 4), xm + sx * (W / 2 + 30), yc - 5, yc + 5, zc - 16, zc + 16)
    # winding squares on plates beside the centre bars, both on the same long side
    for aid, ye, out in (("j-natah", y0, -1), ("b-natah", y1 - 28, 1)):
        a = by_id[aid]
        g.block(a["x"] - 32, a["x"] + 32, ye, ye + 28, zr0, a["z"] + 110)
        ys = a["span"][0] if out < 0 else a["span"][1]
        g.block(a["x"] - 13, a["x"] + 13, ys, ys + out * 50, a["z"] - 13, a["z"] + 13)
        yi_ = a["span"][1] if out < 0 else a["span"][0]
        g.block(a["x"] - 26, a["x"] + 26, yi_ - 8, yi_ + 8, zr0 + 60, a["z"] + 40)
        g.block(xm - W / 2 + 5, xm, yi_ - 8, yi_ + 8, zr0, zr0 + 60)
    # bracket of the pendulum suspension, on top of the centre bar of the going end
    pk = M["kyvadlo"]
    g.block(pk["x"] - 14, xm + 32, y0, y0 + 22, 650, 690)
    g.block(pk["x"] - 14, pk["x"] + 14, pk["y"] - 14, y0, 660, 690)
    obj("klec-stroje", g, m_iron, C["stroj-ram"], smooth=False)

    # --- strike work on the striking end (schematic): detent of the count wheel, release rod, hammer wire ---
    bz = by_id["b-zaverka"]
    cw = wh["b-kolo-zaverkove"]
    g = Geo()
    xl = xm + W / 2 - 32
    g.bar((xl, y1 + 40, bz["z"] + 10), (xm + cw["r"] - cw["rim"] - 4, y1 + 75, bz["z"] + 4), 26, 8)
    g.bar((xl, y1 + 40, bz["z"] + 10), (xl - 20, y1 + 40, zr0 + 120), 26, 8)
    g.bar((xl - 20, y1 + 40, zr0 + 120), (xm + 150, y1 + 40, zr0 + 150), 22, 8)
    g.rod((xl - 40, y0 + 120, 150), (xl - 40, y1 - 60, 150), 9, 8)
    g.bar((xl - 40, y0 + 120, 150), (xm + 60, y0 + 120, by_id["j-buben"]["z"] + 60), 20, 8)
    g.bar((xl - 40, y1 - 60, 150), (xl - 40, y1 - 60, 330), 20, 8, up=(1, 0, 0))
    g.rod((xl - 40, y1 - 60, 330), (xl - 40, y1 - 60, 2500), 4, 6)
    obj("bici-pakovi", g, m_iron, C["stroj"], smooth=False)
    # crank lying on the box
    g = Geo().rod((xm - 340, y1 - 330, zb + 12), (xm - 340, y1 - 130, zb + 12), 11, 8)
    g.rod((xm - 340, y1 - 130, zb + 12), (xm - 170, y1 - 130, zb + 12), 11, 8)
    g.rod((xm - 170, y1 - 130, zb + 12), (xm - 170, y1 - 40, zb + 12), 14, 8)
    obj("klika", g, m_iron, C["stroj"])

    # --- anchor, crutch and pendulum outside the going end ---
    K, E = M["kotva"], M["kolickove"]
    apex = (K["x"], K["y"], K["z"])
    cx, cz, pr = E["x"], E["z"], E["r"]
    # pin-wheel escapement as in the A.R.A.S.S. close-up: the left leg carries the pallet that meets the pins
    # from outside, the right leg passes in front of the pins and carries the pallet inside their circle
    yp = K["y"] + 10.0
    p_in = (cx - pr - 62, K["y"], cz - 8)
    p_out = (cx - 0.42 * pr, K["y"], cz + 0.40 * pr)
    mix = lambda p, q, t: tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
    g = Geo().bar(apex, p_in, 30, 10).bar(apex, p_out, 30, 10)
    q0, q1 = mix(apex, p_in, 0.4), mix(apex, p_out, 0.4)
    g.bar((q0[0] - 18, q0[1], q0[2]), (q1[0] + 18, q1[1], q1[2]), 24, 10)
    g.bar((p_in[0], yp, p_in[2]), (cx - pr - 5, yp, cz + 4), 14, 24)                # outer pallet
    a17 = math.radians(17)
    g.bar((p_out[0], yp, p_out[2]), (cx - pr * math.cos(a17) + 7, yp, cz + pr * math.sin(a17)), 12, 24)
    g.rod((K["x"], K["y"] - 16, K["z"]), (K["x"], y0 + 28, K["z"]), 13, 12)
    yc = K["y"] - 14.0
    kx = pk["x"] + 10
    arc = [(K["x"], K["z"]), (K["x"] - 50, K["z"] + 44), (kx + 60, K["z"] + 52), (kx + 12, K["z"] + 10),
           (kx, K["z"] - 70), (kx, 80)]
    for (xa, za), (xb, zb_) in zip(arc, arc[1:]):                                    # curved crutch
        g.bar((xa, yc, za), (xb, yc, zb_), 24, 8)
    g.rod((kx, yc + 8, 80), (kx, pk["y"] - 46, 80), 7, 8).ball((kx, pk["y"] - 54, 80), 13)
    obj("kotva-a-vidlice", g, m_iron, C["stroj"], smooth=False)
    g = Geo().rod((pk["x"], pk["y"], 662), (pk["x"], pk["y"], 500), 3, 6)             # suspension wire
    g.bar((pk["x"], pk["y"], 500), (pk["x"], pk["y"], pk["cocka"] - pk["r"] - 60), 28, 7)
    g.ball((pk["x"], pk["y"], pk["cocka"] - pk["r"] - 60), 18)
    obj("kyvadlo-tyc", g, m_iron, C["stroj"], smooth=False)
    r = pk["r"]
    prof = [(0.001, -30), (0.45 * r, -27), (0.8 * r, -17), (r, 0), (0.8 * r, 17), (0.45 * r, 27), (0.001, 30)]
    obj("kyvadlo-cocka", Geo().lathe(prof, 48), m_iron, C["stroj"],
        local=Matrix.Translation((pk["x"] * S, pk["y"] * S, pk["cocka"] * S)) @ AXIS_Y)

    # --- wooden box under the cage, cabinet of wooden panels around it ---
    g = Geo().block(xm - 560, xm + 560, y0 - 60, y1 + 60, fz, zb)
    obj("podstavec", g, m_oak, C["skrin-a-podstavec"], smooth=False)
    g = Geo().block(xm - 45, xm + 45, y1 - 660, y1 - 540, zb - 1, zb + 1.5)
    g.block(xm + 90, xm + 190, y0 + 380, y0 + 520, zb - 1, zb + 1.5)
    obj("podstavec-otvory", g, m_dark, C["skrin-a-podstavec"], smooth=False)
    ca, cb, ct = y0 - 600, y1 + 700, 1300.0
    for sx, nm in ((-1, "l"), (1, "p")):
        xc = xm + sx * 800
        g = Geo().block(xc - 15, xc + 15, ca, cb, fz, ct)
        for yc in (ca, cb):
            g.block(xc - 45, xc + 45, yc - 45, yc + 45, fz, ct + 90)
        g.block(xc - 45, xc + 45, ca, cb, ct, ct + 90)
        obj("skrin-stena-" + nm, g, m_wood, C["skrin-a-podstavec"], smooth=False)
    g = Geo()
    for yc in (ca, cb):
        g.block(xm - 800, xm + 800, yc - 45, yc + 45, ct, ct + 90)
    obj("skrin-pricky", g, m_wood, C["skrin-a-podstavec"], smooth=False)

    # --- ropes: the weights hang in the room below; the cord of the astrario runs up to a pulley ---
    g = Geo()
    jb, bb = wh["j-buben-lano"], wh["b-buben-lano"]
    g.rod((xm + jb["r"] + 10, jb["at"] + 40, by_id["j-buben"]["z"]), (xm + jb["r"] + 10, jb["at"] + 40, fz - 40), 9, 8)
    g.rod((xm, bb["at"] - 40, by_id["b-buben"]["z"] - bb["r"]), (xm, bb["at"] - 40, fz - 40), 10, 8)
    yb = b["y"]
    pul = (1010.0, yb, 2230.0)
    g.rod((-b["r"] - 6, yb, 0), (pul[0] - 85, yb, pul[2] + 25), 5, 6)
    g.rod((pul[0] + 85, yb, pul[2]), (pul[0] + 85, yb, fz - 40), 5, 6)
    obj("lana", g, m_rope, C["lana-a-zavazi"])
    g = Geo().rod((pul[0], yb - 12, pul[2]), (pul[0], yb + 12, pul[2]), 85, 28)
    g.bar((pul[0], yb, pul[2]), (pul[0], yb, pul[2] + 260), 30, 40)
    obj("kladka-astraria", g, m_black, C["lana-a-zavazi"])
    return scene


# ----------------------------------------------------------------------------- views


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


def lights(scene):
    world = bpy.data.worlds.new("svet")
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.82, 0.85, 0.90, 1)
    bg.inputs["Strength"].default_value = 0.5
    scene.world = world
    for name, rot, power in (("slunce-venku", (60, 0, -25), 1.9), ("svetlo-uvnitr", (50, 0, 150), 1.3),
                             ("svetlo-bok", (65, 0, 80), 0.9)):
        light = bpy.data.lights.new(name, "SUN")
        light.energy = power
        o = bpy.data.objects.new(name, light)
        scene.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
    M = P["stroj"]
    xm, y0, y1 = M["x"] * S, M["y0"] * S, (M["y0"] + M["delka"]) * S
    for name, loc, power in (("lampa-astrario", (-0.5, 3.0, 1.3), 60), ("lampa-jici", (xm - 0.3, y0 - 1.3, 1.0), 45),
                             ("lampa-bici", (xm + 0.2, y1 + 1.6, 0.9), 45), ("lampa-stroj", (xm, y0 + 0.7, 1.6), 30)):
        light = bpy.data.lights.new(name, "POINT")
        light.energy, light.shadow_soft_size, light.use_shadow = power, 0.4, False
        o = bpy.data.objects.new(name, light)
        scene.collection.objects.link(o)
        o.location = loc


def render(scene, only=None):
    out = os.path.join(HERE, "nahledy")
    os.makedirs(out, exist_ok=True)
    t = P["zed"]["tloustka"] * S
    M, A = P["stroj"], P["astrario"]
    xm, y0 = M["x"] * S, M["y0"] * S
    y1 = y0 + M["delka"] * S
    ze = A["stanice"]["zeme"] * S
    kz = M["kolickove"]["z"] * S
    near = ("skrin-stena-p",)
    views = [
        ("celni-pohled", camera("kamera-celni", (0, -40, 0), (0, 0, 0), ortho=9.6), (1800, 1800), ()),
        ("z-namesti", camera("kamera-namesti", (-5.5, -17, -9), (0, 0, 0.3), lens=55), (1800, 1800), ()),
        ("astrario", camera("kamera-astrario", (-0.32, ze + 2.05, 0.22), (0.0, ze, 0.38), lens=24), (2000, 1900), ()),
        ("stroj-bici", camera("kamera-bici", (xm + 0.02, y1 + 2.7, 0.12), (xm, y1, -0.02), lens=40), (1900, 1900), ()),
        ("stroj-jici", camera("kamera-jici", (xm + 0.55, y0 - 1.75, 0.45), (xm - 0.05, y0, -0.05), lens=26),
         (1700, 2100), ()),
        ("krok", camera("kamera-krok", (xm - 0.55, y0 - 0.72, kz + 0.28), (xm + 0.04, y0 - 0.02, kz + 0.10), lens=30),
         (1600, 2000), ()),
        ("stroj-zboku", camera("kamera-zboku", (xm + 2.9, y0 + 0.2, 0.75), (xm, y0 + 0.7, -0.1), lens=30),
         (2200, 1500), near),
        ("sal", camera("kamera-sal", (3.3, y1 + 1.5, 1.9), (0.0, y0 - 1.3, -0.1), lens=24), (2400, 1500), near),
        ("bocni-pohled", camera("kamera-bok", (40, 2.95, 0.35), (0, 2.95, 0.35), ortho=7.6), (2600, 1500),
         near + ("astrario-drevena-konstrukce",)),
        ("drak", camera("kamera-drak", (1.0, -0.05, 1.5), (0.2, A["y9"] * S, 0.74), lens=30),
         (2000, 1400), ("zed", "plech-za-soukolim", "cifernik-malba", "cifernik-ram", "rucka-drak",
                        "slunecni-kotouc", "rucka-slunce", "mesicni-kotouc", "rucka-mesic-medailon", "rucka-mesic",
                        "zemekoule", "rucka-hodin")),
    ]
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    # sectional side view: the wall is cut along the central axis, the camera cuts the copper frame
    wall = bpy.data.objects["zed"]
    cut = obj("zed-rez", wall_geo(0.0), wall.data.materials[0], wall.users_collection[0], smooth=False)
    cut.hide_render = True
    optional = {n for v in views for n in v[3]}
    for name, cam, (w, h), hidden in views:
        if only and name not in only:
            continue
        side = name == "bocni-pohled"
        wall.hide_render, cut.hide_render = side, not side
        if side:
            cam.data.clip_start = cam.location.x - 1.05
        for o in bpy.data.objects:
            if o.name in optional and not (side and o.name == "zed"):
                o.hide_render = o.name in hidden
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = os.path.join(out, name + ".jpg")
        bpy.ops.render.render(write_still=True)
        print("rendered", name)
    bpy.data.objects.remove(cut)
    wall.hide_render = False
    for o in bpy.data.objects:
        o.hide_render = False


def animate(scene):
    from bpy_extras.anim_utils import action_get_channelbag_for_slot

    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0, 1440  # 2 seconds per simulated hour
    rates = dict(P["turns_per_day"])
    rates["vstup-astraria"] = rates["h-stroj"]
    scene.frame_set(0)
    for name, rate in rates.items():
        shaft = bpy.data.objects[name]
        # Isolate the fixed mounting and initial dial reading from the local
        # spin. Euler Z preserves whole revolutions before glTF sampling.
        mount = empty(name + "-osa", shaft.users_collection[0], shaft.matrix_world.copy())
        shaft.parent = mount
        shaft.matrix_basis = Matrix.Identity(4)
        shaft["turns_per_day"] = rate
        for frame, angle in ((0, 0), (scene.frame_end, TAU * rate)):
            shaft.rotation_euler.z = angle
            shaft.keyframe_insert("rotation_euler", index=2, frame=frame)
        ad = shaft.animation_data
        curve = action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves[0]
        curve.extrapolation = "LINEAR"
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    scene.frame_set(0)
    for hour in range(0, 25, 6):
        scene.timeline_markers.new(f"+{hour} h", frame=hour * 60)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = [a.split("=", 1)[1].split(",") for a in args if a.startswith("--views=")]
    scene = build()
    lights(scene)
    animate(scene)
    scene.camera = camera("pohled-cifernik", (0, -40, 0), (0, 0, 0), ortho=9.6)
    scene.render.resolution_x = scene.render.resolution_y = 1080
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "cremona-torrazzo.blend"))
    if "--no-export" not in args:
        bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "cremona-torrazzo.glb"), export_format="GLB",
                                  export_apply=True, export_cameras=False, export_lights=False,
                                  export_animation_mode="SCENE", export_anim_scene_split_object=False,
                                  export_frame_range=True,
                                  export_force_sampling=True, export_extras=True,
                                  export_optimize_animation_size=False)
    if "--no-render" not in args:
        view = scene.camera
        render(scene, only[0] if only else None)
        scene.camera = view
        scene.render.resolution_x = scene.render.resolution_y = 1080
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "cremona-torrazzo.blend"))
    n = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("objects", len(bpy.data.objects), "faces", n)


main()
