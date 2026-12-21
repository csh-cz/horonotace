# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Builds the 3D model of the Fanzago clock in Clusone in Blender.

    python3 prepare.py                         # parameters and dial textures -> build/
    blender -b -P build_blender.py             # scene, clusone-fanzago.glb, previews
    blender -b -P build_blender.py -- --no-render
    blender -b -P build_blender.py -- --views=stroj-zboku,soukoli-u-zdi

World frame, metres: the dial lies in the XZ plane and faces -Y, the tower is at +Y.
The central axis of the dial is the Y axis. Every arbor is an empty whose local Z is the
axis of rotation; all arbors of this clock are square to the dial, so local Z points to -Y
and a positive turn about it is anticlockwise as seen from the square.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
sys.path.insert(0, os.path.dirname(HERE))
from parts import (AXIS_Y, BUILDERS, S, SMOOTH, TAU, Geo, camera, collection, empty, holed_disc,  # noqa: E402
                   material, obj, planar_uv, plate_hole, reset, shift, spike, text_into, toothed_rim)

P = json.load(open(os.path.join(BUILD, "params.json"), encoding="utf-8"))
NAME = "clusone-fanzago"


def tex(name):
    return os.path.join(BUILD, name)


def facing(y_mm, rot=0.0):
    """Placement of a fixed part drawn in the dial frame (x right, y up, z towards the square)."""
    return Matrix.Translation((0, y_mm * S, 0)) @ AXIS_Y @ Matrix.Rotation(rot, 4, "Z")


def star(g, r0, r1, n, z0, z1, at=(0.0, 0.0), turn=0.0):
    """Flat star with n points."""
    v = []
    for z in (z0, z1):
        v += [(at[0] + (r1 if k % 2 == 0 else r0) * math.sin(turn + math.pi * k / n),
               at[1] + (r1 if k % 2 == 0 else r0) * math.cos(turn + math.pi * k / n), z) for k in range(2 * n)]
        v.append((at[0], at[1], z))
    m = 2 * n + 1
    f = []
    for k in range(2 * n):
        j = (k + 1) % (2 * n)
        f += [(k, j, 2 * n), (m + j, m + k, m + 2 * n), (k, m + k, m + j, j)]
    return g.add(v, f)


def centre(shift):
    """Centre of an eccentric circle in the dial frame (0° Aries at the top, clockwise)."""
    e, a = shift[0], math.radians(shift[1])
    return e * math.sin(a), e * math.cos(a)


def explain_eccentricity(coll, disc, dial):
    """Teaching overlay on the zodiac disc, to scale; not a part of the clock.

    Red: calendar ring with its centre and the line of apsides (A apogee, P perigee), dashed the
    same circle drawn about the axis. Blue: ring of the hours of darkness with its centre.
    White cross: axis of rotation. The centres are visible when the Sun and Moon discs are hidden.
    """
    R, E = dial["r"], dial["eccentric"]
    red = material("vyklad-cervena", (0.78, 0.05, 0.03), 0.0, 0.9)
    blue = material("vyklad-modra", (0.10, 0.42, 0.95), 0.0, 0.9)
    white = material("vyklad-bila", (0.95, 0.95, 0.92), 0.0, 0.9)
    z0 = -dial["y"]["disc"] + 0.5
    z1 = z0 + 2.5
    r_cal, r_night = R["months"][0], R["night"][0]
    c_cal, c_night = centre(E["months"]), centre(E["night"])

    dashed = Geo()
    n = 60
    for k in range(n):                                    # dashes: r_cal about the axis
        a0, a1 = TAU * k / n, TAU * (k + 0.55) / n
        dashed.box((r_cal * math.sin(a0), r_cal * math.cos(a0)), (r_cal * math.sin(a1), r_cal * math.cos(a1)), 7, z0, z1)
    obj("vyklad-kruh-soustredny", dashed, red, coll, disc, smooth=False)

    cal = Geo().cyl(r_cal, z0, z1, 180, bore=r_cal - 9, at=c_cal)
    cal.cyl(17, z0, z1 + 1, 24, at=c_cal)
    a = math.radians(E["months"][1])
    ux, uz = math.sin(a), math.cos(a)
    apogee, perigee = r_cal + E["months"][0] - 10, -(r_cal - E["months"][0] - 10)
    cal.box((perigee * ux, perigee * uz), (apogee * ux, apogee * uz), 5, z0, z1 - 1)
    obj("vyklad-kalendar", cal, red, coll, disc, smooth=False)
    for letter, at in (("A", 700.0), ("P", -700.0)):
        tag = Geo().cyl(44, z0, z1, 40, at=(at * ux, at * uz))
        obj("vyklad-stitek-" + letter, tag, white, coll, disc, smooth=False)
        text = Geo()
        turn = 0.0 if at > 0 else math.pi                 # tops of the letters outwards
        text_into(text, letter, 62, Matrix.Translation((at * ux, at * uz, z1 + 0.5)) @ Matrix.Rotation(-a + turn, 4, "Z"))
        obj("vyklad-pismeno-" + letter, text, red, coll, disc, smooth=False)

    night = Geo().cyl(r_night, z0, z1 + 0.5, 180, bore=r_night - 8, at=c_night)
    night.cyl(17, z0, z1 + 1, 24, at=c_night)
    obj("vyklad-hodiny-tmy", night, blue, coll, disc, smooth=False)
    axis = Geo()
    axis.box((-34, 0), (34, 0), 6, z1, z1 + 2)
    axis.box((0, -34), (0, 34), 6, z1, z1 + 2)
    obj("vyklad-osa", axis, white, coll, disc, smooth=False)


