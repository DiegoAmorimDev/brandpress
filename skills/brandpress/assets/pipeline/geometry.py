# -*- coding: utf-8 -*-
"""
Pure polygon geometry for logo construction.

Everything a mark needs is here: regular polygons, corner rounding, half-plane
clipping and colour mixing. No third-party imports, on purpose — this module is
the one piece that must never fail to load.

Why explicit geometry instead of SVG features: renderers disagree about
`clipPath`, `mask` and group `opacity`, and print RIPs disagree even more.
A polygon you clipped yourself looks the same everywhere, forever.
"""
import math

MM = 2.834645669  # one millimetre in PDF points


# --------------------------------------------------------------- polygons
def regular_polygon(cx, cy, radius, sides, start_deg=-90.0):
    """Vertices of a regular polygon. y grows downwards (SVG convention).

    start_deg=-90 puts the first vertex at the top.
    """
    step = 360.0 / sides
    return [(cx + radius * math.cos(math.radians(start_deg + step * i)),
             cy + radius * math.sin(math.radians(start_deg + step * i)))
            for i in range(sides)]


def hexagon(cx, cy, radius, pointy=True):
    return regular_polygon(cx, cy, radius, 6, -90.0 if pointy else 0.0)


def bounds(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def fit_bounds(pts, width, height):
    """Rescale a polygon so its bounding box is exactly width x height.

    Used to give a shape a locked proportion independent of how it was built.
    """
    x0, y0, x1, y1 = bounds(pts)
    sx = width / (x1 - x0)
    sy = height / (y1 - y0)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [((p[0] - cx) * sx + cx, (p[1] - cy) * sy + cy) for p in pts]


def translate(pts, dx, dy):
    return [(p[0] + dx, p[1] + dy) for p in pts]


def rotate(pts, cx, cy, degrees):
    a = math.radians(degrees)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (p[0] - cx) * ca - (p[1] - cy) * sa,
             cy + (p[0] - cx) * sa + (p[1] - cy) * ca) for p in pts]


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return (0.0, 0.0), 0.0
    return (dx / length, dy / length), length


def rounded_path(pts, radius):
    """SVG path for a polygon with rounded corners.

    The radius is clamped per corner against both adjacent edges, so short
    edges degrade gracefully instead of producing corners that overrun each
    other — the usual cause of a mark that looks fine large and collapses small.
    """
    pts = [p for i, p in enumerate(pts)
           if i == 0 or math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1e-7]
    n = len(pts)
    if n < 3:
        return ""

    radii = []
    for i in range(n):
        _, la = _unit(pts[i], pts[i - 1])
        _, lb = _unit(pts[i], pts[(i + 1) % n])
        radii.append(min(radius, 0.48 * la, 0.48 * lb))

    u0, _ = _unit(pts[0], pts[1])
    start = (pts[0][0] + u0[0] * radii[0], pts[0][1] + u0[1] * radii[0])
    out = ["M %.4f %.4f" % start]
    for i in range(1, n + 1):
        cur, r = pts[i % n], radii[i % n]
        uin, _ = _unit(cur, pts[i - 1])
        uout, _ = _unit(cur, pts[(i + 1) % n])
        out.append("L %.4f %.4f" % (cur[0] + uin[0] * r, cur[1] + uin[1] * r))
        out.append("Q %.4f %.4f %.4f %.4f"
                   % (cur[0], cur[1], cur[0] + uout[0] * r, cur[1] + uout[1] * r))
    out.append("Z")
    return " ".join(out)


def rounded_rect(x, y, w, h, radius):
    return rounded_path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], radius)


def clip_halfplane(poly, point, normal):
    """Sutherland-Hodgman clip: keeps the side the normal points to.

    Cutting a shape in two (a split, a slice, a bite) is done here rather than
    with an SVG clipPath so the result is real geometry in the file.
    """
    def inside(p):
        return (p[0] - point[0]) * normal[0] + (p[1] - point[1]) * normal[1] >= 0

    def crossing(a, b):
        da = (a[0] - point[0]) * normal[0] + (a[1] - point[1]) * normal[1]
        db = (b[0] - point[0]) * normal[0] + (b[1] - point[1]) * normal[1]
        t = da / (da - db)
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    out, n = [], len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ia, ib = inside(a), inside(b)
        if ia:
            out.append(a)
            if not ib:
                out.append(crossing(a, b))
        elif ib:
            out.append(crossing(a, b))
    return out


def teardrop(cx, cy, width, tip_ratio=1.02, shoulder=0.30, flare=0.60):
    """A drop, as cubic beziers. (cx, cy) is the centre of the lower bulb.

    tip_ratio  height of the tip above the bulb centre, in widths
    shoulder   where the curve leaves the tip (low = rounder, high = spikier)
    flare      how far the control point pushes sideways

    Defaults give a liquid drop. Raise tip_ratio and lower flare and it becomes
    a flame — which is almost never what you meant.
    """
    r = width / 2.0
    tip_h = width * tip_ratio
    top = cy - tip_h
    k = 0.5523 * r
    sh = top + tip_h * shoulder
    return ("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f "
            "C %.4f %.4f %.4f %.4f %.4f %.4f "
            "C %.4f %.4f %.4f %.4f %.4f %.4f "
            "C %.4f %.4f %.4f %.4f %.4f %.4f Z" % (
                cx, top,
                cx + r * flare, sh, cx + r, cy - r * 0.72, cx + r, cy,
                cx + r, cy + k, cx + k, cy + r, cx, cy + r,
                cx - k, cy + r, cx - r, cy + k, cx - r, cy,
                cx - r, cy - r * 0.72, cx - r * flare, sh, cx, top))


# --------------------------------------------------------------- colour
def mix(foreground, background, t):
    """Flatten `foreground` at opacity t over `background` into a solid colour.

    Use this instead of opacity. Group opacity is silently dropped by some SVG
    renderers (MuPDF among them), and live transparency in a print file is a
    reliable way to get a surprise back from the printer.
    """
    a = [int(foreground.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(background.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(
        int(round(b[i] + (a[i] - b[i]) * t)) for i in range(3))


def to_rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def to_cmyk(hex_colour):
    """Naive RGB->CMYK. Reference only — always confirm with a press proof."""
    r, g, b = to_rgb(hex_colour)
    k = 1 - max(r, g, b)
    if k >= 0.999:
        return (0, 0, 0, 100)
    return tuple(int(round(v * 100)) for v in
                 ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


# --------------------------------------------------------------- svg
def svg_doc(width, height, body, background=None, viewbox=None):
    vb = viewbox or "0 0 %g %g" % (width, height)
    bg = ""
    if background:
        parts = [float(v) for v in vb.split()]
        bg = ('<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>'
              % (parts[0], parts[1], parts[2], parts[3], background))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" '
            'viewBox="%s">%s%s</svg>' % (width, height, vb, bg, body))


def path(d, fill, even_odd=False):
    return ('<path d="%s" fill="%s"%s/>'
            % (d, fill, ' fill-rule="evenodd"' if even_odd else ""))
