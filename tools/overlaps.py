#!/usr/bin/env python3
"""Horonotace — report overlapping and off-canvas text labels in SVG renders.

Label boxes are estimated from the font size and the text length (0.5 em per
character), so the result is a hint, not a measurement.  Rotated texts and
aria-hidden glyphs are skipped.

    python3 tools/overlaps.py render/cech-1525.svg render/cech-1525-front.svg
    python3 tools/overlaps.py                  # all render/*.svg

Exit code 0 = nothing found.
"""
import glob
import html
import os
import re
import sys


def boxes(svg):
    out = []
    for m in re.finditer(r'<text ([^>]*)>(.*?)</text>', svg, re.S):
        at, body = m.group(1), m.group(2)
        if 'aria-hidden' in at or 'transform=' in at:
            continue
        txt = html.unescape(re.sub(r'<[^>]+>', '', body)).replace('︎', '').strip()
        if not txt:
            continue

        def g(k, d=None):
            m2 = re.search(rf'\b{k}="([^"]*)"', at)
            return m2.group(1) if m2 else d

        try:
            x, y = float(g('x', '0')), float(g('y', '0'))
        except ValueError:
            continue
        size = float(g('font-size', '12'))
        anc = g('text-anchor', 'start')
        w = len(txt) * size * 0.5
        x0 = x - w if anc == 'end' else (x - w / 2 if anc == 'middle' else x)
        out.append((x0, y - size * 0.75, x0 + w, y + size * 0.2, txt))
    return out


def viewbox(svg):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    return (float(m.group(1)), float(m.group(2))) if m else (1e9, 1e9)


def main():
    files = sys.argv[1:]
    if not files:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        files = sorted(glob.glob(os.path.join(root, "render", "*.svg")))
    total = 0
    for f in files:
        svg = open(f).read()
        b = boxes(svg)
        W, H = viewbox(svg)
        res = []
        for i in range(len(b)):
            for j in range(i + 1, len(b)):
                a, c = b[i], b[j]
                ox = min(a[2], c[2]) - max(a[0], c[0])
                oy = min(a[3], c[3]) - max(a[1], c[1])
                if ox > 1.5 and oy > 1.5:
                    res.append((a[4], c[4], round(ox), round(oy)))
        off = [a[4] for a in b if a[0] < -1 or a[2] > W + 1 or a[3] > H + 1 or a[1] < -1]
        total += len(res) + len(off)
        if res or off:
            print(os.path.basename(f), len(res), 'overlaps', len(off), 'off-canvas')
            for r in res[:12]:
                print('   ', r)
            for o in off[:6]:
                print('    OFF', o)
    print('TOTAL', total)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
