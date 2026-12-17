# Wide outdoor Brickell alignment (private review)

Use this check when the block reads generically or the wrong masses frame the
street. This is an aesthetic screen-space comparison, not surveying, map
alignment, reconstruction of routes or access, or a statement of real heights.
It does not operate the game, produce a native render, or approve a release.

## Choose and hold the view

Pick one broad public-looking skywalk image supplied/approved for visual QA.
Use the neutral exterior render with a comparable wide lens and camera
elevation. Preserve upright verticals and aspect ratio, and do not retarget the
second frame, stretch one photo, or crop to hide an incorrect flank. Include the
podium-to-tower transitions, enough street center negative space, and the
roof/canopy relationship. Tight glass or aggressive wide-angle shots cannot tell
you whether the underlying block reads correctly.

Annotate the exact framed image on each side with two visible *screen-side*
mass groups. Name the shapes consistently (for example “rounded tower over
short ribbed plinth” and “unequal tower pair over cool podium”). A group may have
disconnected pieces: trace the tower tops and podium separately rather than
filling sky gaps between silhouettes.

Use `open_sky` when the right composition keeps a generous exterior sky
opening; mark `sky_aperture` rather than introducing a crossing. Use
`layered_crossing` for the separate sightline that deliberately shows upper
canopy and lower graphic bridge shapes. Outline them separately; don't turn
them into one undifferentiated band. Score each view against its own reference.
Exclude traffic, people, signage, entrances, routes and access details. Never
overlay or commit the reference image, annotations, or masks in the repository.

For each image write a local JSON annotation:

- `version`: 1
- `view`: `open_sky` or `layered_crossing`
- `image_sha256`: SHA-256 of the exact framed image
- `size`: width and height, as integers
- `landmarks`: exactly `left`, `right` and `sky_aperture` for `open_sky`, or
  `left`, `right`, `canopy` and `bridge` for `layered_crossing`. Each contains a common
  `label` and `polygons`: one to four arrays of 3–25 screen-normalized
  `[x,y]` vertices (top-left origin). Trace only visible silhouettes.

```sh
python tools/skywalk_alignment.py \
  --reference private-reference.png --reference-annotation private-reference.json \
  --candidate private-candidate.png --candidate-annotation private-candidate.json \
  --output private-alignment-report.json
```

The tool evaluates named shape overlap and screen position, normalized apparent
mass/crown heights, an exterior skyline contour, center negative space at
three fixed image bands, and sky/canopy placement, area and separation. Differences are deliberately
coarse flags, not dimensions or inferred real-world distances. Exit 2 marks a
layout discrepancy. Exit 0 still requires examining the full images: silhouettes
alone cannot judge geometry, lens differences, background plausibility, structural
depth, or material quality. Describe what changed in the block before adding
more decorative refinements.

Once the primary view reads correctly, test additional held-out exterior photos
from different broad public viewpoints with a single chosen lens framing for
each pair. Don't tune several near-duplicates from one camera and count them as
independent confirmation. It is valid to flag a view as not comparable if its
lens/crop or landmarks do not permit a fair test. No new Metal or performance
claims follow from this check.
