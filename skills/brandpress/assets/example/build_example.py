# -*- coding: utf-8 -*-
"""
A complete, small brand package — end to end, in one file.

Fictional client: ASTER, a seed company. The point is not the mark; it is that
one `python build_example.py` produces vector logo files, an icon set, a
press-ready card and a printed manual, then checks its own work.

Copy this file, change the CONSTANTS block and the symbol() function, and you
have a different brand.
"""
import os
import sys
import shutil
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "pipeline")))

import geometry as G
import fonts
import export
import page as P
import printing
import qa
from typography import Typeface, union

# ---------------------------------------------------------------- constants
NAME = "aster"
TAGLINE = "seeds that know where they are going"
DESCRIPTION = "open-pollinated seed, grown and packed in one place"

SEED = "#1F6F4A"      # primary
HUSK = "#C8873B"      # support
INK = "#141813"       # text and dark ground
PAPER = "#F6F3EA"     # light ground

FAMILY = "manrope"
WEIGHTS = (400, 500, 600, 700)
DISPLAY, TEXT = 700, 400

OUT = os.path.join(HERE, "output")
FONTS = os.path.join(HERE, "fonts")
SCRATCH = os.path.join(HERE, "_scratch")
UNIT = 100.0


# ---------------------------------------------------------------- symbol
def symbol(colour=SEED):
    """Six-spoke aster: three rounded bars, rotated. Rotation instead of three
    hand-placed shapes means the spacing can never drift."""
    parts = []
    length, thick = 82.0, 17.0
    for angle in (0, 60, 120):
        bar = [(50 - length / 2, 50 - thick / 2), (50 + length / 2, 50 - thick / 2),
               (50 + length / 2, 50 + thick / 2), (50 - length / 2, 50 + thick / 2)]
        parts.append(G.path(G.rounded_path(G.rotate(bar, 50, 50, angle), thick / 2),
                            colour))
    return "".join(parts)


def symbol_svg(colour=SEED, background=None, margin=0.06):
    m = UNIT * margin
    return G.svg_doc(UNIT + 2 * m, UNIT + 2 * m, symbol(colour), background,
                     "%g %g %g %g" % (-m, -m, UNIT + 2 * m, UNIT + 2 * m))


# ---------------------------------------------------------------- lockup
def lockup(face, size=100.0, word=INK, mark=SEED, stacked=False):
    tracking = size * 0.02
    body, box, _ = face.block(NAME, DISPLAY, size, tracking, word, 0, 0)
    x0, y0, x1, y1 = box
    h = y1 - y0

    if stacked:
        s = h * 2.1 / UNIT
        sx = (x0 + x1) / 2.0 - UNIT * s / 2.0
        sy = y0 - h * 0.6 - UNIT * s
        full = (min(x0, sx), sy, max(x1, sx + UNIT * s), y1)
    else:
        s = h * 1.5 / UNIT
        sx = x0 - h * 0.5 - UNIT * s
        sy = (y0 + y1) / 2.0 - UNIT * s / 2.0
        full = (sx, min(y0, sy), x1, max(y1, sy + UNIT * s))

    g = ('<g transform="translate(%.4f %.4f) scale(%.6f)">%s</g>'
         % (sx, sy, s, symbol(mark)))
    return g + body, full


def to_svg(body, box, margin=0.06, background=None):
    x0, y0, x1, y1 = box
    m = max(x1 - x0, y1 - y0) * margin
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    return G.svg_doc(x1 - x0, y1 - y0, body, background,
                     "%g %g %g %g" % (x0, y0, x1 - x0, y1 - y0))


# ---------------------------------------------------------------- manual
W, H, M = 297.0, 210.0, 22.0


