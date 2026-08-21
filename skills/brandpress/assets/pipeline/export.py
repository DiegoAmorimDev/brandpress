# -*- coding: utf-8 -*-
"""
Writing the files people actually asked for.

One drawing goes out three ways: SVG (the editable source), PDF (vector, what a
printer wants) and PNG (what a website wants). They are generated from the same
string, so they can never drift apart.
"""
import os
import fitz

_counter = [0]
_scratch = None


def scratch_dir(path):
    """Where intermediate SVGs are staged. Set once, delete after the build."""
    global _scratch
    _scratch = path
    os.makedirs(path, exist_ok=True)


def _as_pdf(svg_text):
    global _scratch
    if _scratch is None:
        scratch_dir(os.path.join(os.getcwd(), "_scratch"))
    _counter[0] += 1
    staged = os.path.join(_scratch, "_stage%05d.svg" % _counter[0])
    with open(staged, "w", encoding="utf-8") as f:
        f.write(svg_text)
    # Never rasterise a vector by hand: convert and place it as PDF, so curves
    # stay curves all the way to the press.
    return fitz.open("pdf", fitz.open(staged).convert_to_pdf())


def svg(path, svg_text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_text)
    return path


def pdf(path, svg_text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    _as_pdf(svg_text).save(path, deflate=True, garbage=3)
    return path


def png(path, svg_text, width_px, alpha=True):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    doc = _as_pdf(svg_text)
    page = doc[0]
    zoom = float(width_px) / page.rect.width
    page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=alpha).save(path)
    return path


def trio(base_path, svg_text, png_width=2000, alpha=True):
    """The set a design handover is actually expected to contain."""
    svg(base_path + ".svg", svg_text)
    pdf(base_path + ".pdf", svg_text)
    png(base_path + ".png", svg_text, png_width, alpha)
    return base_path


def icon_set(base_path, svg_text, sizes=(1024, 512, 256, 128, 64, 32, 16)):
    """App icon and favicon sizes. Opaque — icons are composited by the OS."""
    for size in sizes:
        png("%s-%d.png" % (base_path, size), svg_text, size, alpha=False)
    svg(base_path + ".svg", svg_text)
    return base_path
