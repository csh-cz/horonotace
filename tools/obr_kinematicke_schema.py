#!/usr/bin/env python3
"""Draw the typical tower clock of examples/vezni-jici-bici.yaml as a kinematic diagram
in the manner of ISO 3952 / ČSN EN ISO 3952 (developed side view), for the Zpravodaj article.

Symbols used as the standard draws them: shaft = heavy line, gear in side view = thin line
across the shaft with short end strokes and an × where it is fixed to the shaft, radial
bearing = two short lines along the shaft, fixed pivot = small circle on a hatched base,
link = thin line, flywheel = line with heavy dots, cam (front view) = closed curve,
motion arrows from ISO 3952-1 section 1 (one-sided motion with dwell, oscillation).
Parts the standard has no symbol for are drawn grey and dashed and numbered; the article
caption explains each number.

Usage: python3 tools/obr_kinematicke_schema.py
(writes docs/clanek/obr/kinematicke-schema-vezni.svg)
"""
import math
import os

FONT = ("'Helvetica Neue','Segoe UI',Roboto,'Source Sans 3','Fira Sans','Noto Sans',"
        "Arial,sans-serif")
INK = "#101010"
GREY = "#7a7a7a"
S_SHAFT, S_WHEEL, S_THIN = 2.6, 1.1, 0.8
K = 0.6                                  # half-length of a wheel line per tooth (not to scale)

out = []


def line(x1, y1, x2, y2, w=S_WHEEL, c=INK, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
               f'stroke="{c}" stroke-width="{w}"{d} stroke-linecap="round"/>')


def text(x, y, s, size=11.0, anchor="start", c=INK, style=""):
    st = f' font-style="{style}"' if style else ""
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
               f'fill="{c}"{st}>{s}</text>')


def shaft(x1, x2, y, name):
    line(x1, y, x2, y, S_SHAFT)
    text(x2 + 8, y + 4, name, 11)


def bearing(x, y):
    for dy in (-6, 6):
        line(x - 7, y + dy, x + 7, y + dy, S_WHEEL)


def fixed(x, y, s=3):
    line(x - s, y - s, x + s, y + s, S_THIN)
    line(x - s, y + s, x + s, y - s, S_THIN)


def gear(x, y, z, label="right"):
    """label: right / left of the top end, or below = under the bottom end (pinions)."""
    a = K * z
    line(x, y - a, x, y + a, S_WHEEL)
    for yy in (y - a, y + a):
        line(x - 4.5, yy, x + 4.5, yy, S_WHEEL)
    fixed(x, y)
    if label == "below":
        text(x + 6, y + a + 11, f"z{z}", 10)
    else:
        lx = x + 7 if label == "right" else x - 7
        anc = "start" if label == "right" else "end"
        text(lx, y - a + 10, f"z{z}", 10, anc)


def pivot(x, y):
    """Fixed pivot: small circle on a triangle standing on a hatched base."""
    out.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#fff" stroke="{INK}" stroke-width="{S_WHEEL}"/>')
    line(x, y + 3.2, x - 6, y + 12, S_THIN)
    line(x, y + 3.2, x + 6, y + 12, S_THIN)
    line(x - 10, y + 12, x + 10, y + 12, S_WHEEL)
    for i in range(5):
        xx = x - 9 + i * 4.5
        line(xx, y + 12, xx - 4, y + 17, S_THIN)


def callout(x, y, n):
    out.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#fff" stroke="{GREY}" stroke-width="1"/>')
    text(x, y + 4, str(n), 10.5, "middle", GREY)


def box(x, y, w, h):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="none" '
               f'stroke="{GREY}" stroke-width="0.9" stroke-dasharray="4 3"/>')


def arrow_head(x, y, ang, c=INK, s=6):
    p1 = (x - s * math.cos(ang - 0.4), y - s * math.sin(ang - 0.4))
    p2 = (x - s * math.cos(ang + 0.4), y - s * math.sin(ang + 0.4))
    out.append(f'<path d="M{x:.1f},{y:.1f} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} z" fill="{c}"/>')


def drum_and_weight(xl, xr, y, n):
    """No ISO symbol for a rope drum, rope or weight: drawn as an outline, grey, numbered."""
    h = 24
    out.append(f'<rect x="{xl}" y="{y - h}" width="{xr - xl}" height="{2 * h}" fill="none" '
               f'stroke="{GREY}" stroke-width="{S_WHEEL}"/>')
    line(xl + 4, y + h, xl + 4, 318, S_THIN, GREY)
    out.append(f'<rect x="{xl - 8}" y="318" width="24" height="34" fill="none" '
               f'stroke="{GREY}" stroke-width="{S_WHEEL}"/>')
    box(xl - 14, y - h - 8, xr - xl + 26, 352 - y + h + 16)
    callout(xl - 14, y - h - 8, n)


W, H = 900, 470

# ---------------- going train ----------------
text(40, 26, "Jicí soukolí", 12.5)
yI = 70.0
yII = yI + K * 96 + K * 12
yIII = yII + K * 96 + K * 12
yIV = yIII + K * 90 + K * 12

shaft(40, 385, yI, "I")
bearing(40, yI); bearing(375, yI)
drum_and_weight(52, 100, yI, 1)
gear(340, yI, 96)

shaft(120, 385, yII, "II")
bearing(130, yII); bearing(375, yII)
gear(340, yII, 12, "below")
gear(270, yII, 96)

shaft(120, 385, yIII, "III")
bearing(130, yIII); bearing(375, yIII)
gear(270, yIII, 12, "below")
gear(200, yIII, 90)

shaft(120, 385, yIV, "IV")
bearing(130, yIV); bearing(375, yIV)
gear(200, yIV, 12, "below")
gear(162, yIV, 30, "right")