def build():
    scene = reset()
    C = {n: collection(n) for n in ("cifernik", "kotouce-a-ukazatele", "soukoli", "soukoli-konstrukce", "stroj",
                                    "stroj-klec", "natah-a-kyvadlo", "lana-a-zavazi", "zed-a-podlaha", "vyklad")}

    m_cage = material("zelezo-kovane", (0.115, 0.10, 0.09), 0.7, 0.55)
    m_iron = material("zelezo", (0.25, 0.235, 0.215), 0.8, 0.5)
    m_steel = material("ocel", (0.47, 0.46, 0.44), 0.85, 0.42)
    m_bright = material("ocel-svetla", (0.66, 0.66, 0.65), 0.85, 0.35)
    m_brass = material("mosaz", (0.62, 0.48, 0.22), 0.85, 0.4)
    m_wood = material("drevo", (0.24, 0.16, 0.10), 0.0, 0.8)
    m_oak = material("drevo-tramy", (0.20, 0.145, 0.10), 0.0, 0.85)
    m_rope = material("lano", (0.50, 0.38, 0.20), 0.0, 0.9)
    m_stone = material("zavazi", (0.46, 0.45, 0.43), 0.0, 0.9)
    m_wall = material("omitka", (0.56, 0.53, 0.47), 0.0, 0.9)
    m_floor = material("podlaha", (0.30, 0.25, 0.20), 0.0, 0.9)
    m_gold = material("zlaceni", (0.80, 0.62, 0.24), 0.75, 0.35)
    m_dark = material("mesic-tmavy", (0.05, 0.06, 0.08), 0.1, 0.6)
    m_ring = material("hodinovy-prstenec", (1, 1, 1), 0.0, 0.85, tex("ring.png"))
    m_zodiac = material("kotouc-zverokruhu", (1, 1, 1), 0.0, 0.8, tex("zodiac.png"))
    m_sun = material("kotouc-slunce", (1, 1, 1), 0.0, 0.8, tex("sun-disc.png"))
    m_moon = material("kotouc-mesice", (1, 1, 1), 0.0, 0.8, tex("moon-disc.png"))
    mats = {"ocel": m_steel, "zelezo": m_iron, "mosaz": m_brass, "drevo": m_wood}

    dial, T, M, W = P["dial"], P["soukoli"], P["stroj"], P["zed"]
    g = W["tloustka"]
    R, Y = dial["r"], dial["y"]
    by_id = {a["id"]: a for a in P["arbors"]}

    # ------------------------------------------------------------------ arbors
    arb, arb_r, spin = {}, {}, {}
    for a in P["arbors"]:
        coll = C[a["coll"]]
        spin[a["id"]] = a.get("spin", 0.0)
        turn = Matrix.Rotation(spin[a["id"]], 4, "Z")
        if "na" in a:                                       # carried by an arm: placed in its frame
            e = empty(a["id"], coll, Matrix.Identity(4))
            e.parent = arb[a["na"]]
            e.matrix_basis = Matrix.Translation((a["x"] * S, a["z"] * S, 0)) @ turn
        else:
            e = empty(a["id"], coll, Matrix.Translation((a["x"] * S, 0, a["z"] * S)) @ AXIS_Y @ turn)
        e["hridel"] = a["label"]
        arb[a["id"]], arb_r[a["id"]] = e, a["d"] / 2
        obj(a["id"] + "-hridel", Geo().cyl(a["d"] / 2, -a["span"][1], -a["span"][0], 24, bore=a.get("bore", 0) / 2 or None),
            m_iron if a["coll"] == "stroj" else m_steel, coll, e)

    # ------------------------------------------------------------------ wheels
    for w in P["wheels"]:
        a = by_id[w["arbor"]]
        coll = C[a["coll"]]
        geo = BUILDERS[w["kind"]](dict(w, rot=w["rot"] - spin[w["arbor"]]), arb_r[w["arbor"]])
        o = obj(w["id"], geo, mats[w["mat"]], coll, arb[w["arbor"]], shift(-w["at"]), smooth=w["kind"] in SMOOTH)
        o["zuby"], o["oznaceni"] = w["z"], w["name"]
        if w["kind"] == "barrel":
            ln = w["length"]
            obj(w["id"] + "-navin", Geo().cyl(w["r"] + 12, -0.4 * ln, 0.3 * ln, 36), m_rope, coll, arb[w["arbor"]],
                shift(-w["at"]))

    # ------------------------------------------------------------------ wall and floor
    half = W["rozmer"] / 2
    r_rec = R["hours"][1] + 6
    wall = Geo()
    plate_hole(wall, half, r_rec, 0.0, W["vybrani"])
    plate_hole(wall, half, W["otvor"], W["vybrani"], g)
    obj("zed", wall, m_wall, C["zed-a-podlaha"], smooth=False)
    # The gap round the turning disc is black in the photographs.
    lining = Geo().cyl(r_rec - 0.5, 0.5 - W["vybrani"], -0.5, 180, bore=r_rec - 4)
    lining.cyl(r_rec - 4, 0.5 - W["vybrani"], 4 - W["vybrani"], 180, bore=W["otvor"])
    obj("vybrani", lining, material("cerna-vybrani", (0.012, 0.012, 0.013), 0.0, 0.95),
        C["zed-a-podlaha"], local=facing(0), smooth=False)

    y0, y1, ym = M["y0"], M["y1"], M["ym"]
    hw = M["sirka"] / 2
    zr0, zr1, zb = M["zr0"], M["zr1"], M["osa_bubnu"]
    z_beam = zr0 - M["noha"]
    z_floor = z_beam - M["tram"]
    pit = (-380.0, 380.0, g, y1 - 80.0)
    fl = Geo()
    fl.block(-half, pit[0], g, g + 4300, z_floor - M["jama"], z_floor)
    fl.block(pit[1], half, g, g + 4300, z_floor - M["jama"], z_floor)
    fl.block(pit[0], pit[1], pit[3], g + 4300, z_floor - M["jama"], z_floor)
    fl.block(-half, half, g, g + 4300, z_floor - M["jama"] - 60, z_floor - M["jama"])
    obj("podlaha", fl, m_floor, C["zed-a-podlaha"], smooth=False)

    # ------------------------------------------------------------------ dial
    ring = obj("hodinovy-prstenec", Geo().cyl(R["hours"][0], 0, -Y["ring"], 180, bore=R["hours"][1]), m_ring,
               C["cifernik"], local=facing(0))
    planar_uv(ring, R["hours"][0])

    # The disc is mounted off its centre: its edge, the calendar ring, is eccentric to the axis.
    ex, ez = centre(dial["eccentric"]["months"])
    disc_geo = holed_disc(Geo(), R["months"][0], (-ex, -ez), 30.0, -Y["disc"] - 30, -Y["disc"], 180)
    disc_geo.v = [(x + ex, z + ez, d) for x, z, d in disc_geo.v]
    zod = obj("kotouc-zverokruhu", disc_geo, m_zodiac, C["kotouce-a-ukazatele"], arb["h-zverokruh"])
    planar_uv(zod, dial["r_texture"])
    explain_eccentricity(C["vyklad"], arb["h-zverokruh"], dial)

    r_l0, r_l1 = R["lunation"]
    drum = Geo()
    drum.cyl(r_l0, -Y["sun_back"], -Y["sun_front"] - 6, 120, bore=r_l0 - 14)          # wall of the drum
    drum.cyl(r_l0, -Y["sun_back"], -Y["sun_back"] + 10, 120, bore=20.0)               # back
    drum.cyl(r_l0, -Y["sun_front"] - 6, -Y["sun_front"], 120, bore=r_l1 - 4)          # face with the scale
    sun = obj("kotouc-slunce", drum, m_sun, C["kotouce-a-ukazatele"], arb["h-slunce"])
    planar_uv(sun, r_l0)
    ptr = Geo()
    zp = -Y["pointer"]
    ptr.box((0, r_l0 - 6), (0, dial["sun_tip"] - 40), 14, zp - 6, zp + 6)
    star(ptr, 34, 92, 12, zp - 4, zp + 10, at=(0, 0.5 * (r_l0 + dial["sun_tip"])))    # the Sun on the rod
    ptr.cyl(30, zp - 6, zp + 14, 24, at=(0, 0.5 * (r_l0 + dial["sun_tip"])))
    star(ptr, 16, 46, 8, zp - 4, zp + 8, at=(0, dial["sun_tip"] - 40))                # star at the tip
    ptr.box((-14, r_l0 - 2), (14, r_l0 - 2), 30, zp - 10, zp + 10)
    obj("rucka-slunce", ptr, m_gold, C["kotouce-a-ukazatele"], arb["h-slunce"], smooth=False)

    win = dial["window"]
    moon = obj("kotouc-mesice", holed_disc(Geo(), R["moon"], (0, win["at"]), win["r"], -Y["moon_back"],
                                           -Y["moon_front"]), m_moon, C["kotouce-a-ukazatele"], arb["h-mesic"])
    planar_uv(moon, R["moon"])
    trim = Geo()
    trim.cyl(win["r"] + 9, -Y["moon_front"], -Y["moon_front"] + 5, 48, bore=win["r"], at=(0, win["at"]))
    star(trim, 17, 46, 8, -Y["moon_front"], -Y["moon_front"] + 8)                    # the Earth
    spike(trim, (0, 0), math.pi / 2, R["moon"] - 22, dial["moon_tip"], 16, -Y["moon_back"] - 2, -Y["moon_back"] + 4)
    obj("rucka-mesic", trim, m_gold, C["kotouce-a-ukazatele"], arb["h-mesic"], smooth=False)

    # phase disc behind the window: one half gilt, one dark, turned by wheel G
    zf = -Y["moon_back"] - 8
    # The outward half is dark at conjunction. The aperture crosses the
    # diameter at each quarter as G turns clockwise relative to the Moon.
    radius = win["phase_radius"]
    for name, a0, mat in (("faze-svetla", math.pi, m_gold), ("faze-tmava", 0.0, m_dark)):
        half_disc = Geo()
        n = 24
        v = [(0.0, 0.0, zf), (0.0, 0.0, zf + 5)]
        for k in range(n + 1):
            a = a0 + math.pi * k / n
            v += [(radius * math.cos(a), radius * math.sin(a), zf), (radius * math.cos(a), radius * math.sin(a), zf + 5)]
        f = []
        for k in range(n):
            i = 2 + 2 * k
            f += [(0, i + 2, i), (1, i + 1, i + 3), (i, i + 2, i + 3, i + 1)]
        obj(name, half_disc.add(v, f), mat, C["kotouce-a-ukazatele"], arb["h-faze"], smooth=False)

    # ------------------------------------------------------------------ train by the wall
    st = T["stanice"]
    zp32, zcas = T["osa_32"], T["osa_casu"]
    ys = g + st["mustek"]                                   # plane of the bright strap
    tube = Geo()                                            # thick outer tube between the wall and the strap
    tube.cyl(T["trubka"]["d"] / 2, -(ys - 46), -W["vybrani"], 40, bore=30.5)
    tube.cyl(T["trubka"]["krcek"] / 2, -(ys - 10), -(ys - 46), 40, bore=30.5)
    obj("trubka-zverokruhu", tube, m_steel, C["soukoli"], arb["h-zverokruh"])
    # Bright strap on the side of the wall: seats the tube and the pivot of the arbor of 32 and 19.
    strap = Geo()
    strap.cyl(58, -(ys + 5), -(ys - 5), 40, bore=30.5)
    strap.block(-17, 17, P["stroj"]["zr0"], -56, -(ys + 4.5), -(ys - 4.5))
    strap.block(-17, 17, 56, zp32 + 44, -(ys + 4.5), -(ys - 4.5))
    strap.cyl(21, -(ys + 8), -(ys - 8), 20, at=(0, zp32))
    kink = [(0, zp32 + 44, ys), (0, zp32 + 92, ys + 34), (0, zcas - 6, ys + 34)]
    obj("pas-s-luzkem", strap, m_bright, C["soukoli-konstrukce"], local=facing(0), smooth=False)
    bridge = Geo()
    for (x0, z0, ya), (x1, z1, yb) in zip(kink, kink[1:]):
        bridge.bar((x0, ya, z0), (x1, yb, z1), 34, 9)
    # cranked holder of the end of the time arbor, bolted to the centre bar of the cage
    yh = g + st["k32"] - 44
    bridge.bar((0, P["stroj"]["y0"], zcas + 96), (0, yh, zcas + 96), 34, 10, up=(0.0, 0.0, 1.0))
    bridge.bar((0, yh, zcas + 100), (0, yh, zcas - 26), 34, 10)
    bridge.rod((0, yh - 12, zcas), (0, yh + 10, zcas), 24, 16)
    bridge.rod((-9, ys + 20, zcas - 8), (-9, ys + 50, zcas - 8), 5, 8)        # pin that joins strap and holder
    bridge.bar((0, ys + 34, zcas - 8), (0, yh, zcas - 8), 26, 8, up=(0.0, 0.0, 1.0))
    obj("drzak-hridele-casu", bridge, m_bright, C["soukoli-konstrukce"], smooth=False)
    hanger = Geo()                                          # second pivot of the arbor of 32 (assumed)
    yv = g + st["k32"] + 17
    hanger.bar((44, yv, zcas + 96), (44, yv, zp32 + 6), 22, 8)
    hanger.bar((48, yv, zp32), (-14, yv, zp32), 26, 8)
    hanger.bar((44, yv - 4, zcas + 96), (44, P["stroj"]["y0"], zcas + 96), 22, 8, up=(0.0, 0.0, 1.0))
    obj("zaves-hridele-32", hanger, m_iron, C["soukoli-konstrukce"], smooth=False)
    foot = Geo()                                            # the strap is tied to the bottom bar of the cage
    foot.bar((0, ys, P["stroj"]["zr0"] + 12), (0, P["stroj"]["y0"], P["stroj"]["zr0"] + 12), 34, 10, up=(0.0, 0.0, 1.0))
    obj("pas-s-luzkem-pata", foot, m_cage, C["soukoli-konstrukce"], smooth=False)

    # ------------------------------------------------------------------ cage
    cage = Geo()
    posts = [(sx * hw, yy) for sx in (-1, 1) for yy in (y0, ym, y1)]
    for x, yy in posts:
        corner = yy != ym
        cage.block(x - 10, x + 10, yy - 30, yy + 30, z_beam if corner else zr0 - 30, zr1 + (60 if corner else 30))
        if not corner:
            continue
        cage.frustum(26, 0.0, zr1 + 78, zr1 + 150, 4, at=(x, yy))
        cage.block(x - 14, x + 14, yy - 30, yy + 30, zr1 + 60, zr1 + 78)
        sy = -1 if yy == y0 else 1                          # foot scrolled outwards, along the cage
        curl = [(yy + sy * 10, z_beam + 150), (yy + sy * 62, z_beam + 96), (yy + sy * 96, z_beam + 40),
                (yy + sy * 100, z_beam + 6), (yy + sy * 72, z_beam + 2)]
        for p_, q_ in zip(curl, curl[1:]):
            cage.bar((x, p_[0], p_[1]), (x, q_[0], q_[1]), 18, 20, up=(1.0, 0.0, 0.0))
    for sx in (-1, 1):
        for z in (zr0, zr1):
            cage.block(sx * hw - 9, sx * hw + 9, y0, y1, z - 30, z + 30)
    for yy in (y0, ym, y1):
        for z in (zr0, zr1):
            cage.block(-hw, hw, yy - 9, yy + 9, z - 30, z + 30)
        cage.block(-34, 34, yy - 10, yy + 10, zr0, zr1)                               # centre bar with the pivots
    natah = M["natahovaci_kolo"]
    cage.block(0, hw, y1 - 9, y1 + 9, natah["z"] - 62, natah["z"] - 12)               # carries the winding arbor
    cage.block(natah["x"] - 26, natah["x"] + 26, y1 - 12, y1 + 12, natah["z"] - 14, natah["z"] + 26)
    obj("klec", cage, m_cage, C["stroj-klec"], smooth=False)
    levers = Geo()
    for z in M["paky"]["z"]:
        levers.block(hw + 12, hw + 26, y0 + 40, y1 - 40, z - 16, z + 16)
        for yy in (y0 + 40, y0 + 0.36 * (y1 - y0), y1 - 40):
            levers.block(hw + 6, hw + 34, yy - 26, yy + 26, z - 24, z + 24)
            levers.rod((hw, yy, z), (hw + 44, yy, z), 8, 10)
    obj("tahla-na-boku", levers, m_cage, C["stroj-klec"], smooth=False)

    beams = Geo()                                           # one beam under each end frame, a long one in front
    for yy in (y0, y1):
        beams.block(-hw - 420, hw + 420, yy - 125, yy + 125, z_floor, z_beam)
    beams.block(hw + 430, hw + 650, y0 - 300, y1 + 1300, z_floor, z_floor + 210)
    obj("tramy", beams, m_oak, C["stroj-klec"], smooth=False)
    obj("sloup-za-strojem", Geo().block(-hw - 330, -hw - 150, y1 - 330, y1 - 150, z_floor, zr1 + 900), m_oak,
        C["stroj-klec"], smooth=False)

    # ------------------------------------------------------------------ escapement and pendulum
    K, Kv = M["kotva"], M["kyvadlo"]
    drop = K["kolo_z"] - K["z"]
    anchor = Geo()
    anchor.cyl(20, -12, 12, 20)
    for sx in (-1, 1):
        tip = (sx * K["kolo_r"] * math.sin(0.72), drop + K["kolo_r"] * math.cos(0.72) + 4)
        anchor.box((0, 0), (sx * 92, -18), 16, -5, 5)
        anchor.box((sx * 92, -18), tip, 14, -5, 5)
        anchor.box(tip, (tip[0] - sx * 14, tip[1] - 16), 12, -8, 8)
    obj("kotva", anchor, m_iron, C["stroj"], arb["j-kotva"], shift(-K["y"]), smooth=False)

    obj("kyvadlo", Geo().block(-4, 4, -Kv["delka"], 0, -3, 3), m_iron, C["natah-a-kyvadlo"],
        local=Matrix.Translation((Kv["x"] * S, Kv["y"] * S, Kv["zaves"] * S)) @ AXIS_Y, smooth=False)
    bob = Geo().lathe([(0.0, -20.0), (60.0, -15.0), (Kv["r"], 0.0), (60.0, 15.0), (0.0, 20.0)], 48)
    obj("kyvadlo-cocka", bob, m_iron, C["natah-a-kyvadlo"],
        local=Matrix.Translation((Kv["x"] * S, Kv["y"] * S, (Kv["zaves"] - Kv["delka"]) * S)) @ AXIS_Y)
    hang = Geo()
    hang.block(Kv["x"] - 30, Kv["x"] + 30, g, Kv["y"] + 26, Kv["zaves"] + 4, Kv["zaves"] + 26)   # bracket on the wall
    hang.bar((0, Kv["y"], K["z"]), (Kv["x"] + 26, Kv["y"], K["z"] - 150), 14, 8)                 # crutch
    hang.bar((Kv["x"] + 30, Kv["y"], K["z"] - 150), (Kv["x"] - 18, Kv["y"], K["z"] - 150), 12, 22)
    obj("zaves-a-vidlice", hang, m_iron, C["natah-a-kyvadlo"], smooth=False)

    # ------------------------------------------------------------------ winding wheel
    yn = natah["y"]
    hand = Geo()
    hand.cyl(natah["r"], -26, 26, 96, bore=natah["r"] - 46)
    for k in range(4):
        a = TAU * k / 4 + 0.35
        c, s_ = math.cos(a), math.sin(a)
        hand.rod(((natah["r"] - 30) * c, (natah["r"] - 30) * s_, 0), ((natah["r"] + 115) * c, (natah["r"] + 115) * s_, 0),
                 17, 12)
    toothed_rim(hand, 16, natah["r"] - 96, 40.0, 0.0, 30.0, "square")
    obj("natahovaci-kolo", hand, m_wood, C["natah-a-kyvadlo"], arb["b-natah"], shift(-yn), smooth=False)
    spokes = Geo()
    spokes.cyl(44, -30, 30, 24, bore=arb_r["b-natah"])
    for k in range(4):
        a = TAU * k / 4
        spokes.box((40 * math.cos(a), 40 * math.sin(a)),
                   ((natah["r"] - 60) * math.cos(a), (natah["r"] - 60) * math.sin(a)), 16, -5, 5)
    obj("natahovaci-kolo-ramena", spokes, m_iron, C["natah-a-kyvadlo"], arb["b-natah"], shift(-yn), smooth=False)
    post = Geo()
    post.block(natah["x"] - 70, natah["x"] + 70, natah["sloupek"] - 70, natah["sloupek"] + 70, z_floor, zr1 + 900)
    obj("sloupek-natahu", post, m_oak, C["natah-a-kyvadlo"], smooth=False)

    # ------------------------------------------------------------------ ropes and weights
    for name, wid, sx, drop_z, rw, top in (("jici", "j-buben-lano", 1, 420.0, 105.0, zb),
                                           ("bici", "b-buben-lano", -1, 380.0, 150.0, M["osa_biciho"])):
        w = next(x for x in P["wheels"] if x["id"] == wid)
        x, yy = sx * (w["r"] + 12), w["at"] - 0.2 * w["length"]
        rope = Geo().rod((x, yy, top), (x, yy, z_floor - drop_z), 11 if sx > 0 else 16, 10)
        obj("lano-" + name, rope, m_rope, C["lana-a-zavazi"])
        stone = Geo().cyl(rw, z_floor - drop_z - 2.4 * rw, z_floor - drop_z, 28, at=(x, yy))
        obj("zavazi-" + name, stone, m_stone, C["lana-a-zavazi"])
    return scene


