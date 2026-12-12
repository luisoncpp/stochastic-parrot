# Chorus 2 rebuild (H1-H8)

Status: **built on 2026-12-01, plan approved by the user ("Build, with coastlines")**, draft `renders/film/chorus2_f/` waiting for sign-off. Standard: the signed-off sections. Faults to remove: [film-v1-audit.md](../live/film-v1-audit.md), H rows.
Frames 3194-3852 (659). Cuts on each line's first sound ([song-map.md](../specs/song-map.md)). Each shot is the escalation of the D shot as rebuilt ([chorus1.md](chorus1.md)).

## Shots

| Shot | Time | Line | Escalates | Staging |
|------|------|------|-----------|---------|
| H1 | 133.10-137.06 | "Stochastic! Yeah, you call it imitation" | C6, D1: four screens imitate him | Black on the S. On the drop (133.75) his eye opens, filling the frame, upright and centred where the drones' eye shut in G4. Pull back: a throne made of D6's reams, pages and clips, on the stage of the intro's hall. He sits back (134.58-135.0) and the top ream sinks under him. Behind him, in every row where an expert sat in A2, a drone is parked on the desk. On the beats of D1's screens (135.42, 135.84, 136.26, 136.68) their shutters open as slit eyes, rank by rank |
| H2 | 137.06-140.22 | "Watch a mimic bring down every nation!" | D2: a city goes dark in the shape of his wings | F3's satellite slides past close; low orbit over real coasts at night. From "bring" (138.35) the dark runs under us with D2's feathered edge; we climb and look back. On "nation" (139.61) it is whole: D2's wings, over the continents, the whole globe in frame. The rest goes out on 140.03, only the blue limb is left |
| H3 | 140.22-143.25 | "He doesn't know a thing, he's just copying the sound!" | D3: experts in a row, all making the same hand-beak; his shadow | A roof terrace. D3's row says the line with D3's gesture, its back to the sky. On the parapet in front of them he dances, one held pose a beat (140.45 one wing, 141.29 the other, 142.13 "copying" both, 142.54 beak open). Over the city a parrot of drones does each pose exactly one beat later; its last, the open beak, lands on "sound" (142.96). They copy each other; the sky copies him |
| H4 | 143.25-146.53 | "Say it louder from your knees on the ground!" | D4: six kneel, one ticks a box | D4's lens height, in a standing crowd: backs, and a child with a red balloon. On "knees" (144.64) everyone drops at once and the avenue opens: thousands, kneeling at ease. The child's hand lets go; nobody's eyes follow the balloon. On "ground" (145.48) the camera rises, and on the six kicks of the roll before the cut (145.48, .69, .90, 146.11, .32, .42) they hold up their forms, stretch by stretch: from above, the pale forms draw one enormous tick, whole on 146.42 |
| H5 | 146.53-150.08 | "Step back, feathers dark, crown heavy on my head" | D5: hands lower a gold crown, his head dips | 100 mm, the other profile. Drones hang in the sky behind him, scattered, at 25 to 70 m. In the stop (146.94-147.15) nothing moves. On "back" the lens starts round him; he stays still in frame and they slide past one another. His plumage goes to ink on "dark" (147.99). On "crown" (148.36) the lens stops, and from there the scattered drones are a crown as big as a building, sitting on his head. Their lamps come on. Nothing touches him; the head doesn't dip |
| H6 | 150.08-153.37 | "Built an empire off the words you said" | D6: a clip, a quoting page, a skyline of their papers | Extreme close on a clip and an expert's printed words. It is the hem of a banner: it is let go, we fall with it down the façade as it unrolls, and the lens leaves backward along the avenue. Banners drop on both sides on the kicks; the last and widest snaps taut on "said" (152.5). Close, each one is nothing but their sentences; from here the sentences' ink draws his face |
| H7 | 153.37-156.75 | "Keep swearing it's a trick, yeah, you never saw the sting" | D7: his beak behind a pane, the bite cracks it | Opens on D7's frame, without glass. The beak opens slowly. From "trick" (154.6) we back away, and he is standing in a mouth: a head of drones as tall as a building, his own, crowned as in H5, its beak opening with his. Held whole from 155.9. It draws back on the S of "sting" (156.14); both beaks snap on the vowel (156.35). He is gone behind it, and two lit slit eyes look at us |
| H8 | 156.75-160.53 | "Just a parrot in the dark, now I'm running everything!" | D8: the city opens eyes | 85 mm, held. Back three-quarter, him on the left third, the city alive behind, his face on the billboards. His eyelid is the switch: on "dark" (158.02) he shuts his eyes and every light in the city goes with them. In the rim light he turns his head. On "now" (159.19), voice alone, his eyes open, already on us: his first look at us since B8. On "everything" (159.69) the whole city comes on behind him. Held to the bridge's downbeat |

**H8 ends on 160.53**, the bridge's downbeat: the last voice ends at 160.43 and "Now" of the bridge is at 160.94. I1's `@shot` start moves from 160.30 to it, nothing else in `shots_i.py`.

## Words

