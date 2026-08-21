# The brand manual

The manual is the deliverable that survives you. Everyone who touches the brand
later reads it instead of asking.

Generate it from the same modules that generate the logo files. If the manual is
drawn separately it will eventually document a mark that no longer matches the
files, and nobody will notice until a printer does.

## Page order

A4 landscape, 297 × 210 mm, is the safe format: it projects, it prints, and it
reads on a laptop.

**1 · Cover** — the mark, the name, "brand manual", a version and a date.
Version it. A manual without a version cannot be superseded.

**2 · The idea** — where the name comes from and what the symbol says, in a
few sentences. Also say what it deliberately is *not*. "The name comes from the
cell, not the insect — so there is no bee and no honeycomb" prevents a year of
people adding bees.

**3 · Construction** — the mark with its real geometry: bounding box, axes,
vertices, dimensions, and the locked ratios as numbers. The diagram must be
generated from the actual construction, not drawn to look like one. A
circumscribed circle that does not touch the vertices is worse than no diagram,
because it is a lie a designer will spot immediately.

**4 · Clearance and minimum size** — clearance expressed in a unit derived from
the mark itself (`X` = the width of the symbol), so it scales. Minimum sizes in
both mm and px, measured with a reduction proof rather than guessed.

**5 · Lockups** — horizontal, stacked, wordmark alone, symbol alone, and the
rule for when each is used.

**6 · Backgrounds** — the mark on light, on dark, on the brand colour, and the
one-colour versions. Show the actual combinations that will occur.

**7 · Misuse** — six to eight cases, rendered wrong on purpose: distorted,
rotated, recoloured outside the palette, respaced, rearranged, on insufficient
contrast. Generate each by transforming the real lockup, so the examples stay
correct when the mark changes.

This page is read more than any other. Make the examples the mistakes that will
actually be made, not absurd ones.

**8 · Colour** — swatches with HEX, RGB and CMYK; what each colour is *for*;
measured contrast ratios; and a proportion bar showing roughly how much of a
layout each colour should occupy.

Include contrast honestly. A saturated accent usually fails WCAG body-text
contrast on a light ground. Publish the number and turn it into a rule — "this
colour is for shapes and large type, never for paragraphs" — instead of hiding
it and letting every engineer rediscover it.

**9 · Typography** — the family, the weights in use, what each weight is for, a
scale, and the licence, named.

**10 · Supporting graphics** — patterns, textures, secondary marks, and
explicitly whether they may ever substitute for the logo. (They may not.)

**11 · Applications** — real pieces, not mockups on a phone in a café. Show the
actual files that ship with the package.

**12 · Contents** — what is in the delivered folder and how to regenerate it.
One command.

**13 · Back cover** — the mark or the line. End it deliberately.

## Writing

Short declarative sentences. Say why, once, where it matters — a rule with a
reason gets followed and a rule without one gets argued about.

Never pad. A twelve-page manual that is all substance beats forty pages of
stock photography, and it is read to the end.

## Layout

- One idea per page.
- Generous margins; 22 mm on A4 landscape is a good default.
- Caption everything, in a smaller muted style.
- Keep the type scale short: heading, subheading, body, caption.
- Never let a caption collide with the thing above it — check every page by
  rendering it and looking, not by trusting the coordinates.

## Check before shipping

- [ ] Every page rendered and looked at
- [ ] Diagrams generated from the real construction
- [ ] Numbers in the text match the code
- [ ] Contrast figures measured, not estimated
- [ ] Version and date on the cover
- [ ] Regeneration command stated and actually working
