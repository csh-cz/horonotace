#!/usr/bin/env python3
"""Vrstva E — čelní pohled na soukolí (kola jako roztečné kružnice).

Doplněk k elevaci (vrstva C): druhá ortografická projekce stroje. Kolo = roztečná
kružnice (poloměr ∝ počtu zubů); záběr = dotyk kružnic; soustředná kola sdílejí
střed (hřídel/osa). Dva režimy:

  • schématický (default) — polohy hřídelí se dopočtou z počtů zubů (konstantní
    modul; meshující kružnice se dotýkají, sousední hřídele zigzag doprava),
  • věrný (plán stroje) — když KAŽDÁ hřídel s ozubením má pole `poloha: [x, y]`
    (mm), kreslí se podle skutečných poloh a průměrů (`roztecny_prumer`,
    `vnejsi_prumer`); patra stroje (mezi deskami × pod ciferníkem) mají vlastní
    panel ve stejném měřítku a pohledu; hřídel rovnoběžná s deskami se kreslí z boku.

Použití: python3 tools/render_front.py examples/x.yaml render/x-front.svg
"""
import os, sys, math, html, re
from collections import defaultdict, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yaml_merge import load_model_file  # noqa: E402
from render_svg import build, esc, newer  # noqa: E402
import i18n  # noqa: E402
import styly  # noqa: E402

LANG = "cs"

PAPER, INK = styly.PAPER, styly.INK      # základní paleta (styl web)
THIN, ACC = "#8a8170", "#9a3b2e"
PAL = ["#2f6b6b", "#9a3b2e", "#5b4b8a", "#b5702a", "#33506b",   # shodná paleta s vrstvou C (render_svg)
       "#3f7d56", "#6f7a2a", "#8a4b6b", "#4a6a8a"]
ARM = "#33506b"         # rameno planetového soukolí
R_MAX = 118.0          # poloměr největšího kola (px)
MARGIN, TITLE_H = 40, 70


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n else 0.0


def T(cs, en):
    """Popisek tvořený rendererem (ne z modelu): v EN se píše rovnou anglicky."""
    return en if LANG == "en" else cs


def tw(txt, size):
    t = str(txt)
    if LANG == "en":
        t = i18n.TR.get(t, t)
    return len(t) * styly.F(size) * 0.52


class Sheet:
    """Plátno: kresba + texty navrch s podkladem v barvě papíru; hlídá překryvy popisků."""
    def __init__(self):
        self.g, self.t, self.boxes, self.segs, self.discs, self.W = [], [], [], [], [], None
        self.parts = []                          # (cx, cy, r, filled, poly): drawn parts a label may belong to
        self.leaders = []
        self.poly_bounds = {}

    def draw(self, x): self.g.append(x)

    def avoid(self, x1, y1, x2, y2):
        """A drawn line that labels must not sit on (a paper halo does not hide a dashed line
        running through the letters)."""
        self.segs.append((x1, y1, x2, y2))

    def part(self, cx, cy, r, filled=False, poly=None):
        """A drawn part: a circle of radius r, or the outline poly [(x, y)…] that r bounds.
        A label must not end up nearer to another part than to its own, or the reader pairs
        it with the wrong one."""
        self.parts.append((cx, cy, r, filled, poly))
        # Side views can extend beyond r. Bound the actual polygon, not its nominal disc.
        if poly:
            xs, ys = zip(*poly)
            self.poly_bounds[id(poly)] = min(xs), min(ys), max(xs), max(ys)
        return self.parts[-1]

    def area(self, cx, cy, r, clr=None, op=0.0, poly=None):
        """A filled shape (pinion, barrel, fusee disc; star wheel polygon) that labels should
        not cover.  Where a label still sits on one (the tooth count of a pinion at its arbor),
        its halo takes the tint of the shape instead of cutting a pale band out of it.
        `poly` is the outline [(x, y)…] of a shape that is not a disc; r then bounds it."""
        self.discs.append((cx, cy, r, clr, op, poly))
        self.part(cx, cy, r, True, poly)

    @staticmethod
    def _in_poly(x, y, poly):
        c = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                c = not c
        return c

    @classmethod
    def inside(cls, b, d):
        """Box b lies wholly in the filled shape d."""
        cx, cy, r, _, _, poly = d
        corners = [(x, y) for x in (b[0], b[2]) for y in (b[1], b[3])]
        if poly:
            return all(cls._in_poly(x, y, poly) for x, y in corners) and \
                not any(b[0] < x < b[2] and b[1] < y < b[3] for x, y in poly)
        return all(math.hypot(x - cx, y - cy) < r for x, y in corners)

    @classmethod
    def touches(cls, b, d, pad=1.5):
        """Box b (grown by pad) touches the filled shape d at all (even wholly inside it)."""
        cx, cy, r, _, _, poly = d
        if math.hypot(cx - min(max(cx, b[0] - pad), b[2] + pad),
                      cy - min(max(cy, b[1] - pad), b[3] + pad)) >= r:
            return False
        if not poly:
            return True
        g = (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)
        if any(cls._in_poly(x, y, poly) for x in (g[0], g[2]) for y in (g[1], g[3])):
            return True
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
            if any(g[0] <= x1 + (x2 - x1) * i / steps <= g[2] and g[1] <= y1 + (y2 - y1) * i / steps <= g[3]
                   for i in range(steps + 1)):
                return True
        return False

    @staticmethod
    def _edge_pts(poly, step=1.5):
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
            for i in range(n):
                yield x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n

    @classmethod
    def ring_dist(cls, b, part):
        """Distance from box b to the outline of a part (0 where the box crosses it, or lies
        inside a filled one)."""
        cx, cy, r, filled, poly = part
        if poly:
            if filled and all(cls._in_poly(x, y, poly) for x in (b[0], b[2]) for y in (b[1], b[3])):
                return 0.0
            return min(math.hypot(x - min(max(x, b[0]), b[2]), y - min(max(y, b[1]), b[3]))
                       for x, y in cls._edge_pts(poly))
        dmin = math.hypot(cx - min(max(cx, b[0]), b[2]), cy - min(max(cy, b[1]), b[3]))
        if dmin > r: return dmin - r
        if filled: return 0.0
        dmax = math.hypot(max(abs(b[0] - cx), abs(b[2] - cx)), max(abs(b[1] - cy), abs(b[3] - cy)))
        if dmax >= r: return 0.0
        return r - dmax

    def closer(self, b, part, gap):
        """Skip sampling the outline when even its bounding box is too far away."""
        poly = part[4]
        if poly:
            left, top, right, bottom = self.poly_bounds[id(poly)]
            if b[2] + gap < left or b[3] + gap < top or b[0] - gap > right or b[1] - gap > bottom:
                return False
        return self.ring_dist(b, part) < gap

    @classmethod
    def outline_pt(cls, part, b):
        """The point of the part's outline nearest to box b (where a leader line starts)."""
        cx, cy, r, _, poly = part
        if poly:
            return min(cls._edge_pts(poly), key=lambda q: math.hypot(q[0] - min(max(q[0], b[0]), b[2]),
                                                                   q[1] - min(max(q[1], b[1]), b[3])))
        qx, qy = min(max(cx, b[0]), b[2]), min(max(cy, b[1]), b[3])
        L = math.hypot(qx - cx, qy - cy) or 1.0
        return cx + (qx - cx) * r / L, cy + (qy - cy) * r / L

    def near(self, b, owner, size):
        """Box b is close to its own part (owner, as from part()) and no other part — apart
        from those on the same arbor — is nearer to it."""
        if owner is None:
            return True
        d = self.ring_dist(b, owner)
        if d > max(0.5 * owner[2], 6) + styly.F(size):
            return False
        return d == 0 or not any(self.closer(b, q, d) and not self.beneath(q, owner) for q in self.parts
                                 if math.hypot(q[0] - owner[0], q[1] - owner[1]) > 1)

    def beneath(self, q, owner):
        """Part q is a larger filled part the owner lies on (the verge on a crown wheel seen
        edge-on): every spot by the owner is by q too, so q does not compete for the label."""
        return q[3] and q[2] > owner[2] and self.ring_dist((owner[0], owner[1], owner[0], owner[1]), q) == 0

    def ondisc(self, b, pad=1.5):
        """Box b touches a filled shape at all (even wholly inside it)."""
        return any(self.touches(b, d, pad) for d in self.discs)

    def crossed(self, b, pad=1.5):
        """Number of registered lines that box b touches and filled shapes whose edge it straddles
        (a label wholly inside one is fine: its halo takes the tint of the shape)."""
        n = sum(1 for d in self.discs if self.touches(b, d, pad) and not self.inside(b, d))
        for x1, y1, x2, y2 in self.segs:
            steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 2))
            if any(b[0] - pad <= x1 + (x2 - x1) * i / steps <= b[2] + pad and
                   b[1] - pad <= y1 + (y2 - y1) * i / steps <= b[3] + pad for i in range(steps + 1)):
                n += 1
        return n

    def box(self, x, y, txt, size, anchor="start"):
        w = tw(txt, size)
        x0 = x - w if anchor == "end" else (x - w / 2 if anchor == "middle" else x)
        return (x0, y - styly.F(size) * 0.8, x0 + w, y + styly.F(size) * 0.25)

    def free(self, b, pad=1.5):
        return not any(b[0] < o[2] + pad and o[0] - pad < b[2] and b[1] < o[3] + pad and o[1] - pad < b[3]
                       for o in self.boxes)

    def text(self, x, y, txt, size, fill, anchor="start", style="", raw=None):
        a = f'<text x="{round(x,1)}" y="{round(y,1)}" font-size="{size}" text-anchor="{anchor}" {style}'
        body = raw if raw is not None else esc(txt)
        # halo about half an em wide in the colour of the ground: wheel outlines and arbor
        # lines running through a label stop at its letters
        hw = round(size * 0.55, 2)
        self.t.append(f'{a} aria-hidden="true" fill="{PAPER}" stroke="{PAPER}" '
                      f'stroke-width="{hw}" stroke-linejoin="round">{body}</text>')
        b = self.box(x, y, txt, size, anchor)
        for d in self.discs:                      # label on a tinted shape: tint the halo too
            clr, op = d[3], d[4]
            if clr and op and self.inside(b, d):
                self.t.append(f'<g aria-hidden="true" opacity="{op:g}">{a} aria-hidden="true" fill="{clr}" '
                              f'stroke="{clr}" stroke-width="{hw}" stroke-linejoin="round">{body}</text></g>')
        self.t.append(f'{a} fill="{fill}">{body}</text>')
        self.boxes.append(self.box(x, y, txt, size, anchor))

    def put(self, cands, txt, size, fill, style="", owner=None, leads=()):
        """Popisek na první volné místo z kandidátů [(x, y, anchor)…], jinak tam, kde se kryje nejméně.
        With an owner part (as from part()) the label stays by it: a spot nearer to another
        part is used only when nothing else is left.  `leads` are spots further out
        [(x, y, anchor)…], tried before such a spot, with a short leader line from the owner's
        outline to the label."""
        cands = list(cands) + list(leads)
        n0 = len(cands) - len(leads)
        bs = [self.box(c[0], c[1], txt, size, c[2]) for c in cands]
        def ovl(b):
            return sum(max(0, min(b[2], o[2]) - max(b[0], o[0])) * max(0, min(b[3], o[3]) - max(b[1], o[1]))
                       for o in self.boxes)
        ok = [i for i, b in enumerate(bs) if self.W is None or (b[0] >= 4 and b[2] <= self.W - 4)] \
            or list(range(len(bs)))               # popisek nesmí přetéct plátno
        direct = [i for i in ok if i < n0]
        # Most labels fit without a leader. Keep the priority order but postpone
        # evaluating the many more distant spots until both direct tiers fail.
        near = {i: self.near(bs[i], owner, size) for i in direct}
        org = {}
        def leaders():
            if not owner:
                return []
            scores = []
            for i in ok:
                if i < n0 or not self.free(bs[i]) or self.crossed(bs[i]):
                    continue
                touched = self.touching(bs[i], owner)
                if any(q[3] for q in touched):
                    continue
                org[i] = self.outline_pt(owner, bs[i])
                scores.append((len(touched), math.dist(org[i], self.lead_end(bs[i], org[i])), i))
            return [i for _, _, i in sorted(scores)]
        tiers = [
            (direct, lambda b, i: self.free(b) and not self.crossed(b) and not self.ondisc(b) and near[i]),
            (direct, lambda b, i: self.free(b) and not self.crossed(b) and near[i]),
            (None, lambda b, i: not self.ondisc(b) and self.clear(b, org[i], owner)),
            (None, lambda b, i: self.clear(b, org[i], owner)),
            (direct, lambda b, i: self.free(b) and near[i]),
            (direct, lambda b, i: self.free(b) and not self.crossed(b)),
            (direct, lambda b, i: self.free(b)),
        ]
        i = led = None
        for pool, good in tiers:
            if pool is None:
                if led is None:
                    led = leaders()
                pool = led
            i = next((i for i in pool if good(bs[i], i)), None)
            if i is not None: break
        if i is None:
            i = min(direct or ok, key=lambda k: (ovl(bs[k]), self.crossed(bs[k])))
        if i >= n0:
            # The least-overlapping fallback may have been rejected by leaders().
            if i not in org:
                org[i] = self.outline_pt(owner, bs[i])
            x0, y0 = self.lead_end(bs[i], org[i])
            lx, ly = org[i]
            self.g.append(f'<line x1="{round(lx,1)}" y1="{round(ly,1)}" x2="{round(x0,1)}" y2="{round(y0,1)}" '
                          f'stroke="{fill}" stroke-width="0.7"/>')
            self.avoid(lx, ly, x0, y0)
            self.leaders.append((lx, ly, x0, y0))
        self.text(cands[i][0], cands[i][1], txt, size, fill, cands[i][2], style)

    def touching(self, b, owner, filled_only=False, gap=2.5):
        """Parts other than the owner (and those on its arbor) that box b touches."""
        return [q for q in self.parts if math.hypot(q[0] - owner[0], q[1] - owner[1]) > 1
                and (q[3] or not filled_only) and self.closer(b, q, gap)]

    @staticmethod
    def _cross(a, b, c, d):
        def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

    @staticmethod
    def lead_end(b, p, gap=2.0):
        """End of a leader line from p, stopping gap px short of box b."""
        qx, qy = min(max(p[0], b[0]), b[2]), min(max(p[1], b[1]), b[3])
        L = math.hypot(qx - p[0], qy - p[1]) or 1.0
        return qx - (qx - p[0]) * gap / L, qy - (qy - p[1]) * gap / L

    def clear(self, b, p, owner):
        """The leader from p to box b crosses no other label and no filled part (an outline it
        crosses on the way is fine: the line plainly runs on to the label)."""
        x0, y0 = self.lead_end(b, p)
        steps = max(2, int(math.hypot(x0 - p[0], y0 - p[1]) / 2))
        pts = [(p[0] + (x0 - p[0]) * i / steps, p[1] + (y0 - p[1]) * i / steps) for i in range(1, steps + 1)]
        if any(o[0] - 1 <= x <= o[2] + 1 and o[1] - 1 <= y <= o[3] + 1 for o in self.boxes for x, y in pts):
            return False
        if any(self._cross(p, (x0, y0), l[:2], l[2:]) for l in self.leaders):
            return False                         # nor another leader
        # an outline crossed on the way would make the leader point at that part
        for q in self.parts:
            if q is owner or not q[3] or math.hypot(q[0] - owner[0], q[1] - owner[1]) < 1: continue
            if self.beneath(q, owner):
                continue                         # the owner lies on this part: the leader must cross it
            if any(self.closer((x, y, x, y), q, 1.0) for x, y in pts):
                return False
        return True

    def svg(self, W, H, title=""):
        head = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
                f'font-family="{styly.FONT}" role="img">',
                f'<title>{esc(title)}</title>',
                f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
        return "\n".join(head + self.g + self.t + ['</svg>'])


