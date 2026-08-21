# Contributing

Small PRs get merged fast. You do not need to ask first.

## The most valuable contribution

**Anti-patterns.** If you have ever drawn a mark that accidentally read as
something else — a hazard symbol, a body part, a rival's logo, a UI icon — that
is worth more here than any amount of code.

Open an issue titled `anti-pattern: <what it read as>` with:

- what you were trying to draw
- what people actually saw
- ideally, what fixed it

These go into
[`references/anti-patterns.md`](skills/brandpress/references/anti-patterns.md),
which is the part of this repo that cannot be derived from a manual.

## Also wanted

- **Print knowledge** — spot colours, foil, embroidery, die-cuts, imposition,
  overprint. `references/print.md` covers the common case and stops there.
- **Geometry primitives** — stars, spirals, ribbons, arcs, real boolean
  operations. Everything in `geometry.py` is dependency-free and should stay
  that way.
- **Non-Latin scripts** — HarfBuzz already shapes them; the guidance does not
  cover them. Arabic, Devanagari and CJK each need someone who actually knows
  the typography.
- **Worked examples** — a second `build_example.py` for a different kind of
  brand teaches more than prose. Keep it to one file that runs clean.
- **Bug reports with the failing file attached.**

## Ground rules

**Look at the output.** Any PR that changes drawing code must include a rendered
PNG in the description. This is the whole discipline of the project: a defect
you cannot see in the code is obvious in the render.

**No new dependencies** in `pipeline/` beyond `pymupdf`, `fonttools` and
`uharfbuzz`, unless there is no other way. The toolkit is meant to run anywhere
without a build step.

**Explain why in the code.** Comments here say why a number is that number, not
what the line does. `# 1.36 read as a flame; 1.02 reads as liquid` is the house
style.

**Keep prose short.** The references are read mid-task by an agent with a job to
do. Cut anything that is not load-bearing.

## Running things

```bash
pip install pymupdf fonttools uharfbuzz

python skills/brandpress/assets/example/build_example.py   # the demo brand
python brand/make_brand.py                                 # this repo's own logo
python brand/make_showcase.py                              # the README strip
```

The example must end with all checks passing. If a change makes one fail, either
fix the change or explain in the PR why the check was wrong.

## Adding a skill reference

New reference files go in `skills/brandpress/references/` and must be linked
from `SKILL.md` — an unlinked reference is never read.

## Conduct

Be decent. Critique work, not people. Design opinions are welcome and should be
argued with examples rather than taste claims.
