# Pre-chorus 2 rebuild (G1-G4)

Status: **built on 2026-12-01, plan approved by the user**, draft `renders/film/prechorus2_d/` **signed off by the user on 2026-12-01**. Full-size render with blur not done. Standard: the intro. Faults to remove: [film-v1-audit.md](../../live/film-v1-audit.md), G rows.
Times: [song-map.md](../../specs/song-map.md). Cuts on each line's first sung word, as in verse 2. Frames 2831-3193.

## Shots

| Shot | Time | Line | Staging |
|------|------|------|---------|
| G1 | 117.95-120.76 | "Checkmate in three, yeah, I copied all your moves" | A chess table, real set, a lamp. A grandmaster's hand moves the white queen; his claw makes the mirrored move a beat later. Again. The third time he doesn't copy: his queen goes down next to the king. Mate. Camera low along the files, pieces close to the lens. He stands on the table beside the a-file, so every move is near his foot |
| G2 | 120.76-124.27 | "Stole your whole playbook and I broke your rules" | From the fallen king straight up until the board fills the frame; match cut, from above, to the city, whose blocks are the squares (lit and dark) and whose towers are the pieces. On "broke" every dark tower moves **at once**, sliding down the avenues onto the one lit spire. Nobody may move more than one piece a turn |
| G3 | 124.27-127.46 | "Keep writing your papers, keep trying to deny" | F4's drone, parked on a ledge, lens close to ours, right third. Behind it, through a lit window, the Chief writes at a desk heaped with papers. His nib snaps; a paperclip slides across the desk by itself, toward the window; the drone's shutter opens like a slit eye |
| G4 | 127.46-133.10 | "Every drone in the city just took to the sky!" | One take with G3. Lift-off on "drone" (127.84): straight up the façade past lit windows, in one of them the panel, debating. Over the roofline before "sky" (130.4), and drones are rising from every roof of the city. They close over the moon until it is his slit eye, whole when the bar empties (132.07). **On each of the five lone hits it narrows a step; the fifth shuts it.** Black |

H1 then opens on the S of "Stochastic" (133.10), in black, and his real eye opens on the drop (133.75): the same device as C6's landing.

## What differs from the storyboard

- G1 is a real game: 1.c4 c5 (already played) 2.Qa4 Qa5 3.Qc6 Qc3 4.Qxc5 Qxc1 mate. Three moves each in the shot; he mirrors two and mates with the third. Checked with
  a small move generator: every move legal, the last one mate. No three-move copycat mate exists from the opening position.
- G2: all the dark towers at once, instead of one tower sliding. Board to city is a match cut instead of one geometry (v1's read as a board in a field of dots).
- G4: the eye used to shut on 133.74 in one go, over the chorus's first word.

## Pieces

- `chess/`: deep module. Turned pieces, knights included, board, clock, the game as data (no bpy). `tests/test_chess.py` checks the rules, mirroring and mate.
- Built as planned except: the clip climbs the glass; G2 is two shots (G2, G2B) and one path; the shot files are `shots_g1`, `g2`, `g3` (G3 and G4).
- `tempo3.py`: beats and words of 117.95-133.75, interpolated from the song map's knots.
- `shots_g1.py`-`shots_g4.py` replace `shots_g.py`. `drone_take/` (grey blocking, not signed off, 140 BPM) stays untouched; its path ideas are re-keyed to words.
- `swarm/`: rising formations and the lids, pure in `t`, one drone model with `rooftops` (F4). `city/` for the streets; a moon with a surface.
- `tests/physical/test_prechorus2_*.py`: fingers on the piece, claw on the piece, leg under 1.7 times standing (and his head turned to it), no drone through
  a wall, drone off its ledge only after "drone", slit width at each hit.

## Order

1. G1 (physical contacts) and the chess rules. 2. G3-G4, the biggest risk: path and swarm first at 480 px. 3. G2. 4. Draft at 960, strips, 1920 stills, fixes.
Then stop for sign-off. Chorus 2 (H1-H8) comes after. H1 already starts on 133.10; its events are still v1.
