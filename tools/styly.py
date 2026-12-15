#!/usr/bin/env python3
"""Horonotace — render styles (appearance of layers C, D, E and the symbol sheet).

The renderers draw in the base style ``web`` (serif type on cream paper, the muted
palette below).  Every other style is a set of tokens applied to that drawing:

  * type       — font stack, weight, size factor and smallest size,
  * lines      — stroke factor, the thinnest line and the hairline for thin auxiliary lines,
  * colours    — paper and a mapping of the palette (tonal for black-and-white print, unchanged
                 for colour print, darker for a projector),
  * symbols    — scale of the glyphs (hammer, bell, fusee, spring …) about their anchor,
  * omissions  — secondary labels left out (legend, subtitle, stamp).

Sizes that change the layout (type size, glyph size, omitted labels) are read by the
renderers while they lay the drawing out, so label collision checks see the real sizes.
Lines and colours are applied to the finished SVG by ``finish()``.

    --styl=web          today's look (default; output byte for byte as before)
    --styl=tisk         technical style for a printed publication: thin sans-serif type,
                        thinner lines, hairline auxiliaries, grey tones only (black-and-white print)
    --styl=tisk-barva   the same technical style for colour print: type and lines as tisk,
                        the colours of the trains and dials kept, on white paper
    --styl=prezentace   slides / projector: larger type and symbols, heavy lines, high contrast,
                        secondary labels left out
    --styl=clanek       black-and-white print as a small figure in an article: grey tones and
                        line types as tisk, but type and symbols large enough to stay readable
                        when the drawing is reduced to a text column; no title, subtitle,
                        legend or stamp (the caption says it)

Usage in a renderer:

    import styly
    styly.use("tisk", "C")          # style + layer (C, D, E, S = symbol sheet)
    size = styly.F(12.5)            # type size as laid out
    if styly.keep("legend"): ...    # secondary label kept in this style?
    svg = styly.finish(svg)         # lines, colours, fonts
"""
import re

# --- base palette and type (style web) — the renderers draw with these; the other colours
#     of the renderers (palette of trains, dial colours) are mapped by map_color() --------
PAPER = "#f4eedd"
INK = "#1f1c14"
THIN = "#6b6253"
FONT = "Georgia,'Times New Roman',serif"

SANS_LIGHT = ("'Helvetica Neue','Segoe UI',Roboto,'Source Sans 3','Fira Sans',"
              "'Noto Sans',Arial,sans-serif")
SANS = "'Segoe UI','Helvetica Neue',Roboto,'Source Sans 3','Noto Sans',Arial,sans-serif"

STYLES = {
    "web": {
        "font": FONT, "weight": None,
    },
    "tisk": {
        "font": SANS_LIGHT, "weight": "300",
        "font_k": 1.0,
        "stroke_k": 0.72, "hair_at": 0.8, "hair": 0.4, "stroke_min": 0.35,
        "paper": "#ffffff", "colors": "grey",
        "sym": 1.0, "omit": set(),
        # layers where the trains (ústrojí) also get a line type, not only a grey tone
        "train_dash": {"E"},
    },
    # colour print: type and lines as tisk; colours kept (the trains are told apart by colour,
    # so no line types), white paper
    "tisk-barva": {
        "font": SANS_LIGHT, "weight": "300",
        "font_k": 1.0,
        "stroke_k": 0.72, "hair_at": 0.8, "hair": 0.4, "stroke_min": 0.35,
        "paper": "#ffffff", "colors": "print",
        "sym": 1.0, "omit": set(),
        "train_dash": set(),
    },
    "prezentace": {
        "font": SANS, "weight": "500",
        # type: factor per layer (C, D, E, S = symbol sheet), and the smallest size given as
        # pixels on a slide 1920 px wide (the drawing is scaled to the slide width)
        "font_k": {"C": 1.2, "D": 1.2, "E": 1.25, "S": 1.3},
        "font_min_px": 21.0,             # smallest label on a 1920 px wide slide
        "stroke_k": 1.8, "stroke_min_px": 2.6,   # thinnest line on a 1920 px wide slide
        "paper": "#ffffff", "colors": "contrast",
        "sym": {"C": 1.5, "D": 1.0, "E": 1.0, "S": 1.4},
        "omit": {"legend", "subtitle", "stamp", "note", "fine"},
    },
    # a figure in an article, reduced to about 0.35–0.4 pt per drawing unit: the smallest label
    # is 17 units (about 6 pt in print), the thinnest line 0.75 (about 0.25 pt)
    "clanek": {
        "font": SANS, "weight": "400",
        "font_k": {"C": 1.2, "D": 1.2, "E": 1.25, "S": 1.3},
        "font_min": {"C": 17.0, "E": 17.0},      # smallest label in drawing units, per layer
        "stroke_k": 1.0, "hair_at": 0.8, "hair": 0.75, "stroke_min": 0.75,
        "paper": "#ffffff", "colors": "grey",
        "sym": {"C": 1.5, "D": 1.0, "E": 1.0, "S": 1.4},
        "omit": {"title", "legend", "subtitle", "stamp", "note", "fine"},
        "train_dash": {"E"},
        "side_by_side": {"E"},                   # going and striking train next to each other
    },
}
NAMES = tuple(STYLES)

