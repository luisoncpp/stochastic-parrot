# Testing a shot's contacts

- Good-looking stills passed things that were wrong by 16-24 cm: an arm that seemed to touch the cage door was clamped at full reach, and toes
  overhung a bench. Distances measured on the built meshes caught both (`tests/physical/`).
- Before placing a prop for someone to touch, measure shoulder to target. The arm is 0.55 m, and the desk is already 0.43 m from the hips.
- A finger can't push a hinged door open from outside. It hooks the edge and pulls, and the hand stays on the free edge's side, so the hinge
  and the way the door faces decide whether the forearm goes through the cage.
- Someone writing on a board hides the writing from most cameras. Put the body on the far side of the tip, and shoot along the board.
- "Sheen" on dark cloth washes it white at grazing angles: sleeves looked transparent at 0.3, fine at 0.06.
- Contact tests pass while something else goes through something else: his leg went through the open chest with the claw exactly on the stone.
  Also cut every moving limb against every solid near it (`world.crossing`), over the whole move.
- Before staging a hand-over, ask what the thing must pass. A medal can't go over a crest, nor past a lifted leg: the pose changed, not the prop.
- Re-posing the bird costs half a second a frame. Tests that only need places stub `Bird.pose`.
- Blender's "ZXY" turns about Z first, so a lean set that way tips about the world's X. It went unnoticed while everybody faced along Y.
- "The chalk is on the slate" passed while the toes were 6 cm inside it. Test what must not touch next to what must.
- sin(pi x) starts at full speed: a nod made of it jerks. Square it. The frame-difference scan shows it as a spike that isn't a cut.
- A match cut, a wipe or a page over the lens can be tested: cast rays from the lens and read what they hit (`world.first_hit`).
- A test written after the fix can pass with the fix removed ("no bare neck" measured points that were always there). Take the fix out once and watch it fail.
- Shrinking a subject moves every camera in, and the close-ups show what distance hid: a bald ring round the neck, a brow cutting the eye.
- A camera path's smooth tangents overshoot before a fast leg: it dipped toward his face just before pulling away. Add a key on the way out.
- Two equal keys in one `path` don't hold: the curve overshoots between them and the camera wiggles (a one-frame flash in the scan). Use `clock.moves`, one path per move.
- A person's head is as tall as he is. Whoever leans over him puts it on top of him: stand them higher, not closer.
- Scaling a whole staging down keeps its faults: the leg was three times too long at the big size too. Contacts all passed; nobody measured the limb.
- A slow test run is not a hung one: the same suite took 117 s and then 402 s, for no cause found. Time each test (`--durations`) before stopping it.
- Something that tips over must turn about the point it stands on. Turning the root sent the toes through the ledge: raise it by toes x sin(tip).
- Two easings in a row make a snap: the wings have their own, so `fold` eased again shut in 0.9 s of a 2 s move. Feed it the inverse easing.
- A small thing's event needs the lens beside it. Seen from where it lands, the cut ribbon was a few pixels: start close and fall with it.
- A frame-difference scan is blind to a 4-frame stretch of empty frame. Look at every second frame around each camera move.
- `path` through keys that grow tenfold each (1, 22, 150, 400 m) dips far below the first one before it climbs: he was a metre under the pavement and the lens with him. Key the logarithm.
- Rays test what is *seen*, so glass in front of the subject answers for it: the bare-skull test passed with the fault in place until the pane was out of the way.
- Sampling every sixth frame missed a hand inside his head for seven frames. Around a hand-over, test every frame.
- A hand must not go on following a thing after it has put it down: it was carried into the head as the head dipped. Freeze the hold where it lets go.
- A frame picked for a test must be one where the contact is meant to hold. Read it from the shot's own timing.
