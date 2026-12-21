#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Parameters and dial textures for the 3D model of the Fanzago clock in Clusone.

Reads the layer A description (examples/clusone-fanzago.yaml), adds the dimensions the
notation does not carry and writes

    build/params.json        geometry for build_blender.py, every group with its origin
    build/ring.png           fixed hour ring
    build/zodiac.png         turning disc with months, signs and hours of darkness
    build/sun-disc.png       disc of the Sun pointer with the scale of the Moon's age
    build/moon-disc.png      central disc with the figure of aspects

Run with the system Python (needs PyYAML and Pillow), then run build_blender.py in Blender.
An ISO moment in UTC may be given as the only argument; the default is the moment of the
author's photograph of the dial, so that the preview can be compared with it.

Origin of a value (key `puvod`):
    dolozeno    stated by a source (tooth counts, diameter of the dial, width of the hour ring)
    zapis       diameters of the bands as recorded in the layer A description (measured there)
    foto        proportion read from the author's photographs of 14 August 2018
    odhad       absolute size judged from those photographs
    rukopis     arrangement taken from the manuscript sheet of c. 1800
    predpoklad  assumed by the author of the model; not documented
"""
import datetime as dt
import json
import math
import os
import sys

import yaml
from PIL import Image, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "build")
sys.path.insert(0, os.path.dirname(HERE))
from textures import SYMBOLS, Polar  # noqa: E402

# --------------------------------------------------------------------------- scale
# No source states a dimension of the movement. The length of the cage is an estimate; the
# other sizes follow from proportions measured on the photographs (README, "Fotografie
# stroje"). The overall photograph was taken close to the cage, so sizes in the plane of the
# arbors are scaled by the ratio of the centre bars to the front posts (0.8).
CAGE_L, CAGE_W, CAGE_H = 1450.0, 1050.0, 1200.0   # along the arbors, across, height   odhad / foto
WALL = 800.0                # thickness of the tower wall                              predpoklad
GAP = 425.0                 # from the wall to the end bar of the cage                 odhad
RECESS = 120.0              # depth of the round recess that holds the turning disc    predpoklad

# modules read from the close-ups of the wheels by the wall, scaled by the going barrel (190 mm)
M_SUN = 3.4                 # wheels of 57 and 59 teeth and the conical pinion         odhad
M_IN = 4.6                  # pinion of 8 and wheel of 32                              odhad
M_FINE = 1.5                # train to the zodiac: 20/40, 15/36, 26/67                 odhad
PLANET_AT = 200.0           # direction of arbor A on the Sun wheel, degrees           predpoklad

# stations along the central axis, mm behind the inner face of the wall
ST = dict(mustek=190.0, k67=225.0, k36=248.0, k57=278.0, k40=306.0, k59=332.0, p19=307.0, k32=366.0, vnejsi=396.0)
DROP = 90.0                 # the striking barrel lies lower than the going barrel     foto
P19_LEN = 78.0
Y_PHASE = -62.0             # plane of the phase wheels F and G inside the drum of the Sun disc


def turns_per_day(model):
    """Signed turns about local Z in a day (anticlockwise on the dial is positive).

    Solved by tools/periody.py from the two-hour input and the meshes. Arbors carried by an
    arm get their rate relative to that arm, which is how they are parented in the scene.
    """
    sys.path.insert(0, ROOT)
    from tools.periody import Solver

    train = Solver(model)
    train.solve()
    if train.problems or set(train.seeds) != {"h-cas"}:
        raise ValueError(f"Expected a single two-hour input: {train.seeds}, {train.problems}")
    rates = {}
    for h in train.H:
        rate, known = train.relative(h)
        if not known:
            raise ValueError(f"Unknown direction: {h}")
        rates[h] = float(-rate)                           # the solver counts clockwise as positive
    return rates


def teeth(model):
    return {p["id"]: p["zuby"] for p in model["stroj"]["prvky"] if "zuby" in p}


def mesh_phase(phi, a1, z1, z2):
    """Rotation of wheel 2 so that its tooth gap faces a tooth of wheel 1.

    phi = direction from wheel 1 to wheel 2, a1 = rotation of wheel 1 (radians).
    """
    # The two signed tooth offsets at the contact add to half a pitch.
    return phi + math.pi - math.pi / z2 + (phi - a1) * z1 / z2


# --------------------------------------------------------------------------- state
def civil(when):
    """Central European civil time for a moment in UTC (summer time by the EU rule)."""
    def last_sunday(month):
        d = dt.datetime(when.year, month, 31, 1)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)

    summer = last_sunday(3) <= when < last_sunday(10)
    return when + dt.timedelta(hours=2 if summer else 1)


def state(when):
    """Positions for a moment (UTC): angles in degrees clockwise from the top.

    Mean longitudes only: the clock shows mean motions. The pointer of the Sun reads civil
    time on the fixed ring, noon at the top, as on the photograph of 14 August 2018.
    """
    d = (when - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0
    sun = (280.460 + 0.9856474 * d) % 360
    moon = (218.316 + 13.176396 * d) % 360
    local = civil(when)
    hour = local.hour + local.minute / 60 + local.second / 3600
    pointer = -(hour - 12) * 15 % 360                     # the numerals run anticlockwise
    elong = (moon - sun) % 360
    return {
        "okamzik_utc": when.isoformat(timespec="minutes"),
        "obcansky_cas": local.isoformat(timespec="minutes"),
        "slunce": round(pointer, 3),
        "zverokruh": round((pointer - sun) % 360, 3),     # angle of 0° Aries on the turning disc
        "mesic": round((pointer + elong) % 360, 3),       # the Moon falls behind the Sun clockwise
        "faze": round(elong, 3),
        "delka_slunce": round(sun, 2), "delka_mesice": round(moon, 2),
        "stari_mesice": round(elong / 360 * 29.5, 2),
    }


# --------------------------------------------------------------------------- geometry
def fields(ring):
    """Fields of an inscription ring: (label, start, width) in degrees of longitude."""
    edges = ring["hranice"]
    return [(text, a, (b - a) % 360) for text, a, b in zip(ring["texty"].values(), edges, edges[1:] + edges[:1])]


def eccentricity(ring):
    """Shift of the outer circle from the axis (mm) and its direction (degrees of longitude)."""
    return [ring.get("vystrednost", 0.0), ring.get("vystrednost_uhel", 0.0)]


def geometry(model, st):
    z = teeth(model)
    rings = [r for p in model["stroj"]["prvky"] if p["id"] == "cifernik" for r in p["prstence"]]
    rad = math.radians
    g = WALL

    def ring(druh, i=0):
        return [r for r in rings if r["druh"] == druh][i]

    hours, months, zodiac, night = ring("hodiny"), ring("napis", 0), ring("zverokruh"), ring("napis", 1)
    lun, moon_disc, aspects = ring("lunace"), ring("kotouc"), ring("aspekty")
    sun_hand, moon_hand = ring("ukazatel", 0), ring("ukazatel", 1)

    # spins of the three concentric arbors, anticlockwise positive
    th_s, th_m, th_z = -rad(st["slunce"]), -rad(st["mesic"]), -rad(st["zverokruh"])

    # ---------------------------------------------------------------- train by the wall
    r57, r59 = M_SUN * z["kolo-slunce"] / 2, M_SUN * z["kolo-mesic"] / 2
    z_p = M_SUN * (z["p-19"] + (z["kolo-slunce"] + z["kolo-mesic"]) / 2) / 2        # arbor of 32 and 19
    r8, r32 = M_IN * z["p-cas"] / 2, M_IN * z["kolo-32"] / 2
    z_b = z_p + r8 + r32                                                           # barrel arbor
    # the conical pinion meets both wheels at one centre distance
    slope = ((z_p - r59) - (z_p - r57)) / (ST["k59"] - ST["k57"])
    r19 = lambda y: (z_p - r57) + slope * (y - ST["k57"])
    fine = lambda key: M_FINE * z[key] / 2
    d_a = fine("p-20") + fine("kolo-40")
    d_ab = fine("p-15") + fine("kolo-36")
    d_b = fine("p-26") + fine("kolo-67")
    b_a = rad(PLANET_AT)
    b_b = b_a + math.acos((d_a ** 2 + d_b ** 2 - d_ab ** 2) / (2 * d_a * d_b))
    c_a = (d_a * math.cos(b_a), d_a * math.sin(b_a))                               # on the Sun wheel
    c_b = (d_b * math.cos(b_b), d_b * math.sin(b_b))
    way = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])

    # Tooth phases are given in the frame the arbor is mounted in: the room for the fixed
    # arbors (build_blender.py takes the spin of the arbor off), the Sun wheel for A and B.
    # Pinions 20 and wheel 67 stand at phase 0 in the room, that is at -th_s on the Sun wheel.
    a32 = mesh_phase(-math.pi / 2, 0.0, z["p-cas"], z["kolo-32"])
    a57 = mesh_phase(-math.pi / 2, 0.0, z["p-19"], z["kolo-slunce"])
    a59 = mesh_phase(-math.pi / 2, 0.0, z["p-19"], z["kolo-mesic"])
    a40 = mesh_phase(b_a, -th_s, z["p-20"], z["kolo-40"])
    a36 = mesh_phase(way(c_a, c_b), 0.0, z["p-15"], z["kolo-36"])
    a26 = mesh_phase(b_b, -th_s, z["kolo-67"], z["p-26"])

    # ---------------------------------------------------------------- dial side
    r_moon = moon_disc["vnejsi"] / 2
    r_win = 0.74 * r_moon                                 # Moon at 0.74 of the radius      foto
    # An offset window samples the two halves of the phase disc.
    # Its centre distance from the pivot is assumed, not measured.
    aperture = 60.0
    offset = aperture + 8
    pivot = r_win - offset
    m_ph = 2 * pivot / (z["kolo-f"] + z["kolo-g"])                            # F and G of 40 teeth span the distance
    phase = -rad(st["faze"])
    a_g = mesh_phase(math.pi / 2, -th_m, z["kolo-f"], z["kolo-g"])        # in the frame of the Moon disc

    def wheel(id_, name, arbor, kind, zz, r, at, rot=0.0, mat="ocel", **kw):
        d = dict(id=id_, name=name, arbor=arbor, kind=kind, z=zz, r=round(r, 2), at=round(at, 1),
                 rot=round(rot, 5), mat=mat)
        d.update(kw)
        return d

    wheels = [
        wheel("p-cas", "1", "h-cas", "disc", z["p-cas"], r8, g + ST["k32"], 0.0, th=22.0),
        wheel("kolo-32", "2", "h-32", "flat", z["kolo-32"], r32, g + ST["k32"], a32, rim=12, spokes=4, th=10.0),
        wheel("p-19", "3", "h-32", "cone", z["p-19"], r19(ST["p19"]), g + ST["p19"], 0.0, length=P19_LEN,
              r_dial=round(r19(ST["p19"] - P19_LEN / 2), 2), r_room=round(r19(ST["p19"] + P19_LEN / 2), 2)),
        wheel("kolo-mesic", "4", "h-mesic", "flat", z["kolo-mesic"], r59, g + ST["k59"], a59, rim=14, spokes=4,
              th=12.0),
        wheel("kolo-slunce", "5", "h-slunce", "disc", z["kolo-slunce"], r57, g + ST["k57"], a57, th=12.0, hub=32.0),
        wheel("p-20", "6", "h-mesic", "disc", z["p-20"], fine("p-20"), g + ST["k40"], 0.0, th=10.0),
        wheel("kolo-40", "7", "h-a", "disc", z["kolo-40"], fine("kolo-40"), g + ST["k40"], a40, th=8.0, hub=9.0),
        wheel("p-15", "8", "h-a", "disc", z["p-15"], fine("p-15"), g + ST["k36"], 0.0, th=10.0),
        wheel("kolo-36", "9", "h-b", "disc", z["kolo-36"], fine("kolo-36"), g + ST["k36"], a36, th=8.0, hub=9.0),
        wheel("p-26", "10", "h-b", "disc", z["p-26"], fine("p-26"), g + ST["k67"], a26, th=10.0),
        wheel("kolo-67", "11", "h-zverokruh", "disc", z["kolo-67"], fine("kolo-67"), g + ST["k67"], 0.0, th=8.0,
              hub=38.0),
        wheel("kolo-f", "F", "h-slunce", "flat", z["kolo-f"], m_ph * z["kolo-f"] / 2, Y_PHASE, 0.0, rim=16,
              spokes=4, th=10.0, mat="zelezo"),
        wheel("kolo-g", "G", "h-faze", "flat", z["kolo-g"], m_ph * z["kolo-g"] / 2, Y_PHASE, a_g, rim=16,
              spokes=4, th=10.0, mat="zelezo"),
    ]

    for gear in wheels:
        gear["form"] = "mesh"

    def arbor(id_, label, x, zz, span, d, coll="soukoli", **kw):
        a = dict(id=id_, label=label, axis="y", x=round(x, 2), z=round(zz, 2), span=[round(v, 1) for v in span],
                 d=d, coll=coll)
        a.update(kw)
        return a

    y0 = g + GAP                                          # end bar of the cage that faces the wall
    y1, ym = y0 + CAGE_L, y0 + 600.0                      # far end, centre bars                 foto
    arbors = [
        arbor("h-zverokruh", "vnější trubka", 0, 0, [50, g + ST["k67"] + 7], 60, bore=44, spin=round(th_z, 6)),
        arbor("h-slunce", "první trubka", 0, 0, [-70, g + ST["k57"] + 8], 40, bore=24, spin=round(th_s, 6)),
        arbor("h-mesic", "osa", 0, 0, [-160, g + ST["k59"] + 20], 20, spin=round(th_m, 6)),
        arbor("h-a", "A", c_a[0], c_a[1], [g + ST["k36"] - 10, g + ST["k40"] + 10], 8, na="h-slunce"),
        arbor("h-b", "B", c_b[0], c_b[1], [g + ST["k67"] - 8, g + ST["k57"]], 8, na="h-slunce"),
        arbor("h-faze", "čep kola G", 0, pivot, [-106, Y_PHASE + 12], 12, na="h-mesic", spin=round(phase, 6)),
        arbor("h-32", "hřídel kola 32", 0, z_p, [g + ST["mustek"] - 8, g + ST["k32"] + 20], 16),
        arbor("h-cas", "hřídel kola času", 0, z_b, [g + ST["k32"] - 36, ym + 14], 24, "stroj"),
    ]

    # ---------------------------------------------------------------- movement
    # The going train stands in the half that faces the wall, the striking train in the other,
    # both on the centre bars (x = 0). Sizes and positions come from the photographs; the tooth
    # counts of these two trains are not known and are chosen so that the wheels mesh.
    zr0, zr1 = z_b - 500.0, z_b + 700.0                   # top of the bottom rails, top rails    foto
    z_s = z_b - DROP                                      # arbor of the striking barrel
    # Going train 78/6 and 60/8 with an escape wheel of 30 teeth: one turn of the barrel arbor
    # in two hours then asks for a beat of 2.46 s, a pendulum of 1.5 m. Chosen, not documented.
    g_r, g_z, g_pz = 280.0, 78, 6                         # going great wheel and its pinion
    g_p = g_r * g_pz / g_z
    j2 = z_b + g_r + g_p
    g2_r, g2_z = 160.0, 60                                # second wheel, six spokes
    g2_p = g2_r * 8 / g2_z
    j3 = j2 + g2_r + g2_p
    e_r, e_z = 105.0, 30                                  # brass escape wheel
    jk = j3 + e_r + 36.0
    beat = 7200.0 / (g_z / g_pz * g2_z / 8 * e_z)
    pendulum = 9806.65 * (beat / math.tau) ** 2
    s_r, s_z, s_pz = 480.0, 78, 8                         # striking great wheel with the lifting pins
    s_p = s_r * s_pz / s_z
    b2 = z_s + s_r + s_p
    s2_r, s2_z = 200.0, 48
    w_r, w_z, w_pz = 230.0, 44, 9                         # winding wheel on the barrel, lantern pinion
    w_p = w_r * w_pz / w_z
    c_r, c_z, c_pz = 260.0, 78, 9                         # ring with inner teeth beyond the end bar
    c_p = c_r * c_pz / c_z
    iron = dict(mat="zelezo")
    arbors += [
        arbor("j-druhe", "J2", 0, j2, [y0 - 6, ym + 14], 26, "stroj"),
        arbor("j-krok", "J3", 0, j3, [y0 - 6, ym + 8], 14, "stroj"),
        arbor("j-kotva", "JK", 0, jk, [g + 30, ym + 8], 12, "stroj"),
        arbor("b-buben", "B1", 0, z_s, [ym - 14, y1 + 62], 40, "stroj"),
        arbor("b-druhe", "B2", 0, b2, [ym - 14, y1 + 14], 28, "stroj"),
        arbor("b-natah", "BN", w_r + w_p, z_s, [y1 - 150, y1 + 900], 24, "stroj"),
        arbor("b-zaverka", "BZ", 0, z_s + c_r - c_p, [y1 + 14, y1 + 66], 22, "stroj"),
    ]
    wheels += [
        wheel("j-kolo-vnejsi", "J0", "h-cas", "flat", 72, 190.0, g + ST["vnejsi"], 0.0, rim=20, spokes=4, th=12.0,
              hub=36.0, **iron),
        wheel("j-rohatka", "J1r", "h-cas", "flat", 20, 78.0, y0 + 150, 0.0, form="saw", rim=18, spokes=0, th=12.0,
              hub=60.0, **iron),
        wheel("j-buben-lano", "J1b", "h-cas", "barrel", 0, 95.0, y0 + 290, 0.0, mat="drevo", length=220),
        wheel("j-kolo-hlavni", "J1", "h-cas", "flat", g_z, g_r, y0 + 470, 0.0, form="square", rim=34, spokes=4,
              th=14.0, **iron),
        wheel("j-p-druhy", "J2p", "j-druhe", "lantern", g_pz, g_p, y0 + 470, 0.0, length=44, **iron),
        wheel("j-kolo-druhe", "J2", "j-druhe", "flat", g2_z, g2_r, y0 + 150, 0.0, rim=20, spokes=6, th=10.0, **iron),
        wheel("j-p-krok", "J3p", "j-krok", "lantern", 8, g2_p, y0 + 150, 0.0, length=30, **iron),
        wheel("j-kolo-krokove", "J3", "j-krok", "flat", e_z, e_r, y0 + 300, 0.0, form="saw", rim=10, spokes=4,
              th=6.0, mat="mosaz"),
        wheel("b-kolo-hlavni", "B1", "b-buben", "flat", s_z, s_r, ym + 70, 0.0, form="square", rim=62, spokes=4,
              th=16.0, pins=16, **iron),
        wheel("b-rohatka", "B1r", "b-buben", "flat", 24, 118.0, ym + 140, 0.0, form="saw", rim=22, spokes=0, th=12.0,
              hub=90.0, **iron),
        wheel("b-buben-lano", "B1b", "b-buben", "barrel", 0, 130.0, ym + 400, 0.0, mat="drevo", length=460),
        wheel("b-kolo-natah", "B1n", "b-buben", "flat", w_z, w_r, y1 - 110, 0.0, form="square", rim=30, spokes=4,
              th=14.0, **iron),
        wheel("b-p-natah", "BN", "b-natah", "lantern", w_pz, w_p, y1 - 110, 0.0, length=60, **iron),
        wheel("b-p-zaverka", "B1z", "b-buben", "lantern", c_pz, c_p, y1 + 40, 0.0, length=24, **iron),
        wheel("b-p-druhy", "B2p", "b-druhe", "lantern", s_pz, s_p, ym + 70, 0.0, length=60, **iron),
        wheel("b-kolo-druhe", "B2", "b-druhe", "flat", s2_z, s2_r, y1 - 60, 0.0, rim=22, spokes=4, th=12.0, **iron),
        wheel("b-kolo-zaverkove", "BZ", "b-zaverka", "inner", c_z, c_r, y1 + 40, 0.0, rim=26, th=10.0, **iron),
    ]

    movement = dict(
        y0=y0, y1=y1, ym=ym, sirka=CAGE_W, zr0=round(zr0, 1), zr1=round(zr1, 1), noha=170.0, tram=220.0,
        osa_bubnu=round(z_b, 2), osa_biciho=round(z_s, 2), jama=700.0,
        kyvadlo=dict(x=-100.0, y=g + 42.0, zaves=round(jk + 40.0, 1), delka=round(pendulum, 1), r=95.0,
                     kyv_s=round(beat, 3), puvod="foto a rukopis: tenká tyč mezi zdí a soukolím, čočka hluboko "
                     "pod klecí; délka dopočtena ze zvolených počtů zubů; závěs stranou osy je predpoklad"),
        kotva=dict(y=y0 + 300.0, z=round(jk, 1), kolo_z=round(j3, 1), kolo_r=e_r),
        paky=dict(z=[round(z_b + 117, 1), round(z_b + 39, 1)], puvod="foto: dvě tyče s oky po celé délce přední "
                  "strany ve výšce bubnů; účel není z fotografií zřejmý"),
        natahovaci_kolo=dict(x=round(w_r + w_p, 1), z=round(z_s, 1), y=y1 + 600.0, r=500.0, sloupek=y1 + 930.0,
                             puvod="foto: dřevěný věnec asi 1 m s čtyřmi rukojeťmi a vnitřním ozubeným věncem "
                                   "na dlouhé hřídeli, ložisko na dřevěném sloupku"),
        puvod=("odhad z fotografií 14. 8. 2018: délka klece 1,45 m ±20 %; výška a šířka z poměrů na celkovém "
               "snímku; jicí stroj v polovině u zdi, bicí v druhé, hřídele nad sebou ve středových pásech; "
               "buben bicího stroje leží asi o 90 mm níž než buben jicího; kolo J0 vně klece na hřídeli kola "
               "času je na snímcích vidět, jeho úloha a počet zubů nejsou určeny; "
               "průměry kol a bubnů odměřeny na snímcích; počty zubů jicího a bicího stroje žádný pramen "
               "neuvádí a jsou zvoleny jen tak, aby kola zabírala"),
    )
    dial = dict(
        r=dict(hours=[hours["vnejsi"] / 2, hours["vnitrni"] / 2], months=[months["vnejsi"] / 2, months["vnitrni"] / 2],
               zodiac=[zodiac["vnejsi"] / 2, zodiac["vnitrni"] / 2], night=[night["vnejsi"] / 2, night["vnitrni"] / 2],
               lunation=[lun["vnejsi"] / 2, lun["vnitrni"] / 2], moon=r_moon, aspects=aspects["vnejsi"] / 2),
        months=fields(months), night_cells=fields(night),
        eccentric=dict(months=eccentricity(months), zodiac=eccentricity(zodiac), night=eccentricity(night)),
        y=dict(ring=-30.0, disc=50.0, sun_front=-110.0, sun_back=44.0, moon_front=-150.0, moon_back=-114.0,
               pointer=-46.0, phase=Y_PHASE),
        sun_tip=sun_hand["delka"], moon_tip=moon_hand["delka"], window=dict(at=round(r_win, 1), r=aperture, phase_radius=offset + aperture + 6),
        puvod=("zapis: výstřednost kruhů a hranice polí podle proměření kresby v GeoGebře (D. Knespl 2018), "
               "u kruhu mezi měsíci a znameními a u měsíců odečtené z téže kresby; průměry pásů (odhad z fotografie a odměření z kresby kotouče, ±5 %); dolozeno: průměr "
               "3,5 m (en.wikipedia) a šířka hodinového prstence 71,5 cm (italia.it); foto: číslice, body "
               "a ozdoby hodinového prstence (snímek 2018 narovnaný podle hodinových bodů), kotouče "
               "vystupují před zeď stupňovitě, Měsíc je kulaté okno na 0,74 poloměru středového kotouče a je "
               "společným vrcholem obrazce aspektů; hloubky stupňů jsou odhad"),
    )
    train = dict(
        stanice=ST, osa_32=round(z_p, 2), osa_casu=round(z_b, 2), trubka=dict(d=90.0, krcek=72.0), a=[round(v, 2) for v in c_a],
        b=[round(v, 2) for v in c_b], moduly=dict(slunce_mesic=M_SUN, nahon=M_IN, zverokruh=M_FINE, faze=round(m_ph, 3)),
        puvod=("dolozeno: počty zubů (rukopis, panel 2013); rukopis: pastorek 8 na hřídeli kola času, pod ním "
               "kolo 32 s kuželovým pastorkem, kola 57 a 59 na ose; foto: silná trubka ze zdi, světlý svislý "
               "pás s lůžkem trubky a čepem hřídele kola 32 na straně ke zdi, lomený držák konce hřídele kola "
               "času, jemná kola u pásu, kola 57 a 59 vedle sebe, kolo 32 a pastorek 8 u klece; odhad: moduly "
               "±25 % a vzdálenost od zdi; predpoklad: pastorek 20 s kolem 40 mezi koly 57 a 59, hřídel A "
               "procházející kolem Slunce a závěs druhého čepu hřídele kola 32"),
    )
    return dict(
        popis="3D model Fanzagova orloje v Clusone; délky v mm",
        zed=dict(tloustka=WALL, rozmer=5200.0, vybrani=RECESS, otvor=72.0, puvod="predpoklad"),
        stav=st, dial=dial, soukoli=train, stroj=movement, arbors=arbors, wheels=wheels,
    )


# --------------------------------------------------------------------------- textures
GLYPHS = "♈♉♊♋♌♍♎♏♐♑♒♓"
HOURS = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
WHITE, BLACK, EDGE = (240, 238, 230), (24, 24, 28), (52, 50, 54)
OCHRE, TURQ, NIGHT, GOLD = (190, 160, 92), (62, 128, 136), (20, 21, 24), (216, 180, 96)
PALE, GREY, SKY = (204, 204, 196), (70, 66, 62), (88, 148, 168)


# Hour ring, read from the photograph of 14 August 2018 rectified on the 24 hour dots (mm).
STEM, HAIR, SERIF_H, OVERHANG = 46.0, 9.0, 8.0, 16.0     # every thick stroke has the same width  foto
FOOT, HEAD = 1156.0, 1557.0                              # radii of the feet and heads             foto
RIM = 60.0                                               # dark border outside the white field     foto
FAN = 0.00055                                            # strokes spread outwards, per mm         foto


def strokes(numeral):
    """Axes of the strokes of a numeral as (x at the foot, x at the head, thick), serif feet and heads.

    I, V and X have one shape each, so a numeral grows only by the number of its strokes.
    """
    lines, feet, heads, x, last = [], [], [], 0.0, None
    for ch in numeral:
        if ch == "I":
            x += {None: 0, "I": 64, "V": 49, "X": 62}[last]
            lines.append((x, x, True))
            feet.append((x, True))
            heads.append((x, True))
        elif ch == "V":
            x += 40 if last else 0
            lines += [(x + 58, x, True), (x + 58, x + 117, False)]
            heads += [(x, True), (x + 117, False)]
            x += 117
        else:
            x += 74 if last else 0
            lines += [(x + 108, x, True), (x + 2, x + 118, False)]
            feet += [(x + 108, True), (x + 2, False)]
            heads += [(x, True), (x + 118, False)]
            x += 118
        last = ch
    mid = x / 2
    return ([(p - mid, q - mid, t) for p, q, t in lines], [(c - mid, t) for c, t in feet],
            [(c - mid, t) for c, t in heads], x)


def numeral(shape, name, foot, head, stem, hair, serif, overhang, fan, colour, width=None):
    """Roman numeral with strokes of a constant width; only the spacing adapts to width (mm)."""
    lines, feet, heads, total = strokes(name)
    k = min(1.0, (width - stem) / total) if width and total else 1.0
    mid = (foot + head) / 2

    def x_at(x, r):
        return x * k * (1 + fan * (r - mid))

    for x0, x1, thick in lines:
        lo, hi = x_at(x0, foot), x_at(x1, head)
        h = (stem if thick else hair) / 2 * math.hypot(1, (hi - lo) / (head - foot))      # slanted strokes as thick
        if thick and any(q[0] == x0 and not q[2] for q in lines):
            # The thick stroke of V ends in a point; its right edge meets the hairline before that.
            end = x_at(next(q[1] for q in lines if q[0] == x0 and not q[2]), head)
            t = (end - hi - h) / (end - hi)
            shape([(hi - h, head), (hi + h, head), (end + (lo - end) * t, head + (foot - head) * t),
                   (lo, foot - hair / 2)], colour)
        else:
            shape([(lo - h, foot), (hi - h, head), (hi + h, head), (lo + h, foot)], colour)
    for ends, r in ((feet, foot), (heads, head - serif)):
        for c, thick in ends:
            c, h = x_at(c, r), (stem if thick else hair) / 2 + overhang
            shape([(c - h, r), (c - h, r + serif), (c + h, r + serif), (c + h, r)], colour)


def pen(p, a, radius=lambda r: r):
    """Fills polygons given as (mm across, radius) in the cell centred on angle a."""
    def shape(points, colour):
        way = []
        for (x0, r0), (x1, r1) in zip(points, points[1:] + points[:1]):
            m = max(1, int(math.hypot(x1 - x0, r1 - r0) / 8))
            for i in range(m):
                r = r0 + (r1 - r0) * i / m
                way.append((radius(r), a + math.degrees((x0 + (x1 - x0) * i / m) / r)))
        p.polygon(way, colour)
    return shape


def ring_texture(g, n=4096):
    """Fixed white ring: I-XII twice, anticlockwise, XII at the top and at the bottom."""
    r_out, r_in = g["r"]["hours"]
    p = Polar(2 * n, r_out)                               # drawn double size and reduced: smooth edges
    p.disc(r_out, EDGE)
    p.disc(r_out - RIM, WHITE)

    # The photograph gives the white field 620 mm wide; stretch it to the width used here.
    def radius(r):
        return r_in + (r - 1035.0) * (r_out - RIM - r_in) / 620.0

    def dot(x, r, a, size):
        x, y = p.xy(radius(r), a + math.degrees(x / r))
        size *= p.k
        p.d.ellipse([x - size, y - size, x + size, y + size], fill=BLACK)

    e = 1035.0
    for j in range(24):
        a = -15 * j
        numeral(pen(p, a, radius), HOURS[j % 12], FOOT, HEAD, STEM, HAIR, SERIF_H, OVERHANG, FAN, BLACK)
        dot(0, 1077, a, 22)                               # dot of the hour
        for q in (a - 3.75, a - 11.25):                   # quarters: a short bud
            pen(p, q, radius)([(-17, e - 4), (-16, e + 14), (-8, e + 30), (-8, e + 44), (0, e + 69), (8, e + 44),
                               (8, e + 30), (16, e + 14), (17, e - 4)], BLACK)
        q = a - 7.5                                       # half hours: a taller finial with two curled leaves
        shape = pen(p, q, radius)
        shape([(-20, e - 4), (-20, e + 18), (-9, e + 18), (-4, e + 27), (-20, e + 43), (-4, e + 60), (4, e + 60),
               (20, e + 43), (4, e + 27), (9, e + 18), (20, e + 18), (20, e - 4)], BLACK)
        shape([(0, e + 78), (-9, e + 93), (0, e + 131), (9, e + 93)], BLACK)
        for s in (-1, 1):
            shape([(-3 * s, e + 56), (6 * s, e + 52), (19 * s, e + 68), (12 * s, e + 75)], BLACK)
            dot(16 * s, e + 70, q, 8)
    p.circle(r_in + 4, BLACK, int(5 * p.k))
    p.disc(r_in, (0, 0, 0, 0))
    return p.img.resize((n, n), Image.Resampling.LANCZOS)


def reach(r, shift):
    """Distance from the axis to an eccentric circle, as a function of the direction."""
    e, a0 = shift

    def at(a):
        t = math.radians(a - a0)
        return e * math.cos(t) + math.sqrt(r * r - (e * math.sin(t)) ** 2)
    return at


def band(p, f0, f1, a0, a1, fill):
    steps = max(2, int(abs(a1 - a0) / 0.5))
    way = [a0 + (a1 - a0) * i / steps for i in range(steps + 1)]
    p.polygon([(f1(a), a) for a in way] + [(f0(a), a) for a in reversed(way)], fill)


def rim(p, f, colour, w):
    way = [p.xy(f(a / 2), a / 2) for a in range(721)]
    p.d.line(way, fill=colour, width=w, joint="curve")


def checks(p, f0, f1, count):
    for k in range(count):
        band(p, f0, f1, 360 * k / count, 360 * (k + 1) / count, TURQ if k % 2 else OCHRE)
    rim(p, f0, BLACK, 2)
    rim(p, f1, BLACK, 2)


def zodiac_texture(g, n=4096):
    """Turning disc: months, signs and hours of darkness; 0° Aries at the top, clockwise.

    The canvas is centred on the axis of rotation. The circles have centres of their own and
    the lines between the fields point to the axis, from which the pointer reads them.
    """
    R, E = g["r"], g["eccentric"]
    r_out, r_m = R["months"]
    r_z, r_n = R["zodiac"][1], R["night"][1]
    p = Polar(n, g["r_texture"])
    p.disc(g["r_texture"], NIGHT)
    f_out, f_day = reach(r_out, E["months"]), reach(r_out - 22, E["months"])
    f_low, f_m = reach(r_m + 16, E["zodiac"]), reach(r_m, E["zodiac"])
    f_z = reach(r_z, E["night"])
    mid = lambda lo, hi, a: (lo(a) + hi(a)) / 2
    checks(p, f_day, f_out, 180)
    band(p, f_low, f_day, 0, 360, OCHRE)
    for name, a0, width in g["months"]:
        p.line(f_low(a0), f_day(a0), a0, BLACK, 5)
        a = a0 + width / 2
        rm = mid(f_low, f_day, a)
        size = min(92.0, 0.8 * math.radians(width) * rm / (0.72 * 1.1 * len(name)))
        p.text(name, rm, a, size, BLACK, spacing=1.1)
    checks(p, f_m, f_low, 150)
    band(p, f_z, f_m, 0, 360, TURQ)
    f = ImageFont.truetype(SYMBOLS, int(230 * p.k))
    for i in range(12):
        p.line(f_z(30 * i), f_m(30 * i), 30 * i, GOLD, 5)
        p.glyph(GLYPHS[i], mid(f_z, f_m, 30 * i + 15), 30 * i + 15, f, GOLD)
    rim(p, f_z, GOLD, 5)
    for name, a0, width in g["night_cells"]:
        p.line(r_n, f_z(a0), a0, GOLD, 4)
        a = a0 + width / 2
        rm = (r_n + f_z(a)) / 2
        arc = math.radians(width) * rm
        half = 0.29 * (f_z(a) - r_n)
        numeral(pen(p, a), name, rm - half, rm + half, 13, 6, 4, 6, 0.0012, GOLD,
                min(0.8 * arc, 130 * len(name) - 25))
    p.circle(r_n, GOLD, 4)
    return p.img


def sun_texture(g, n=2048):
    """Disc of the Sun pointer: 29 1/2 divisions of the Moon's age, clockwise from the pointer."""
    r_out, r_in = g["r"]["lunation"]
    p = Polar(n, r_out)
    p.disc(r_out, PALE)
    part = 360 / 29.5
    for k in range(30):
        p.line(r_in, r_out, k * part, GREY, 3)
    for k in range(1, 30):
        p.word(str(k), (r_out + r_in) / 2, (k - 0.5) * part, 52, 0.72 * math.radians(part) * r_in, GREY)
    p.circle(r_out - 4, GREY, 4)
    p.disc(r_in, (30, 34, 38))
    return p.img