# print (tisk): the palette of trains and tubes as distinct grey tones, so that the colour
# key (legend) still tells the trains apart in black-and-white print
TONES = {
    # trains (render_svg PALETTE = render_front PAL), in the order the blocks get them
    "#2f6b6b": "#3c3c3c", "#9a3b2e": "#000000", "#5b4b8a": "#5e5e5e", "#b5702a": "#7c7c7c",
    "#33506b": "#262626", "#3f7d56": "#6c6c6c", "#6f7a2a": "#4a4a4a", "#8a4b6b": "#8c8c8c",
    "#4a6a8a": "#1a1a1a",
    # coaxial tubes (render_svg TUBEPAL)
    "#2e5e8c": "#202020", "#2f7d5a": "#555555", "#9a5a2e": "#868686", "#6b4b8a": "#3a3a3a",
    "#8a3b3b": "#707070", "#3f7d7d": "#4e4e4e",
}

# print (tisk): a second channel for the trains — a line type per train, so that the trains
# stay apart even where two greys are close.  The first train is drawn solid.  The patterns
# avoid the dashes the layers already use for other meanings (2 3, 1 4, 2 2, 1 3, 5 3, 7 3, 8 2 1 2).
TRAIN_DASH = {
    "#2f6b6b": None, "#9a3b2e": "14 3", "#5b4b8a": "1.5 1.5", "#b5702a": "3 1.5",
    "#33506b": "14 2 2 2", "#3f7d56": "14 2 2 2 2 2", "#6f7a2a": "6 1.5 1.5 1.5 1.5 1.5",
    "#8a4b6b": "2 1 2 4", "#4a6a8a": "20 3 3 3",
}

# --- current style ------------------------------------------------------------------------
NAME = "web"
LAYER = "C"
S = STYLES["web"]
CANVAS_W = None          # width of the drawing, set by the renderer once known (prezentace)


def use(name="web", layer=None):
    """Select the style (and the layer the next drawing belongs to)."""
    global NAME, S, LAYER, CANVAS_W
    if name not in STYLES:
        raise ValueError(f"unknown style {name!r}; choose one of {', '.join(NAMES)}")
    NAME, S = name, STYLES[name]
    if layer:
        LAYER = layer
    CANVAS_W = None


def from_argv(argv, layer):
    """Read --styl=… (default web) from command-line arguments and select it."""
    name = next((a.split("=", 1)[1] for a in argv if a.startswith("--styl=")), "web")
    use(name, layer)
    return name


def is_web():
    return NAME == "web"


def canvas(w):
    """Tell the style how wide the drawing is (the smallest type size depends on it)."""
    global CANVAS_W
    CANVAS_W = float(w)


def _tok(key, default=None):
    v = S.get(key, default)
    return v.get(LAYER, default) if isinstance(v, dict) else v