def dF(v, size):
    """Odstup, který roste s písmem aktuálního stylu (web: beze změny)."""
    return v if styly.is_web() else round(v * styly.F(size) / size, 1)


def key_w():
    """Width of the train sample in the legend, up to its label."""
    return 30 if styly.train_lines() else 15


def key_sample(A, x, ly, clr):
    """Sample of a train (ústrojí) in the legend: a ring, or a short line where the style
    tells the trains apart by line type as well (tisk) — a ring is too small to show it."""
    if styly.train_lines():
        A(f'<line x1="{x}" y1="{ly-4}" x2="{x+24}" y2="{ly-4}" fill="none" stroke="{clr}" stroke-width="1.4"/>')
    else:
        A(f'<circle cx="{x+5}" cy="{ly-4}" r="5" fill="none" stroke="{clr}" stroke-width="1.4"/>')


def legend_rows(items, x0, width):
    """Rozdělí položky legendy [(šířka, …)] do řádků, aby nepřetekly šířku plátna."""
    rows, cur, x = [], [], x0
    for it in items:
        if cur and x + it[0] > x0 + width:
            rows.append(cur); cur, x = [], x0
        cur.append((x, it)); x += it[0] + 18
    if cur:
        rows.append(cur)
    return rows


def num(v):
    return f"{v:g}".replace(".", ",") if LANG != "en" else f"{v:g}"


def is_faithful(B):
    """Věrný režim: každá hřídel, která nese ozubení, má `poloha`."""
    hr = B["doc"]["stroj"].get("hridele", [])
    gear_h = [h for h in hr if any(B["is_gear"](e) for e in h.get("nese", []) if e in B["P"])]
    have = [h for h in gear_h if h.get("poloha")]
    if have and len(have) < len(gear_h):
        miss = [h["id"] for h in gear_h if not h.get("poloha")]
        print(f"⚠ poloha zadána jen u části hřídelí ({len(have)}/{len(gear_h)}); "
              f"věrný režim vypnut, kreslím schématicky. Chybí: {', '.join(miss)}", file=sys.stderr)
    return bool(gear_h) and len(have) == len(gear_h)


def astronomical_roles():
    return {
        "slunecni": ("sun", T("Slunce", "Sun"), "#96530d"),
        "hvezdny": ("zodiac", T("Zvěrokruh", "Zodiac"), "#5b4b8a"),
        "mesicni": ("moon", T("Měsíc", "Moon"), "#166666"),
    }


def add_overlays(sheet, overlays):
    if overlays:
        # SVG fragment links work in the static gallery and in the full-size drawing.
        sheet.t.append('<style class="mesh-switch">.astro-mesh:target { display: inline }</style>')
        for group in overlays.values():
            sheet.t.extend(group)


def panel_overlay(key, title, color, a, b, projected, width, bottom, left, panel_width):
    """Redraw the actual two pitch circles, even when their outlines were merged."""
    x1, y1, r1 = projected[a["id"]]
    x2, y2, r2 = projected[b["id"]]
    teeth = f'{a["zuby"]} → {b["zuby"]}'
    ids = f'{a["id"]} → {b["id"]}'
    group = [
        f'<g id="mesh-{key}" class="astro-mesh" display="none" data-teeth="{teeth}" '
        f'data-driver="{html.escape(a["id"])}" fill="{INK}">',
        f'<rect y="102" width="{width}" height="293" fill="{PAPER}" opacity="0.84"/>',
        # Clear the active panel, including counts for wheels sharing the same axis.
        f'<rect x="{left}" y="102" width="{panel_width}" height="293" fill="{PAPER}"/>',
        f'<rect y="395" width="{width}" height="{bottom-395}" fill="{PAPER}"/>',
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="1.5" stroke-dasharray="4 4"/>',
    ]
    for part, tint in ((a, 0.25), (b, 0.09)):
        x, y, r = projected[part["id"]]
        label_x = x + (r + 10 if r < 60 else 14)
        # Clear the rim of the larger wheel beside a small lantern pinion.
        label_y = y + 6 + (math.copysign(10, y1-y2 if part is a else y2-y1) if r < 10 else 0)
        group.extend([
            f'<circle data-part="{html.escape(part["id"])}" cx="{x}" cy="{y}" r="{r}" fill="{color}" fill-opacity="{tint}" '
            f'stroke="{color}" stroke-width="3"/>',
            f'<circle cx="{x}" cy="{y}" r="2"/>',
            f'<text transform="translate({label_x:.2f} {label_y:.2f})" '
            f'font-size="18" font-weight="bold" fill="{INK}">{part["zuby"]}</text>',
        ])
    # Only mark a contact when the edited pitch circles still meet.
    if abs(math.hypot(x2-x1, y2-y1) - r1 - r2) < 0.1 and r1 + r2 > 0:
        t = r1 / (r1 + r2)
        group.append(f'<circle cx="{x1+(x2-x1)*t:.2f}" cy="{y1+(y2-y1)*t:.2f}" r="{min(5, r1/2, r2/2)}" '
                     f'fill="{PAPER}" stroke="{color}" stroke-width="2.5"/>')
    group.extend([
        f'<text transform="translate({width/2-82} 428)" text-anchor="end" font-size="21" '
        f'fill="{color}">{esc(title)}</text>',
        f'<text transform="translate({width/2} 428)" text-anchor="middle" font-size="23" '
        f'font-weight="bold">{teeth}</text>',
        f'<text transform="translate({width/2+82} 428)" font-size="{min(17, 540/len(ids)):.1f}" '
        f'fill="{color}">{esc(ids)}</text>',
        '</g>',
    ])
    return group


def astrolabe_overlay(pair, title, color, pinion, wheel, a, b, rp, rw, contact, panel, order):
    """Draw the selected mesh above the complete plan, including coincident outlines."""
    px, py = a
    x, y = b
    cx, cy = contact
    width, top, height = panel
    position = ""
    if len(order) == 3 and pinion["id"] in order:
        position = (T("Horní pastorek v elevaci", "Top pinion in elevation"),
                    T("Prostřední pastorek v elevaci", "Middle pinion in elevation"),
                    T("Dolní pastorek v elevaci", "Bottom pinion in elevation"))[order.index(pinion["id"])]
    ids = f'{pinion["id"]} → {wheel["id"]}'
    size = min(15, 432 / len(ids))
    # Keep the annotations inside the driven wheel even when its dimensions change.
    return [
        f'<g id="mesh-{pair}" class="astro-mesh" display="none" text-anchor="middle" '
        f'data-driver="{html.escape(pinion["id"])}" data-teeth="{pinion["zuby"]} → {wheel["zuby"]}" fill="{INK}">',
        f'<rect y="{top}" width="{width}" height="{height}" fill="{PAPER}" opacity="0.88"/>',
        f'<circle data-part="{html.escape(wheel["id"])}" cx="{x:.2f}" cy="{y:.2f}" r="{rw:.2f}" fill="{color}" fill-opacity="0.05" '
        f'stroke="{color}" stroke-width="3"/>',
        f'<circle data-part="{html.escape(pinion["id"])}" cx="{px:.2f}" cy="{py:.2f}" r="{rp:.2f}" fill="{color}" fill-opacity="0.35" '
        f'stroke="{color}" stroke-width="3"/>',
        f'<line x1="{px:.2f}" y1="{py:.2f}" x2="{x:.2f}" y2="{y:.2f}" '
        f'stroke="{color}" stroke-width="1.2" stroke-dasharray="4 4"/>',
        f'<circle cx="{px:.2f}" cy="{py:.2f}" r="2.5"/>',
        f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.5"/>',
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="5" fill="{PAPER}" stroke="{color}" stroke-width="2.5"/>',
        f'<g transform="translate({x:.2f} {y:.2f}) scale({rw/178:.4f})">',
        f'<text y="-72" fill="{color}" font-size="24">{title}</text>',
        f'<text y="-32" font-size="30">{pinion["zuby"]} → {wheel["zuby"]}</text>',
        f'<text y="44" font-size="17">{position}</text>',
        f'<text y="70" font-size="{size:.1f}" fill="{color}">{esc(ids)}</text>',
        '</g></g>',
    ]


