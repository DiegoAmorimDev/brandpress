# Shapes that read as something you did not intend

Read this before drawing. Every entry below is a real rejection — a mark that
looked reasonable in isolation and turned out to say something else.

A symbol does not get to explain itself. Whatever a stranger sees in the first
half-second is what it means.

---

## The hazard shapes

**Outlined ring containing three shapes at 120°** → radiation symbol.

This is the single most common accidental collision, because "a container plus
three parts" is such a natural way to draw *distribution*, *sharing* or
*splitting*. An outlined hexagon with three smaller hexagons arranged radially
inside it is, visually, the trefoil.

The fix is not to abandon the idea — it is to break the radial symmetry. Make
the inner shapes unequal, push them off-centre, cluster them to one side. Solid
beats outlined: outlines read as warning signage, filled shapes read as objects.

Related collisions worth knowing:

| You drew | It reads as |
|---|---|
| Three wedges around a centre disc | radiation |
| Circle with a diagonal bar | prohibition |
| Triangle with a mark inside | warning sign |
| Cross with equal arms, solid red | medical / Red Cross (legally protected) |
| Curved wedges radiating from a corner | wifi / signal |
| Six-pointed star from two triangles | religious symbol |

## Broken shapes

**A shape with a crack, fault line or offset slice** → damage, failure, error.

Fine for a demolition company. For anything holding money, data or trust, a
fractured mark says the thing it must never say. This kills a lot of otherwise
elegant "split" and "divide" concepts: the moment the two halves separate along
a jagged or diagonal seam, the shape looks broken rather than divided.

Division reads as intentional when the seam is clean and orthogonal, the parts
stay aligned, and neither part is displaced.

## The drop that became a flame

A teardrop is defined by the tip. Long tip, narrow shoulders, curve leaving the
tip almost vertically → flame. Short tip, curve flaring early, round bulb →
liquid.

In `geometry.teardrop()`: `tip_ratio` above roughly 1.3 with a low `flare`
gives fire. Around 1.0 with `flare` near 0.6 gives honey.

The same applies to leaves (add a vein or asymmetry or it is a drop), and to
petals.

## Accidental letters and objects

Before finalising, ask what else the silhouette could be:

- Two rounded halves side by side → often reads as `D` and `D`, or a pill
  capsule (pharma)
- A rounded square with a smaller square knocked out → a UI stop button
- A downward chevron over a line → a download icon
- An organic split oval → an avocado, a coffee bean, a leaf
- Any spiral → a snail, or a well-known cinnamon roll

None of these is fatal. What is fatal is discovering it after delivery.

## Category clichés

These are not wrong, they are *invisible* — the audience has seen them a
thousand times and reads nothing.

- Fintech: a shield; a stylised graph line going up-right; a purple-to-blue
  gradient; an abstract swoosh
- Sustainability: a leaf; a globe with an arc around it; two arrows in a circle
- AI: a brain; a circuit-board trace; a hexagon grid; a spark or four-point star
- Delivery: a pin; a box with a swoosh; a stylised road
- Health: a cross; a heartbeat line; cupped hands

If the brief pushes you to one of these, go one level more specific. Not "a
seed company is growth, so: a leaf", but "this seed company is *open
pollinated*, so: radiating dispersal".

## Do not imitate an existing brand

Distinct from cliché, and more serious. Before finalising, consider whether the
mark resembles a known logo in the same or adjacent market. Simple geometry
collides easily. If it looks like an existing brand's mark, change it — say
plainly why you did.

Trademark clearance is a lawyer's job, not yours. Recommend a search before
commercial use, and never assert that a mark is available.

## The reduction test settles arguments

Render the mark at 128, 64, 32, 24 and 16 px and look at all five. Counters
fill in, thin joins weld shut, gaps disappear. A mark that only works above
100 px is not finished.

`qa.counter_closes_at()` measures where ink coverage jumps, which is a good
hint — but the eye decides.

## Checklist before you commit to a direction

- [ ] Rendered and looked at, not just described
- [ ] Checked against the hazard collisions above
- [ ] Silhouette does not accidentally spell a letter or become an object
- [ ] Not the category cliché
- [ ] Does not resemble a known brand in this market
- [ ] Survives to 16 px
- [ ] Works in one colour
- [ ] Works in negative on a dark ground
- [ ] The idea can be said in one sentence without apologising for it