def F(size):
    """Type size as drawn in the current style (web: unchanged, same type)."""
    if NAME == "web":
        return size
    k = _tok("font_k", 1.0)
    v = size * k
    px = S.get("font_min_px")
    if px and CANVAS_W:
        v = max(v, px * CANVAS_W / 1920.0)
    v = max(v, _tok("font_min", 0.0))
    return round(v, 1)


def sym():
    """Scale of glyphs (symbols) about their anchor point."""
    return 1.0 if NAME == "web" else _tok("sym", 1.0)


def keep(kind):
    """Is a secondary label of this kind drawn? (title, legend, subtitle, stamp, note)"""
    return NAME == "web" or kind not in S.get("omit", ())


def train_lines():
    """Are the trains (ústrojí) of this layer told apart by line type too? (tisk, layer E)"""
    return LAYER in S.get("train_dash", ())


def side_by_side():
    """Are separate trains laid out next to each other instead of one below the other?"""
    return LAYER in S.get("side_by_side", ())


def g_open(x, y):
    """Opening tag that scales a glyph about (x, y); '' when the glyph is not scaled."""
    k = sym()
    if k == 1.0:
        return ""
    return f'<g transform="translate({round(x, 1)},{round(y, 1)}) scale({k}) translate({round(-x, 1)},{round(-y, 1)})">'


def g_close():
    return "" if sym() == 1.0 else "</g>"


# --- colours ------------------------------------------------------------------------------
def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def _luma(rgb):
    r, g, b = rgb
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def map_color(h, role="line"):
    """Colour of the base palette → colour in the current style.

    role: "line" (stroke), "text" (fill of a label) or "area" (fill of a shape).
    Areas keep their lightness, lines and type get darker where the style asks for it.
    """
    if NAME == "web":
        return h
    lo = h.lower()
    if lo in ("#f4eedd", "#fff", "#ffffff"):
        return S["paper"]
    rgb = _rgb(lo)
    y = _luma(rgb)
    if S["colors"] == "grey":                  # tones only: grey of the same lightness
        if lo in TONES:
            return TONES[lo]
        if role == "area":
            return _hex(*(255 * (y if y < 0.8 else 0.5 + 0.5 * y),) * 3)
        return _hex(*(255 * min(0.6, y ** 1.25),) * 3)   # lines and type a little darker for print
    if S["colors"] == "print":                 # colour print: only the paper turns white
        return h
    if S["colors"] == "contrast":              # darker, more saturated lines and type
        if lo == INK:
            return "#000000"
        if role == "area" or y >= 0.62:        # areas and light colours stay
            return lo
        k = min(1.0, 0.30 / y) if y > 0 else 1.0
        return _hex(*(c * k for c in rgb))
    return h


HALO_EM = 0.55                                 # width of the halo under a label, in em


def halo(text_el, colour=PAPER):
    """Halo copy of a <text> element: the same text stroked and filled in the colour of the
    ground, about half an em wide, to be drawn just under the label (aria-hidden, so screen
    readers read the label once).  Lines and outlines running through the label then stop
    at its letters."""
    m = re.search(r'\sfont-size="([\d.]+)"', text_el)
    w = round(float(m.group(1)) * HALO_EM, 2) if m else 5.5
    h = re.sub(r'(\s)fill="[^"]*"', rf'\1fill="{colour}"', text_el)
    return h.replace("<text ", f'<text aria-hidden="true" stroke="{colour}" stroke-width="{_fmt(w)}" '
                               f'stroke-linejoin="round" ', 1)


# --- finishing the SVG --------------------------------------------------------------------
_SHAPES = {"line", "path", "circle", "rect", "ellipse", "polyline", "polygon"}
_TAG = re.compile(r"<([a-zA-Z]+)((?:\s[^<>]*?)?)(/?)>")
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _fmt(v):
    v = round(v, 2)
    return str(int(v)) if v == int(v) else str(v)


def _stroke(sw, W):
    if "hair_at" in S:                         # print styles (tisk, tisk-barva, clanek)
        if sw <= S["hair_at"]:
            return S["hair"]
        return max(sw * S["stroke_k"], S["stroke_min"])
    if "stroke_min_px" in S:                   # prezentace
        return max(sw * S["stroke_k"], S["stroke_min_px"] * W / 1920.0)
    return sw


