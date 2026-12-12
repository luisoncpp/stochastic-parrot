# A swarm that covers a shape needs a side per drone

- Flying each drone straight from its roof to its place in the lid looks fine in the path data, but for two seconds the
  whole swarm crosses the moon on the way and it reads as a speckled asteroid. Give each drone a side, park it on that
  side, and push it out of the still-open area as seen from the camera.
- Widening that keep-out shape to slow the push was worse: a visible halo, a blunt slit, barely lower speeds. Paths that
  slide across below the moon and climb outside it fixed most of it (575 drones over 100 m/s down to 17).
- A covering shape closes visually before its gap reaches zero, because drones have size. Time it on rendered pixels.
- The lids must be darker than the sky or an eclipse reads as a pale disc.
- Specks read as ash, not drones. What made them drones: one recognizable silhouette, a few at 40+ px near the lens,
  ordered rows and vertical rises instead of random wobble, and pads on every roof. Test pixel size and roof coverage.
- Path tests passed on frames that looked wrong. Look at stills before trusting them.
