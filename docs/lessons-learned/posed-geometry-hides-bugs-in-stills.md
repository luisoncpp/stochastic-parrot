# Geometry rebuilt per pose hides its animation bugs in stills

- Random scatter seeded by world position looks fine in every still and shimmers as soon as the body moves. Seed it with a
  place on the body (u, theta).
- `if wing is open: add feathers` looks fine in every still and pops on one frame. Keep the count and order constant, and test it.
- `np.cross` on single vectors and re-measuring a spline per feather made one bird cost 4 s. Caching the spline and a
  hand-written cross product cut that to 1.3 s with identical points.
- A shut wing posed by bone angles stands off the body like a board. Placing its joints on the torso's surface and taking each
  feather's normal from there made it lie flat.
- Overlapping feathers look like knitting when they are wider than about twice their spacing (only the crossings show) or when
  rows are perfectly regular. Narrower blades and a small scatter in row, length and angle fixed it.
- A human read on a standing bird came from visible long thighs. Lower the belly before touching the legs.
- Contact sheets passed a crown sunk into the skull and a mask scraping through the beak. Distance tests on the point data
  found both. Write them for every worn or held thing.
- Colour by eye is wrong across a lit and a shaded side. A "fixed" teal measured greener (131 degrees against 143) because pale
  feather edges took the warm light. Sample the same pixels before and after, on both sides, and check the boxes hit the bird.
- Spring easing into a smoothstep doubles up: the wings opened in one frame. Measure the tip's travel per frame.
- Building feathers row by row cost 1.1 s; one array operation per feather gives the same points in 0.14 s.
- A guard against dividing by zero must cover every term that uses the value. `spine.bend` clamped the curl for the radius but not the angle, so a back curled by exactly 0 lost half a metre: only at the one pose where hands are fully up, which K4's stills never hit. J2's crowd turned into rows of loose hands (seen from behind, the next row's desk hid the sunk bodies). Test the end values of every pose parameter, 0 and 1, not only values in between.
- A shake built from fast sines reads as a fault in motion even when every still looks like "a rattling cup". F1's cup rocked at
  11 Hz (above half of 24 fps, so each frame landed on an unrelated tilt) and never stopped, with nothing on screen knocking the desk.
  The user saw it as "trembling with no stop" and it was taken out. A prop moves only when something on screen moves it, and it
  settles after. A test that only asks "does it move?" (`test_the_cup_rattles`) can't catch a motion that is wrong.
