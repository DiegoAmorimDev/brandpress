# -*- coding: utf-8 -*-
"""
Builds the README strip showing what one run of the example actually produces.

Run `skill/assets/example/build_example.py` first — this only arranges what
that script wrote.
"""
import os
import sys
import shutil
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "brandpress", "assets", "pipeline"))

import geometry as G
import fonts
import export
import page as P
from typography import Typeface

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")
EX = os.path.join(ROOT, "skills", "brandpress", "assets", "example", "output")
SCRATCH = os.path.join(HERE, "_scratch")

INK = "#15120F"
PAPER = "#F5F0E6"
SPOT = "#FF4A1C"


def main():
    export.scratch_dir(SCRATCH)
    P.scratch_dir(SCRATCH)
    face = Typeface(os.path.join(HERE, "fonts"),
                    fonts.ensure("manrope", os.path.join(HERE, "fonts")))

    manual = os.path.join(EX, "aster-brand-manual.pdf")
    if not os.path.exists(manual):
        raise SystemExit("run skill/assets/example/build_example.py first")

    doc = fitz.open()
    W, H = 320.0, 134.0
    pg = P.Page(doc, W, H, INK, face, 400)

    pg.text(14, 15, "one command, from a brief", 700, 11, PAPER)
    pg.text(14, 21, "everything below came out of skill/assets/example/build_example.py",
            400, 7, G.mix(PAPER, INK, 0.50))

    # manual spreads
    src = fitz.open(manual)
    x, y, w = 14.0, 28.0, 66.0
    h = w * src[0].rect.height / src[0].rect.width
    for i in range(min(4, src.page_count)):
        pg.rect(x - 0.8, y - 0.8, w + 1.6, h + 1.6, fill=G.mix(PAPER, INK, 0.16))
        pg.embed_pdf(manual, x, y, w, h, i)
        x += w + 5
    pg.text(14, y + h + 6, "brand manual — vector, every page", 400, 7.5,
            G.mix(PAPER, INK, 0.50))

    # second row: card, icon, logo files
    y2 = y + h + 14
    card = os.path.join(EX, "aster-card_85x55mm_bleed3mm.pdf")
    pg.embed_pdf(card, 14, y2, 48, 32, 0)
    pg.text(14, y2 + 35, "press-ready card · TrimBox + 3 mm bleed", 400, 7.5,
            G.mix(PAPER, INK, 0.50))

    ico = os.path.join(EX, "aster-icon-256.png")
    if os.path.exists(ico):
        for i, mm in enumerate((24, 15, 9, 6)):
            pg.image(ico, 70 + i * 28, y2 + (24 - mm), mm)
        pg.text(70, y2 + 35, "icon set, 16 → 1024 px", 400, 7.5,
                G.mix(PAPER, INK, 0.50))

    lock = os.path.join(EX, "aster-lockup-negative.svg")
    if os.path.exists(lock):
        with open(lock, encoding="utf-8") as f:
            pg.svg(f.read(), 190, y2 + 4, width=70)
        pg.text(190, y2 + 35, "logo in outlines — svg · pdf · png", 400, 7.5,
                G.mix(PAPER, INK, 0.50))

    pg.rect(272, y2, 34, 26, fill=G.mix(PAPER, INK, 0.10))
    pg.text(276, y2 + 7, "checks", 600, 7.5, SPOT)
    for i, line in enumerate(("outlined", "TrimBox", "reduction", "contrast")):
        pg.text(276, y2 + 12 + i * 4, "PASS  " + line, 400, 6.5,
                G.mix(PAPER, INK, 0.62))

    out = os.path.join(OUT, "showcase.png")
    tmp = os.path.join(SCRATCH, "showcase.pdf")
    P.save(doc, tmp)
    d = fitz.open(tmp)
    z = 1400.0 / d[0].rect.width
    d[0].get_pixmap(matrix=fitz.Matrix(z, z), alpha=False).save(out)
    shutil.rmtree(SCRATCH, ignore_errors=True)
    print("written", out)


if __name__ == "__main__":
    main()
