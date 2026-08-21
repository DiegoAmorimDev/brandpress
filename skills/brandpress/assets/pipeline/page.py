# -*- coding: utf-8 -*-
"""
Laying out pages: brand manuals, spec sheets, presentation boards.

Millimetres everywhere. Vector art is placed with show_pdf_page, never
rasterised. Text is written with the real typeface so the document and the
logotype it documents come from the same source.
"""
import os
import re
import fitz

from geometry import MM

_seq = [0]
_scratch = None


def scratch_dir(path):
    global _scratch
    _scratch = path
    os.makedirs(path, exist_ok=True)


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _dimensions(svg_text):
    w = re.search(r'width="([\d.]+)"', svg_text)
    h = re.search(r'height="([\d.]+)"', svg_text)
    return float(w.group(1)), float(h.group(1))


class Page:
    """One page. All coordinates in millimetres, origin top-left."""

    def __init__(self, doc, width_mm, height_mm, background=None, typeface=None,
                 default_weight=400):
        self.doc = doc
        self.W = width_mm
        self.H = height_mm
        self.typeface = typeface
        self.default_weight = default_weight
        self.page = doc.new_page(width=width_mm * MM, height=height_mm * MM)
        self._fonts = {}
        if background:
            self.rect(0, 0, width_mm, height_mm, fill=background)

    # ------------------------------------------------------------ primitives
    def rect(self, x, y, w, h, fill=None, stroke=None, width=0.5):
        self.page.draw_rect(
            fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM),
            color=rgb(stroke) if stroke else None,
            fill=rgb(fill) if fill else None, width=width)

    def line(self, x1, y1, x2, y2, colour="#000000", width=0.4):
        self.page.draw_line(fitz.Point(x1 * MM, y1 * MM),
                            fitz.Point(x2 * MM, y2 * MM),
                            color=rgb(colour), width=width)

    # ------------------------------------------------------------ text
    def _font(self, weight):
        if weight not in self._fonts:
            self._fonts[weight] = fitz.Font(fontfile=self.typeface.file(weight))
        return self._fonts[weight]

    def text(self, x, y, string, weight=None, size=9, colour="#111111",
             tracking=0.0):
        weight = weight or self.default_weight
        font = self._font(weight)
        writer = fitz.TextWriter(self.page.rect)
        point = fitz.Point(x * MM, y * MM)
        if tracking:
            for ch in string:
                writer.append(point, ch, font=font, fontsize=size)
                point = fitz.Point(
                    point.x + font.text_length(ch, fontsize=size) + tracking, point.y)
        else:
            writer.append(point, string, font=font, fontsize=size)
        writer.write_text(self.page, color=rgb(colour))

    def text_width(self, string, weight=None, size=9):
        return self._font(weight or self.default_weight).text_length(
            string, fontsize=size) / MM

    def paragraph(self, x, y, width, string, weight=None, size=9,
                  colour="#111111", leading=1.45):
        """Wraps to `width` mm. Returns the y after the last line."""
        weight = weight or self.default_weight
        font = self._font(weight)
        lines, current = [], ""
        for word in string.split():
            trial = (current + " " + word).strip()
            if font.text_length(trial, fontsize=size) / MM > width and current:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        step = size * leading / MM
        for i, line in enumerate(lines):
            self.text(x, y + i * step, line, weight, size, colour)
        return y + len(lines) * step

    def centred(self, y, string, weight=None, size=9, colour="#111111"):
        self.text(self.W / 2 - self.text_width(string, weight, size) / 2,
                  y, string, weight, size, colour)

    # ------------------------------------------------------------ vector
    def svg(self, svg_text, x, y, width=None, height=None, anchor="tl"):
        """Place an SVG, preserving aspect. Give width OR height."""
        sw, sh = _dimensions(svg_text)
        if width is None and height is None:
            width = sw
        if width is None:
            width = height * sw / sh
        if height is None:
            height = width * sh / sw
        if anchor in ("tc", "cc"):
            x -= width / 2.0
        elif anchor == "tr":
            x -= width
        if anchor == "cc":
            y -= height / 2.0

        global _scratch
        if _scratch is None:
            scratch_dir(os.path.join(os.getcwd(), "_scratch"))
        _seq[0] += 1
        staged = os.path.join(_scratch, "_page%05d.svg" % _seq[0])
        with open(staged, "w", encoding="utf-8") as f:
            f.write(svg_text)
        src = fitz.open("pdf", fitz.open(staged).convert_to_pdf())
        self.page.show_pdf_page(
            fitz.Rect(x * MM, y * MM, (x + width) * MM, (y + height) * MM), src, 0)
        return width, height

    def image(self, path, x, y, width, caption=None, caption_gap=4.5,
              caption_colour="#8A8074", caption_size=8):
        """Place a raster and return the y below it (caption included)."""
        pix = fitz.Pixmap(path)
        height = width * pix.height / pix.width
        self.page.insert_image(
            fitz.Rect(x * MM, y * MM, (x + width) * MM, (y + height) * MM),
            filename=path)
        if caption:
            self.text(x, y + height + caption_gap, caption, 400,
                      caption_size, caption_colour)
            return y + height + caption_gap + caption_size / MM
        return y + height

    def embed_pdf(self, path, x, y, width, height, page_number=0):
        src = fitz.open(path)
        self.page.show_pdf_page(
            fitz.Rect(x * MM, y * MM, (x + width) * MM, (y + height) * MM),
            src, page_number)


def save(doc, path, preview_pattern=None, dpi=90):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    doc.save(path, deflate=True, garbage=3)
    if preview_pattern:
        for i, pg in enumerate(doc):
            pg.get_pixmap(dpi=dpi).save(preview_pattern % (i + 1))
    return path
