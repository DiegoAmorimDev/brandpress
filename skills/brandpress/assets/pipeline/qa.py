# -*- coding: utf-8 -*-
"""
Checks that catch the mistakes a brand package actually ships with.

None of this replaces looking at the artwork. It catches the failures that are
invisible on screen at full size and expensive later: a logo that still depends
on a font, a print file with no cut marks, a palette that fails contrast, a
symbol whose counters close up at favicon size.
"""
import os
import fitz

from geometry import to_rgb, MM


# ------------------------------------------------------------------ colour
def relative_luminance(hex_colour):
    def channel(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [channel(c) for c in to_rgb(hex_colour)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b):
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def contrast_report(pairs):
    """pairs: [(label, foreground, background), ...]

    4.5 is the WCAG AA floor for body text, 3.0 for large text and UI shapes.
    A brand palette that cannot clear 4.5 anywhere will be quietly broken by
    every engineer who implements it.
    """
    rows = []
    for label, fg, bg in pairs:
        ratio = contrast_ratio(fg, bg)
        rows.append({
            "label": label, "fg": fg, "bg": bg, "ratio": round(ratio, 2),
            "body_text": ratio >= 4.5,
            "large_text": ratio >= 3.0,
        })
    return rows


# ------------------------------------------------------------------ files
def svg_is_outlined(path):
    """A logo SVG must not contain <text>. If it does, it renders differently
    on any machine without that font — including the printer's."""
    with open(path, encoding="utf-8") as f:
        content = f.read()
    return "<text" not in content and "<tspan" not in content


def pdf_boxes(path):
    """TrimBox/BleedBox per page, in mm, as the printer will read them."""
    doc = fitz.open(path)
    out = []
    for page in doc:
        media = page.mediabox
        entry = {"page": page.number + 1,
                 "media_mm": (round(media.width / MM, 2), round(media.height / MM, 2))}
        for key in ("TrimBox", "BleedBox"):
            raw = doc.xref_get_key(page.xref, key)
            entry[key.lower()] = raw[1] if raw and raw[0] != "null" else None
        out.append(entry)
    return out


def has_trimbox(path):
    return all(p["trimbox"] for p in pdf_boxes(path))


# ------------------------------------------------------------------ scale
def reduction_proof(svg_text, sizes_px=(128, 64, 32, 24, 16), directory="_qa",
                    name="reduction"):
    """Render the mark at real small sizes and write them out to be looked at.

    Judging a symbol at 800 px tells you nothing about the favicon. Counters
    close, thin joins fill in, and a shape that read as a drop becomes a blob.
    """
    os.makedirs(directory, exist_ok=True)
    staged = os.path.join(directory, "_%s.svg" % name)
    with open(staged, "w", encoding="utf-8") as f:
        f.write(svg_text)
    src = fitz.open("pdf", fitz.open(staged).convert_to_pdf())
    page = src[0]
    written = []
    for size in sizes_px:
        zoom = float(size) / page.rect.width
        out = os.path.join(directory, "%s-%dpx.png" % (name, size))
        page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).save(out)
        written.append(out)
    return written


def ink_coverage(png_path):
    """Fraction of non-background pixels. Compare across sizes: if coverage
    climbs steeply as the size drops, the counters are filling in."""
    pix = fitz.Pixmap(png_path)
    if pix.n > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    data = pix.samples
    bg = data[0:3]
    total = pix.width * pix.height
    different = sum(1 for i in range(0, len(data), pix.n)
                    if data[i:i + 3] != bg)
    return different / float(total)


def counter_closes_at(svg_text, sizes_px=(128, 64, 32, 24, 16), tolerance=0.06,
                      directory="_qa"):
    """Smallest size where ink coverage jumps — the practical minimum size.

    Returns (safe_size, measurements). Treat it as a strong hint to verify by
    eye, not as a verdict.
    """
    files = reduction_proof(svg_text, sizes_px, directory, "counter")
    measured = [(size, ink_coverage(path)) for size, path in zip(sizes_px, files)]
    reference = measured[0][1]
    safe = sizes_px[0]
    for size, coverage in measured:
        if abs(coverage - reference) <= tolerance:
            safe = size
        else:
            break
    return safe, measured


# ------------------------------------------------------------------ report
def report(lines):
    width = max(len(str(l[0])) for l in lines) if lines else 0
    out = []
    for label, ok, detail in lines:
        mark = "PASS" if ok else "FAIL"
        out.append("  [%s] %-*s  %s" % (mark, width, label, detail))
    return "\n".join(out)
