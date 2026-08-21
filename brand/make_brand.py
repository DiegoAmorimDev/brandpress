# -*- coding: utf-8 -*-
"""
The brandpress logo, made with brandpress.

Nothing here is special-cased for this repository: it imports the same pipeline
the skill ships to everyone else. If you want to know whether the toolkit is any
good, this file is the honest answer — it is the only thing that produced the
artwork in the README.

    python brand/make_brand.py
"""
import os
import sys
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "brandpress", "assets", "pipeline"))

import geometry as G
import fonts
import export
import page as P
import qa
from typography import Typeface

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")
FONTS = os.path.join(HERE, "fonts")
SCRATCH = os.path.join(HERE, "_scratch")

# ---------------------------------------------------------------- palette
INK = "#15120F"     # near-black, warm
SPOT = "#FF4A1C"    # press vermilion
OVER = "#B4290A"    # where the two plates overlap — a real overprint, not decor
PAPER = "#F5F0E6"
MUTE = "#9A9184"

WEIGHTS = (400, 500, 600, 700, 800)


# ---------------------------------------------------------------- symbol
# Two plates, deliberately out of register. "brand" and "press" as two passes
# through the machine; the overlap is the third colour printing does for free.
UNIT = 100.0
PLATE = 56.0
OFFSET = 22.0
RADIUS = 14.0


def symbol(front=SPOT, back=INK, overlap=OVER):
    x = (UNIT - PLATE - OFFSET) / 2.0
    a = G.rounded_rect(x, x, PLATE, PLATE, RADIUS)
    b = G.rounded_rect(x + OFFSET, x + OFFSET, PLATE, PLATE, RADIUS)
    both = G.rounded_rect(x + OFFSET, x + OFFSET, PLATE - OFFSET, PLATE - OFFSET, RADIUS)
    return G.path(a, front) + G.path(b, back) + G.path(both, overlap)


def symbol_svg(front=SPOT, back=INK, overlap=OVER, background=None, margin=0.06):
    m = UNIT * margin
    vb = "%g %g %g %g" % (-m, -m, UNIT + 2 * m, UNIT + 2 * m)
    return G.svg_doc(UNIT + 2 * m, UNIT + 2 * m, symbol(front, back, overlap),
                     background, vb)


def symbol_flat(colour=SPOT):
    """One-colour version: the plates merge, the offset stays readable."""
    x = (UNIT - PLATE - OFFSET) / 2.0
    a = G.rounded_rect(x, x, PLATE, PLATE, RADIUS)
    b = G.rounded_rect(x + OFFSET, x + OFFSET, PLATE, PLATE, RADIUS)
    gap = G.rounded_rect(x + OFFSET - 3, x + OFFSET - 3, PLATE, PLATE, RADIUS + 2)
    return G.path(a + " " + gap, colour, even_odd=True) + G.path(b, colour)


# ---------------------------------------------------------------- wordmark
def wordmark(face, size=100.0, tracking=None, first=INK, second=SPOT, split=5):
    """`brandpress` with the two halves of the name in two colours."""
    tracking = size * 0.012 if tracking is None else tracking
    items, advance = face.glyphs("brandpress", 700, size, tracking)
    body = "".join(
        '<path d="%s" fill="%s"/>' % (g["d"], first if i < split else second)
        for i, g in enumerate(items) if g["d"])
    from typography import union
    return body, union([g["box"] for g in items]), advance


def lockup(face, size=100.0, first=INK, second=SPOT,
           front=SPOT, back=INK, overlap=OVER):
    body, box, _ = wordmark(face, size, None, first, second)
    x0, y0, x1, y1 = box
    height = y1 - y0
    s = height * 1.42 / UNIT
    gap = height * 0.44
    sx = x0 - gap - UNIT * s
    sy = (y0 + y1) / 2.0 - UNIT * s / 2.0
    mark = ('<g transform="translate(%.4f %.4f) scale(%.6f)">%s</g>'
            % (sx, sy, s, symbol(front, back, overlap)))
    full = (sx, min(y0, sy), x1, max(y1, sy + UNIT * s))
    return mark + body, full


def to_svg(body, box, margin=0.06, background=None):
    x0, y0, x1, y1 = box
    m = max(x1 - x0, y1 - y0) * margin
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    return G.svg_doc(x1 - x0, y1 - y0, body, background,
                     "%g %g %g %g" % (x0, y0, x1 - x0, y1 - y0))


