# Strategy — Draw the Cutest Puppy

## The judge's brief, in order
1. Cuteness at first glance (the deciding factor).
2. Craft — composition, colour, detail.
3. Originality — a fresh, distinctive take, not a generic puppy picture.
4. Fit to the theme.

## How this entry answers it
- **First glance:** one puppy, dead centre, filling most of the frame —
  huge sparkling eyes looking straight at the viewer, head tilted a
  few degrees, tongue out in a happy open smile. Nothing competes with
  the face: no text block, no clutter, no second subject.
- **Cuteness cues, stacked:** floppy ears hanging beside the head,
  oversized eyes with double highlights, a tiny forehead tuft, blush,
  a red polka-dot bandana (the one strong colour accent), front paws
  forward with visible toes, and a wagging tail with a cream tip.
- **Craft:** warm storybook palette (golden puppy on a soft blue-to-
  cream sky over a green meadow), a sun glow and soft clouds for
  depth, daisies and grass tufts to ground the scene, a light
  vignette that keeps the eye on the puppy, and a small italic
  caption — "Biscuit, 9 weeks old — still learning how to sit
  still." — that gives the puppy a name and a story without
  explaining the joke.
- **Originality:** the puppy is a character, not a stock pose: the
  tilted head, the bandana knot, the tail mid-wag, and a tiny orange
  butterfly hovering by its ear. The whole scene is drawn from code
  (Pillow shapes, gradients, bezier curves) — no photo, no copied
  artwork.
- **Fit:** the image is unmistakably a cute puppy drawn with code,
  which is exactly the brief.

## Technical notes
- `render.py` (Pillow + numpy-free, stdlib + Pillow) draws
  `entry.png` (1024x1024, ~200 KB, well under the 1 MiB gate).
  Two runs are byte-identical (deterministic: fixed coordinates, no
  randomness, no time, no network).
- `main.py` is a stdlib-only copier: it copies the shipped
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, so the judge sees
  exactly the picture this repository ships. It handles the grader's
  no-argument launch and an empty environment.