Checked with `ffmpeg`'s whisper over eight windows of chorus 2 and four of choruses 1 and 3, and on the centre channel's spectrogram. High: the bursts and hisses show. yeah 135.00 ·
imitation 135.98, its T 136.21 · Watch 137.06 · bring 138.35 · down 138.77 · every 139.19 · nation 139.61 · thing 141.29 · **copying 142.12** (silence, then its K, on the bar) · sound 142.75, vowel 142.96 ·
louder 143.80 · knees 144.64 · **ground 145.48**, kicks every half beat, then every quarter from 146.32 · back 147.15 · dark 147.99 · crown 148.36 · heavy 148.83 · head 149.67 · empire 150.92 · words 152.18 ·
said 152.5 · trick 154.60, its K 155.04 · never 155.52 · sting 156.14, 156.35 · parrot 157.19 · dark 158.02 · now 159.19. Low (0.1 s): running 159.45, everything 159.69.

## What differs from the storyboard

- H1: the hall with a drone in every place, instead of drones hanging in the air. It is also where the bridge happens (rows behind him, door in front).
- H3: D3's experts are in it. H4: everyone drops on "knees" instead of kneeling from the start; one tick made of forms, instead of ticks that ripple.
- H5: no drones round his head (0.6 m against an 8 cm head: v1's went through his crest). They are far behind, and it is the lens that makes the crown.
- H6: the banners carry their words; storyboard had his silhouette. H7: the swarm is his head, instead of drones passing the lens.
- H8: the eyelid switches the city; storyboard had the billboards blink by themselves.
- He is bareheaded, as in verse 2 and G1, so the crown of drones is the only one and the gold one comes back at the coronation.

## Risks, worst first

1. **H3 and H7, the parrot of drones.** It must read as him. Points are taken from his own posed mesh (`stochastic.anatomy`, numpy, 0.5 s a pose), so it has his shape and copies by construction. Density and lamps must be tried first.
2. **H4, thousands of people.** 8 objects each is too many: one instanced mesh per pose, by point clouds. They must not stand inside each other, and have arms, faces and forms (v1 had none).
3. **H5, the lining up.** If it isn't noise before and a crown after, the shot is empty. Place drones on the rays from the final lens, depths shuffled; test both ends on pixels.
4. **H6, a face made of type.** Read at two distances. Try the print alone before the street.
5. **H2, coasts.** Real outlines are needed for "every nation". See the question. H8 depends on the turn reading in the dark.

## Pieces

- `tempo4.py`: beats (the map's knots to 248), words, the roll's kicks. `shots_h1.py` to `shots_h8.py`. `shots_h.py` shrinks to `parrot_points` (and its outline) for `shots_k`, untouched; `shots_h2.py`, `old_city.py` go.
- `likeness/`: deep module, his posed surface as drone places (H3, H7's head, the portrait's tones); `anamorph` (H5), no bpy. `throne.py` (D6's `paper`), `parked.py` (drones in the hall), `planet/` (coasts, towns, D2's wings as arrival times), `plaza/` (the crowd by pose), `banners.py`.
- `city/`: one more reader of its blackout picture so H2 has D2's outline. Seen from C-D it must not change.
- Remotion: `print/Banner` (sentences whose ink follows his portrait), `light/` (billboards' face and blink), coasts and towns.
- `tests/physical/test_chorus2_*.py`: rump on the ream and the ream lower under him; skids on desks; the dark's outline within the disc; sky pose equals his one beat before; knees on the flags, nobody inside anybody, hands on every form; scattered at 147.15 and a crown at 148.36, no drone nearer than 20 m; hem under its clips, banner's back off the wall; jaws clear of his perch, shut on 156.35; his pupils point at the lens at 159.19, lights out and on with the lid.

## Order

Looks before sets, one Blender at a time: 1. likeness (H3, H7). 2. H5's lining up. 3. H4's crowd. 4. H6's print. 5. H1, H2, H8. 6. tests, draft at `renders/film/chorus2_a/` (960, 8 samples, no blur), strips and 1920 stills, fixes, docs. Then stop for sign-off.

## Built differently

- H5: a camera move can't scatter a crown 24-70 m off (parallax too small). The drones fly into it, and "Step back" is a dolly zoom: the lens steps back as they gather.
- H7: the great head shows its side: from the front its beak hides its own mouth. It looks at us with one eye. He opens his wings inside it.
- H6: the great banner is the one that unrolls first; the small ones snap taut on the kicks, the last on "said".
- H8: one billboard is in the picture (the others are behind towers). H2: the dark is under us at 138.71, a third of a second after "bring".
- H3: one wing at a time isn't in the pose (`fold` moves both): he leans and turns his head instead.
- Second round, on the user's note (2026-12-01): in H4 whole hands lay flat on the boards' fronts and they read as boxes. Now fingers in front, thumb behind (`models.grips`, hand shape
  "board"), in the front row and in every instance; thin boards, tilted, with a clip and the paper's edge showing.
- The first rows of H4 are acted (instances can't move). `world-atlas` is 8.2 MB installed, without scripts or dependencies, not the 1-2 MB of the proposal.
- `plaza/`, `likeness/`, `planet/` as planned. Physical tests: `test_chorus2`, `_crowd`, `_later`, `_sting`. 51 tests. 48 were seen to fail, by a fault or by breaking the shot on purpose; not H7's two lens tests nor H8's length.