def _attr(attrs, name):
    m = re.search(rf'\s{name}="([^"]*)"', attrs)
    return m.group(1) if m else None


def _set(attrs, name, val):
    return re.sub(rf'(\s{name}=")[^"]*(")', lambda m: m.group(1) + val + m.group(2), attrs, count=1)


def _train_dash(name, attrs, sw):
    """Line type of a train outline (tisk), or None.  Small markers and fine detail stay solid."""
    if not train_lines() or name not in _SHAPES:
        return None
    st = _attr(attrs, "stroke")
    if not st or st.lower() not in TRAIN_DASH or _attr(attrs, "stroke-dasharray"):
        return None
    try:
        if sw is None or float(sw) < 1.0:
            return None
        if name == "circle" and float(_attr(attrs, "r") or 0) < 4:
            return None
        if name == "rect" and float(_attr(attrs, "width") or 0) < 10:
            return None
    except ValueError:
        return None
    return TRAIN_DASH[st.lower()]


def finish(svg):
    """Apply lines, colours and type of the current style to a finished SVG (web: unchanged)."""
    if NAME == "web":
        return svg
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    W = float(m.group(1)) if m else 1000.0
    if CANVAS_W is None and S.get("font_min_px"):
        canvas(W)

    def tag(m):
        name, attrs, close = m.group(1), m.group(2), m.group(3)
        if not attrs:
            return m.group(0)
        if name == "svg":
            attrs = attrs.replace(f'font-family="{FONT}"', f'font-family="{S["font"]}"'
                                  + (f' font-weight="{S["weight"]}"' if S.get("weight") else ""))
        fs = _attr(attrs, "font-size")
        sw = _attr(attrs, "stroke-width")
        dash = _train_dash(name, attrs, sw)
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        k_fs = 1.0
        if fs is not None:
            try:
                f0 = float(fs)
                f1 = F(f0)
                k_fs = f1 / f0 if f0 else 1.0
                attrs = _set(attrs, "font-size", _fmt(f1))
            except ValueError:
                pass
        if name in ("text", "tspan"):
            if sw is not None and k_fs != 1.0:  # halo under a label grows with the type
                try:
                    attrs = _set(attrs, "stroke-width", _fmt(float(sw) * k_fs))
                except ValueError:
                    pass
        elif sw is None and name in _SHAPES and re.search(r'\sstroke="(?!none)[^"]*"', attrs):
            attrs += f' stroke-width="{_fmt(_stroke(1.0, W))}"'     # výchozí tloušťka 1
        elif sw is not None:
            try:
                old = float(sw)
                new = _stroke(old, W)
                attrs = _set(attrs, "stroke-width", _fmt(new))
                da = _attr(attrs, "stroke-dasharray")
                if da and NAME == "prezentace" and old > 0:
                    k = min(3.0, max(1.0, new / old) ** 0.6)
                    attrs = _set(attrs, "stroke-dasharray",
                                 _NUM.sub(lambda q: _fmt(float(q.group(0)) * k), da))
            except ValueError:
                pass
        hal = 'aria-hidden="true"' in attrs     # halo under a label: coloured like the ground under it
        if NAME == "prezentace" and not hal:
            for op in ("opacity", "stroke-opacity"):
                o = _attr(attrs, op)
                if o:
                    try:
                        ov = float(o)
                        if ov >= 0.4:
                            attrs = _set(attrs, op, _fmt(ov + (1 - ov) * 0.5))
                    except ValueError:
                        pass
        def col(q):
            key, val = q.group(1), q.group(2)
            role = ("area" if hal else
                    "line" if key == "stroke" else
                    "text" if name in ("text", "tspan") else "area")
            return f'{key}="{map_color(val, role)}"'
        attrs = re.sub(r'([\w-]+)="(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})"', col, attrs)
        return f"<{name}{attrs}{close}>"

    return _TAG.sub(tag, svg)


if __name__ == "__main__":
    print("styles:", ", ".join(NAMES))