def moon_texture(g, n=2048):
    """Central disc: figure of aspects with the Moon as the common vertex at the top."""
    r, rv = g["r"]["moon"], g["window"]["at"]
    p = Polar(n, r)
    p.disc(r, SKY)
    p.circle(g["r"]["aspects"] / 2, GOLD, 4)
    for step in (60, 90, 120, 180):
        pts = [(rv, a) for a in range(0, 360, step)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            p.chord(a, b, GOLD, 5)
    for a in (60, 300):                                   # sextile
        for k in range(3):
            x, y = p.xy(rv, a)
            dx, dy = 22 * p.k * math.cos(k * math.pi / 3), 22 * p.k * math.sin(k * math.pi / 3)
            p.d.line([x - dx, y - dy, x + dx, y + dy], fill=GOLD, width=5)
    for a in (90, 270):                                   # square
        x, y = p.xy(rv, a)
        q = 17 * p.k
        p.d.rectangle([x - q, y - q, x + q, y + q], outline=GOLD, width=5)
    for a in (120, 240):                                  # trine
        x, y = p.xy(rv, a)
        q = 22 * p.k
        p.d.polygon([(x, y - q), (x + 0.87 * q, y + q / 2), (x - 0.87 * q, y + q / 2)], outline=GOLD, width=5)
    x, y = p.xy(rv, 180)                                  # opposition
    q = 11 * p.k
    for s in (-1, 1):
        p.d.ellipse([x + s * q - q, y - q, x + s * q + q, y + q], outline=GOLD, width=5)
    star = [(46 if k % 2 == 0 else 17, 22.5 * k) for k in range(16)]              # the Earth in the centre
    p.polygon(star, GOLD)
    return p.img


def main():
    when = dt.datetime(2018, 8, 14, 12, 54)               # photograph of the dial, 14:54 CEST
    if len(sys.argv) > 1:
        when = dt.datetime.fromisoformat(sys.argv[1])
    model = yaml.safe_load(open(os.path.join(ROOT, "examples", "clusone-fanzago.yaml"), encoding="utf-8"))
    params = geometry(model, state(when))
    params["turns_per_day"] = turns_per_day(model)
    params["dial"]["r_texture"] = params["dial"]["r"]["months"][0] + params["dial"]["eccentric"]["months"][0] + 4
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, ensure_ascii=False, indent=1)
    dial = params["dial"]
    ring_texture(dial).save(os.path.join(OUT, "ring.png"))
    zodiac_texture(dial).save(os.path.join(OUT, "zodiac.png"))
    sun_texture(dial).save(os.path.join(OUT, "sun-disc.png"))
    moon_texture(dial).save(os.path.join(OUT, "moon-disc.png"))
    for w in params["wheels"]:
        print(f'{w["name"]:>4} {w["kind"]:<8} z={w["z"]:<4} r={w["r"]:8.2f} mm   {w["arbor"]}')
    print("state:", params["stav"])
    print("rates:", params["turns_per_day"])


if __name__ == "__main__":
    main()
