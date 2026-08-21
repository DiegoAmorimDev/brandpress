# -*- coding: utf-8 -*-
"""
Turning text into outlines.

A logotype is not typed text, it is drawing. To own it you need the glyph
contours themselves: to swap a letter for a symbol, to tighten the spacing, and
to hand the printer curves rather than a font dependency.

Shaping goes through HarfBuzz so real kerning is applied — the difference
between `favopay` and `f a v o p a y` set by a naive advance-width loop is
visible at logo size, which is the only size a logotype is ever judged at.
"""
import os

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform


def union(boxes):
    live = [b for b in boxes if b]
    if not live:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(b[0] for b in live), min(b[1] for b in live),
            max(b[2] for b in live), max(b[3] for b in live))


class Typeface:
    """One family, several static weights, addressed by number.

        face = Typeface("assets/fonts", "Outfit")
        body, box, advance = face.block("hello", 600, size=100)
    """

    def __init__(self, directory, prefix):
        self.directory = directory
        self.prefix = prefix
        self._cache = {}

    def file(self, weight):
        path = os.path.join(self.directory, "%s-%d.ttf" % (self.prefix, weight))
        if not os.path.exists(path):
            raise FileNotFoundError(
                "%s missing. Run fonts.ensure() for this family and weight first."
                % path)
        return path

    def _open(self, weight):
        if weight not in self._cache:
            path = self.file(weight)
            face = hb.Face(hb.Blob.from_file_path(path))
            font = hb.Font(face)
            font.scale = (face.upem, face.upem)
            tt = TTFont(path)
            self._cache[weight] = (face, font, tt, tt.getGlyphSet(), tt.getGlyphOrder())
        return self._cache[weight]

    # ---------------------------------------------------------------- core
    def glyphs(self, text, weight, size, tracking=0.0):
        """Every glyph as a positioned outline, with real kerning applied.

        Returns (items, advance). Each item carries the SVG path `d`, an exact
        `box`, the source character and the advance width. Baseline sits at y=0
        and y grows downwards, matching SVG.
        """
        face, font, tt, gset, order = self._open(weight)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf)

        scale = float(size) / face.upem
        x = 0.0
        items = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = order[info.codepoint]
            matrix = Transform(scale, 0, 0, -scale,
                               x + pos.x_offset * scale, -pos.y_offset * scale)

            pen = SVGPathPen(gset)
            gset[name].draw(TransformPen(pen, matrix))

            # Exact bounds must come from a pen, never from parsing the path
            # text: SVGPathPen emits shorthand H and V commands, which carry a
            # single coordinate and destroy any x,y pairing you assume.
            bpen = BoundsPen(gset)
            gset[name].draw(TransformPen(bpen, matrix))

            items.append({
                "name": name,
                "char": text[info.cluster] if info.cluster < len(text) else "",
                "d": pen.getCommands(),
                "box": bpen.bounds,
                "x": x,
                "advance": pos.x_advance * scale,
            })
            x += pos.x_advance * scale + tracking
        if items:
            x -= tracking
        return items, x

    # ---------------------------------------------------------------- sugar
    def block(self, text, weight, size, tracking=0.0, fill="#000000",
              x=0.0, y=0.0):
        """Text as outlines, placed by its baseline at (x, y)."""
        items, advance = self.glyphs(text, weight, size, tracking)
        body = "".join('<path d="%s" fill="%s"/>' % (g["d"], fill)
                       for g in items if g["d"])
        box = union([g["box"] for g in items])
        return ('<g transform="translate(%.4f %.4f)">%s</g>' % (x, y, body),
                (box[0] + x, box[1] + y, box[2] + x, box[3] + y),
                advance)

    def size_for_width(self, text, weight, target_width, tracking_ratio=0.0,
                       cap=None):
        """Point size that makes this string exactly `target_width` wide.

        Headlines set to a fixed size overflow the moment the copy changes.
        Fit them instead, and cap the result so short strings stay sane.
        """
        _, advance = self.glyphs(text, weight, 100.0, 100.0 * tracking_ratio)
        size = 100.0 * target_width / advance
        return min(size, cap) if cap else size

    def height(self, text, weight, size, tracking=0.0):
        items, _ = self.glyphs(text, weight, size, tracking)
        box = union([g["box"] for g in items])
        return box[3] - box[1]