def label_region(links, sheet, *ids):
    """Reuse the final collision-adjusted label bounds, including shared labels."""
    if links is not None:
        x0, y0, x1, y1 = sheet.boxes[-1]
        for ident in ids:
            links.append(dict(id=ident, x=(x0+x1)/2, y=(y0+y1)/2,
                              rx=(x1-x0)/2, ry=(y1-y0)/2, label=True))


def plan(B, regions=None, links=None):
    """Věrný čelní pohled: skutečné polohy hřídelí a průměry kol (mm), patra v samostatných panelech."""
    doc, P, vazby = B["doc"], B["P"], B["vazby"]
    st = doc["stroj"]
    hr = st.get("hridele", [])
    konstr = st.get("konstrukce", {})
    ust = {u["id"]: u for u in st.get("ustroji", [])}
    blocks = list(ust)
    uclr = {b: PAL[i % len(PAL)] for i, b in enumerate(blocks)}
    def color(e): return uclr.get(P[e].get("ustroji"), INK)
    def level(e):
        return 1 if ust.get(P[e].get("ustroji"), {}).get("umisteni") == "cifernik" else 0
    h_of = {e: h for h in hr for e in h.get("nese", [])}
    def par(h): return h.get("smer") == "rovnobezna"

    # --- poloměry (mm): roztečný podle modelu, jinak z modulu stroje ---
    mods = [p["roztecny_prumer"] / p["zuby"] for p in P.values()
            if p.get("roztecny_prumer") and isinstance(p.get("zuby"), int) and p["zuby"] > 1]
    mod = median(mods) if mods else None
    def pitch(e):
        p = P[e]
        if p.get("roztecny_prumer"): return p["roztecny_prumer"] / 2
        if p.get("vnejsi_prumer"): return None
        if mod and isinstance(p.get("zuby"), int): return mod * p["zuby"] / 2
        return None
    def outer(e):
        p = P[e]
        return p["vnejsi_prumer"] / 2 if p.get("vnejsi_prumer") else None
    def nums(sv):                                # čísla z textového rozměru („23,6 → 11,2 mm")
        return [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", str(sv or ""))]

    def kind(e):
        p = P[e]; t = p.get("typ")
        if t == "rohatka" or p.get("ozubeni") == "rohatkove": return "ratchet"
        if t == "hvezdice" or p.get("ozubeni") == "hvezdice": return "star"
        if t == "koliky" or p.get("ozubeni") == "koliky": return "pins"
        if t == "perovnik": return "barrel"
        if t == "pero": return "spring"
        if t in ("snek", "zavitek"): return "fusee"
        if t == "natahovaci-ctyrhran": return "square"
        if t == "vreteno": return "verge"
        if t in ("lihyr", "foliot", "setrvacka"): return "foliot"
        if t in ("kladivko",): return "hammer"
        if t in ("zvon", "cimbal"): return "bell"
        if B["is_gear"](e): return "gear"
        return None

    def pos(e):                                  # poloha prvku v mm (hřídel, nebo vlastní `poloha`)
        if P[e].get("poloha"): return tuple(P[e]["poloha"])
        h = h_of.get(e)
        return tuple(h["poloha"]) if h and h.get("poloha") else None

    def rdraw(e):                                # poloměr, který prvek v plánu zabírá
        k = kind(e)
        if k == "fusee": return (max(nums(P[e].get("prumer")) or [20]) / 2)
        return pitch(e) or outer(e) or 4.0

    items = [e for e in P if kind(e) and pos(e) is not None]
    levels = sorted({level(e) for e in items}) or [0]
    LNAME = {0: T("Mezi deskami", "Between the plates"), 1: T("Pod ciferníkem", "Under the dial")}

    # --- měřítko: všechny panely stejné, podle obrysu desky nebo největšího rozsahu ---
    plate = (nums(konstr.get("prumer")) or [None])[0]
    ext = max([math.hypot(*pos(e)) + rdraw(e) for e in items] + [(plate or 0) / 2]) + 3
    S = 236.0                                    # poloviční šířka panelu (px)
    k = S / ext                                  # px na mm
    GAP, TOP = 46, 118
    n = len(levels)
    W = round(2 * MARGIN + n * 2 * S + (n - 1) * GAP)
    if newer(doc) and styly.keep("title"):       # dlouhý název se musí vejít
        W = max(W, round(2 * MARGIN + tw(doc.get("hlavicka", {}).get("nazev", "") , 17) + tw("— čelní pohled", 12) + 12))
    mirror = konstr.get("pohled") == "zepredu"   # y vždy nahoru; pohled jen popisuje, odkud se díváme
    def P2(lv, xy):
        i = levels.index(lv)
        return (MARGIN + S + i * (2 * S + GAP) + xy[0] * k, TOP + S - xy[1] * k)

    styly.canvas(W)                              # nejmenší písmo stylu se odvíjí od šířky plátna
    sh = Sheet()
    sh.W = W
    A = sh.draw

    # --- záběry: bod dotyku, odchylka od osové vzdálenosti ---
    devs, contacts, steps, side = [], [], [], {}
    # Use the actual driving pinion and pitch circles before the plan merges
    # nearly coincident outlines. A role identifies the wheel in either language.
    roles = astronomical_roles()
    overlays = {}
    for v in vazby:
        if v.get("typ") != "zaber": continue
        z, d = v.get("z"), v.get("do")
        if z not in P or d not in P or pos(z) is None or pos(d) is None: continue
        hz, hd = h_of.get(z, {}), h_of.get(d, {})
        if v.get("druh") == "krokovy":
            steps.append((z, d)); continue
        if par(hz) != par(hd):                   # úhlový záběr: pastorek leží tam, kde osa protíná roztečnou kružnici
            pe, we = (z, d) if par(hz) else (d, z)
            hp = h_of[pe]; az = math.radians(hp.get("azimut", 0))
            u = (math.cos(az), math.sin(az)); a0 = pos(pe); c0 = pos(we); r = pitch(we) or outer(we) or 0
            bx, by = a0[0] - c0[0], a0[1] - c0[1]
            b_ = bx * u[0] + by * u[1]; c_ = bx * bx + by * by - r * r
            disc = b_ * b_ - c_
            t_ = min((-b_ + sg * math.sqrt(disc) for sg in (-1, 1)), key=abs) if disc >= 0 else -b_
            side[pe] = (a0[0] + t_ * u[0], a0[1] + t_ * u[1])
            contacts.append((level(we), side[pe]))
            continue
        if par(hz): continue
        r1, r2 = pitch(z), pitch(d)
        if not (r1 and r2): continue
        (x1, y1), (x2, y2) = pos(z), pos(d)
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist <= 0: continue
        devs.append((abs(dist - (r1 + r2)) / dist, z, d))
        t_ = r1 / (r1 + r2)
        contacts.append((level(z), (x1 + (x2 - x1) * t_, y1 + (y2 - y1) * t_)))
        a, b = P2(level(z), (x1, y1)), P2(level(z), (x2, y2))
        role = P[d].get("role")
        if (P[d].get("ustroji") == "astrolab" and P[d].get("typ") == "kolo"
                and P[z].get("typ") == "pastorek" and isinstance(role, str) and role in roles
                and all(type(P[e].get("zuby")) is int for e in (z, d)) and level(z) == level(d)):
            pair, title, accent = roles[role]
            order = sorted((e for e in hz.get("nese", []) if P.get(e, {}).get("typ") == "pastorek"),
                           key=lambda e: B["row"].get(e, 0))
            overlays[pair] = astrolabe_overlay(pair, title, accent, P[z], P[d], a, b, r1 * k, r2 * k,
                                                P2(*contacts[-1]), (W, TOP, 2 * S), order)
        A(f'<line x1="{round(a[0],1)}" y1="{round(a[1],1)}" x2="{round(b[0],1)}" y2="{round(b[1],1)}" '
          f'stroke="{THIN}" stroke-width="0.6" stroke-dasharray="2 3"/>')

    # --- panely: obrys desky, název patra ---
    for lv in levels:
        c0 = P2(lv, (0, 0))
        if plate:
            A(f'<circle cx="{round(c0[0],1)}" cy="{round(c0[1],1)}" r="{round(plate/2*k,1)}" fill="none" '
              f'stroke="{THIN}" stroke-width="1" stroke-dasharray="1 4"/>')
        A(f'<path d="M{round(c0[0]-5,1)},{round(c0[1],1)} h10 M{round(c0[0],1)},{round(c0[1]-5,1)} v10" '
          f'stroke="{THIN}" stroke-width="0.6"/>')
        sh.text(c0[0] - S + 2, TOP - 14, LNAME[lv], 13.5, INK)

    def lab_around(c, rpx, txt, size, fill, style="", xy=(0, 0)):
        cands = []
        base = math.degrees(math.atan2(xy[1], xy[0])) if math.hypot(*xy) > 3 else 55   # nejdřív ven od středu stroje
        # also outside a larger filled disc on the same arbor (ratchet on a barrel), so that
        # the label need not straddle its edge
        coax = [d for d in sh.discs if math.hypot(d[0] - c[0], d[1] - c[1]) < 1]
        outer = [d[2] for d in coax if d[2] > rpx]
        filled = any(abs(d[2] - rpx) < 0.5 for d in coax)
        offs = (0, 32, -32, 64, -64, 100, -100, 140, -140, 180)
        def spot(rad_, ang):
            a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
            anc = "start" if ca > 0.3 else ("end" if ca < -0.3 else "middle")
            return (c[0] + rad_ * ca, c[1] - rad_ * sa + (size * 0.35 if abs(sa) < 0.5 else
                                                          (0 if sa > 0 else size * 0.75)), anc)
        for rr_ in [rpx] + ([max(outer)] if outer else []):
            for off in offs:
                cands.append(spot(rr_ + 5, base + off))
        leads = [spot(rpx + gap, base + off) for gap in (18, 32, 50, 75)          # with a leader line
                 for off in range(0, 360, 20)]
        own = next((q for q in sh.parts if math.hypot(q[0] - c[0], q[1] - c[1]) < 1 and abs(q[2] - rpx) < 0.5),
                   (c[0], c[1], rpx, filled, None))
        sh.put(cands, txt, size, fill, style, owner=own, leads=leads)

    labels = []                                  # popisky až po kresbě (kvůli pořadí a kolizím)
    label_ids = defaultdict(list)
    drawn_r = defaultdict(list)                  # souosé kružnice téhož poloměru → jeden společný popisek
    outlines = {}                                # shared hit geometry for merged gears
    # spouštění (kolík → kladivo → zvon): kladivo se natočí patkou ke kolíku a hlavou ke zvonu,
    # kolík se kreslí na straně kladiva; spojnice se kreslí až po prvcích
    trig = [(v["z"], v["do"]) for v in vazby if v.get("typ") == "spousteni"
            and v.get("z") in P and v.get("do") in P and pos(v["z"]) and pos(v["do"])]
    def trig_from(e): return next((a for a, b in trig if b == e), None)
    def trig_to(e): return next((b for a, b in trig if a == e), None)
    anchor = {}                                  # prvek → (bod, z něhož spouští, bod, kde se ho spouštění dotkne) v px
    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy) or 1.0
        return dx / L_, dy / L_, L_
    def pin_r(e):                                # poloměr kružnice kolíků v px
        if P[e].get("roztecny_prumer") or outer(e): return rdraw(e) * k
        co = [rdraw(x) for x in items if x != e and h_of.get(x) is h_of.get(e) and level(x) == level(e)]
        return (max(co) * 0.72 if co else 6.0) * k   # neznámý → u obvodu největšího souosého prvku
    def pin_spot(e):                             # jediný spouštěcí kolík stojí na straně spouštěného prvku (mm)
        tg = trig_to(e)
        if not tg or P[e].get("zuby", 1) != 1: return None
        a_ = math.atan2(pos(tg)[1] - pos(e)[1], pos(tg)[0] - pos(e)[0]); r_ = pin_r(e) / k
        return (pos(e)[0] + r_ * math.cos(a_), pos(e)[1] + r_ * math.sin(a_)), a_
    order = sorted(items, key=lambda e: -rdraw(e))
    for e in order:
        p, kd, lv, clr = P[e], kind(e), level(e), color(e)
        h = h_of.get(e, {})
        z = p.get("zuby")
        if par(h):                               # hřídel rovnoběžná s deskami: prvky z boku (obdélník)
            az = math.radians(h.get("azimut", 0)); u = (math.cos(az), math.sin(az)); nn = (-u[1], u[0])
            ctr = side.get(e) or pos(e)
            half = (pitch(e) or outer(e) or 4.0)
            th = 3.0 if p.get("typ") == "pastorek" else 2.2      # poloviční tloušťka (schematicky)
            pts = [P2(lv, (ctr[0] + a_ * th * u[0] + b_ * half * nn[0], ctr[1] + a_ * th * u[1] + b_ * half * nn[1]))
                   for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            A('<path d="M' + " L".join(f"{round(x,1)},{round(y,1)}" for x, y in pts) + f' z" fill="{clr}" '
              f'fill-opacity="{0.18 if p.get("typ") == "pastorek" else 0.05}" stroke="{clr}" stroke-width="1.4"/>')
            if p.get("typ") == "korunove-kolo":  # zuby na čele, obrácené k vřeteni
                vx = next((pos(x) for x in P if kind(x) == "verge" and pos(x)), None)
                sg = -1 if (vx and (vx[0] - ctr[0]) * u[0] + (vx[1] - ctr[1]) * u[1] < 0) else 1
                m = 7
                for i in range(m):
                    f0 = -1 + 2 * i / m; f1 = -1 + 2 * (i + 1) / m
                    q = [P2(lv, (ctr[0] + sg * th * u[0] + f0 * half * nn[0], ctr[1] + sg * th * u[1] + f0 * half * nn[1])),
                         P2(lv, (ctr[0] + sg * (th + 2.2) * u[0] + f0 * half * nn[0], ctr[1] + sg * (th + 2.2) * u[1] + f0 * half * nn[1])),
                         P2(lv, (ctr[0] + sg * th * u[0] + f1 * half * nn[0], ctr[1] + sg * th * u[1] + f1 * half * nn[1]))]
                    A('<path d="M' + " L".join(f"{round(x,1)},{round(y,1)}" for x, y in q) +
                      f'" fill="none" stroke="{clr}" stroke-width="0.9"/>')
                labels.append((lv, ctr, half * k, T("korunové kolo", "crown wheel") + f" {z}", clr, 10))
            elif z:
                labels.append((lv, ctr, half * k, str(z), clr, 10))
            sh.area(*P2(lv, ctr), half * k, clr, 0.18 if p.get("typ") == "pastorek" else 0.05, pts)
            if regions is not None:
                x, y = P2(lv, ctr)
                regions.append(dict(id=e, x=x, y=y, rx=th * k, ry=half * k, angle=-h.get("azimut", 0)))
            continue
        c = P2(lv, pos(e)); rr = rdraw(e) * k
        cxs, cys = round(c[0], 1), round(c[1], 1)
        if regions is not None and kd in ("ratchet", "star", "barrel", "fusee"):
            regions.append(dict(id=e, x=cxs, y=cys, rx=round(rr, 1)))
        if kd == "gear":
            key = (lv, round(c[0]), round(c[1]), round(rr))
            if regions is not None:
                circle = outlines.setdefault(key, dict(x=cxs, y=cys, rx=round(rr, 1)))
                regions.append(dict(id=e, **circle))
            label_ids[key].append(e)
            if key in drawn_r:                   # druhé kolo téhož průměru na téže ose: popisek se spojí
                drawn_r[key].append((z, clr))
                continue
            drawn_r[key].append((z, clr))
            if p.get("typ") == "pastorek":
                A(f'<circle cx="{cxs}" cy="{cys}" r="{round(rr,1)}" fill="{clr}" fill-opacity="0.18" '
                  f'stroke="{clr}" stroke-width="1.3"/>')
                sh.area(c[0], c[1], rr, clr, 0.18)
            else:
                A(f'<circle cx="{cxs}" cy="{cys}" r="{round(rr,1)}" fill="none" stroke="{clr}" stroke-width="1.5"/>')
                sh.part(c[0], c[1], rr)
                if p.get("ozubeni") == "pricne":  # příčné kolo: zuby na čele → dvojitá kružnice
                    A(f'<circle cx="{cxs}" cy="{cys}" r="{round(rr-3,1)}" fill="none" stroke="{clr}" '
                      f'stroke-width="0.7" stroke-dasharray="2 2"/>')
            labels.append((lv, pos(e), rr, key, clr, 11))
        elif kd == "ratchet":
            m = int(z) if isinstance(z, int) else 20
            pts = []
            for i in range(m):
                a0 = 2 * math.pi * i / m; a1 = 2 * math.pi * (i + 1) / m
                pts.append(f"L{round(c[0]+rr*math.cos(a0),1)},{round(c[1]-rr*math.sin(a0),1)} "
                           f"L{round(c[0]+(rr-3.2)*math.cos(a1),1)},{round(c[1]-(rr-3.2)*math.sin(a1),1)}")
            A('<path d="M' + " ".join(pts)[1:] + f' z" fill="none" stroke="{clr}" stroke-width="1.1"/>')
            sh.part(c[0], c[1], rr)
            nm = T("rohatka", "ratchet") if p.get("typ") == "rohatka" else T("pilové zuby", "saw teeth")
            unc = f" ±{p['zuby_nejistota']}" if p.get("zuby_nejistota") else ""
            labels.append((lv, pos(e), rr, f"{nm} {z}{unc}" if z else nm, clr, 9.5))
        elif kd == "star":
            m = int(z) if isinstance(z, int) else 12
            ri = rr * 0.5
            poly = []
            for i in range(m):
                a0 = 2 * math.pi * i / m; a1 = a0 + math.pi / m
                poly.append((round(c[0] + rr * math.cos(a0), 1), round(c[1] - rr * math.sin(a0), 1)))
                poly.append((round(c[0] + ri * math.cos(a1), 1), round(c[1] - ri * math.sin(a1), 1)))
            A(f'<path d="M{" L".join(f"{x},{y}" for x, y in poly)} z" fill="{clr}" fill-opacity="0.06" '
              f'stroke="{clr}" stroke-width="1.2"/>')
            sh.area(c[0], c[1], rr, clr, 0.06, poly)
            labels.append((lv, pos(e), rr, T("hvězdice", "star wheel") + f" {z}", clr, 9.5))
        elif kd == "pins":
            m = int(z) if isinstance(z, int) else 1
            rr = pin_r(e)
            if regions is not None and B["is_gear"](e):
                regions.append(dict(id=e, x=cxs, y=cys, rx=round(rr, 1)))
            if m > 1:
                A(f'<circle cx="{cxs}" cy="{cys}" r="{round(rr,1)}" fill="none" stroke="{clr}" '
                  f'stroke-width="0.6" stroke-dasharray="1 3"/>')
            sh.part(c[0], c[1], rr)
            spot = pin_spot(e)
            a_t = spot[1] if spot else math.pi / 2
            for i in range(m):
                a0 = 2 * math.pi * i / m + a_t
                q = (c[0] + rr * math.cos(a0), c[1] - rr * math.sin(a0))
                A(f'<circle cx="{round(q[0],1)}" cy="{round(q[1],1)}" r="2.6" fill="{clr}"/>')
            if spot:                             # spouštěcí kolík: popisek u kolíku
                anchor[e] = (P2(lv, spot[0]),) * 2
                labels.append((lv, spot[0], 4, T("kolík", "pin"), clr, 9.5))
            else:
                labels.append((lv, pos(e), rr, (T("kolíky", "pins") + f" {m}") if m > 1 else T("kolík", "pin"), clr, 9.5))
        elif kd == "barrel":
            A(f'<circle cx="{cxs}" cy="{cys}" r="{round(rr,1)}" fill="{clr}" fill-opacity="0.05" stroke="{clr}" stroke-width="1.6"/>')
            sh.area(c[0], c[1], rr, clr, 0.05)
            sp = []
            for i in range(0, 109):               # pero: tři závity (schematicky)
                a0 = i * math.pi / 18; r_ = 4 + (rr - 8) * i / 108
                sp.append(f"{round(c[0]+r_*math.cos(a0),1)},{round(c[1]-r_*math.sin(a0),1)}")
            A(f'<path d="M{" L".join(sp)}" fill="none" stroke="{clr}" stroke-width="0.7" stroke-opacity="0.4"/>')
            d_ = f" ⌀{num(p['vnejsi_prumer'])} mm" if p.get("vnejsi_prumer") else ""
            labels.append((lv, pos(e), rr, T("pérovník", "barrel") + d_, clr, 10))
        elif kd == "fusee":
            ds = nums(p.get("prumer"))
            for d_ in (ds or [rr * 2 / k]):
                A(f'<circle cx="{cxs}" cy="{cys}" r="{round(d_/2*k,1)}" fill="{clr}" fill-opacity="0.08" stroke="{clr}" stroke-width="1.4"/>')
                sh.area(c[0], c[1], d_ / 2 * k, clr, 0.08)
            labels.append((lv, pos(e), rr, T("šnek", "fusee") + (f" ⌀{p['prumer']}" if p.get("prumer") else ""), clr, 10))
        elif kd == "square":
            A(f'<rect x="{round(c[0]-4,1)}" y="{round(c[1]-4,1)}" width="8" height="8" fill="{PAPER}" stroke="{clr}" '
              f'stroke-width="1.2" transform="rotate(45 {cxs} {cys})"/>')
        elif kd == "verge":
            A(f'<circle cx="{cxs}" cy="{cys}" r="3.2" fill="{PAPER}" stroke="{clr}" stroke-width="1.6"/>')
            sh.part(c[0], c[1], 3.2)
            labels.append((lv, pos(e), 4, T("vřeteno", "verge"), clr, 9.5))
        elif kd == "foliot":
            ln = ((nums(p.get("delka")) or [None])[0] or (plate * 0.42 if plate else 60.0)) / 2 * k
            a0 = math.radians(28)
            x1, y1 = c[0] - ln * math.cos(a0), c[1] + ln * math.sin(a0)
            x2, y2 = c[0] + ln * math.cos(a0), c[1] - ln * math.sin(a0)
            A(f'<line x1="{round(x1,1)}" y1="{round(y1,1)}" x2="{round(x2,1)}" y2="{round(y2,1)}" stroke="{clr}" '
              f'stroke-width="1.2" stroke-dasharray="7 3"/>')
            sh.avoid(x1, y1, x2, y2)
            for xx, yy in ((x1, y1), (x2, y2)):
                A(f'<rect x="{round(xx-3.5,1)}" y="{round(yy-3.5,1)}" width="7" height="7" fill="{clr}"/>')
            sh.put([(x2 + 8, y2 + 3, "start"), (x2, y2 - 8, "middle"), (x1 - 8, y1 + 3, "end")],
                   T("lihýř", "foliot") + ("" if p.get("delka") else T(" (délka schematicky)", " (length schematic)")),
                   9.5, clr)
        elif kd == "hammer":
            src, tgt = trig_from(e), trig_to(e)
            if src or tgt:                       # natočené podle spouštění: hlava ke zvonu, patka ke kolíku
                if tgt:
                    hx, hy, hd = unit(c, P2(lv, pos(tgt)))
                    ln = min(max(hd - 17, 12), 40)
                else:
                    hx, hy, ln = 0.8, -0.6, 20
                head = (c[0] + ln * hx, c[1] + ln * hy)
                A(f'<line x1="{cxs}" y1="{cys}" x2="{round(head[0],1)}" y2="{round(head[1],1)}" stroke="{INK}" stroke-width="1.5"/>')
                A(f'<rect x="{round(head[0]-4,1)}" y="{round(head[1]-4,1)}" width="8" height="8" fill="{INK}"/>')
                sh.avoid(c[0], c[1], head[0], head[1])
                tail = c
                if src:                          # patka sahá až ke kolíku, který ji zvedá (jinak krátké rameno)
                    spot = pin_spot(src) if kind(src) == "pins" else None
                    tx, ty, td = unit(c, P2(lv, spot[0] if spot else pos(src)))
                    tl = min(max(td - 5, 11), 160) if spot else 11
                    tail = (c[0] + tl * tx, c[1] + tl * ty)
                    A(f'<line x1="{cxs}" y1="{cys}" x2="{round(tail[0],1)}" y2="{round(tail[1],1)}" stroke="{INK}" stroke-width="1.5"/>')
                    sh.avoid(c[0], c[1], tail[0], tail[1])
                A(f'<circle cx="{cxs}" cy="{cys}" r="2.2" fill="{INK}"/>')
                anchor[e] = (head, tail)
            else:
                A(f'<circle cx="{cxs}" cy="{cys}" r="2.2" fill="{INK}"/>')
                A(f'<line x1="{cxs}" y1="{cys}" x2="{round(c[0]+16,1)}" y2="{round(c[1]-12,1)}" stroke="{INK}" stroke-width="1.5"/>')
                A(f'<rect x="{round(c[0]+14,1)}" y="{round(c[1]-17,1)}" width="8" height="7" fill="{INK}"/>')
            if src or tgt:                       # natočené kladivo: popisek na straně čepu bez ramen
                lift = src and kind(src) == "pins"
                sh.put([(c[0] + 10, c[1] - 8, "start"), (c[0] + 10, c[1] + 14, "start"),
                        (c[0] - 10, c[1] + 14, "end"), (c[0], c[1] - 14, "middle")],
                       T("kladivo (zvedá ho kolík)", "hammer (lifted by the pin)") if lift
                       else T("kladivo", "hammer"), 9.5, INK)
            else:
                labels.append((lv, pos(e), 20, T("kladivo", "hammer"), INK, 9.5))
        elif kd == "bell":
            A(f'<path d="M{round(c[0]-11,1)},{round(c[1]+8,1)} q0,-19 11,-19 q11,0 11,19 z" fill="none" stroke="{INK}" stroke-width="1.5"/>')
            A(f'<line x1="{round(c[0]-14,1)}" y1="{round(c[1]+8,1)}" x2="{round(c[0]+14,1)}" y2="{round(c[1]+8,1)}" stroke="{INK}" stroke-width="1.2"/>')
            sh.part(c[0], c[1] - 1, 13, True)
            labels.append((lv, pos(e), 16, T("zvon", "bell") if p.get("typ") == "zvon" else T("cimbál", "bell"), INK, 9.5))
            anchor[e] = (c, c)

    # --- spouštění: čárkovaná šipka od toho, co spouští, k tomu, co se spouští ---
    trig_drawn = []
    for a, b in trig:
        if a not in anchor or b not in anchor: continue
        p0, p1 = anchor[a][0], anchor[b][1]
        ux, uy, d_ = unit(p0, p1)
        if kind(b) == "bell": d_ -= 12           # šipka končí u okraje zvonu
        if d_ < 9: continue                      # dotyk (patka u kolíku, hlava u zvonu) stačí
        trig_drawn.append((a, b))
        p0 = (p0[0] + 4 * ux, p0[1] + 4 * uy); p1 = (p0[0] + (d_ - 6) * ux, p0[1] + (d_ - 6) * uy)
        A(f'<line x1="{round(p0[0],1)}" y1="{round(p0[1],1)}" x2="{round(p1[0],1)}" y2="{round(p1[1],1)}" '
          f'stroke="{ACC}" stroke-width="1.1" stroke-dasharray="3 2"/>')
        sh.avoid(p0[0], p0[1], p1[0], p1[1])
        nx, ny = -uy, ux
        tip = (p1[0] + 5 * ux, p1[1] + 5 * uy)
        A(f'<path d="M{round(tip[0],1)},{round(tip[1],1)} L{round(p1[0]+3*nx,1)},{round(p1[1]+3*ny,1)} '
          f'L{round(p1[0]-3*nx,1)},{round(p1[1]-3*ny,1)} z" fill="{ACC}"/>')

    # --- hřídel rovnoběžná s deskami: osa ---
    for h in hr:
        if not (par(h) and h.get("poloha")): continue
        es = [e for e in h.get("nese", []) if e in P and kind(e)]
        pp = [side.get(e) or pos(e) for e in es]
        if len(pp) < 2: continue
        az = math.radians(h.get("azimut", 0)); u = (math.cos(az), math.sin(az))
        ts = [(q[0] - pp[0][0]) * u[0] + (q[1] - pp[0][1]) * u[1] for q in pp]
        a = P2(level(es[0]), (pp[0][0] + (min(ts) - 5) * u[0], pp[0][1] + (min(ts) - 5) * u[1]))
        b = P2(level(es[0]), (pp[0][0] + (max(ts) + 5) * u[0], pp[0][1] + (max(ts) + 5) * u[1]))
        A(f'<line x1="{round(a[0],1)}" y1="{round(a[1],1)}" x2="{round(b[0],1)}" y2="{round(b[1],1)}" '
          f'stroke="{INK}" stroke-width="1.1" stroke-dasharray="8 2 1 2"/>')

    # --- struna / řetízek: tečna z pérovníku na šnek ---
    for v in vazby:
        z, d = v.get("z"), v.get("do")
        if v.get("typ") == "pohon" and z in P and d in P and kind(z) == "barrel" and kind(d) == "fusee" \
                and pos(z) and pos(d):
            (x1, y1), (x2, y2) = pos(z), pos(d); r1, r2 = rdraw(z), rdraw(d)
            dist = math.hypot(x2 - x1, y2 - y1)
            if dist > abs(r1 - r2):
                best = None                       # ze dvou vnějších tečen ta dál od středu stroje (strana schematicky)
                for sg in (1, -1):
                    th = math.atan2(y2 - y1, x2 - x1) + sg * math.acos((r1 - r2) / dist)
                    qa = (x1 + r1 * math.cos(th), y1 + r1 * math.sin(th))
                    qb = (x2 + r2 * math.cos(th), y2 + r2 * math.sin(th))
                    far = math.hypot((qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2)
                    if best is None or far > best[0]: best = (far, qa, qb)
                a, b = P2(level(z), best[1]), P2(level(z), best[2])
                A(f'<line x1="{round(a[0],1)}" y1="{round(a[1],1)}" x2="{round(b[0],1)}" y2="{round(b[1],1)}" '
                  f'stroke="{color(z)}" stroke-width="1.1"/>')
                ch = P.get(v.get("pres"), {})
                nm = ch.get("material") or T("struna", "line")
                sh.put([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 5, "middle"),
                        ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 12, "middle")], nm, 9, color(z), 'font-style="italic"')

    # --- krokový převod (kolíky → hvězdice): čárkovaná spojnice středů ---
    for z, d in steps:
        a, b = P2(level(z), pos(z)), P2(level(z), pos(d))
        A(f'<line x1="{round(a[0],1)}" y1="{round(a[1],1)}" x2="{round(b[0],1)}" y2="{round(b[1],1)}" '
          f'stroke="{INK}" stroke-width="1.1" stroke-dasharray="5 3"/>')
    for lv, q in contacts:                       # body záběru
        c = P2(lv, q)
        A(f'<circle cx="{round(c[0],1)}" cy="{round(c[1],1)}" r="2.6" fill="{PAPER}" stroke="{ACC}" stroke-width="1.2"/>')

    # --- středy hřídelí; hřídel, která prochází do druhého patra, má kroužek ---
    cen = defaultdict(set)
    for e in items:
        h = h_of.get(e)
        if h and not par(h): cen[tuple(pos(e))].add(level(e))
    through = False
    for xy, lvs in cen.items():
        for lv in levels:
            c = P2(lv, xy)
            if lv in lvs:
                A(f'<circle cx="{round(c[0],1)}" cy="{round(c[1],1)}" r="2.1" fill="{INK}"/>')
            if len(lvs) > 1:
                through = True
                A(f'<circle cx="{round(c[0],1)}" cy="{round(c[1],1)}" r="5.5" fill="none" stroke="{INK}" stroke-width="0.9"/>')

    # --- popisky (počty zubů, názvy zvláštních prvků) ---
    # smallest parts first, so that they get the spots next to them; parts seen edge-on (a crown
    # wheel on an arbor parallel to the plates) go before them all, being boxed in by their
    # neighbours on most sides
    edge = {id(t) for t in labels if t[1] in side.values() or any(t[1] == pos(e) for e in items
                                                                  if par(h_of.get(e, {})))}
    for lv, xy, rpx, txt, clr, size in sorted(labels, key=lambda t: (id(t) not in edge, t[2])):
        owners = label_ids.get(txt, ())
        if isinstance(txt, tuple):               # kolo: počet zubů (souosá kola téhož průměru společně)
            zz = [str(z) for z, _ in drawn_r[txt] if z is not None]
            if not zz: continue
            txt = " + ".join(zz)
        lab_around(P2(lv, xy), rpx, txt, size, clr, 'font-style="italic"' if size == 11 else "", xy)

        if owners:
            label_region(links, sh, *owners)

    # --- měřítko ---
    bar = 20 if ext > 45 else 5
    bx, by = MARGIN + 4, TOP + 2 * S + 14
    A(f'<path d="M{bx},{by-4} v8 M{bx},{by} h{round(bar*k,1)} M{round(bx+bar*k,1)},{by-4} v8" fill="none" stroke="{INK}" stroke-width="1.1"/>')
    sh.text(bx + bar * k + 8, by + 4, f"{bar} mm", 10.5, THIN)
    if plate and styly.keep("note"):
        sh.text(bx + bar * k + 62, by + 4, T(f"tečkovaně: obrys desky ⌀{num(plate)} mm",
                                             f"dotted: plate outline ⌀{num(plate)} mm"), 10.5, THIN, style='font-style="italic"')

    # --- hlavička ---
    hl = doc.get("hlavicka", {})
    name = hl.get("nazev", "Soukolí")
    if styly.keep("title"):
        if overlays and not styly.keep("subtitle"):
            # The larger slide font leaves no room for the view name alongside the title.
            sh.text(MARGIN, 40, name, 17, INK)
            sh.text(MARGIN, 62, T("Čelní pohled", "Front view"), 12, THIN)
        else:
            sh.text(MARGIN, 40, name + " — čelní pohled", 17, INK,
                    raw=f'{esc(name)} <tspan font-size="12" fill="{THIN}">— čelní pohled</tspan>')
    view = {"zezadu": T("pohled od víka (zezadu); ze strany ciferníku je obraz zrcadlový",
                        "seen from the back (lid side); mirrored when seen from the dial"),
            "zepredu": T("pohled od ciferníku (zepředu)", "seen from the dial (front)")}.get(konstr.get("pohled"), "")
    if styly.keep("subtitle"):
        subs = (T("kola = roztečné kružnice ve skutečných průměrech · záběr = dotyk kružnic · "
                  "režim: věrný (polohy hřídelí a průměry z modelu, mm)",
                  "wheels = pitch circles at true diameters · mesh = circles touching · "
                  "mode: faithful (arbor positions and diameters from the model, mm)"),
                T("kola = roztečné kružnice ve skutečných průměrech (mm) · záběr = dotyk kružnic",
                  "wheels = pitch circles at true diameters (mm) · mesh = circles touching"),
                T("roztečné kružnice ve skutečných průměrech (mm)", "pitch circles at true diameters (mm)"))
        # a single-panel sheet is too narrow for the full subtitle: take the longest one that fits
        sh.text(MARGIN, 58, next((x for x in subs if tw(x, 11) <= W - 2 * MARGIN), subs[-1]), 11, THIN)
    if view and styly.keep("subtitle"):
        sh.text(MARGIN, 74, view + (T(" · obě patra ve stejném pohledu", " · both levels in the same view")
                                    if n > 1 else ""), 11, THIN, style='font-style="italic"')

    # --- legenda: ústrojí + značky; zalamuje se do šířky plátna ---
    present = [b for b in blocks if any(P[e].get("ustroji") == b for e in items)]
    its = [(key_w() + tw(B["ust_name"].get(u, u), 10), "ust", u) for u in present]
    kinds = {kind(e) for e in items}
    syms = [("mesh", T("Bod záběru", "Point of mesh"))]
    if "ratchet" in kinds: syms.append(("ratchet", T("Pilové zuby: rohatka, není záběr", "Saw teeth: ratchet, not a mesh")))
    if "pins" in kinds: syms.append(("pins", T("Kolíky", "Pins")))
    if steps: syms.append(("step", T("Krokový převod", "Stepped transmission")))
    if any(par(h) for h in hr): syms.append(("side", T("Hřídel rovnoběžná s deskami (kola z boku)",
                                                        "Arbor parallel to the plates (wheels edge-on)")))
    if through: syms.append(("thru", T("Hřídel prochází do druhého patra", "Arbor passes to the other level")))
    if trig_drawn:
        syms.append(("trig", T("Spouštění", "Trigger")))
    if not styly.keep("legend"):                 # prezentace: barvy ústrojí a jen šipka spouštění
        syms = [s for s in syms if s[0] == "trig"]
    its += [(26 + tw(t, 10), "sym", (sk, t)) for sk, t in syms]
    rows = legend_rows(its, MARGIN, W - 2 * MARGIN)
    ly = TOP + 2 * S + 44
    for row in rows:
        for x, (w_, what, dat) in row:
            if what == "ust":
                key_sample(A, x, ly, uclr[dat])
                sh.text(x + key_w(), ly, B["ust_name"].get(dat, dat), 10, THIN)
                continue
            sk, t = dat
            if sk == "mesh":
                A(f'<circle cx="{x+8}" cy="{ly-4}" r="2.6" fill="{PAPER}" stroke="{ACC}" stroke-width="1.2"/>')
            elif sk == "ratchet":
                A(f'<path d="M{x},{ly-1} l4,-6 v6 l4,-6 v6 l4,-6 v6 l4,-6 v6" fill="none" stroke="{INK}" stroke-width="1"/>')
            elif sk == "pins":
                A(f'<circle cx="{x+4}" cy="{ly-4}" r="2.6" fill="{INK}"/><circle cx="{x+13}" cy="{ly-4}" r="2.6" fill="{INK}"/>')
            elif sk == "step":
                A(f'<line x1="{x}" y1="{ly-4}" x2="{x+18}" y2="{ly-4}" stroke="{INK}" stroke-width="1.1" stroke-dasharray="5 3"/>')
            elif sk == "side":
                A(f'<line x1="{x}" y1="{ly-4}" x2="{x+18}" y2="{ly-4}" stroke="{INK}" stroke-width="1.1" stroke-dasharray="8 2 1 2"/>')
                A(f'<rect x="{x+6}" y="{ly-10}" width="5" height="12" fill="none" stroke="{INK}" stroke-width="1"/>')
            elif sk == "trig":
                A(f'<line x1="{x}" y1="{ly-4}" x2="{x+13}" y2="{ly-4}" stroke="{ACC}" stroke-width="1.1" stroke-dasharray="3 2"/>'
                  f'<path d="M{x+18},{ly-4} L{x+13},{ly-1} L{x+13},{ly-7} z" fill="{ACC}"/>')
            elif sk == "thru":
                A(f'<circle cx="{x+8}" cy="{ly-4}" r="5.5" fill="none" stroke="{INK}" stroke-width="0.9"/>'
                  f'<circle cx="{x+8}" cy="{ly-4}" r="2.1" fill="{INK}"/>')
            sh.text(x + 24, ly, t, 10, THIN)
        ly += dF(17, 10)
    H = round(ly + 16)
    if styly.keep("stamp"):
        sh.text(W - MARGIN, H - 12, "horonotace · vrstva E", 10, THIN, "end", 'font-style="italic"')
    worst = max(devs)[0] * 100 if devs else 0.0
    plan.report = (len(devs), worst)
    add_overlays(sh, overlays)
    return sh.svg(W, H, name)