def manual(face):
    doc = fitz.open()

    # cover
    pg = P.Page(doc, W, H, INK, face, TEXT)
    body, box = lockup(face, 100.0, PAPER, SEED, stacked=True)
    pg.svg(to_svg(body, box), W / 2, 58, width=72, anchor="tc")
    pg.centred(150, TAGLINE, 400, 10, G.mix(PAPER, INK, 0.62))
    pg.centred(160, "brand manual · v1", 400, 8, G.mix(PAPER, INK, 0.40))

    # construction
    pg = P.Page(doc, W, H, PAPER, face, TEXT)
    pg.text(M, M, "construction", 600, 13, INK)
    pg.line(M, M + 4.5, W - M, M + 4.5, G.mix(INK, PAPER, 0.14))
    pg.paragraph(M, 40, 150,
                 "Three bars of equal length, rotated 60 degrees about a shared "
                 "centre. The corner radius is exactly half the bar thickness, so "
                 "every end is a true semicircle.", TEXT, 9.5, G.mix(INK, PAPER, 0.72))
    guides = []
    for angle in (0, 60, 120):
        bar = [(50 - 47, 50 - 0.35), (50 + 47, 50 - 0.35),
               (50 + 47, 50 + 0.35), (50 - 47, 50 + 0.35)]
        guides.append(G.path(G.rounded_path(G.rotate(bar, 50, 50, angle), 0),
                             G.mix(INK, PAPER, 0.25)))
    guides.append('<circle cx="50" cy="50" r="41" fill="none" stroke="%s" '
                  'stroke-width="0.5"/>' % G.mix(INK, PAPER, 0.25))
    pg.svg(G.svg_doc(UNIT, UNIT, "".join(guides) + symbol(SEED), None, "-8 -8 116 116"),
           M, 70, width=76)
    pg.text(120, 74, "reduction", 600, 11, INK)
    for i, mm in enumerate((26, 16, 10, 6)):
        pg.svg(symbol_svg(SEED), 120 + i * 30, 84, width=mm)
    pg.text(120, 120, "minimum 6 mm / 24 px", 400, 8, G.mix(INK, PAPER, 0.55))

    # colour
    pg = P.Page(doc, W, H, PAPER, face, TEXT)
    pg.text(M, M, "colour", 600, 13, INK)
    pg.line(M, M + 4.5, W - M, M + 4.5, G.mix(INK, PAPER, 0.14))
    x = M
    for label, hexv, use in (("seed", SEED, "primary"), ("husk", HUSK, "support"),
                             ("ink", INK, "text and dark ground"),
                             ("paper", PAPER, "light ground")):
        pg.rect(x, 46, 54, 40, fill=hexv,
                stroke=G.mix(INK, PAPER, 0.14) if hexv == PAPER else None, width=0.4)
        pg.text(x, 94, label, 600, 11, INK)
        pg.text(x, 101, hexv.upper(), 500, 8.5, G.mix(INK, PAPER, 0.72))
        pg.text(x, 106, "CMYK %d %d %d %d" % G.to_cmyk(hexv), 400, 8,
                G.mix(INK, PAPER, 0.55))
        pg.text(x, 111, use, 400, 8, G.mix(INK, PAPER, 0.55))
        x += 58
    pg.text(M, 130, "contrast, measured", 600, 11, INK)
    y = 139.0
    for row in qa.contrast_report([("seed on paper", SEED, PAPER),
                                   ("husk on paper", HUSK, PAPER),
                                   ("paper on ink", PAPER, INK),
                                   ("seed on ink", SEED, INK)]):
        verdict = "body text ok" if row["body_text"] else (
            "large text only" if row["large_text"] else "decorative shapes only")
        pg.text(M, y, row["label"], 500, 9, INK)
        pg.text(M + 42, y, "%.2f : 1" % row["ratio"], 400, 9, G.mix(INK, PAPER, 0.72))
        pg.text(M + 70, y, verdict, 400, 9, G.mix(INK, PAPER, 0.55))
        y += 7.0

    # applications
    pg = P.Page(doc, W, H, PAPER, face, TEXT)
    pg.text(M, M, "applications", 600, 13, INK)
    pg.line(M, M + 4.5, W - M, M + 4.5, G.mix(INK, PAPER, 0.14))
    card = os.path.join(OUT, "aster-card_85x55mm_bleed3mm.pdf")
    if os.path.exists(card):
        pg.text(M, 44, "business card 85 × 55 mm, 3 mm bleed", 400, 8,
                G.mix(INK, PAPER, 0.55))
        pg.embed_pdf(card, M, 48, 91, 61, 0)
        pg.embed_pdf(card, M, 116, 91, 61, 1)
    icon = os.path.join(OUT, "aster-icon-512.png")
    if os.path.exists(icon):
        pg.text(130, 44, "icon", 400, 8, G.mix(INK, PAPER, 0.55))
        pg.image(icon, 130, 48, 30)
    body, box = lockup(face)
    pg.text(130, 92, "horizontal lockup", 400, 8, G.mix(INK, PAPER, 0.55))
    pg.svg(to_svg(body, box), 130, 96, width=90)
    body, box = lockup(face, 100.0, PAPER, SEED)
    pg.rect(130, 124, 100, 34, fill=INK)
    pg.svg(to_svg(body, box), 136, 133, width=88)

    return P.save(doc, os.path.join(OUT, "aster-brand-manual.pdf"),
                  preview_pattern=os.path.join(SCRATCH, "man_%d.png"), dpi=100)