# escapement + pendulum: only a lever touching the wheel, as a ratchet pawl would
ew_bottom = yIV + K * 30
px, py = 190, 318
line(162, ew_bottom, px, py, S_WHEEL)
pivot(px, py)
line(px, py, px, 440, S_WHEEL)
# oscillation (ISO 3952-1, 1.8.5): double-headed arc
cx, cy, r = px, py, 112
a1, a2 = math.radians(80), math.radians(100)
x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" '
           f'stroke="{INK}" stroke-width="{S_THIN}"/>')
arrow_head(x1, y1, a1 - math.pi / 2)
arrow_head(x2, y2, a2 + math.pi / 2)
box(150, ew_bottom - 6, 62, 452 - ew_bottom)
callout(150, ew_bottom - 6, 2)
callout(212, 446, 3)
# one-sided motion with dwell (ISO 3952-1, 1.8.3) at the escape wheel
sx, sy = 122, 234
out.append(f'<path d="M{sx},{sy} h12 v-7 h14" fill="none" stroke="{INK}" stroke-width="{S_THIN}"/>')
arrow_head(sx + 26, sy - 7, 0)

# hands: no symbol either; the minute arbor just leaves the frame
line(385, yII, 420, yII, S_SHAFT, GREY, "5 3")
text(424, yII - 6, "ručky ?", 10, "start", GREY)
callout(447, yII + 14, 8)

# ---------------- strike train ----------------
X0 = 470
text(X0, 26, "Bicí soukolí", 12.5)
yV = yI
yVI = yV + K * 96 + K * 12
yVII = yVI + K * 84 + K * 12
yVIII = yVII + K * 48 + K * 8

shaft(X0, 855, yV, "V")
bearing(X0, yV); bearing(845, yV)
drum_and_weight(X0 + 12, X0 + 60, yV, 1)
gear(810, yV, 96)

shaft(700, 855, yVI, "VI")
bearing(710, yVI); bearing(845, yVI)
gear(810, yVI, 12, "below")
gear(745, yVI, 84)

shaft(650, 855, yVII, "VII")
bearing(660, yVII); bearing(845, yVII)
gear(745, yVII, 12, "below")
gear(690, yVII, 48, "right")

shaft(575, 735, yVIII, "VIII")
bearing(585, yVIII); bearing(725, yVIII)
gear(690, yVIII, 8, "below")
# fly: nearest symbol is the flywheel (line with heavy dots)
fa = 20
line(610, yVIII - fa, 610, yVIII + fa, S_WHEEL)
for yy in (yVIII - fa, yVIII + fa):
    out.append(f'<circle cx="610" cy="{yy:.1f}" r="3.2" fill="{INK}"/>')
fixed(610, yVIII)
callout(596, yVIII - fa - 8, 4)

# hammer: a lever lifted by the pin wheel; the bell has no symbol
pw_top = yVII - K * 48
hx, hy = 655, 150
line(690, pw_top, hx, hy, S_WHEEL)
pivot(hx, hy)
line(hx, hy, 600, 134, S_WHEEL)
out.append(f'<path d="M566,140 q0,-16 14,-16 q14,0 14,16 z" fill="none" stroke="{GREY}" stroke-width="{S_WHEEL}"/>')
text(580, 156, "zvon ?", 10, "middle", GREY)
box(556, 112, 142, 58)
callout(556, 112, 7)

# count wheel and locking lever: cam (front view) with a lever follower
ccx, ccy = 640, 380
pts = []
notches = [0, 25, 60, 105, 160, 230, 300]
for deg in range(0, 361, 3):
    rr = 30
    for nd in notches:
        if abs(((deg - nd + 180) % 360) - 180) < 5:
            rr = 23
    pts.append((ccx + rr * math.cos(math.radians(deg)), ccy + rr * math.sin(math.radians(deg))))
out.append('<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f' z" fill="none" '
           f'stroke="{INK}" stroke-width="{S_WHEEL}"/>')
line(ccx - 36, ccy, ccx + 36, ccy, S_THIN, INK, "6 2 1 2")
line(ccx, ccy - 36, ccx, ccy + 36, S_THIN, INK, "6 2 1 2")
text(ccx + 40, ccy + 34, "IX", 11)
lx, ly = 722, 360
line(ccx + 22, ccy - 21, lx, ly, S_WHEEL)
pivot(lx, ly)
line(lx, ly, 790, 330, S_WHEEL)
box(598, 318, 206, 112)
callout(598, 318, 5)
# blocking and triggering: no means in the standard; a dashed line would be read as a
# kinematic link between parts drawn apart
line(790, 330, 790, yVII + 8, S_WHEEL, GREY, "5 3")
text(796, 300, "blokuje ?", 10, "start", GREY)
line(275, yII + 30, 432, yII + 30, S_WHEEL, GREY, "5 3")
line(432, yII + 30, 432, 400, S_WHEEL, GREY, "5 3")
line(432, 400, 598, 400, S_WHEEL, GREY, "5 3")
text(340, yII + 44, "spouští ?", 10, "middle", GREY)
callout(432, 290, 6)
text(W - 10, H - 10, "šedě, čárkovaně: části a vazby, pro které norma značku nemá", 10, "end", GREY, "italic")

svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" '
       f'font-family="{FONT}" font-weight="300" role="img">\n'
       f'<title>Věžní hodiny jako kinematické schéma podle ISO 3952</title>\n'
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n")
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "clanek", "obr",
                   "kinematicke-schema-vezni.svg")
dst = os.path.normpath(dst)
open(dst, "w", encoding="utf-8").write(svg)
print("→", dst)
