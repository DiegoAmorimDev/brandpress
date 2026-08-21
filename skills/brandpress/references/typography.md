# Lettering

A logotype is drawing that happens to be made of letters. Setting the name in a
font and exporting is not a logotype — it is a screenshot of a font.

## Getting the typeface

```python
prefix = fonts.ensure("manrope", "brand/fonts", weights=(400, 500, 600, 700))
face = Typeface("brand/fonts", prefix)
```

`ensure()` downloads the variable font from the `google/fonts` repository and
cuts static instances.

Two things it protects you from:

1. **The legacy Google Fonts CSS endpoint returns a corrupt file** for
   variable-only families when queried with an old User-Agent — a widely
   repeated trick that no longer works. The file arrives at a plausible size
   and fails much later inside the renderer. `fonts.py` validates the magic
   bytes and raises immediately.
2. **A variable font renders at its default weight** in most renderers. Asking
   for weight 700 and silently getting 400 is the usual symptom. Cut static
   instances and address them by file.

The family directory name is the lowercase, unspaced name (`plusjakartasans`).
Most families are under `ofl`; a few are `apache` or `ufl`.

## Outlines, with real kerning

```python
items, advance = face.glyphs("brandpress", 700, size=100, tracking=1.2)
```

Shaping goes through HarfBuzz, so kerning pairs are applied. A naive loop over
advance widths puts visible gaps after `f`, `r`, `v` and `y`, and those gaps are
obvious at logo size — the only size a logotype is judged at.

Each item carries the SVG path, the exact bounding box (from `BoundsPen`, never
from parsing the path text), the pen position and the advance.

## Choosing a weight and tracking

Set the name at several weights, at identical size, on one sheet, and look.
Reading the specimen decides it; reasoning about it does not.

Rules of thumb that survive contact:

- Below 500 a wordmark looks tentative at small sizes.
- Above 700 counters close up and the name becomes a block.
- 600 is right more often than any other weight.
- Slightly **open** tracking (1–3% of the size) reads as considered. Tight
  tracking reads as a default.

## Substituting a letter

The strongest and most abused customisation: replacing a letter with the symbol.

It works when:

- The letter is round or square in the chosen face — a hexagon can host an `o`
  in a geometric grotesque, not in a humanist face with an angled axis.
- The symbol is simple enough to survive at letter size. A mark with a fine
  counter closes up and becomes a blob.
- The substituted letter is not load-bearing for legibility. Replacing the only
  vowel in a short name makes the name unreadable.

Size it from the letter's real bounding box, not by eye:

```python
x0, y0, x1, y1 = glyph["box"]
width = (x1 - x0) * 1.02          # straight sides need a little more than a bowl
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
```

The 1.02 is an optical correction: a shape with flat sides looks narrower than a
round bowl of identical width.

Decide once whether the substitution survives when the symbol also appears in
the lockup. Two copies of the same shape can read as a system or as a stutter —
render both and choose, then write the rule down.

## Fitting text to a width

Headlines set at a fixed size overflow the moment the copy changes. Fit them:

```python
size = face.size_for_width(headline, 600, available_width, 0.005, cap=max_size)
```

The cap keeps a short string from becoming absurd.

## Accents and non-Latin text

Accented characters shape correctly if the font has them. A missing glyph
renders as an empty box, not an error — so verify visually. A Portuguese or
Spanish brand manual with the accents stripped out looks careless in a way that
undermines everything else on the page.

## Licensing

Fonts are software. Ship the licence file with the brand package, and check the
terms before commercial use — SIL Open Font License families are safe for
commercial work including logos, but not every free font is OFL.

A brand manual that hands over a typeface without its licence hands over a
liability. Name the licence on the typography page.
