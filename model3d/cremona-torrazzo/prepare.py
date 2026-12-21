#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Parameters and dial textures for the 3D model of the Torrazzo clock in Cremona.

Reads the layer A description (examples/cremona-torrazzo.yaml), adds the dimensions
the notation does not carry and writes

    build/params.json        geometry for build_blender.py, every value with its origin
    build/dial.png           fixed rings of the dial
    build/sun-disc.png       solar disc with the lunation scale
    build/moon-disc.png      lunar disc

Run with the system Python (needs PyYAML and Pillow), then run build_blender.py in Blender.

Origin of a value (key `puvod`):
    dolozeno    stated by a source (tooth counts, ring widths)
    odmereno    measured from the photograph of the dial (Wikimedia Commons, M. Telò)
    foto        proportion read from a photograph of the mechanism (README lists them)
    odhad       absolute size judged from people and tools in the photographs
    schema      order of the wheels taken from V. Ferraroni's diagram (Margotti 2013, p. 7)
    predpoklad  assumed by the author of the model; not documented
"""
import datetime as dt
import json
import math
import os
import random
import sys

import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "build")

# --------------------------------------------------------------------------- scale
# No source states a dimension of the mechanism. The proportions are read from photographs
# (README, section "Fotografie stroje") and scaled by estimates: the pitch radius of the
# hour wheel TERRA and the width of the movement frame, both judged from people and tools
# that appear in the photographs. Ferraroni's diagram is a schematic and is used only for
# the order of the wheels along the central axis.
R_TERRA = 750.0             # mm, pitch radius of the hour wheel R2      odhad
WALL = 1200.0               # thickness of the tower wall                predpoklad
NICHE = 500.0               # depth of the vaulted recess of the astrario predpoklad
FLOOR = -1200.0             # floor of the clock room below the centre   odhad
BACK = WALL - NICHE         # sheet-metal back of the recess

# proportions read from the photographs, in units of R_TERRA (foto)
K_H4 = 1.13                 # arbor 4 (hub of R9 on the upper bars) above the centre
K_R9 = 0.78                 # wheel R9 of 180 teeth
K_R3 = 0.25                 # R3 = R4
K_R7 = 0.90                 # LUNA
K_R17 = 0.85                # DRAGO
PHI_R1 = 17.0               # R1 meshes 17 degrees from the top of TERRA

# stations along the central axis, mm behind the outer face of the wall; the order
# TERRA - R9 - R3 - LUNA - SOLE - DRAGO from the room to the dial follows Ferraroni
YS = dict(drak=BACK + 90, a8=BACK + 180, slunce=BACK + 300, mesic=BACK + 420, r3=BACK + 520,
          r9=BACK + 610, zeme=BACK + 700, buben=BACK + 870)

# the movement (going and striking train in one iron cage)
XM = 350.0                  # sideways offset of the cage from the central axis  predpoklad
Y0 = 4200.0                 # end of the cage that faces the dial                predpoklad
MW, ML = 1000.0, 1350.0     # width and length of the cage                       odhad
ZR0, ZR1 = -430.0, 430.0    # underside of the bottom rails, top of the top rails
BOX = -540.0                # top of the wooden box the cage stands on


def turns_per_day(model):
    """Signed local Z turns, solved from the hourly input and the actual meshes."""
    sys.path.insert(0, ROOT)
    from tools.periody import Solver

    train = Solver(model)
    train.solve()
    if train.problems or set(train.seeds) != {"h-stroj"}:
        raise ValueError(f"Expected a single hourly input: {train.seeds}, {train.problems}")
    rates = {}
    for h in train.H:
        rate, known = train.relative(h)
        # Solver uses clockwise positive. The two perpendicular meshes leave
        # the transverse pair ambiguous. At +X on R12 and +Y on R13 the
        # contact velocities both point down, so R13 turns about -X.
        if h == "h-pricna":
            local = -abs(rate)
        elif h == "h-sroub":
            local = abs(rate)
        elif known:
            local = -rate
        else:
            raise ValueError(f"Unknown direction: {h}")
        rates[h] = float(local)
    return rates


def teeth(model):
    return {p["id"]: p["zuby"] for p in model["stroj"]["prvky"] if "zuby" in p}


def pair(d, za, zb):
    """Pitch radii of two meshing wheels from their centre distance."""
    return d * za / (za + zb), d * zb / (za + zb)


def mesh_phase(phi, a1, z1, z2):
    """Rotation of wheel 2 so that its tooth gap faces a tooth of wheel 1.

    phi = direction from wheel 1 to wheel 2, a1 = rotation of wheel 1 (radians).
    """
    # The two signed tooth offsets at the contact add to half a pitch.
    return phi + math.pi - math.pi / z2 + (phi - a1) * z1 / z2


# --------------------------------------------------------------------------- state
def state(when):
    """Mean positions for a moment (UTC): angles in degrees clockwise from the top.

    Mean longitudes only (no equation of centre): the clock itself shows mean motions.
    """
    d = (when - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0
    sun = (280.460 + 0.9856474 * d) % 360
    moon = (218.316 + 13.176396 * d) % 360
    node = (125.045 - 0.0529539 * d) % 360
    local = when + dt.timedelta(hours=1)                  # central European time
    hour = local.hour + local.minute / 60
    return {
        "okamzik_utc": when.isoformat(timespec="minutes"),
        "hodiny": round((hour - 12) / 24 * 360 % 360, 3),   # XII at the top, clockwise
        "slunce": round(-sun % 360, 3),                     # Aries at the top, anticlockwise
        "mesic": round(-moon % 360, 3),
        "drak": round(-node % 360, 3),                      # head = ascending node
        "delka_slunce": round(sun, 2), "delka_mesice": round(moon, 2), "delka_uzlu": round(node, 2),
    }


# --------------------------------------------------------------------------- geometry
def count_wheel_notches():
    """Notches of the count wheel as (start, width) angles, and the blows of one turn.

    A.R.A.S.S. (2022, p. 22): the wheel was remade for the reform of 1786 and strikes two systems
    at once. From one to six the French and the Italian count agree and "two full sectors of
    equal width follow each other"; from seven on the French count runs to twelve while the
    Italian count starts again from one. Two mirrored halves make the 24 hours. One half thus
    reads 1-1, 2-2, ... 6-6, 7-1, 8-2, ... 12-6: 120 blows, 240 in a turn. The width of the
    notches is not documented; here a notch is one blow wide, so an hour of one blow is a
    notch with no land before it.
    """
    lands = [v for n in range(1, 7) for v in (n, n)] + [v for n in range(7, 13) for v in (n, n - 6)]
    gap = 1.0                                       # width of a notch in units of one blow
    unit = math.pi / sum(lands)
    out, a = [], -math.pi / 2                       # the first half starts at the bottom
    for _ in range(2):
        for ln in lands:
            a += (ln - gap) * unit
            out.append([round(a % (2 * math.pi), 5), round(gap * unit, 5)])
            a += gap * unit
    return out, 2 * sum(lands)


def geometry(model, st):
    z = teeth(model)
    rings = [r for p in model["stroj"]["prvky"] if p["id"] == "cifernik" for r in p["prstence"]]
    rad = math.radians

    # ---------------------------------------------------------------- astrario
    r2 = R_TERRA
    r1 = r2 * z["p-stroj"] / z["kolo-zeme"]
    h4 = K_H4 * R_TERRA
    r10, r11 = pair(h4, z["p-slunce"], z["kolo-slunce"])
    r9 = K_R9 * R_TERRA
    r8 = r9 * z["p-vlozeny"] / z["kolo-30d"]
    r3 = r4 = K_R3 * R_TERRA
    r5 = r4 * z["kolo-mesic-37"] / z["kolo-vlozene"]
    r7 = K_R7 * R_TERRA
    r6 = r7 * z["p-mesic"] / z["kolo-mesic"]
    r17 = K_R17 * R_TERRA
    rworm = 30.0
    h9 = r17 + rworm
    y9, y8 = YS["drak"], YS["a8"]
    r14, r15 = pair(math.hypot(y8 - y9, h4 - h9), z["p-drak-18"], z["kolo-drak-24"])
    r12 = r13 = 45.0
    y12 = y8 + r13 + 17.0
    xd = 430.0                                      # station of R14/R15 on the cross arbors

    # arbor 3 is 2*r3 from the centre and r8+r9 from arbor 4; arbor 6 is r6+r7 from the
    # centre and r4+r5 from arbor 3. Their positions follow from the meshes, not from a photograph.
    side = -1.0
    d23, d34, d26, d36 = r3 + r4, r8 + r9, r6 + r7, r4 + r5
    t3 = math.acos((d23 ** 2 + h4 ** 2 - d34 ** 2) / (2 * d23 * h4))
    t6 = t3 - math.acos((d23 ** 2 + d26 ** 2 - d36 ** 2) / (2 * d23 * d26))
    c2, c4 = (0.0, 0.0), (0.0, h4)
    c3 = (side * d23 * math.sin(t3), d23 * math.cos(t3))
    c6 = (side * d26 * math.sin(t6), d26 * math.cos(t6))
    c1 = (-(r1 + r2) * math.sin(rad(PHI_R1)), (r1 + r2) * math.cos(rad(PHI_R1)))

    def way(a, b):
        return math.atan2(b[1] - a[1], b[0] - a[0])

    # rotations: hand tubes from the state, the rest phased so that the teeth interleave
    a2 = -rad(st["hodiny"])
    a7 = -rad(st["mesic"])
    a11 = -rad(st["slunce"])
    a17 = -rad(st["drak"])
    a1 = mesh_phase(way(c2, c1), a2, z["kolo-zeme"], z["p-stroj"])
    a3 = a2
    a4 = mesh_phase(way(c2, c3), a3, z["kolo-hnaci"], z["kolo-vlozene"])
    a5 = mesh_phase(way(c3, c6), a4, z["kolo-vlozene"], z["kolo-mesic-37"])
    a6 = mesh_phase(way(c2, c6), a7, z["kolo-mesic"], z["p-mesic"])
    a9 = mesh_phase(way(c3, c4), a4, z["p-vlozeny"], z["kolo-30d"])
    a10 = mesh_phase(way(c2, c4), a11, z["kolo-slunce"], z["p-slunce"])

    # Local XY of the cross shafts corresponds to world -Z, +Y.
    a15 = mesh_phase(math.atan2(y9 - y8, h4 - h9), 0, z["p-drak-18"], z["kolo-drak-24"])
    # Centre the thread in a gap at the top of R17.
    worm_phase = (math.pi / 2 - a17) * z["kolo-drak"] + math.pi

    def wheel(id_, name, arbor, kind, zz, r, at, rot=0.0, mat="cerne", **kw):
        d = dict(id=id_, name=name, arbor=arbor, kind=kind, z=zz, r=round(r, 2), at=round(at, 1),
                 rot=round(rot, 5), mat=mat)
        if kind == "lantern" and arbor.startswith("h-"):
            d["trundle"] = round(min(12, 0.32 * math.tau * r / zz), 2)
        d.update(kw)
        return d

    big = dict(form="mesh", th=14.0)
    wheels = [
        wheel("p-stroj", "R1", "h-stroj", "lantern", z["p-stroj"], r1, YS["zeme"], a1, length=60),
        wheel("kolo-zeme", "R2", "h-cas", "flat", z["kolo-zeme"], r2, YS["zeme"], a2, rim=105, spokes=8, **big),
        wheel("kolo-hnaci", "R3", "h-cas", "flat", z["kolo-hnaci"], r3, YS["r3"], a3, rim=32, spokes=4, **big),
        wheel("kolo-vlozene", "R4", "h-vlozena", "flat", z["kolo-vlozene"], r4, YS["r3"], a4, rim=32, spokes=4, **big),
        wheel("kolo-mesic-37", "R5", "h-predloha", "flat", z["kolo-mesic-37"], r5, YS["r3"], a5, rim=32, spokes=4,
              **big),
        wheel("p-mesic", "R6", "h-predloha", "lantern", z["p-mesic"], r6, YS["mesic"], a6, length=60),
        wheel("kolo-mesic", "R7", "h-mesic", "flat", z["kolo-mesic"], r7, YS["mesic"], a7, rim=70, spokes=6, **big),
        wheel("p-vlozeny", "R8", "h-vlozena", "lantern", z["p-vlozeny"], r8, YS["r9"], a4, length=60),
        wheel("kolo-30d", "R9", "h-30d", "flat", z["kolo-30d"], r9, YS["r9"], a9, rim=80, spokes=4, **big),
        wheel("p-slunce", "R10", "h-30d", "lantern", z["p-slunce"], r10, YS["slunce"], a10, length=60),
        wheel("kolo-slunce", "R11", "h-slunce", "flat", z["kolo-slunce"], r11, YS["slunce"], a11, rim=70, spokes=6,
              **big),
        wheel("p-drak-a", "12", "h-30d", "pin", z["p-drak-a"], r12, y12, 0.0, length=17),
        wheel("p-drak-b", "13", "h-pricna", "lantern", z["p-drak-b"], r13, r12, math.pi / 8, length=60, trundle=9),
        wheel("p-drak-18", "R14", "h-pricna", "lantern", z["p-drak-18"], r14, xd, 0.0, length=60),
        wheel("kolo-drak-24", "R15", "h-sroub", "flat", z["kolo-drak-24"], r15, xd, a15, rim=24, spokes=4, **big),
        wheel("sroub-drak", "16", "h-sroub", "worm", 1, rworm, 0.0, worm_phase % math.tau, length=150,
              lead=round(2 * math.pi * r17 / z["kolo-drak"], 2)),
        wheel("kolo-drak", "R17", "h-drak", "flat", z["kolo-drak"], r17, y9, a17, rim=70, spokes=6, **big),
    ]

    # arbors: axis "y" = parallel to the central axis at (x, z), "x" = cross arbor at (y, z)
    front = {"h-cas": -330.0, "h-mesic": -250.0, "h-slunce": -175.0, "h-drak": -95.0}

    def arbor(id_, label, x, zz, span, d, coll="astrario", **kw):
        a = dict(id=id_, label=label, axis="y", x=round(x, 1), z=round(zz, 1), span=[round(v, 1) for v in span],
                 d=d, coll=coll)
        a.update(kw)
        return a

    arbors = [
        arbor("h-stroj", "1", c1[0], c1[1], [YS["zeme"] - 40, YS["zeme"] + 95], 30,
              pozn="short arbor of R1; the long inclined time arbor from the movement joins it"),
        arbor("h-cas", "2", 0, 0, [front["h-cas"], YS["buben"] + 170], 50),
        arbor("h-mesic", "7", 0, 0, [front["h-mesic"], YS["mesic"] + 50], 84, bore=54),
        arbor("h-slunce", "5", 0, 0, [front["h-slunce"], YS["slunce"] + 50], 118, bore=88),
        arbor("h-drak", "10", 0, 0, [front["h-drak"], y9 + 50], 152, bore=122),
        arbor("h-vlozena", "3", c3[0], c3[1], [YS["r3"] - 55, YS["r9"] + 55], 30),
        arbor("h-predloha", "6", c6[0], c6[1], [YS["mesic"] - 55, YS["r3"] + 55], 30),
        arbor("h-30d", "4", 0, h4, [y12 - 8, YS["zeme"] + 90], 40),
        dict(id="h-pricna", label="8", axis="x", z=round(h4, 1), y=y8, span=[r12 - 40, xd + 90], d=34,
             coll="astrario"),
        dict(id="h-sroub", label="9", axis="x", z=round(h9, 1), y=y9, span=[-170, xd + 90], d=34, coll="astrario"),
    ]

    # ---------------------------------------------------------------- movement
    # Arbors run lengthwise, stacked on the centre bars of the cage: the going train in the
    # half that faces the dial, the striking train in the other half. Positions and sizes are
    # read from the photographs; the numbers of teeth are not known and are chosen for the look.
    y1, ym = Y0 + ML, Y0 + ML / 2
    top = ZR0 + 60.0                                # top of the bottom rails
    gz1 = top + 160.0                               # going barrel arbor: one turn an hour
    g_r1, g_p2, g_r2, g_p3 = 195.0, 26.0, 200.0, 25.0
    gz2 = gz1 + g_r1 + g_p2
    gx3 = 80.0
    gz3 = gz2 + math.sqrt((g_r2 + g_p3) ** 2 - gx3 ** 2)
    g_ring, g_wp = 250.0, 40.0                      # winding wheel on the barrel and its pinion
    sz1 = top + 105.0                               # striking barrel arbor
    s_r1, s_p2, s_r2, s_p3 = 325.0, 36.0, 190.0, 28.0
    sz2 = sz1 + s_r1 + s_p2
    sx3 = 150.0
    sz3 = sz2 + math.sqrt((s_r2 + s_p3) ** 2 - sx3 ** 2)
    s_ring, s_wp = 262.0, 38.0
    c_r = 335.0                                     # count wheel
    c_p = sz2 - sz1 - c_r                           # its pinion on the barrel arbor
    notches, blows = count_wheel_notches()
    iron = dict(mat="zelezo")
    arbors += [
        arbor("j-buben", "J1", XM, gz1, [Y0 - 85, ym + 14], 44, "stroj"),
        arbor("j-druhe", "J2", XM, gz2, [Y0 - 10, ym + 14], 34, "stroj"),
        arbor("j-krok", "J3", XM + gx3, gz3, [Y0 - 75, Y0 + 420], 28, "stroj"),
        arbor("j-natah", "JN", XM - (g_ring + g_wp), gz1, [Y0 - 75, Y0 + 245], 30, "stroj"),
        arbor("j-kotva", "JK", XM - 15, 620.0, [Y0 - 135, Y0 + 40], 24, "stroj"),
        arbor("b-buben", "B1", XM, sz1, [ym - 14, y1 + 100], 44, "stroj"),
        arbor("b-druhe", "B2", XM, sz2, [ym - 14, y1 + 10], 34, "stroj"),
        arbor("b-vetrnik", "B3", XM + sx3, sz3, [ym - 14, y1 - 60], 24, "stroj"),
        arbor("b-zaverka", "BZ", XM, sz2, [y1 + 14, y1 + 100], 30, "stroj"),
        arbor("b-natah", "BN", XM - math.hypot(s_ring + s_wp, 0), sz1, [y1 - 245, y1 + 75], 30, "stroj"),
    ]
    wheels += [
        wheel("j-kolo-hlavni", "J1", "j-buben", "flat", 60, g_r1, Y0 + 110, 0.0, form="square", rim=46, spokes=4,
              th=16.0, **iron),
        wheel("j-kolo-natah", "J1n", "j-buben", "flat", 75, g_ring, Y0 + 200, 0.0, form="square", rim=36, spokes=4,
              th=14.0, **iron),
        wheel("j-p-natah", "JN", "j-natah", "lantern", 12, g_wp, Y0 + 200, 0.0, length=50, **iron),
        wheel("j-buben-lano", "J1b", "j-buben", "barrel", 0, 110.0, Y0 + 440, 0.0, mat="drevo", length=380),
        wheel("j-p-druhy", "J2p", "j-druhe", "lantern", 8, g_p2, Y0 + 110, 0.0, length=55, **iron),
        wheel("j-kolo-druhe", "J2", "j-druhe", "flat", 64, g_r2, Y0 + 330, 0.0, form="square", rim=40, spokes=4,
              th=14.0, **iron),
        wheel("j-p-krok", "J3p", "j-krok", "lantern", 8, g_p3, Y0 + 330, 0.0, length=50, **iron),
        wheel("j-kolo-kolickove", "J3", "j-krok", "pinface", 30, 100.0, Y0 - 50, 0.0, length=26, **iron),
        wheel("b-kolo-hlavni", "B1", "b-buben", "flat", 72, s_r1, y1 - 600, 0.0, form="square", rim=55, spokes=4,
              th=18.0, pins=8, **iron),
        wheel("b-buben-lano", "B1b", "b-buben", "barrel", 0, 150.0, y1 - 380, 0.0, mat="drevo", length=340),
        wheel("b-kolo-natah", "B1n", "b-buben", "flat", 69, s_ring, y1 - 150, 0.0, form="square", rim=30, spokes=4,
              th=14.0, mat="mosaz"),
        wheel("b-p-natah", "BN", "b-natah", "lantern", 10, s_wp, y1 - 150, 0.0, length=50, **iron),
        wheel("b-p-zaverka", "B1z", "b-buben", "flat", 18, c_p, y1 + 75, 0.0, form="round", rim=6, spokes=0,
              th=18.0, hub=14.0, **iron),
        wheel("b-p-druhy", "B2p", "b-druhe", "lantern", 8, s_p2, y1 - 600, 0.0, length=60, **iron),
        wheel("b-kolo-druhe", "B2", "b-druhe", "flat", 54, s_r2, y1 - 110, 0.0, form="square", rim=34, spokes=4,
              th=14.0, **iron),
        wheel("b-obruc", "B2o", "b-druhe", "hoop", 0, 125.0, y1 - 210, 0.0, **iron),
        wheel("b-p-vetrnik", "B3p", "b-vetrnik", "lantern", 8, s_p3, y1 - 110, 0.0, length=50, **iron),
        wheel("b-vetrnik", "B3", "b-vetrnik", "fly", 0, 105.0, y1 - 330, 0.0, length=200, **iron),
        wheel("b-kolo-zaverkove", "BZ", "b-zaverka", "count", 240, c_r, y1 + 75, 0.0, rim=52, notch=22,
              zarezy=notches, th=10.0, **iron),
    ]
    movement = dict(
        x=XM, y0=Y0, sirka=MW, delka=ML, zr0=ZR0, zr1=ZR1, podstavec=BOX,
        kyvadlo=dict(x=XM - 190.0, y=Y0 - 150.0, zaves=640.0, cocka=ZR0 - 200.0, r=150.0),
        kotva=dict(x=XM - 15.0, z=620.0, y=Y0 - 92.0),
        kolickove=dict(x=XM + gx3, z=round(gz3, 1), r=100.0, koliku=30),
        uderu_za_otacku=blows,
        puvod=("odhad z fotografií: šířka klece podle postav a ruky na klice ±20 %; poměry klece, "
               "závěrkového kola, kolíčkového kola a kyvadla odměřeny na snímcích; počty zubů jicího a "
               "bicího stroje žádný pramen neuvádí a jsou zvoleny jen pro vzhled"),
    )

    def ring(druh, i=0):
        return [r for r in rings if r["druh"] == druh][i]

    hours, names = ring("hodiny"), ring("napis", 0)
    deg1, deg10 = ring("stupne", 0), ring("stupne", 1)
    zod, cal = ring("zverokruh"), ring("napis", 1)
    lun = ring("lunace")
    discs = [r for r in rings if r["druh"] == "kotouc"]
    dial = dict(
        r_paint=hours["vnejsi"] / 2,
        r=dict(hours=[hours["vnejsi"] / 2, hours["vnitrni"] / 2], names=[names["vnejsi"] / 2, names["vnitrni"] / 2],
               deg1=[deg1["vnejsi"] / 2, deg1["vnitrni"] / 2], deg10=[deg10["vnejsi"] / 2, deg10["vnitrni"] / 2],
               zodiac=[zod["vnejsi"] / 2, zod["vnitrni"] / 2], calendar=[cal["vnejsi"] / 2, cal["vnitrni"] / 2]),
        sign_names=names["texty"], month_names=cal["texty"],
        frame=dict(r_out=4550.0, depth=250.0, puvod="odmereno: rám je na fotografii široký asi 0,45 m; "
                   "prameny uvádějí s rámem 8,40–8,44 m"),
        sun_disc=dict(r=lun["vnejsi"] / 2, r_scale_in=lun["vnitrni"] / 2, y=-175.0),
        moon_disc=dict(r=discs[0]["vnejsi"] / 2, hole_r=225.0, hole_at=700.0, y=-250.0, puvod="odmereno"),
        earth=dict(r=discs[1]["vnejsi"] / 2, y=-330.0),
        window=dict(w=760.0, h=300.0, puvod="foto: okénko v číselníku nad kotouči (A.R.A.S.S. 2022, s. 13)"),
        hand_tip=3900.0,
    )
    astrario = dict(
        r_zeme=R_TERRA, stanice=YS, zada=BACK, h4=round(h4, 1), h9=round(h9, 1), xd=xd, y8=y8, y9=y9,
        c1=[round(v, 1) for v in c1], c3=[round(v, 1) for v in c3], c6=[round(v, 1) for v in c6],
        vyklenek=dict(pul_sirka=900.0, pata=1250.0, vrchol=1700.0),
        pasy_y=[YS["mesic"] + 50, YS["r3"] + 45, YS["zeme"] + 62, YS["zeme"] + 92], pasy_z=870.0,
        sloupky=dict(svetlost=1424.0, sirka=188.0, y=[BACK + 1000, BACK + 1180], vrch=1900.0),
        tram=dict(z=[-230.0, -45.0]),
        buben=dict(r=200.0, sirka=110.0, y=YS["buben"]),
        hodina=round((st["hodiny"] / 15 + 12) % 24, 3),
        puvod=("foto: věnce s nápisy TERRA, LUNA, SOLE, DRAGO a hodinami 1–24, kolo R9 nahoře na pásech, "
               "pastorek R1 vpravo od vrcholu kola TERRA, dřevěný buben s lankem na ose, trám a sloupky, "
               "nýtovaný plech vzadu; průměr kola TERRA je odhad ±15 %, polohy hřídelí 3 a 6 plynou ze záběrů"),
    )
    return dict(
        popis="3D model orloje na Torrazzu v Cremoně; délky v mm",
        meritko=dict(r_zeme=R_TERRA, puvod="odhad: žádný pramen neuvádí rozměr stroje; poměry z fotografií"),
        zed=dict(tloustka=WALL, rozmer=11000.0, vyklenek=NICHE, puvod="predpoklad"),
        podlaha=dict(z=FLOOR, puvod="odhad z fotografií astraria"),
        stav=st, dial=dial, astrario=astrario, stroj=movement, arbors=arbors, wheels=wheels,
    )


# --------------------------------------------------------------------------- textures
SERIF = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
SYMBOLS = "/System/Library/Fonts/Apple Symbols.ttf"
SIGNS = ["beran", "byk", "blizenci", "rak", "lev", "panna", "vahy", "stir", "strelec", "kozoroh", "vodnar", "ryby"]
GLYPHS = "♈♉♊♋♌♍♎♏♐♑♒♓"
MONTHS = ["ianuarius", "februarius", "martius", "aprilis", "maius", "iunius", "iulius", "augustus",
          "september", "october", "november", "december"]
MDAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
ROMAN = ["I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV"]

PAPER, WHITE, INK = (236, 232, 238), (250, 249, 251), (58, 56, 66)
LAVENDER, CREAM, RED, GREY = (146, 154, 180), (247, 232, 205), (206, 72, 52), (110, 108, 124)
GOLD = (226, 196, 118)
BRONZE, PALE = (34, 42, 36), (226, 230, 224)


class Polar:
    """Drawing in polar coordinates: angle in degrees clockwise from the top, radius in mm."""

    def __init__(self, n, r_mm, bg=(0, 0, 0, 0)):
        self.n, self.k = n, n / 2 / r_mm
        self.img = Image.new("RGBA", (n, n), bg)
        self.d = ImageDraw.Draw(self.img)

    def xy(self, r, a):
        t = math.radians(a)
        return self.n / 2 + r * self.k * math.sin(t), self.n / 2 - r * self.k * math.cos(t)

    def disc(self, r, fill):
        c, q = self.n / 2, r * self.k
        self.d.ellipse([c - q, c - q, c + q, c + q], fill=fill)

    def circle(self, r, colour=INK, w=3):
        c, q = self.n / 2, r * self.k
        self.d.ellipse([c - q, c - q, c + q, c + q], outline=colour, width=w)

    def sector(self, r0, r1, a0, a1, fill):
        steps = max(2, int(abs(a1 - a0) / 0.25))
        pts = [self.xy(r1, a0 + (a1 - a0) * i / steps) for i in range(steps + 1)]
        pts += [self.xy(r0, a1 + (a0 - a1) * i / steps) for i in range(steps + 1)]
        self.d.polygon(pts, fill=fill)

    def line(self, r0, r1, a, colour=INK, w=3):
        self.d.line([self.xy(r0, a), self.xy(r1, a)], fill=colour, width=w)

    def text(self, s, r, a, size_mm, colour=INK, font=SERIF, flip=False, spacing=1.0):
        """Text along the arc centred on angle a; tops outwards, or inwards when flipped."""
        f = ImageFont.truetype(font, max(8, int(size_mm * self.k)))
        widths = [f.getlength(ch) * spacing for ch in s]
        total = sum(widths)
        pos = -total / 2
        for ch, w in zip(s, widths):
            mid = pos + w / 2
            da = math.degrees(mid / (r * self.k))
            ang = a - da if flip else a + da
            self.glyph(ch, r, ang, f, colour, flip)
            pos += w

    def glyph(self, ch, r, a, f, colour, flip=False):
        box = f.getbbox(ch)
        w, h = int(box[2] - box[0]) + 8, int(f.size * 1.4)
        tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((w / 2, h / 2), ch, font=f, fill=colour, anchor="mm")
        tile = tile.rotate(-a + (180 if flip else 0), expand=True, resample=Image.Resampling.BICUBIC)
        x, y = self.xy(r, a)
        self.img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))


def flipped(a):
    """Labels in the lower part of the dial are turned to stay readable (as on the dial)."""
    return 100 < a % 360 < 260


def dial_texture(g, n=4096):
    R = g["r"]
    p = Polar(n, g["r_paint"])
    # 1 hours I-XXIV, XII at the top, clockwise
    p.disc(R["hours"][0], PAPER)
    for h in range(24):
        a = (h + 1 - 12) * 15
        p.text(ROMAN[h], sum(R["hours"]) / 2, a, 250, spacing=1.02)
    # 2 names of the signs with their symbols, Aries from the top anticlockwise
    p.disc(R["names"][0], WHITE)
    for i, s in enumerate(SIGNS):
        a0 = -30 * i
        p.line(R["names"][1], R["names"][0], a0, GREY, 4)
        mid = a0 - 15
        fl = flipped(mid)
        p.text(g["sign_names"][s], sum(R["names"]) / 2, mid + 3, 170, flip=fl, spacing=1.06)
        f = ImageFont.truetype(SYMBOLS, int(200 * p.k))
        p.glyph(GLYPHS[i], sum(R["names"]) / 2, a0 - 27, f, INK, fl)
    # 3 degrees, 30 black and white divisions to a sign
    p.disc(R["deg1"][0], WHITE)
    for d in range(360):
        if d % 2 == 0:
            p.sector(R["deg1"][1], R["deg1"][0], -d, -d - 1, INK)
    # 4 tens of degrees
    p.disc(R["deg10"][0], WHITE)
    for d in range(360):
        if d % 10 == 0 and d % 30:
            p.text(str(d % 30), sum(R["deg10"]) / 2, -d, 80, GREY, flip=flipped(-d))
    # 5 zodiac band, grey-blue with golden figures and stars (photographs of the dial);
    #   the painted figures are replaced by the symbols
    p.disc(R["zodiac"][0], LAVENDER)
    rnd = random.Random(1583)
    for _ in range(260):
        rr = rnd.uniform(R["zodiac"][1] + 40, R["zodiac"][0] - 40)
        x, y = p.xy(rr, rnd.uniform(0, 360))
        q = rnd.choice((2, 3, 3, 5))
        p.d.ellipse([x - q, y - q, x + q, y + q], fill=CREAM)
    f = ImageFont.truetype(SYMBOLS, int(760 * p.k))
    for i in range(12):
        mid = -30 * i - 15
        p.glyph(GLYPHS[i], sum(R["zodiac"]) / 2, mid, f, GOLD, flipped(mid))
    # 6-8 calendar: months, days in pairs, decades; 21 March under the first point of Aries
    r_out, r_in = R["calendar"]
    r_m, r_d = r_out - 210, r_out - 270          # widths 21, 6 and 9 cm
    p.disc(r_out, WHITE)
    step = 360 / 365
    start = -(31 + 28 + 20) * step               # angle of 1 January, anticlockwise positive
    day = 0
    for m, nd in enumerate(MDAYS):
        a0 = -(start + day * step)
        a1 = -(start + (day + nd) * step)
        p.line(r_d, r_out, a0, GREY, 3)
        mid = (a0 + a1) / 2
        p.text(g["month_names"][MONTHS[m]], (r_out + r_m) / 2, mid, 120, flip=flipped(mid), spacing=1.1)
        for k in range(0, nd, 2):                # one division = two days
            if (k // 2) % 2 == 0:
                p.sector(r_d, r_m, -(start + (day + k) * step), -(start + (day + min(k + 2, nd)) * step), RED)
        for dec in (10, 20, nd):
            ad = -(start + (day + dec) * step)
            p.text(str(dec), (r_d + r_in) / 2, ad + (1.2 if not flipped(ad) else -1.2), 62, GREY, flip=flipped(ad))
        day += nd
    p.disc(r_in, (232, 230, 240))
    for key in ("hours", "names", "deg1", "deg10", "zodiac", "calendar"):
        p.circle(R[key][0], GREY, 4)
    p.circle(r_m, GREY, 3)
    p.circle(r_d, GREY, 3)
    p.circle(r_in, GREY, 4)
    # service window in the dial, above the discs; its top lies on the ring of decades
    w = g["window"]
    x0, y0 = p.xy(math.hypot(w["w"] / 2, r_d), -math.degrees(math.atan2(w["w"] / 2, r_d)))
    x1, y1 = x0 + w["w"] * p.k, y0 + w["h"] * p.k
    p.d.rectangle([x0, y0, x1, y1], outline=INK, width=4)
    return p.img


def sun_texture(g, moon, n=2048):
    """Solar disc, the Sun hand at the top. Lunation scale of 29 1/2 divisions, anticlockwise."""
    r, r_in = g["r"], g["r_scale_in"]
    p = Polar(n, r)
    p.disc(r, BRONZE)
    # field seen through the opening of the lunar disc: light opposite the Sun, dark at the Sun.
    # The sources do not describe it; an eccentric light disc is assumed.
    c, h = 450.0, moon["hole_at"]
    rho = math.hypot(h, c)
    mask = Image.new("L", (n, n), 0)
    md = ImageDraw.Draw(mask)
    cx, cy = p.xy(c, 180)
    md.ellipse([cx - rho * p.k, cy - rho * p.k, cx + rho * p.k, cy + rho * p.k], fill=255)
    clip = Image.new("L", (n, n), 0)
    q = (moon["r"] - 40) * p.k
    ImageDraw.Draw(clip).ellipse([n / 2 - q, n / 2 - q, n / 2 + q, n / 2 + q], fill=255)
    light = Image.new("RGBA", (n, n), PALE + (255,))
    p.img.paste(light, (0, 0), Image.composite(mask, Image.new("L", (n, n), 0), clip))
    p.d = ImageDraw.Draw(p.img)
    part = 360 / 29.5
    for k in range(30):
        p.line(r_in, r, -k * part, PALE, 3)
    for k in range(1, 30):
        a = -(k - 0.5) * part
        p.text(str(k), (r + r_in) / 2, a, 95, PALE)
    p.circle(r_in, PALE, 3)
    p.circle(r - 6, PALE, 3)
    return p.img


def moon_texture(g, n=1024):
    p = Polar(n, g["r"])
    p.disc(g["r"], (40, 48, 41))
    p.circle(g["r"] - 8, (70, 80, 70), 3)
    return p.img


def main():
    when = dt.datetime(2026, 12, 21, 14, 0)
    if len(sys.argv) > 1:
        when = dt.datetime.fromisoformat(sys.argv[1])
    model = yaml.safe_load(open(os.path.join(ROOT, "examples", "cremona-torrazzo.yaml"), encoding="utf-8"))
    params = geometry(model, state(when))
    params["turns_per_day"] = turns_per_day(model)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, ensure_ascii=False, indent=1)
    dial_texture(params["dial"]).save(os.path.join(OUT, "dial.png"))
    sun_texture(params["dial"]["sun_disc"], params["dial"]["moon_disc"]).save(os.path.join(OUT, "sun-disc.png"))
    moon_texture(params["dial"]["moon_disc"]).save(os.path.join(OUT, "moon-disc.png"))
    for w in params["wheels"]:
        print(f'{w["name"]:>4} {w["kind"]:<9} z={w["z"]:<4} r={w["r"]:8.1f} mm   {w["arbor"]}')
    print("state:", params["stav"])


if __name__ == "__main__":
    main()