# ---------------------------------------------------------------- hero
def hero(face, W, H, path_out):
    """README banner. Framed by crop marks, because of course it is."""
    body = []
    body.append('<rect width="%g" height="%g" fill="%s"/>' % (W, H, INK))

    # crop marks
    t, ln, m = H * 0.006, H * 0.055, H * 0.052
    for sx in (0, 1):
        for sy in (0, 1):
            x = m if sx == 0 else W - m - ln
            y = m if sy == 0 else H - m - t
            body.append(G.path(G.rounded_rect(x, y, ln, t, t / 2), G.mix(PAPER, INK, 0.30)))
            x2 = m if sx == 0 else W - m - t
            y2 = m if sy == 0 else H - m - ln
            body.append(G.path(G.rounded_rect(x2, y2, t, ln, t / 2), G.mix(PAPER, INK, 0.30)))

    lock, box = lockup(face, 100.0, PAPER, SPOT, SPOT, PAPER, OVER)
    lw, lh = box[2] - box[0], box[3] - box[1]
    target = W * 0.50
    s = target / lw
    body.append('<g transform="translate(%.4f %.4f) scale(%.6f) translate(%.4f %.4f)">%s</g>'
                % ((W - target) / 2.0, H * 0.36 - lh * s / 2.0, s, -box[0], -box[1], lock))

    tag = "brand identity that comes out press-ready"
    size = face.size_for_width(tag, 400, W * 0.44, 0.02, cap=H * 0.055)
    tb, tbox, _ = face.block(tag, 400, size, size * 0.02, G.mix(PAPER, INK, 0.62), 0, 0)
    body.append('<g transform="translate(%.4f %.4f)">%s</g>'
                % ((W - (tbox[2] - tbox[0])) / 2.0 - tbox[0], H * 0.60, tb))

    chips = ["SVG", "PDF", "PNG", "TrimBox", "bleed", "outlines"]
    csize = H * 0.036
    widths = [face.glyphs(c, 500, csize, csize * 0.06)[1] for c in chips]
    padx, gap = csize * 0.95, csize * 0.7
    total = sum(w + 2 * padx for w in widths) + gap * (len(chips) - 1)
    x = (W - total) / 2.0
    y = H * 0.76
    for c, w in zip(chips, widths):
        bw = w + 2 * padx
        body.append(G.path(G.rounded_rect(x, y, bw, csize * 2.1, csize * 1.05),
                           G.mix(PAPER, INK, 0.10)))
        cb, _, _ = face.block(c, 500, csize, csize * 0.06,
                              G.mix(PAPER, INK, 0.72), x + padx, y + csize * 1.42)
        body.append(cb)
        x += bw + gap

    svg = G.svg_doc(W, H, "".join(body))
    export.png(path_out, svg, int(W), alpha=False)
    export.svg(path_out.replace(".png", ".svg"), svg)
    return path_out


def main():
    os.makedirs(OUT, exist_ok=True)
    export.scratch_dir(SCRATCH)
    P.scratch_dir(SCRATCH)

    prefix = fonts.ensure("manrope", FONTS, weights=WEIGHTS)
    face = Typeface(FONTS, prefix)

    # ---- symbol
    export.trio(os.path.join(OUT, "symbol"), symbol_svg(), 1200)
    export.trio(os.path.join(OUT, "symbol-on-dark"),
                symbol_svg(SPOT, PAPER, OVER), 1200)
    export.trio(os.path.join(OUT, "symbol-flat-ink"),
                G.svg_doc(UNIT * 1.12, UNIT * 1.12, symbol_flat(INK), None,
                          "-6 -6 112 112"), 1200)
    export.trio(os.path.join(OUT, "symbol-flat-paper"),
                G.svg_doc(UNIT * 1.12, UNIT * 1.12, symbol_flat(PAPER), None,
                          "-6 -6 112 112"), 1200)

    # ---- lockups
    body, box = lockup(face)
    export.trio(os.path.join(OUT, "lockup"), to_svg(body, box), 2400)
    body, box = lockup(face, 100.0, PAPER, SPOT, SPOT, PAPER, OVER)
    export.trio(os.path.join(OUT, "lockup-on-dark"), to_svg(body, box), 2400)

    # ---- icons
    icon = G.svg_doc(UNIT, UNIT,
                     G.path(G.rounded_rect(0, 0, UNIT, UNIT, 22.5), INK) +
                     '<g transform="translate(14 14) scale(0.72)">%s</g>'
                     % symbol(SPOT, PAPER, OVER))
    export.icon_set(os.path.join(OUT, "icon"), icon)

    # ---- README banner
    hero(face, 1280, 640, os.path.join(OUT, "hero.png"))

    # ---- QA, run on our own artwork
    print("\ncontrast")
    for row in qa.contrast_report([
            ("spot on ink", SPOT, INK),
            ("paper on ink", PAPER, INK),
            ("ink on paper", INK, PAPER),
            ("spot on paper", SPOT, PAPER)]):
        print("  %-16s %5.2f  body:%-5s large:%s"
              % (row["label"], row["ratio"], row["body_text"], row["large_text"]))

    outlined = qa.svg_is_outlined(os.path.join(OUT, "lockup.svg"))
    print("\nlockup.svg has no <text>:", outlined)

    safe, measured = qa.counter_closes_at(symbol_svg(), directory=SCRATCH)
    print("symbol still reads down to: %d px" % safe)

    import shutil
    shutil.rmtree(SCRATCH, ignore_errors=True)
    print("\nwritten to", OUT)


if __name__ == "__main__":
    main()