def lights(scene):
    world = bpy.data.worlds.new("svet")
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.82, 0.85, 0.90, 1)
    bg.inputs["Strength"].default_value = 0.4
    scene.world = world
    for name, rot, power in (("slunce-venku", (60, 0, -25), 1.9), ("svetlo-uvnitr", (50, 0, 150), 0.55),
                             ("svetlo-bok", (65, 0, 80), 0.75)):
        light = bpy.data.lights.new(name, "SUN")
        light.energy = power
        o = bpy.data.objects.new(name, light)
        scene.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
    M = P["stroj"]
    g = P["zed"]["tloustka"] * S
    y0, y1 = M["y0"] * S, M["y1"] * S
    for name, loc, power in (("lampa-soukoli", (1.3, g + 0.6, 0.9), 12), ("lampa-jici", (1.5, y0 + 0.5, 1.1), 22),
                             ("lampa-bici", (1.5, y1 - 0.3, 1.1), 22), ("lampa-shora", (0.3, y0 + 1.3, 2.0), 12),
                             ("lampa-natah", (-0.6, y1 + 1.2, 1.2), 22)):
        light = bpy.data.lights.new(name, "POINT")
        light.energy, light.shadow_soft_size, light.use_shadow = power, 0.4, False
        o = bpy.data.objects.new(name, light)
        scene.collection.objects.link(o)
        o.location = loc