def train_panels(B, regions, links=None):
    """Show the positioned frame by assembly when the dial has no coordinates.

    Coincident astronomical wheels share one outline. Split a return train
    into stages so its two almost identical pitch circles remain readable.
    """
    st, parts = B["doc"]["stroj"], B["P"]
    axes = {e: h for h in st["hridele"] for e in h.get("nese", [])}
    dial = {u["id"] for u in st.get("ustroji", []) if u.get("umisteni") == "cifernik"}
    gears = {e for e in parts if B["is_gear"](e)}
    frame = {e for e in gears if parts[e].get("ustroji") not in dial}
    if not frame or not (gears - frame) or any("poloha" in axes.get(e, {}) for e in gears - frame):
        return None
    circles = {}
    for e in sorted(frame):
        pos = axes.get(e, {}).get("poloha")
        diameter = parts[e].get("roztecny_prumer")
        if not pos or not diameter or not parts[e].get("zuby") or diameter <= 0:
            return None
        circles[e] = (*pos, diameter / 2)
    groups = defaultdict(list)
    for a, b in B["meshes"]:
        if a in frame or b in frame:
            u = parts[a].get("ustroji")
            if a not in frame or b not in frame or u != parts[b].get("ustroji") or u not in B["ust_name"]:
                return None
            groups[u].append((a, b))
    if {e for pairs in groups.values() for pair in pairs for e in pair} != frame:
        return None
    roles = astronomical_roles()
    going = {u["id"] for u in st.get("ustroji", []) if u.get("typ") == "soukoli-jdouci"}
    projected, overlays = {}, {}
    columns = []
    for i, u in enumerate(B["ust_name"]):
        pairs = groups.get(u)
        if not pairs:
            continue
        # Follow a serial train by its shared arbors, independently of YAML link order.
        if len(pairs) in (2, 3):
            chain = [p for p in pairs if all(axes[p[0]] != axes[b] for _, b in pairs)]
            if len(chain) == 1:
                while len(chain) < len(pairs):
                    following = [p for p in pairs if p not in chain and axes[p[0]] == axes[chain[-1][1]]]
                    if len(following) != 1:
                        break
                    chain.extend(following)
                if len(chain) == len(pairs):
                    pairs = chain
        # A reversal between two axes returns power to a coaxial sleeve.
        split = (len(pairs) == 2 and B["col_of"](pairs[0][0]) == B["col_of"](pairs[1][1])
                 and axes[pairs[0][1]] == axes[pairs[1][0]])
        columns.append((u, PAL[i % len(PAL)], [[p] for p in pairs] if split else [pairs]))

    sh = Sheet()
    name = B["doc"].get("hlavicka", {}).get("nazev", "")
    width = max(270, max(tw(B["ust_name"][u], 16) for u, _, _ in columns) + 32)
    W = 40 + sum(width * len(stages) for _, _, stages in columns)
    styly.canvas(W)
    if styly.keep("title"):
        sh.text(25, 30, name, 20, INK)
    if styly.keep("subtitle"):
        sh.text(25, 53, T("Čelní pohled · shodné roztečné kružnice splývají · každé ústrojí má vlastní měřítko",
                          "Front view · coincident pitch circles share an outline · each assembly has its own scale"), 13, THIN)
    x = 20
    rows = max(3, max(len(stage) for _, _, stages in columns for stage in stages))
    bottom = 405 + rows*22
    for u, color, stages in columns:
        mid = x + width * len(stages) / 2
        sh.text(mid, 87, B["ust_name"][u], 16, color, "middle")
        sh.draw(f'<path d="M{x+8} 98 H{2*mid-x-8}" stroke="{color}" stroke-width="1.5"/>')
        def extent(stage):
            discs = [circles[e] for pair in stage for e in pair]
            return (min(x-r for x,y,r in discs), max(x+r for x,y,r in discs),
                    min(y-r for x,y,r in discs), max(y+r for x,y,r in discs))
        bounds = [extent(stage) for stage in stages]
        scale = min(min((width-36)/(r-l), 266/(t-b)) for l,r,b,t in bounds)
        lunar = False
        if len(stages) == 2:
            sh.text(mid, 440, T("Obě kladnice na společném čepu se otáčejí spolu.",
                                "The two pinions on the lower pivot turn together."), 14, color, "middle")
            output = stages[1][0][1]
            onward = [(a, b) for a, b in B["meshes"] if axes.get(a) == axes[output]]
            lunar = any(parts[b].get("role") == "mesicni" for _, b in onward)
            if len(onward) == 1:
                a, b = onward[0]
                msg = T("Volná trubka nese pastorek", "The free sleeve carries the pinion")
                sh.text(mid, 462, f'{msg}  ·  {parts[a]["zuby"]} → {parts[b]["zuby"]}', 14, color, "middle")
        for index, (stage, (left, right, low, top)) in enumerate(zip(stages, bounds), 1):
            cx = x + width / 2
            seen = set()
            for j, (a, b) in enumerate(stage):
                for e in (a, b):
                    px, py, radius = circles[e]
                    X = round(cx + (px - (left+right)/2)*scale, 2)
                    Y = round(251 - (py - (low+top)/2)*scale, 2)
                    R = round(radius * scale, 2)
                    if regions is not None:
                        regions.append(dict(id=e, x=X, y=Y, rx=R))
                    projected[e] = X, Y, R
                    if (X,Y,R) in seen:
                        continue
                    seen.add((X,Y,R))
                    sh.draw(f'<circle cx="{X}" cy="{Y}" r="{R}" stroke="{color}" stroke-width="1.8" '
                            f'fill="{color}" fill-opacity="0.05"/>')
                    sh.draw(f'<circle cx="{X}" cy="{Y}" r="2.6" fill="{INK}"/>')
                    counts = [str(parts[g]["zuby"]) for pair in stage for g in pair if circles[g] == circles[e]]
                    label = " / ".join(counts) if len(set(counts)) > 1 else (
                        f"{len(counts)} × {counts[0]}" if len(counts) > 1 else counts[0])
                    if R < 24:
                        sh.text(X-R-8, Y+5, label, 14, color, "end")
                    else:
                        sh.text(X+11, Y+5, label, 14, color)
                    label_region(links, sh, *(g for pair in stage for g in pair if circles[g] == circles[e]))
                pair = f'{parts[a]["zuby"]} → {parts[b]["zuby"]}'
                role = roles.get(parts[b].get("role"))
                sh.text(cx, 416+j*22, f"{role[1]}   {pair}" if role else pair, 15, INK, "middle")
                if role:
                    key, title, accent = role
                elif lunar:
                    key = f"correction-{index}"
                    title = T(f"Oprava Měsíce · {index}. stupeň", f"Lunar correction · stage {index}")
                    accent = "#a34a24" if index == 1 else "#166666"
                elif u in going and len(stage) == 3:
                    key = f"going-{j+1}"
                    title = T(f"Jicí soukolí · {j+1}. záběr", f"Going train · mesh {j+1}")
                    accent = color
                else:
                    continue
                if all(type(parts[e]["zuby"]) is int for e in (a, b)):
                    overlays[key] = panel_overlay(key, title, accent, parts[a], parts[b],
                                                  projected, W, bottom, x, width)
            x += width
    y = bottom + 20
    # Keep unpositioned dial parts in the key without inventing their locations.
    notes = []
    for u, label in B["ust_name"].items():
        if u not in dial:
            continue
        counts = [str(p.get("chody") or p.get("zuby")) for e, p in parts.items()
                  if e in gears and p.get("ustroji") == u]
        if counts:
            if LANG == "en":
                label = i18n.TR.get(label, label)
            notes.append(f"{label}  " + " → ".join(counts))
    sh.text(25, y, T("Na straně číselníku", "Dial side"), 13, THIN)
    sh.text(215, y, "     ·     ".join(notes), 13, INK)
    if styly.keep("stamp"):
        sh.text(W-25, y, T("horonotace · vrstva E", "horonotace · layer E"), 12, THIN, "end")
    add_overlays(sh, overlays)
    return sh.svg(W, y+22, name)


