#!/usr/bin/env python3
"""Horonotace — overview of a whole clock on level 1 (assemblies and the flow between them).

Draws every `ustroji` as a box and every link between two assemblies as an arrow.  Links between
elements count for the assemblies the elements belong to, so the overview works for a detailed
model as well as for one that has assemblies only.

  * column = distance from the source of motion (or `ustroji.misto: [column, row]`),
  * colour of an arrow = kind of link (flow of motion × let-off and locking),
  * line of an arrow or box = `jistota` (documented, derived, assumed, missing in the source).

Usage:  python3 tools/render_prehled.py examples/ukazka-prehled.yaml render/ukazka-prehled-ustroji.svg [--lang=en] [--styl=tisk]
"""
import html
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yaml_merge import load_model_file
import i18n
import styly

LANG = "cs"
PAPER, INK, THIN = styly.PAPER, styly.INK, styly.THIN
FLOW, TRIG, DRV = "#33506b", "#9a3b2e", "#705f31"
TRIGGERS = {"spousteni", "blokuje"}
DASH = {"dolozeno": "", "odvozeno": "9 4", "predpoklad": "4 3", "chybi": "1.5 4"}
MARGIN, BOXW, TOP = 40, 190, 84


def T(cs, en):
    return en if LANG == "en" else cs


def esc(s):
    return html.escape(str(s), quote=True)


def tr(s):
    return i18n.TR.get(s, s) if LANG == "en" else s


def tw(txt, size):
    return len(str(txt)) * styly.F(size) * 0.52


def dF(v, size):
    return v if styly.is_web() else round(v * styly.F(size) / size, 1)


def flows(doc):
    """Links between assemblies: [{z, do, trig, jistota, pozn}], one per pair and kind."""
    st = doc.get("stroj") or {}
    of = {u["id"]: u["id"] for u in st.get("ustroji") or []}
    own = set(of)
    of.update({p["id"]: p["ustroji"] for p in st.get("prvky") or [] if p.get("ustroji") in own and p["id"] not in own})
    out = {}
    for v in st.get("vazby") or []:
        a, b = of.get(v.get("z")), of.get(v.get("do"))
        if not a or not b or a == b:
            continue
        trig = v["typ"] in TRIGGERS
        if v["typ"] == "blokuje" and (a, b, True) in out:
            continue
        direct = v.get("z") in own and v.get("do") in own
        e = out.setdefault((a, b, trig), dict(z=a, do=b, trig=trig, jistota=None, pozn=None))
        if direct or len(e) and e["jistota"] is None:
            e["jistota"] = v.get("jistota") or e["jistota"]
        if direct and v.get("pozn") and len(v["pozn"]) <= 32:      # a short note is a label, a long one is a remark
            e["pozn"] = v["pozn"]
    drives = {u["id"] for u in st.get("ustroji") or [] if u["typ"] == "pohon"}
    for h in st.get("hridele") or []:            # a drive often passes the power on by a common arbor
        bs = list(dict.fromkeys(of[e] for e in h.get("nese", []) if e in of))
        for a in bs:
            for b in bs:
                if a in drives and b not in drives and not any({a, b} == {k[0], k[1]} for k in out):
                    out[a, b, False] = dict(z=a, do=b, trig=False, jistota=None, pozn=None)
    return list(out.values())


def places(us, es):
    """Column and row of every assembly: `misto`, otherwise column = longest way from a source."""
    ids, col = [u["id"] for u in us], {u["id"]: 0 for u in us}
    back = set()                                 # links that close a loop do not push columns to the right
    nxt = defaultdict(list)
    for e in es:
        nxt[e["z"]].append(e["do"])
    state = {}

    def visit(a):
        state[a] = 1
        for b in nxt[a]:
            if state.get(b) == 1:
                back.add((a, b))
            elif b not in state:
                visit(b)
        state[a] = 2
    for a in [i for i in ids if not any(e["do"] == i for e in es)] + ids:
        if a not in state:
            visit(a)
    for _ in ids:
        for e in es:
            if (e["z"], e["do"]) not in back:
                col[e["do"]] = max(col[e["do"]], col[e["z"]] + 1)
    place, used = {}, set()
    for u in us:
        if u.get("misto"):
            # JSON Schema also accepts integral floats. Incrementing a large
            # float may leave it unchanged, so search for free rows in integers.
            coords = u["misto"]
            if not isinstance(coords, list) or len(coords) != 2 or not all(
                (type(n) is int or type(n) is float and n.is_integer()) and n >= 0 for n in coords
            ):
                raise ValueError("Expected two non-negative integer coordinates in misto")
            place[u["id"]] = tuple(map(int, coords))
            used.add(place[u["id"]])
    for i in sorted((i for i in ids if i not in place), key=lambda i: (col[i], ids.index(i))):
        src = [place[e["z"]][1] for e in es if e["do"] == i and e["z"] in place]
        r = min(src) if src else 0
        while (col[i], r) in used:
            r += 1
        place[i] = (col[i], r)
        used.add(place[i])
    cs, rs = sorted({c for c, _ in place.values()}), sorted({r for _, r in place.values()})
    return {i: (cs.index(c), rs.index(r)) for i, (c, r) in place.items()}