def section_wall():
    """Half of the wall behind the central axis, for the sectional side view."""
    W, R = P["zed"], P["dial"]["r"]
    half, g, rec, r1, r0 = W["rozmer"] / 2, W["tloustka"], W["vybrani"], R["hours"][1] + 6, W["otvor"]
    cut = Geo()
    for lo, hi in ((-half, -r1), (r1, half)):
        cut.block(-half, 0, 0, rec, lo, hi)
    for lo, hi in ((-half, -r0), (r0, half)):
        cut.block(-half, 0, rec, g, lo, hi)
    cut.block(-half, -r1, 0, rec, -r1, r1)
    cut.block(-half, -r0, rec, g, -r0, r0)
    return cut


def render(scene, only=None):
    out = os.path.join(HERE, "nahledy")
    os.makedirs(out, exist_ok=True)
    M = P["stroj"]
    g = P["zed"]["tloustka"] * S
    y0, y1 = M["y0"] * S, M["y1"] * S
    zb = M["osa_bubnu"] * S
    mid = (y0 + y1) / 2
    front = ("zed", "vybrani", "hodinovy-prstenec", "kotouc-zverokruhu", "kotouc-slunce", "rucka-slunce",
             "kotouc-mesice", "rucka-mesic", "faze-svetla", "faze-tmava", "kolo-f", "kolo-g", "h-faze-hridel")
    above = ("kotouc-slunce", "rucka-slunce", "kotouc-mesice", "rucka-mesic", "faze-svetla", "faze-tmava", "kolo-f",
             "kolo-g", "h-faze-hridel", "h-slunce-hridel", "h-mesic-hridel", "h-zverokruh-hridel")
    views = [
        ("celni-pohled", camera("kamera-celni", (0, -40, 0), (0, 0, 0), ortho=3.9), (1800, 1800), ()),
        ("vystrednost", camera("kamera-vystrednost", (0, -40, 0), (0, 0, 0), ortho=2.25), (1800, 1800), above),
        ("cifernik-stred", camera("kamera-stred", (-0.55, -1.9, 0.5), (0, 0, 0.02), lens=50), (1800, 1800), ()),
        ("stroj-zboku", camera("kamera-zboku", (3.3, mid - 0.25, 0.75), (0, mid - 0.1, 0.2), lens=30), (2400, 1700), ()),
        ("celek", camera("kamera-celek", (3.2, y1 + 2.6, 1.9), (0, mid - 0.2, 0.15), lens=30), (2400, 1600), ()),
        ("soukoli-u-zdi", camera("kamera-soukoli", (0.62, g + 0.08, 0.30), (0.0, g + 0.30, 0.08), lens=30),
         (2000, 1700), ()),
        ("soukoli-od-zdi", camera("kamera-od-zdi", (-0.50, g + 0.02, 0.30), (0.0, g + 0.29, 0.04), lens=34),
         (2000, 1700), front + ("pas-s-luzkem",)),
        ("krok", camera("kamera-krok", (0.75, y0 - 0.35, zb + 0.75), (0.0, y0 + 0.25, zb + 0.42), lens=30),
         (1700, 1900), ()),
        ("bocni-rez", camera("kamera-rez", (40, mid - 0.45, 0.25), (0, mid - 0.45, 0.25), ortho=4.6), (2600, 1600), ("vybrani",)),
    ]
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    wall = bpy.data.objects["zed"]
    cut = obj("zed-rez", section_wall(), wall.data.materials[0], wall.users_collection[0], smooth=False)
    cut.hide_render = True
    optional = {n for v in views for n in v[3]}
    for name, cam, (w, h), hidden in views:
        if only and name not in only:
            continue
        side = name == "bocni-rez"
        for o in bpy.data.objects:
            if o.name in optional:
                o.hide_render = o.name in hidden
            elif o.name.startswith("vyklad-"):
                o.hide_render = name != "vystrednost"
        if side:
            wall.hide_render, cut.hide_render = True, False
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = os.path.join(out, name + ".jpg")
        bpy.ops.render.render(write_still=True)
        cut.hide_render = True
        print("rendered", name)
    bpy.data.objects.remove(cut)
    for o in bpy.data.objects:
        o.hide_render = False


def animate(scene):
    """One day in 48 seconds: every arbor of the description turns at its rate.

    The rate of an arbor carried by an arm is relative to that arm; the mounting empty
    stays a child of the arm, so the planetary motion composes by itself.
    """
    from bpy_extras.anim_utils import action_get_channelbag_for_slot

    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0, 1440          # 2 seconds per simulated hour
    for name, rate in P["turns_per_day"].items():
        shaft = bpy.data.objects[name]
        mount = empty(name + "-osa", shaft.users_collection[0], Matrix.Identity(4))
        mount.parent = shaft.parent
        mount.matrix_basis = shaft.matrix_basis.copy()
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
    scene.camera = camera("pohled-cifernik", (0, -40, 0), (0, 0, 0), ortho=3.9)
    scene.render.resolution_x = scene.render.resolution_y = 1080
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, NAME + ".blend"))
    if "--no-export" not in args:
        bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, NAME + ".glb"), export_format="GLB",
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
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, NAME + ".blend"))
    n = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("objects", len(bpy.data.objects), "faces", n)


main()