# Stable fragment IDs shared with the two 3D viewers. Match directed YAML
# links rather than positions in the list or tooth counts (both can change).
CREMONA_PAIRS = {
    ("p-stroj", "kolo-zeme"): ("r1-2", "Vstup", "Input"),
    ("kolo-hnaci", "kolo-vlozene"): ("r3-4", "Mezikolo", "Idler"),
    ("kolo-vlozene", "kolo-mesic-37"): ("r4-5", "Předloha", "Countershaft"),
    ("p-mesic", "kolo-mesic"): ("r6-7", "Měsíc", "Moon"),
    ("p-vlozeny", "kolo-30d"): ("r8-9", "30 dní", "30 days"),
    ("p-slunce", "kolo-slunce"): ("r10-11", "Slunce", "Sun"),
    ("p-drak-a", "p-drak-b"): ("r12-13", "Drak 1", "Dragon 1"),
    ("p-drak-18", "kolo-drak-24"): ("r14-15", "Drak 2", "Dragon 2"),
    ("sroub-drak", "kolo-drak"): ("r16-17", "Šnek", "Worm"),
}
CLUSONE_PAIRS = {
    ("p-cas", "kolo-32"): ("c1-2", "Vstup", "Input"),
    ("p-19", "kolo-slunce"): ("c3-5", "Slunce", "Sun"),
    ("p-19", "kolo-mesic"): ("c3-4", "Měsíc", "Moon"),
    ("p-20", "kolo-40"): ("c6-7", "Planeta A", "Planet A"),
    ("p-15", "kolo-36"): ("c8-9", "A → B", "A → B"),
    ("p-26", "kolo-67"): ("c10-11", "Zvěrokruh", "Zodiac"),
    ("kolo-f", "kolo-g"): ("c-fg", "Fáze Měsíce", "Moon phase"),
}