# ---------------------------------------------------------------- print
def card(face):
    piece = printing.PrintPiece(85, 55, bleed=3)
    cw, ch = piece.canvas
    sx, sy, sw, sh = piece.safe_box

    body, box = lockup(face, 100.0, PAPER, SEED)
    lw = sw * 0.62
    s = lw / (box[2] - box[0])
    front = ('<rect width="%g" height="%g" fill="%s"/>' % (cw, ch, INK) +
             '<g transform="translate(%.4f %.4f) scale(%.6f) translate(%.4f %.4f)">%s</g>'
             % (sx, sy + sh * 0.30, s, -box[0], -box[1], body))
    tb, _, _ = face.block(DESCRIPTION, TEXT, 2.4, 0.04,
                          G.mix(PAPER, INK, 0.55), sx, sy + sh * 0.72)
    front = G.svg_doc(cw, ch, front + tb)

    back = G.svg_doc(cw, ch,
                     '<rect width="%g" height="%g" fill="%s"/>' % (cw, ch, SEED) +
                     '<g transform="translate(%.4f %.4f) scale(%.6f)">%s</g>'
                     % (cw / 2 - ch * 0.22, ch * 0.28, ch * 0.44 / UNIT, symbol(PAPER)))

    piece.add(front, SCRATCH)
    piece.add(back, SCRATCH)
    return piece.save(os.path.join(OUT, "aster-card_85x55mm_bleed3mm.pdf"))


# ---------------------------------------------------------------- run
def main():
    os.makedirs(OUT, exist_ok=True)
    export.scratch_dir(SCRATCH)
    P.scratch_dir(SCRATCH)

    prefix = fonts.ensure(FAMILY, FONTS, weights=WEIGHTS)
    face = Typeface(FONTS, prefix)

    export.trio(os.path.join(OUT, "aster-symbol"), symbol_svg(), 1200)
    body, box = lockup(face)
    export.trio(os.path.join(OUT, "aster-lockup"), to_svg(body, box), 2400)
    body, box = lockup(face, 100.0, PAPER, SEED)
    export.trio(os.path.join(OUT, "aster-lockup-negative"), to_svg(body, box), 2400)

    icon = G.svg_doc(UNIT, UNIT,
                     G.path(G.rounded_rect(0, 0, UNIT, UNIT, 22.5), INK) +
                     '<g transform="translate(20 20) scale(0.60)">%s</g>' % symbol(SEED))
    export.icon_set(os.path.join(OUT, "aster-icon"), icon)

    card(face)
    manual(face)

    print("\nchecks")
    lines = [
        ("logo is outlined", qa.svg_is_outlined(os.path.join(OUT, "aster-lockup.svg")),
         "no <text> in the SVG"),
        ("card has TrimBox",
         qa.has_trimbox(os.path.join(OUT, "aster-card_85x55mm_bleed3mm.pdf")),
         str(qa.pdf_boxes(os.path.join(OUT, "aster-card_85x55mm_bleed3mm.pdf"))[0]["media_mm"])
         + " mm sheet"),
    ]
    safe, _ = qa.counter_closes_at(symbol_svg(), directory=SCRATCH)
    lines.append(("mark survives reduction", safe <= 24, "reads down to %d px" % safe))
    for row in qa.contrast_report([("seed on paper", SEED, PAPER)]):
        lines.append(("palette contrast", row["body_text"],
                      "%s %.2f:1" % (row["label"], row["ratio"])))
    print(qa.report(lines))

    shutil.rmtree(SCRATCH, ignore_errors=True)
    print("\n%d files in %s" % (len(os.listdir(OUT)), OUT))


if __name__ == "__main__":
    main()
