# SPDX-FileCopyrightText: 2026 David Knespl / Český spolek horologický
# SPDX-License-Identifier: EUPL-1.2
"""Drawing of dial textures in polar coordinates (system Python with Pillow, not Blender)."""
import math

from PIL import Image, ImageDraw, ImageFont

SERIF = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
SERIF_BOLD = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
SYMBOLS = "/System/Library/Fonts/Apple Symbols.ttf"
INK = (58, 56, 66)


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

    def polygon(self, pts, fill):
        """Filled polygon through points given as (radius, angle)."""
        self.d.polygon([self.xy(r, a) for r, a in pts], fill=fill)

    def chord(self, p, q, colour=INK, w=3):
        """Straight line between two points given as (radius, angle)."""
        self.d.line([self.xy(*p), self.xy(*q)], fill=colour, width=w)

    def stamp(self, tile, r, a):
        """Pastes an RGBA tile centred on (r, a), its top turned outwards."""
        tile = tile.rotate(-a, expand=True, resample=Image.Resampling.BICUBIC)
        x, y = self.xy(r, a)
        self.img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))

    def word(self, s, r, a, height_mm, max_width_mm, colour=INK, font=SERIF):
        """A word set straight and squeezed to fit a cell: cap height and largest width in mm."""
        f = ImageFont.truetype(font, 400)
        box = f.getbbox(s)
        tile = Image.new("RGBA", (box[2] - box[0] + 8, box[3] - box[1] + 8), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((4 - box[0], 4 - box[1]), s, font=f, fill=colour)
        h = max(4, int(height_mm * self.k))
        w = max(4, int(min(tile.width * h / tile.height, max_width_mm * self.k)))
        self.stamp(tile.resize((w, h), Image.Resampling.LANCZOS), r, a)