def schematic_pairs(B):
    parts = B["P"]
    # The Sun and Moon pinions also occur in the Prague and astrolabe examples.
    if {"kolo-zeme", "kolo-vlozene"} <= parts.keys():
        pairs = CREMONA_PAIRS
    elif {"kolo-32", "p-19"} <= parts.keys():
        pairs = CLUSONE_PAIRS
    else:
        return
    links = set(B["meshes"])
    for (a, b), (key, cs, en) in pairs.items():
        if (a, b) not in links:
            continue
        worm = parts[a]["typ"] == "sroub-bez-konce"
        n = parts[a].get("chody" if worm else "zuby")
        m = parts[b].get("zuby")
        if all(type(v) is int and v > 0 for v in (n, m)):
            yield key, T(cs, en), a, b, n, m, worm


def schematic_overlay(key, title, a, b, n, m, worm, projected, width, mid, crossed):
    """Trace both gears in situ and show a readable, separate diagram of the pair."""
    gold, teal = "#99550b", "#106965"
    x, y, r = projected[a]
    u, v, s = projected[b]
    counts = f"{n} → {m}"
    group = [
        f'<g id="mesh-{key}" class="astro-mesh" display="none" data-teeth="{counts}" data-driver="{a}" fill="{INK}">',
        f'<rect y="72" width="{width}" height="{2*mid-144:.1f}" fill="{PAPER}" opacity="0.84"/>',
        f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{THIN}" stroke-dasharray="4 3"/>',
    ]

    def wheel(cx, cy, radius, color, part):
        group.append(f'<circle data-part="{part}" cx="{cx}" cy="{cy}" r="{radius}" '
                     f'fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-width="2.5"/>')
        group.append(f'<circle cx="{cx}" cy="{cy}" r="1.7" fill="{color}"/>')

    def screw(cx, cy):
        group.append(f'<rect data-part="{a}" x="{cx-5}" y="{cy-11}" width="10" height="22" '
                     f'fill="{PAPER}" stroke="{gold}" stroke-width="2"/>')
        for q in range(-9, 8, 4):
            group.append(f'<path d="M{cx-5} {cy+q} l10 3" stroke="{gold}" stroke-width="1.5"/>')

    wheel(u, v, s, teal, b)
    if worm:
        screw(x, y)
    else:
        wheel(x, y, r, gold, a)
    # A closed train need not close geometrically in the schematic projection.
    # Only mark a real external tangency, never a crossing of the two axes.
    if not crossed and not worm and r+s > 0 and abs(math.hypot(u-x, v-y)-r-s) < .2:
        t = r / (r+s)
        group.append(f'<circle cx="{x+(u-x)*t:.2f}" cy="{y+(v-y)*t:.2f}" r="{min(4, r/2, s/2)}" '
                     f'fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>')

    # The inset uses its own scale. Keep very small pinions legible.
    group.append(f'<g transform="translate({width-94:.1f} {mid:.1f})" text-anchor="middle">')
    group.append(f'<path d="M-88 -122 V122" stroke="{THIN}" opacity="0.5"/>')

    def label(y, text, size, color=INK):
        group.append(f'<text y="{y}" font-size="{size}" fill="{color}">{esc(text)}</text>')

    label(-102, title, 21)
    label(-73, counts, 25)
    if worm:
        wheel(12, -9, 42, teal, b)
        group.append('<g transform="translate(-41 -9) scale(2.2)">')
        screw(0, 0)
        group.append('</g>')
    elif crossed and key == "r12-13":
        # Side view of the lantern at right angles to the pin wheel.
        wheel(-17, -9, 39, gold, a)
        for i in range(n if n <= 24 else 0):
            angle = math.tau*i/n
            group.append(f'<circle cx="{-17+32*math.cos(angle):.2f}" cy="{-9+32*math.sin(angle):.2f}" '
                         f'r="3" fill="{gold}"/>')
        group.append(f'<path d="M17 -42 H64 M17 24 H64 M21 -19 H60 M21 1 H60" stroke="{teal}" stroke-width="3"/>')
        group.append(f'<path d="M19 -48 V30 M62 -48 V30" stroke="{teal}" stroke-width="5"/>')
    else:
        scale = min(74/(n+m), 48/max(n, m))
        ra, rb = (round(max(8, z*scale), 2) for z in (n, m))
        wheel(-rb, -9, ra, gold, a)
        wheel(ra, -9, rb, teal, b)
    driver = T("Chody šneku", "Worm starts") if worm else T("Hnací", "Driver")
    label(64, f"{driver} · {n}", 16, gold)
    label(82, a, 15, gold)
    label(108, f'{T("Hnané", "Driven")} · {m}', 16, teal)
    label(126, b, 15, teal)
    group.append('</g></g>')
    return group


