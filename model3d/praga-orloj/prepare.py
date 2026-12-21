"""Build the 1866 train and original polar artwork for the Prague Orloj."""

from fractions import Fraction
import json
from math import acos, asin, atan2, cos, degrees, pi, radians, sin, tan
from pathlib import Path
import sys

import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / "build"
sys.path.insert(0, str(HERE.parent))
from textures import Polar, SERIF_BOLD, SYMBOLS

GOLD = (249, 201, 102)
BLACK = (15, 25, 32, 255)
EPS, PHI = radians(23.44), radians(50.087)
R = 740
OFFSET = R * sin(EPS)
EQUATOR = R * cos(EPS)


def gearing():
    data = yaml.safe_load((HERE.parents[1] / "examples/praga-orloj.yaml").read_text())
    movement = data["stroj"]
    parts = {p["id"]: p for p in movement["prvky"]}
    driven = {v["z"]: v["do"] for v in movement["vazby"] if v["typ"] == "zaber"}
    nodes = {
        "h-pastorek": "drive", "h-oprava": "idler", "h-trubka": "sleeve",
        "h-slunce": "sun", "h-zverokruh": "zodiac", "h-mesic": "moon",
        "h-koruna": "crown", "h-mezi": "intermediate", "h-vetrnik": "fly",
    }
    node = {e: nodes[h["id"]] for h in movement["hridele"] if h["id"] in nodes for e in h["nese"]}
    rates = {"drive": Fraction(parts[driven["p-slunce"]]["zuby"], parts["p-slunce"]["zuby"])}
    pairs = []

    def mesh(driver, depth, branch):
        follower = driven[driver]
        source, dest = node[driver], node[follower]
        a, b = parts[driver]["zuby"], parts[follower]["zuby"]
        rates[dest] = -rates[source] * a / b
        pairs.append([source, a, dest, b, depth, branch])

    # The scene supplies depths and selection groups. YAML supplies the train.
    mesh("p-zverokruh", -1270, "zodiac")
    mesh("p-slunce", -1120, "sun")
    mesh("kolo-w", -1195, "moon")
    mesh("p-x", -1045, "moon")
    mesh("p-mesic", -970, "moon")
    mesh("going", -1570, "release")
    mesh("kolo-koruna", -1670, "release")
    mesh("kolo-mezi", -1770, "release")
    rates["globe"] = -rates["moon"] * parts["sroub-koule"]["chody"] / parts[driven["sroub-koule"]]["zuby"]
    assert rates["fly"] == -1440 and rates["sun"] == -1
    print(
        "Lunar hand, sidereal month, phase (days):",
        *[float(1 / f) for f in (-rates["moon"], rates["moon"] - rates["zodiac"], rates["globe"])],
    )
    return dict(
        pairs=pairs,
        rates={k: float(v) for k, v in rates.items()},
        eccentricity=OFFSET,
        track=R,
        inset=86,
        latitude=PHI,
        equator=EQUATOR,
    )


def paint_earth(face):
    """Orthographic graticule centred on Prague, painted on the stationary plate."""
    radius = 240
    face.disc(radius, (37, 104, 139))
    centre = face.n / 2
    scale = radius * face.k

    def curve(points):
        line = []
        for lon, lat in points:
            # Longitude is relative to the central meridian.
            x = cos(lat) * sin(lon)
            y = cos(PHI) * sin(lat) - sin(PHI) * cos(lat) * cos(lon)
            depth = sin(PHI) * sin(lat) + cos(PHI) * cos(lat) * cos(lon)
            if depth >= 0:
                line.append((centre + scale * x, centre - scale * y))
            else:
                if len(line) > 1:
                    face.d.line(line, fill=GOLD, width=3)
                line = []
        if len(line) > 1:
            face.d.line(line, fill=GOLD, width=3)

    for lon in range(-180, 180, 18):
        curve((radians(lon), radians(lat)) for lat in range(-90, 91))
    for lat in range(-72, 73, 18):
        curve((radians(lon), radians(lat)) for lon in range(-180, 181))
    face.circle(radius, GOLD, 4)


def paint():
    face = Polar(2304, 1300, BLACK)
    face.disc(1130, (46, 130, 165))
    for altitude, fill in [(0, (175, 76, 43)), (-18, (21, 33, 47))]:
        a = radians(altitude)
        south = EQUATOR * tan((PHI + a) / 2)
        north = EQUATOR / tan((PHI - a) / 2)
        radius = (north + south) / 2
        face.d.ellipse(
            [
                face.xy(radius, 270)[0],
                face.xy(0, 0)[1] - south * face.k,
                face.xy(radius, 90)[0],
                face.xy(0, 0)[1] + north * face.k,
            ],
            fill=fill,
            outline=GOLD,
            width=5,
        )
    # Unequal hours: divide each declination's daylight arc into twelve.
    for i in range(1, 12):
        points = []
        for j in range(101):
            dec = -EPS + j * EPS / 50
            r = EQUATOR * tan(pi / 4 + dec / 2)
            half = degrees(acos(-tan(PHI) * tan(dec)))
            points.append(face.xy(r, (i - 6) * half / 6))
        face.d.line(points, fill=GOLD, width=4)
    for i in range(12):
        face.text(
            str(i + 1), 1045, (i - 5.5) * degrees(acos(-tan(PHI) * tan(EPS))) / 6, 86, GOLD, SERIF_BOLD
        )
    for word, angle in [("ORTVS", -91), ("OCCASVS", 91), ("AVRORA", -126), ("CREPVSCVLVM", 126)]:
        face.text(word, 706, angle, 48, GOLD, SERIF_BOLD, flip=abs(angle) > 95)
    face.sector(1130, 1300, 0, 360, BLACK)
    for r in [R - OFFSET, EQUATOR, 1128, 1146, 1278, 1294]:
        face.circle(r, GOLD, 5)
    paint_earth(face)
    roman = "XII I II III IV V VI VII VIII IX X XI".split()
    ring = Polar(2048, 1500, BLACK)
    for i in range(24):
        face.text(roman[i % 12], 1210, i * 15, 113, GOLD, SERIF_BOLD)
        ring.text(str((i - 6) % 24 or 24), 1400, i * 15, 144, GOLD, SERIF_BOLD)
        for dial, r in [(face, 1210), (ring, 1400)]:
            dial.polygon(
                [(r - 26, i * 15 + 7.5), (r, i * 15 + 8.1), (r + 26, i * 15 + 7.5), (r, i * 15 + 6.9)], GOLD
            )
    for r in [1317, 1332, 1472, 1490]:
        ring.circle(r, GOLD, 5)
    belt = Polar(1792, 900, (20, 32, 42, 255))
    for r in [753, 768, 866, 893]:
        belt.circle(r, GOLD, 4)

    def longitude(lon):
        a = radians(lon)
        dec = asin(sin(EPS) * sin(a))
        ra = atan2(cos(EPS) * sin(a), cos(a))
        r = EQUATOR * tan(pi / 4 + dec / 2)
        return degrees(atan2(r * cos(ra), r * sin(ra) - OFFSET))

    for i in range(72):
        belt.line(751 if i % 6 == 0 else 866, 900, longitude(5 * i), GOLD, 5)
    for i, symbol in enumerate("♈♉♊♋♌♍♎♏♐♑♒♓"):
        belt.text(symbol, 818, longitude(30 * i + 15), 107, GOLD, SYMBOLS)
    for dial, name in [(face, "sky"), (ring, "hours"), (belt, "ecliptic")]:
        dial.img.convert("RGB").save(OUT / (name + ".png"))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "train.json").write_text(json.dumps(gearing(), indent=2))
    paint()