def wrap(txt, size, width):
    lines, cur = [], ""
    for w in str(txt).split():
        if cur and tw(cur + " " + w, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur] if cur else lines


def render(doc, links=None):
    us = (doc.get("stroj") or {}).get("ustroji") or []
    es = flows(doc)
    at = places(us, es)
    U = {u["id"]: u for u in us}
    ncol = max([c for c, _ in at.values()] + [0]) + 1
    nrow = max([r for _, r in at.values()] + [0]) + 1
    for _ in range(2):                           # the smallest type of a style follows the canvas width
        boxw = round(max([BOXW] + [tw(w, 13) + 34 for u in us for w in tr(u.get("nazev", u["id"])).split()]
                         + [tw(os.path.basename(u.get("soubor", "")), 9.5) + 24 for u in us]))
        gap = defaultdict(lambda: 44)            # gutter in front of each column, wide enough for the labels
        for c in range(ncol + 1):
            ins = [e for e in es if at[e["do"]][0] == c]
            lab = max([tw(tr(e["pozn"]), 10) for e in ins if e["pozn"]] + [0])
            gap[c] = 34 + 10 * len(ins) + lab + 12 if ins else 44
        gap[0] = gap[0] if any(at[e["do"]][0] == 0 and at[e["z"]][0] != 0 for e in es) else 0
        xs, x = {}, MARGIN
        for c in range(ncol):
            x += gap[c]
            xs[c] = round(x, 1)
            x += boxw
        side = any(at[e["z"]][0] == at[e["do"]][0] for e in es) or any(at[e["do"]][0] < at[e["z"]][0] for e in es)
        hl = doc.get("hlavicka", {})
        title = tr(hl.get("nazev", ""))
        W = round(max(x + (70 if side else 0) + MARGIN, 560, tw(title, 19) + 2 * MARGIN if styly.keep("title") else 0))
        styly.canvas(W)
    s, tx = [], []

    def text(x, y, t, size, fill=INK, anchor="start", style=""):
        line = (f'<text x="{round(x, 1)}" y="{round(y, 1)}" font-size="{size}" text-anchor="{anchor}" {style} '
                f'fill="{fill}">{esc(t)}</text>')
        tx.extend([styly.halo(line, PAPER), line])

    names = {u["id"]: wrap(tr(u.get("nazev", u["id"])), 13, boxw - 34) for u in us}

    def height(u):
        return (14 + dF(16, 13) * len(names[u["id"]]) + (dF(14, 10.5) if u.get("popis") else 0)
                + (dF(13, 9.5) if u.get("soubor") else 0) + 8)
    rowh = {r: max([height(u) for u in us if at[u["id"]][1] == r] + [40]) for r in range(nrow)}
    lanes = defaultdict(list)                    # links that run in the space above a row
    for e in es:
        (ca, ra), (cb, rb) = at[e["z"]], at[e["do"]]
        if cb != ca + 1 and ca != cb:
            lanes[rb].append(e)
    ys, y = {}, TOP
    for r in range(nrow):
        y += 22 + 9 * len(lanes[r])
        ys[r] = y
        y += rowh[r] + 12
    ports = defaultdict(list)                    # (assembly, side) -> links, in the order of the other end
    for e in es:
        e["same"] = at[e["z"]][0] == at[e["do"]][0]
        ports[e["z"], "r"].append((at[e["do"]][1], 0, es.index(e), e))
        ports[e["do"], "r" if e["same"] else "l"].append((at[e["z"]][1], 1, es.index(e), e))
    port = {}
    for (i, sd), lst in ports.items():
        c, r = at[i]
        for k, (_, end, n, e) in enumerate(sorted(lst, key=lambda q: q[:3])):
            port[n, end] = (xs[c] + (boxw if sd == "r" else 0),
                            ys[r] + rowh[r] * (k + 1) / (len(lst) + 1))
    chan = defaultdict(list)                     # gutter -> links with a vertical stretch at its left edge
    for n, e in enumerate(es):
        (ca, ra), (cb, rb) = at[e["z"]], at[e["do"]]
        chan[ca + 1 if e["same"] else cb].append((ra - rb if rb >= ra else 1000 + rb - ra, n))
    vx = {}
    for g, lst in chan.items():
        left = xs[g - 1] + boxw if g else MARGIN - 6
        for k, (_, n) in enumerate(sorted(lst)):
            vx[n] = left + 18 + 10 * k

    used = set()
    labels = []
    lines, asks = [], []                         # (link, segment) of every link; where a question mark may stand
    for n, e in enumerate(es):
        (ca, ra), (cb, rb) = at[e["z"]], at[e["do"]]
        (xa, ya), (xb, yb) = port[n, 0], port[n, 1]
        clr, j = TRIG if e["trig"] else FLOW, e["jistota"]
        used.add(("e", e["trig"], j))
        pts = [(xa, ya)]
        if cb == ca + 1 or e["same"]:
            pts += [(vx[n], ya), (vx[n], yb)]
        else:
            yl = ys[rb] - 14 - 9 * lanes[rb].index(e)
            out = [q for r in range(nrow) for q in lanes[r] if at[q["z"]][0] == ca]
            xo = xa + 4 + 11 * out.index(e) / len(out)          # own vertical, left of those of the next column
            pts += [(xo, ya), (xo, yl), (vx[n], yl), (vx[n], yb)]
        lines += [(n, p, q) for p, q in zip(pts, pts[1:] + [(xb, yb)])]
        sg = -1 if e["same"] else 1              # the arrow enters from the left, within a column from the right
        pts.append((xb - sg * 7, yb))
        d = "M" + " L".join(f"{round(px, 1)},{round(py, 1)}" for px, py in pts)
        dash = f' stroke-dasharray="{DASH[j]}"' if DASH.get(j) else ""
        s.append(f'<path d="{d}" fill="none" stroke="{clr}" stroke-width="1.6"{dash}/>')
        s.append(f'<path d="M{round(xb, 1)},{round(yb, 1)} l{-sg * 9},-4 v8 z" fill="{clr}"/>')
        if e["pozn"] and not e["same"]:
            text(xb - 14, yb - 5, tr(e["pozn"]), 10, clr, "end")
            labels.append((xb - 14 - tw(tr(e["pozn"]), 10), yb - 5 - dF(10, 10), xb - 14, yb - 3))
        if j == "chybi":
            asks.append((n, pts, clr))

    qw, qh, taken = tw("?", 13), dF(13, 13), []
    for n, pts, clr in asks:                     # beside or on its own line, clear of the other links, labels and boxes
        segs, cand = list(zip(pts, pts[1:])), []
        for (ax, ay), (bx, by) in sorted(segs, key=lambda q: -abs(q[0][0] - q[1][0]) - abs(q[0][1] - q[1][1])):
            for f in (0.5, 0.35, 0.65, 0.2, 0.8):
                mx, my = ax + f * (bx - ax), ay + f * (by - ay)
                cand += [(mx - 5 - qw, my), (mx + 5, my)] if ax == bx else [(mx - qw / 2, my)]
        cand.insert(0, (vx[n] - 5 - qw, (pts[-2][1] + pts[-3][1]) / 2))

        def clash(c):
            x0, y0, x1, y1 = c[0] - 2, c[1] - qh * 0.45, c[0] + qw + 2, c[1] + qh * 0.45
            hit = sum(min(p[0], q[0]) < x1 and max(p[0], q[0]) > x0 and min(p[1], q[1]) < y1 and max(p[1], q[1]) > y0
                      for m, p, q in lines if m != n)
            hit += sum(xs[c_] < x1 and xs[c_] + boxw > x0 and ys[r_] < y1 and ys[r_] + rowh[r_] > y0 for c_, r_ in at.values())
            hit += sum(b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0 for b in taken + labels)
            return hit
        c = min(cand, key=clash)                 # the first of the best places
        taken.append((c[0], c[1] - qh * 0.45, c[0] + qw, c[1] + qh * 0.45))
        text(c[0], c[1] + 4, "?", 13, clr, "start", 'font-weight="bold"')

    def own_drive(u):                            # default of the trains, unless their drive has a box of its own
        return (u["typ"] in ("soukoli-jdouci", "soukoli-bici", "soukoli-zvonici")
                and not any(e["do"] == u["id"] and U[e["z"]]["typ"] == "pohon" for e in es))
    for u in us:
        c, r = at[u["id"]]
        x0, y0, h, j = xs[c], ys[r], rowh[r], u.get("jistota")
        if links is not None:
            links.append(dict(id=u["id"], x=x0+boxw/2, y=y0+h/2, rx=boxw/2, ry=h/2))
        used.add(("u", None, j))
        dash = f' stroke-dasharray="{DASH[j]}"' if DASH.get(j) else ""
        s.append(f'<rect x="{x0}" y="{round(y0, 1)}" width="{boxw}" height="{round(h, 1)}" rx="3" fill="{PAPER}" '
                 f'stroke="{INK}" stroke-width="1.5"{dash}/>')
        yy = y0 + 4 + dF(16, 13)
        for ln in names[u["id"]]:
            text(x0 + 12, yy, ln, 13)
            yy += dF(16, 13)
        if u.get("popis"):
            text(x0 + 12, yy - 1, tr(u["popis"]), 10.5, THIN)
            yy += dF(14, 10.5)
        if u.get("soubor"):
            text(x0 + 12, yy - 1, re.sub(r"\.ya?ml$", "", os.path.basename(u["soubor"])), 9.5, THIN, style='font-style="italic"')
        if u.get("pohon", "vlastni" if own_drive(u) else None) == "vlastni":
            xw, yw = x0 + boxw - 17, y0 + 8      # its own drive: a small weight on a line
            s.append(f'<path d="M{xw},{yw} v6 M{xw-5},{yw+6} h10 l-1.5,11 h-7 z" fill="none" stroke="{DRV}" stroke-width="1.4"/>')

    y = max([ys[r] + rowh[r] for r in ys] + [TOP]) + 34
    if styly.keep("legend"):
        items = []
        if any(k == "e" and t is False for k, t, _ in used): items.append(("l", FLOW, "", T("tok pohybu", "flow of motion")))
        if any(k == "e" and t for k, t, _ in used): items.append(("l", TRIG, "", T("spouštění, blokování", "let-off, locking")))
        for j, t in (("odvozeno", T("odvozeno", "derived")), ("predpoklad", T("předpoklad", "assumed")),
                     ("chybi", T("v prameni chybí", "missing in the source"))):
            if any(q == j for _, _, q in used): items.append(("l", INK, DASH[j], t))
        if any(DRV in q for q in s): items.append(("w", DRV, "", T("vlastní pohon", "own drive")))
        x = MARGIN
        for k, clr, dash, t in items:
            if x > MARGIN and x + 34 + tw(t, 10.5) > W - MARGIN:
                x, y = MARGIN, y + dF(17, 10.5)
            if k == "l":
                da = f' stroke-dasharray="{dash}"' if dash else ""
                s.append(f'<line x1="{round(x, 1)}" y1="{round(y-4, 1)}" x2="{round(x+26, 1)}" y2="{round(y-4, 1)}" stroke="{clr}" stroke-width="1.6"{da}/>')
            else:
                s.append(f'<path d="M{round(x+15, 1)},{round(y-14, 1)} v4 m-5,0 h10 l-1.5,11 h-7 z" fill="none" stroke="{clr}" stroke-width="1.4"/>')
            text(x + 34, y, t, 10.5, THIN)
            x += 34 + tw(t, 10.5) + 22
        y += 24
    if styly.keep("stamp"):
        text(W - MARGIN, y, T("horonotace · přehled ústrojí", "horonotace · overview of assemblies"), 10, THIN, "end", 'font-style="italic"')
    H = round(y + 16)
    if styly.keep("title"):
        text(MARGIN, 38, title, 19)
    if styly.keep("subtitle"):
        text(MARGIN, 58, T("Přehled ústrojí: odkud kam jde pohyb a co co spouští",
                           "Overview of assemblies: where the motion goes and what lets off what"), 11, THIN)
    return "\n".join([f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="{styly.FONT}" role="img">',
                      f'<title>{esc(title)}</title>', f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'] + s + tx + ["</svg>"])


def main(argv):
    global LANG
    for a in argv:
        if a.startswith("--lang="):
            LANG = a.split("=", 1)[1]
    styly.from_argv(argv, "C")
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 0
    doc = load_model_file(args[0], cli=__name__ == "__main__")
    svg = styly.finish(render(doc))
    if os.path.dirname(args[1]):
        os.makedirs(os.path.dirname(args[1]), exist_ok=True)
    with open(args[1], "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"→ {args[1]}  ({len((doc.get('stroj') or {}).get('ustroji') or [])} ústrojí)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
