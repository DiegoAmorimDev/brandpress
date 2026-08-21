# Print production

The difference between artwork and a picture of artwork is mostly here.

## Bleed and boxes

Paper shifts as it is cut. If colour stops exactly at the trim line, a stack of
cards comes back with a white hairline on one edge. So background art runs
past the cut — that overrun is the **bleed**, usually 3 mm.

Three rectangles describe the page:

| Box | What it is |
|---|---|
| MediaBox | the whole sheet, bleed included |
| BleedBox | how far the art extends past the trim |
| TrimBox | **where the blade goes** — the finished size |

A PDF with no TrimBox tells the printer nothing. They will guess, and the guess
is the page edge, which means they cut through your bleed.

```python
piece = printing.PrintPiece(85, 55, bleed=3)   # 85 × 55 mm finished
canvas_w, canvas_h = piece.canvas               # 91 × 61 mm — draw at this size
piece.add(front_svg)
piece.add(back_svg)
piece.save("print/card_85x55mm_bleed3mm.pdf")
```

Draw the artwork at the **canvas** size with the background running to all four
edges. `PrintPiece` writes both boxes on every page, including pieces with no
bleed, for consistency.

Do not call `set_cropbox()` with the MediaBox rect — it raises `CropBox not in
MediaBox`, and it is already correct.

## Safe area

Keep anything that must survive — text, logo, anything alignment-sensitive — at
least 4 mm inside the trim. `piece.safe_box` returns that rectangle.

Bleed protects against cutting short. The safe area protects against cutting
long. You need both.

## Verify, do not assume

```python
qa.pdf_boxes("print/card_85x55mm_bleed3mm.pdf")
```

Check the trim width equals the size you promised. A 3 mm bleed on an 85 mm card
gives a 91 mm sheet with the TrimBox inset 8.504 pt on every side.

## Resolution

Any raster placed in print must hold up at its **placed** size:

```python
printing.effective_dpi(pixel_width, placed_width_mm)
```

Below 150 is visibly soft. 300 is the normal requirement. This is why logos
belong in the file as vector — a vector has no resolution to be wrong.

## Colour

Screens are RGB and additive; presses are CMYK and subtractive. They do not
cover the same colours. Saturated oranges, greens and blues shift noticeably
when converted, usually toward muddy.

`geometry.to_cmyk()` is a naive conversion — useful as a starting number,
wrong as a specification. In the manual, state HEX/RGB as authoritative and
label CMYK as reference to be confirmed on a press proof. If colour fidelity
really matters, the answer is a spot colour, not a better conversion formula.

Never promise a Pantone match you have not verified against a physical book.

## Transparency

Flatten it. Live transparency and blend modes are the classic source of
"it looked right on screen" — RIPs handle them inconsistently and the result
can be a visible box around the affected area.

`geometry.mix(foreground, background, t)` computes the resulting colour and
emits it as solid. Use it everywhere you would have reached for opacity. It is
also the only thing that works when the renderer ignores group opacity
outright, which MuPDF does.

## One-colour versions

Ask early where the mark will be silk-screened, embroidered, foil-stamped or
laser-etched. All of those are one colour, and some cannot hold a fine counter
at all. That constraint should influence the mark while it is still cheap to
change, not after approval.

## Filenames

```
02_card_85x55mm_bleed3mm.pdf
```

Index, piece, trim size, bleed. A print shop receives a folder with no context;
the filename has to carry the specification. Never reuse an index, and never
leave an old file next to its replacement.

## Handover checklist

- [ ] TrimBox and BleedBox present on every page
- [ ] Background art reaches every bleed edge
- [ ] Nothing important outside the safe area
- [ ] All logos vector, all type outlined
- [ ] Every raster ≥ 300 dpi at placed size
- [ ] No live transparency
- [ ] Filenames carry size and bleed
- [ ] A note stating CMYK values are reference, to confirm on proof
