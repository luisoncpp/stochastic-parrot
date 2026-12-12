# Glints and lenses that swing round a subject

**A glint is a mirror angle, so place the lens, not the lamp.** For a flat thing on the floor (L1's medal) to show a lamp at height H and distance d, the lens at height h must be on the line from the lamp through the thing, at h x d / H from it. Anywhere else the reflection lands on the boards beside it.

**A small glint lamp needs no shadow.** A shadowed point light with a soft radius renders as coloured speckle at draft samples. Without a shadow it also lights the body it sits in: keep its power low and judge it at the word.

**A screen's glare is usually the set, not the picture.** Check the PNG the screen plays first; if that is clean, the glass is mirroring something lit nearby. A matte panel (low specular) fixes it.

**A lens that orbits a subject passes through what stands behind the subject.** K1's fall swung out 1.3 m and back through the throne: stills at the start and the end both looked fine. Print the eye per frame against the nearby meshes (bounding boxes are enough to find it), and bound the orbit's radius by where it lands.

**Lamps that "come on one a beat" only read if they are in the frame when they strike.** List which lamps the lens sees per frame (`world_to_camera_view`) and give the visible ones the beats.

**A rigid foot frame makes a joint orbit.** When a joint (the bird's ankle) is fixed in a child's frame, rotating the child about any axis that misses the joint swings it round, fast if the turn is sprung: it reads as a broken IK. Rotate about the axis through the joints that must stay (the shank), and add it as a new field defaulting to 0 so signed-off shots don't move.

**Hands: say which side the thumb goes, then point the fingers along the forearm.** `grasp(front=False)` puts the hand on the thing's front with the thumb behind; a `way` that leaves the forearm's line at 90 degrees is a broken wrist however good the fingers look.
