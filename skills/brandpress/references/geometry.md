# Construction

Marks are built from numbers, not from dragging points. That is the advantage
here: the proportions are stated once and cannot drift.

## Lock the proportion, then forget it

Give the mark a named ratio and derive everything from one dimension:

```python
HEIGHT_RATIO = 1.054   # a pointy-top hexagon is taller than it is wide
CORNER = 0.095         # corner radius as a fraction of the width
```

Now `symbol(cx, cy, width)` is the only entry point, and a symbol placed
anywhere at any size is the same symbol. Write these numbers into the manual —
they are what stops a future contractor redrawing it "close enough".

## Rounded corners

`geometry.rounded_path(points, radius)` cuts back along both edges of each
corner and joins them with a quadratic through the original vertex.

The radius is clamped per corner to 48% of the shorter adjacent edge. Without
that clamp, a short edge produces corners that overrun each other — which looks
fine at display size and turns into a visible notch when the mark is small.

Rounded corners change the personality more than almost anything else:

| Radius / width | Reads as |
|---|---|
| 0 | technical, severe, signage |
| 0.02 – 0.05 | precise, engineered |
| 0.08 – 0.12 | friendly, contemporary, app-like |
| > 0.2 | soft, toy-like, loses the underlying form |

## Cutting shapes

Use `clip_halfplane(polygon, point, normal)` rather than an SVG `clipPath`.
Renderers disagree about clipping and print RIPs disagree more; a polygon you
clipped yourself is the same everywhere.

Splitting a shape in two with a visible gap: clip twice, with the plane offset
in each direction by half the gap.

```python
left  = clip_halfplane(shape, (cx - gap, cy), (-1, 0))
right = clip_halfplane(shape, (cx + gap, cy), (1, 0))
```

Both results are ordinary polygons, so they can be rounded afterwards.

## Holes

Two subpaths in one `d` plus `fill-rule="evenodd"` gives a counter. One path
with one hole is the most robust thing you can hand a printer, and the reason a
mark survives being silk-screened in a single colour.

```python
path(outer + " " + inner, colour, even_odd=True)
```

## Rotation instead of repetition

Three bars at 0°, 60° and 120° from one definition cannot drift apart. Three
bars placed by hand can. Anything with radial repetition should be built with
`rotate()` from a single element.

Then check the result against `anti-patterns.md` — radial repetition is exactly
what produces accidental hazard symbols.

## Optical adjustments

Geometry is not perception:

- A pointed shape (triangle, hexagon on its point) needs to **overshoot** a
  round or flat neighbour slightly to look the same size.
- A shape's optical centre sits **above** its geometric centre. Content inside a
  container usually needs to move up by 1–3% of the height.
- A hexagon and a circle of identical width do not look identical in weight;
  the hexagon reads heavier because it fills its corners.

These are small numbers with large effects. Make the change, re-render, and
compare — never reason about it abstractly.

## Meshes and patterns

A honeycomb-style mesh interlocks when the horizontal step is the cell width
plus the gap, and the vertical step is 0.75 of the cell height, with every other
row offset by half a step.

Background pattern colour must be flattened with `mix()`, not set with opacity.

## Bounding boxes

Never derive a bounding box by parsing a path string. Path data contains
shorthand commands (`H`, `V`) that carry a single coordinate and break any
assumed x,y pairing. For glyphs use `BoundsPen`; for shapes you drew, compute
the box from the input points, which you already have.
