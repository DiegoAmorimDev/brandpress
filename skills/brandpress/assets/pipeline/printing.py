# -*- coding: utf-8 -*-
"""
Print pieces: bleed, TrimBox, BleedBox.

A PDF without a TrimBox tells the printer nothing about where to cut. They will
guess, and the guess is usually the page edge — which is why artwork comes back
with a white hairline down one side. Every piece produced here carries both
boxes, including pieces with no bleed, for consistency.
"""
import os
import fitz

from geometry import MM


class PrintPiece:
    """A print job in millimetres.

        piece = PrintPiece(90, 50, bleed=3)
        piece.add(front_svg)
        piece.add(back_svg)
        piece.save("out/card.pdf")

    The SVG you pass must be drawn in the *full* canvas including bleed, i.e.
    (width + 2*bleed) x (height + 2*bleed), with background art running all the
    way to the edge. `piece.canvas` gives you those numbers.
    """

    def __init__(self, width_mm, height_mm, bleed=3.0, safe=4.0):
        self.trim_w = float(width_mm)
        self.trim_h = float(height_mm)
        self.bleed = float(bleed)
        self.safe = float(safe)
        self.doc = fitz.open()

    @property
    def canvas(self):
        """(width, height) in mm of the artboard, bleed included."""
        return (self.trim_w + 2 * self.bleed, self.trim_h + 2 * self.bleed)

    @property
    def safe_box(self):
        """(x, y, w, h) in canvas mm where content is guaranteed to survive."""
        m = self.bleed + self.safe
        return (m, m, self.trim_w - 2 * self.safe, self.trim_h - 2 * self.safe)

    def add(self, svg_text, scratch="_scratch"):
        cw, ch = self.canvas
        W, H = cw * MM, ch * MM
        page = self.doc.new_page(width=W, height=H)

        os.makedirs(scratch, exist_ok=True)
        staged = os.path.join(scratch, "_print%02d.svg" % page.number)
        with open(staged, "w", encoding="utf-8") as f:
            f.write(svg_text)
        src = fitz.open("pdf", fitz.open(staged).convert_to_pdf())
        page.show_pdf_page(fitz.Rect(0, 0, W, H), src, 0)

        # CropBox is deliberately untouched: it is already the MediaBox, and
        # setting it to an identical rect raises "CropBox not in MediaBox".
        b = self.bleed * MM
        trim = fitz.Rect(b, b, W - b, H - b)
        for key, r in (("TrimBox", trim), ("BleedBox", fitz.Rect(0, 0, W, H))):
            self.doc.xref_set_key(page.xref, key,
                                  "[%g %g %g %g]" % (r.x0, H - r.y1, r.x1, H - r.y0))
        return page

    def save(self, path, preview_pattern=None, dpi=150):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.doc.save(path, deflate=True, garbage=3)
        if preview_pattern:
            for i, pg in enumerate(self.doc):
                pg.get_pixmap(dpi=dpi).save(preview_pattern % (i + 1))
        return path


def effective_dpi(pixel_width, placed_width_mm):
    """Resolution a raster will actually print at, at its placed size.

    Below 150 is visibly soft; 300 is the usual requirement.
    """
    return pixel_width / (placed_width_mm / 25.4)


def filename(index, name, width_mm, height_mm, bleed=None):
    """Convention that survives a folder handed to a print shop."""
    stem = "%02d_%s_%gx%gmm" % (index, name, width_mm, height_mm)
    return stem + ("_bleed%gmm" % bleed if bleed else "") + ".pdf"