def front(B, regions=None, links=None):
    if B.get("stacked"):
        panels = train_panels(B, regions, links)
        if panels:
            return panels
    if is_faithful(B):
        return plan(B, regions, links)
    doc = B["doc"]
    P, meshes, col_of = B["P"], B["meshes"], B["col_of"]
    corder, col_gears = B.get("corder0", B["corder"]), B["col_gears"]
    ust_name = B["ust_name"]

    gear_cols = [c for c in corder if col_gears[c]]
    allz = [P[e]["zuby"] for c in gear_cols for e in col_gears[c] if P[e].get("zuby")]
    zmax = max(allz) if allz else 60
    M = R_MAX / zmax                                   # px na zub (poloměr = M·zuby)

    def rad(e):
        z = P[e].get("zuby")
        return M * z if z else 9.0

    def colrad(c):                                     # největší kružnice ve sloupci
        return max((rad(e) for e in col_gears[c]), default=10.0)

    # barva podle ústrojí — stejné klíčování i pořadí jako vrstva C (barvy C↔E sedí)
    blocks = [u["id"] for u in doc["stroj"].get("ustroji", [])]
    uclr = {b: PAL[i % len(PAL)] for i, b in enumerate(blocks)}
    def color(e): return uclr.get(P[e].get("ustroji"), INK)
    present = {P[e].get("ustroji") for c in gear_cols for e in col_gears[c]}
    usts = [b for b in blocks if b in present]      # do legendy jen přítomné bloky, v pořadí modelu

    # adjacenční seznam sloupců přes záběry
    # (guard: přeskoč záběr s prvkem mimo hřídel → col_of je None; jinak KeyError v colrad)
    cadj = defaultdict(list)
    for z, d in meshes:
        cz, cd = col_of(z), col_of(d)
        if cz is None or cd is None or cz == cd:
            continue
        cadj[cz].append((cd, z, d))
        cadj[cd].append((cz, d, z))

    HR = {h["id"]: h for h in doc["stroj"].get("hridele", [])}
    new = newer(doc)                                   # pravidla 0.3 nesmějí změnit starší výkresy
    def inner(e): return P[e].get("ozubeni") == "vnitrni"
    def gap(za, db):                                   # osová vzdálenost záběru; u vnitřního rozdíl poloměrů
        return abs(rad(za) - rad(db)) if new and (inner(za) or inner(db)) else rad(za) + rad(db)

    center = {}
    if True:                                           # schématický režim — BFS zigzag
        ALT = math.radians(24)
        counter = 0
        placed = set()
        comps = []                                     # samostatné stroje (jicí, bicí…) = komponenty
        for root in gear_cols:
            if root in placed:
                continue
            local = {root: (0.0, 0.0)}
            placed.add(root)
            q = deque([root])
            while q:
                c = q.popleft()
                for (cc, za, db) in cadj[c]:
                    if cc in placed:
                        continue
                    placed.add(cc)
                    cd = gap(za, db)                   # středová vzdálenost = součet poloměrů
                    ang = ALT * (1 if counter % 2 == 0 else -1)
                    if new:                            # směr, v němž se kola nejméně kryjí a smyčka záběrů se zavře
                        def cost(a):
                            x, y = local[c][0] + cd * math.cos(a), local[c][1] + cd * math.sin(a)
                            v = sum(max(0.0, colrad(o) + colrad(cc) - math.hypot(x - q[0], y - q[1]))
                                    for o, q in local.items() if o != c)
                            return v + sum(4 * abs(math.hypot(x - local[o][0], y - local[o][1]) - gap(p, r))
                                           for o, p, r in cadj[cc] if o in local and o != c)
                        ang = min((ang + math.radians(s * d) for d in range(0, 181, 6) for s in (1, -1)),
                                  key=lambda a: round(cost(a), 3))
                    counter += 1
                    x, y = local[c]
                    local[cc] = (x + cd * math.cos(ang), y + cd * math.sin(ang))
                    q.append(cc)
            comps.append(local)
        xcur = ycur = 0.0                              # komponenty pod sebe (bez překryvu) …
        for local in comps:
            cys = [local[c][1] + s * colrad(c) for c in local for s in (-1, 1)]
            cxs = [local[c][0] + s * colrad(c) for c in local for s in (-1, 1)]
            lo, hi, lx = min(cys), max(cys), min(cxs)
            dy = ycur - lo
            for c in local:
                center[c] = (local[c][0] - lx + xcur, local[c][1] + dy)
            if styly.side_by_side():                   # … nebo vedle sebe (obrázek v článku)
                xcur += (max(cxs) - lx) + 50
            else:
                ycur += (hi - lo) + 60

    # normalizace do plátna
    xs = [center[c][0] + dx for c in gear_cols if c in center for dx in (-colrad(c), colrad(c))]
    ys = [center[c][1] + dy for c in gear_cols if c in center for dy in (-colrad(c), colrad(c))]
    minx, miny = (min(xs), min(ys)) if xs else (0, 0)
    ox, oy = MARGIN - minx, TITLE_H + MARGIN - miny
    def pt(c): x, y = center[c]; return (round(x + ox, 1), round(y + oy, 1))
    h = doc.get("hlavicka", {})
    name = h.get("nazev", "Soukolí")
    sub = ("kola = roztečné kružnice (⌀ ∝ zubům) · záběr = dotyk kružnic · režim: schématický (z počtu zubů)")
    # legenda ústrojí se zalamuje; šířka plátna pojme i titulek a podtitul
    W = round(max((max(xs) - minx) + 2 * MARGIN if xs else 400, 600,
                  tw(name, 17) + tw("— čelní pohled", 12) + 2 * MARGIN + 12 if styly.keep("title") else 0,
                  tw(sub, 11) + 2 * MARGIN if styly.keep("subtitle") else 0), 1)
    pairs = list(schematic_pairs(B)) if xs else []
    if pairs:
        W = max(W, round(max(xs) + ox + 189, 1))
    its = [(key_w() + tw(ust_name.get(u, u), 10), u) for u in usts]
    rows = legend_rows(its, MARGIN, W - 2 * MARGIN - (150 if styly.keep("stamp") else 0))   # vpravo dole zůstává místo na razítko
    H = round((max(ys) - miny) + TITLE_H + 2 * MARGIN + 30 + dF(17, 10) * (len(rows) - 1), 1) if ys else 300

    styly.canvas(W)                              # nejmenší písmo stylu se odvíjí od šířky plátna
    sh = Sheet()
    sh.W = W
    A = sh.draw
    if styly.keep("title"):
        sh.text(MARGIN, 40, name + " — čelní pohled", 17, INK,
                raw=f'{esc(name)} <tspan font-size="12" fill="{THIN}">— čelní pohled</tspan>')
    if styly.keep("subtitle"):
        sh.text(MARGIN, 58, sub, 11, THIN)

    # rameno planetového soukolí: od osy ramene ke hřídelím, které unáší
    carried = False
    dial_u = {u["id"] for u in doc["stroj"].get("ustroji", []) if u.get("umisteni") == "cifernik"}
    def at_dial(c): return any(P[e].get("ustroji") in dial_u for e in col_gears[c])
    for c in gear_cols if new else []:
        arm = next((HR[a]["unasec"] for a in B["col_arbors"][c] if HR[a].get("unasec")), None)
        ca = min((k for k, v in B["col_arbors"].items() if arm in v and k in center),
                 key=lambda k: at_dial(k) != at_dial(c), default=None)       # osa ramene na téže straně desky
        if arm is None or ca not in center or c not in center or ca == c: continue
        carried = True
        (x1, y1), (x2, y2) = pt(ca), pt(c)
        A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ARM}" stroke-opacity="0.28" stroke-width="9" stroke-linecap="round"/>')

    # spojnice středů (osa záběru)
    drawn = set()
    for z, d in meshes:
        cz, cd = col_of(z), col_of(d)
        if cz == cd or cz not in center or cd not in center:
            continue
        key = frozenset((cz, cd))
        if key in drawn:
            continue
        drawn.add(key)
        (x1, y1), (x2, y2) = pt(cz), pt(cd)
        A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{THIN}" stroke-width="0.6" stroke-dasharray="2 3"/>')
        # bod záběru
        L = math.hypot(x2 - x1, y2 - y1) or 1
        t = rad(z) / L
        if new:
            if abs(L - gap(z, d)) > 2: continue        # smyčka se v rovině nezavřela: kružnice se nedotýkají
            if inner(d) and not inner(z): t = -t       # vnitřní záběr: dotyk na opačné straně, než je střed věnce
        A(f'<circle cx="{round(x1+(x2-x1)*t,1)}" cy="{round(y1+(y2-y1)*t,1)}" r="2.4" '
          f'fill="none" stroke="{ACC}" stroke-width="1.1"/>')

    # kružnice kol
    for c in gear_cols:
        if c not in center:
            continue
        cx, cy = pt(c)
        for e in sorted(col_gears[c], key=lambda e: -rad(e)):
            r = rad(e); typ = P[e].get("typ"); clr = color(e); z = P[e].get("zuby")
            if regions is not None and typ != "segment":
                size = dict(rx=5, ry=11) if typ == "sroub-bez-konce" else dict(rx=round(r, 1))
                regions.append(dict(id=e, x=cx, y=cy, **size))
            if typ == "segment":                       # ozubený segment: jen výseč na straně záběru
                mate = next((col_of(b if a == e else a) for a, b in meshes if e in (a, b)), None)
                mx, my = pt(mate) if mate in center else (cx + 1, cy)
                mid = math.atan2(my - cy, mx - cx)
                half = math.pi * min(1.0, P[e].get("zuby_segmentu", (z or 6) / 6) / (z or 6))
                if regions is not None:
                    regions.append(dict(id=e, x=cx, y=cy, rx=r, angle=math.degrees(mid), arc=math.degrees(half)))
                (xa, ya), (xb, yb) = ((cx + r * math.cos(mid + q), cy + r * math.sin(mid + q)) for q in (-half, half))
                A(f'<path d="M{cx},{cy} L{xa:.1f},{ya:.1f} A{r:.1f},{r:.1f} 0 {int(half > math.pi / 2)} 1 {xb:.1f},{yb:.1f} z" '
                  f'fill="{clr}" fill-opacity="0.08" stroke="{clr}" stroke-width="1.4"/>')
                continue
            if typ == "sroub-bez-konce":               # šroub bez konce z boku
                A(f'<rect x="{cx-5}" y="{cy-11}" width="10" height="22" fill="{PAPER}" stroke="{clr}" stroke-width="1.3"/>')
                for q in range(-9, 8, 4):
                    A(f'<line x1="{cx-5}" y1="{round(cy+q,1)}" x2="{cx+5}" y2="{round(cy+q+3,1)}" stroke="{clr}" stroke-width="1"/>')
                continue
            if new and inner(e):                       # věnec s vnitřním ozubením: druhá kružnice vně
                A(f'<circle cx="{cx}" cy="{cy}" r="{round(r+4,1)}" fill="none" stroke="{clr}" stroke-width="0.8"/>')
            if typ == "krokove-kolo":
                A(f'<circle cx="{cx}" cy="{cy}" r="{round(r,1)}" fill="none" stroke="{clr}" stroke-width="1.5"/>')
                n = min(int(z or 24), 36)
                for k in range(n):
                    a0 = 2 * math.pi * k / n
                    x1 = cx + r * math.cos(a0); y1 = cy + r * math.sin(a0)
                    x2 = cx + (r + 4) * math.cos(a0 + 0.10); y2 = cy + (r + 4) * math.sin(a0 + 0.10)
                    A(f'<path d="M{round(x1,1)},{round(y1,1)} L{round(x2,1)},{round(y2,1)} '
                      f'L{round(cx+r*math.cos(a0+2*math.pi/n),1)},{round(cy+r*math.sin(a0+2*math.pi/n),1)}" '
                      f'fill="none" stroke="{clr}" stroke-width="0.7"/>')
            elif typ == "pastorek":
                A(f'<circle cx="{cx}" cy="{cy}" r="{round(r,1)}" fill="{clr}" fill-opacity="0.18" '
                  f'stroke="{clr}" stroke-width="1.3"/>')
                sh.area(cx, cy, r, clr, 0.18)
            else:
                A(f'<circle cx="{cx}" cy="{cy}" r="{round(r,1)}" fill="none" stroke="{clr}" stroke-width="1.4"/>')
        # popisek největšího kola (počet zubů) na horním okraji
        big = max(col_gears[c], key=lambda e: rad(e))
        if P[big].get("zuby"):
            rb = rad(big)
            if P[big].get("typ") == "segment":   # počet zubů segmentu u oblouku, ne nad celou kružnicí
                mate = next((col_of(b if a == big else a) for a, b in meshes if big in (a, b)), None)
                mx, my = pt(mate) if mate in center else (cx + 1, cy)
                q = math.hypot(mx - cx, my - cy) or 1
                n_ = f'{P[big]["zuby"]}' + (f' ({P[big]["zuby_segmentu"]})' if P[big].get("zuby_segmentu") else "")
                sh.put([(cx + (mx - cx) / q * rb * k, cy + (my - cy) / q * rb * k + 4, "middle") for k in (0.55, 0.4, 0.7)],
                       n_, 11, color(big))
                label_region(links, sh, big)
                A(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{INK}"/>')
                continue
            sh.put([(cx, cy - rb - 4, "middle"), (cx, cy + rb + 12, "middle"), (cx + rb + 4, cy + 4, "start"),
                    (cx - rb - 4, cy + 4, "end")], P[big]["zuby"], 11, color(big))
            label_region(links, sh, big)
        # menší soustředná kola: čísla u středu (stohovaná, ať se nepřekrývají)
        i = 0
        rp = max([rad(e) for e in col_gears[c] if e is not big and P[e].get("typ") == "pastorek"] + [0.0])
        for e in col_gears[c]:
            if e is big or not P[e].get("zuby"):
                continue                         # vně vyplněného pastorku, ať do něj podklad nevyřízne pruh
            sh.text(cx + max(6, rp + 4), cy + 3 + i * dF(11, 9), P[e]["zuby"], 9, color(e))
            label_region(links, sh, e)
            i += 1
        A(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{INK}"/>')

    if carried and styly.keep("legend"):
        la = H - 16 - dF(17, 10) * len(rows)
        A(f'<line x1="{MARGIN+2}" y1="{la-4}" x2="{MARGIN+20}" y2="{la-4}" stroke="{ARM}" stroke-opacity="0.28" stroke-width="9" stroke-linecap="round"/>')
        sh.text(MARGIN + 30, la, T("Rameno, které unáší hřídele", "Arm carrying the arbors"), 10, THIN)

    # legenda ústrojí (zalomená do šířky) + razítko vpravo dole
    ly = H - 16 - dF(17, 10) * (len(rows) - 1)
    for row in rows:
        for x, (w_, u) in row:
            key_sample(A, x, ly, uclr[u])
            sh.text(x + key_w(), ly, ust_name.get(u, u), 10, THIN)
        ly += dF(17, 10)
    if styly.keep("stamp"):
        sh.text(W - MARGIN, H - 16, "horonotace · vrstva E", 10, THIN, "end", 'font-style="italic"')
    if pairs:
        projected = {e: (*pt(c), round(rad(e), 1)) for c in gear_cols if c in center for e in col_gears[c]}
        crossed = {(v["z"], v["do"]) for v in B["vazby"] if v.get("typ") == "zaber" and v.get("uhel") == 90}
        mid = (TITLE_H + max(ys) + oy + 22) / 2
        overlays = {}
        for key, title, a, b, n, m, worm in pairs:
            if a in projected and b in projected:
                overlays[key] = schematic_overlay(key, title, a, b, n, m, worm, projected, W, mid, (a, b) in crossed)
        add_overlays(sh, overlays)
    return sh.svg(W, H, name)


def main():
    global LANG
    for a in sys.argv[1:]:
        if a.startswith("--lang="):
            LANG = a.split("=", 1)[1]
    styly.from_argv(sys.argv[1:], "E")          # --styl=web|tisk|prezentace
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src = args[0] if args else "examples/ukazka-jednoduchy.yaml"
    dst = args[1] if len(args) > 1 else src.rsplit("/", 1)[-1].replace(".yaml", "-front.svg")
    if "/" not in dst:
        dst = "render/" + dst
    doc = load_model_file(src, cli=__name__ == "__main__")
    B = build(doc)
    svg = styly.finish(i18n.localize(front(B), LANG))
    d = os.path.dirname(dst)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(svg)
    nc = len([c for c in B["corder"] if B["col_gears"][c]])
    extra = ""
    if getattr(plan, "report", None) and is_faithful(B):
        nm, worst = plan.report
        extra = f"; věrný režim: {nm} čelních záběrů, největší odchylka dotyku {worst:.2f} % osové vzdálenosti"
    print(f"→ {dst}  ({nc} hřídelí se soukolím{extra})")


if __name__ == "__main__":
    main()
