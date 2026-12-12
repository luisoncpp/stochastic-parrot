# The film (`blender/film/`)

EEVEE. `stochastic_v1.mp4` (2026-11-30) was rejected: [film-v1-audit.md](../live/film-v1-audit.md). The shared parts, the intro (A1-A4) and verse 1 (B1-B8) are rebuilt.
The bird is now 34 cm and bare-faced: the intro is restaged for it (draft `renders/film/intro_c2/`, signed off; `intro_b4` was the signed-off
version with the big bird). Verse 1 is restaged for it too (draft `renders/film/verse1_e3/`, awaiting sign-off), and so is pre-chorus 1 (C1-C6, draft `renders/film/prechorus1_b1/`, C2 again in `fix_c2_box/` with the projector going out, awaiting sign-off). Chorus 1 (D1-D8) is rebuilt: draft `renders/film/chorus1_a3/`, awaiting sign-off. The tag and verse 2 (E1, F1-F8) are rebuilt: draft `renders/film/verse2_e/`, awaiting sign-off. Pre-chorus 2 (G1-G4) is rebuilt: draft `renders/film/prechorus2_f/`, signed off on 2026-12-01. Chorus 2 (H1-H8) is rebuilt: draft `renders/film/chorus2_f/`, awaiting sign-off. The bridge (I1-I8) is rebuilt: draft `renders/film/bridge_b/`, awaiting sign-off. Every other shot
still has its v1 staging on top of the new humans and hall, and has not been re-rendered or reviewed.

| Path | Role |
|------|------|
| `blender/film/` | Deep module. `SHOTS` (name → first frame, end, builder) and `open_shot(name, bird_maker)`, which returns `(scene, show(frame))` |
| `film/Private/shots_*.py` | One function per shot: builds its set, returns `show(t)`, t in song seconds. `@shot(name, start, end)` |
| `film/Private/stage.py` | `Stage`: camera (`cam`), birds (`bird`, any `Pose` field), world (`air`) |
| `film/Private/kit.py`, `build.py`, `paths.py` | Cached materials, lamps; the mesh builder; tube frames that never flip |
| `film/Private/finish.py` | Textured surfaces (wood, planks, plaster, cloth, skin, hair), procedural |
| `film/Private/human/` | Deep module: meshes of the human's pieces, cached per file, and the two-bone arm solver. `eyes(look)`: open, lidded eyes for a face with no glasses (`bare_head` has only beads) |
| `film/Private/room/` | Deep module: the whole amphitheatre, the slate, where people sit. `sets.hall` forwards to it. `hall(written=room.Chalked(path, low, size))` lays one picture on the slate instead of the proof (the thumbnail) |
| `film/Private/drawing.py`, `writing.py` | A1's curves and timing (no bpy); the pose that puts the chalk's tip on a point |
| `film/Private/scribble.py` | Verse 1's chalk (no bpy): what he writes in B1 and the circle of B2, when, and where the chalk is |
| `film/Private/lights.py` | What the projector throws, where and when (no bpy): chart (B1), slider in a lens (B3), box and glyph (B8). B1's chart is a still (the board shows nothing smart before B8's box) of Olympiad points, never over 42 (6 problems of 7): expert 35, him a perfect 42 (`video/src/light/Bars.tsx`) |
| `film/Private/pictures.py` | Remotion's pictures in materials: `laid`, `sequence` (swaps per frame), `printed` (paper, ink showing through the back) |
| `film/Private/holding.py` | What hands do with things: `Thing`, `grasp`, `Pen`, `clap`, and the papers, page, book, clipboard |
| `film/Private/table/` | Deep module: B5's table, chest and letter lock, go board, tea, stool (pushed back). The grandmaster who walks out is G1's `Person("master")` on `steps.Legs`, in `shots_b3` |
| `film/Private/prize.py` | C1's medal and ribbon once they leave him: the cut strip, the disc that falls and rolls |
| `film/Private/landing/` | Deep module: the landing outside the hall's side door, at the top of the tower, its open window; `Outside`: the tower's face and the square (C3-C6) |
| `film/Private/tempo2.py` | The tag's and verse 2's clock, measured: `cut(line)` (each shot starts on its line's first sung word), `at(line, beat)` (from the downbeat), `WORDS`. Never put song seconds in a verse 2 shot: key to these |
| `film/Private/shots_v2_*.py` | The tag (E1, `meeting`, `steps`, `rescale`) and verse 2 (F1-F8), one file per shot or take |
| `film/Private/trading/`, `bunker/`, `parliament/` | Deep modules: F1-F2's trading room, F5-F6's bunker and its officers, F7-F8's chamber, members, seal and wax |
| `film/Private/coin.py`, `relief.py`, `mint.py`, `satellite.py`, `nightside.py`, `rooftops.py`, `studio.py`, `monitor.py`, `panel.py`, `yawn.py` | Verse 2's props and sets: F2's coin, F3's craft and night side, F4's room and drones, F8's television and its pundits' turns (`panel.py`), F1's yawn |
| `film/Private/tempo3.py` | Pre-chorus 2's clock: `beat(k)` (beats counted from chorus 1's drop, between the song map's knots), words, the five `HITS` |
| `film/Private/chess/` | Deep module: G1-G2's table, pieces, room, and the game. `Private/rules.py` (no bpy) proves the game: `tests/test_chess.py` |
| `film/Private/game.py`, `clawing.py` | Who holds which queen when: hand and claw follow the piece, never the other way round; the pose that puts the claw's tips on a point |
| `film/Private/institute/` | Deep module: the front the drone climbs, the balcony, the Chief's study, the panel's room. Its face is y = 0 |
| `film/Private/swarm/` | Deep module: the drone with the eye, the clouds of instanced drones, the moon. `Private/paths.py` is numpy only: every drone, pure in `t` |
| `film/Private/tempo.py` | Beats and words of 42-85 s, measured: `beat()` counts down to the drop, `chorus(k)` up from it, `cut(shot)`. `clock.BEAT` (140 BPM) is not the song's tempo |
| `film/Private/tempo4.py` | Chorus 2's clock: `beat(k)`, its inverse `count(t)`, words, the `ROLL` of kicks under "ground", `END` (the bridge's downbeat, where I1 starts) |
| `film/Private/shots_h1.py` to `h8` | Chorus 2, one file per shot |
| `film/Private/tempo5.py` | The build-up's, chorus 3's and the outro's clock: `beat(k)`, `count(t)`, `third(t)` (chorus 2's moment moved 144 beats), cuts and words (J1-L4). Never song seconds in those shots |
| `film/Private/shots_j1.py` to `l4`, `shots_k2_earth.py` | Build-up, chorus 3, outro, one file per shot (K2 is `shots_k2_earth`). Plan, staging and state: `docs/plans/finale.md`; per-shot notes in `docs/plans/finale/` |
| `film/Private/arena/` | Deep module: the hall from J2 to L4. `Arena(s, crowd=, rise=, pit=)`: the bridge's `revolve` floor with the pit, H1's throne on telescoping rings (`rise`), the cage in the pit, a lit truss of 16 spots, broadcast cameras on cranes, the monitor, night windows, the crowd. `plan.py`: its numbers, no bpy |
| `arena/Private/crowd.py`, `sitter.py`, `spine.py` | The experts in the rows, one body mesh per look and pose (made lazily), `act(hands=, bow=, look=)`. Half the looks are bare-faced (`GLASSES`), so the rows are not one doll. `spine.bend` curls a back, numpy only (`tests/test_spine.py`) |
| `film/Private/cage/` | Deep module: A3's cage, enormous (radius 1.2, 3.4 tall), no floor, door with a glass pane, brass lock that shuts by a share (`shackle`), `claw_at`, `on_pane`, `bar(k)`, `fall(z)` |
| `film/Private/k6/` | Deep module: K6's country of paper towers that spell PARROT from above, the last tower and its clip, dawn |
| `j34_*`, `k1_*`, `k57_set`, `l12_set`, `l3_*`, `l4_eyes`, `l1_*`, `l2_*`, `plume`, `beak_inside`, `gripping`, `meridians` | What those shots need: hops up the rings, crown bearers, crest through the crown, the beak seen from inside (`Mouth(flesh=False)`: horn only), a hand round a bar, meridians that become bars, the medal at rest, chalk and fog on the pane (L3 sits between two bars: `l3_plan.SIDE`), the slits |
| `film/Private/tempo_bridge.py` | The bridge's clock (I1-I8): words, cuts, `beat(k)` and `count(t)` |
| `film/Private/lair.py`, `shots_i1.py` to `i8` | The bridge's set (H1's hall and throne, darker, on the turning floor, with a door that opens) and its shots. I5 is I5 and I5B; `shots_i6` has I6 and I7. `shots_i.py` is only what v1's J takes |
| `film/Private/revolve/` | Deep module: the floor that turns (`Revolve`, its lift and pit) and what turns round it (`Turning`: the whole hall). The disc, whoever is on it and the lens never move in the flip |
| `film/Private/entrance.py`, `armful.py`, `captive.py` | The side door and its corridor; the papers of I2 (one flight each, pure in `t`, they lie where they fell in every later shot); the pit, the cage's free fall, the dust |
| `film/Private/likeness/` | Deep module: him drawn by drones (H3, H7). `Likeness.at(pose)` are places on his own posed data, in the order of `tones`; `Flock` is a cloud per lamp colour |
| `film/Private/plaza/` | Deep module: H4's crowd. `plan.py` (numpy only): who is where, the tick, who has sunk how far. Instances by look and pose; the first rows are acted |
| `film/Private/planet/` | Deep module: H2's Earth, by longitude and latitude (`spot`). Coasts and people are Remotion's `EarthMap`; the dark is D2's picture, `city.wings()` |
| `film/Private/throne.py`, `parked.py`, `terrace.py`, `banners.py`, `anamorph.py` | H1's throne and the drones on the desks, H3's roof, H6's cloth, H5's crown (no bpy) |
| `film/Private/turning.py` | C2: the dolly zoom, the lamps going out (the projector first, `projected(t)`), his shadow (a lamp light-linked so it spares him) |
| `film/Private/flight.py` | His way from the window to the square, pure in `t`: speeds keyed, the fastest one solved so he is down on the drop |
| `film/Private/city/` | Deep module: the night city, `City.show(t, awake=, pulse=, dark=, gaze=)`, `City.fronts` (faces to hang things on), `Chessmen` (G2: the same piece meshes as towers). For C3-C6, D, G and H |
| `film/Private/screens.py`, `paper.py` | D1's billboards; D6's towers of reams with the experts' pages (`Press`, `Tower.rise`) |
| `film/Private/sets.py` | `city`, `planet`, billboards |
| `film/Private/people.py`, `casting.py`, `props.py` | `Person` (looks, acts, reaches), crowds; seating, audience, strokes; cage, clip, swarm, throne |
| `film/Private/shaders.py` | Windows with a feathered blackout radius; the planet's lights with a wing mask |
| `blender/render_film.py` | Renders shots to JPEG. Skips frames that exist, so it resumes and runs in parallel on different shots |
| `blender/assemble_film.sh` | Checks every frame exists, then muxes the song. `check_frames.py` scans for blank frames and pops. `tests/test_film.py` checks coverage and the clock |
| `blender/tests/physical/` | Run inside Blender on built shots: what holds, touches, stands on what, and what pops. One file per half section; `opening.py` and `world.py` are shared |
| `video/src/board/`, `light/`, `print/`, `chorus2/` | Remotion: chalk (white-on-black masks), projections (black is no light), paper. See `docs/flows/change-the-board.md` |

## Invariants

- `drawing.spot(u, v)` turns the chart's own units (1.5 by 1.2) into board metres; `drawing.SCALE` is how big it is drawn. Remotion draws in those
  units too. Cameras, dust and focus in A1-A2 are multiples of it.
- `scribble.spot(u, v)` does the same for verse 1's line and circle. A projection can be shrunk with `"scale"` in `lights.py`; its picture doesn't change.
- A camera closer by some factor needs its f-number divided by that factor, or the depth of field collapses.
- The bench top is level with the slate's foot and reaches over the chalk tray; its rear legs are set in to clear the tray.
- Visible faces of different parts never share a plane, or they z-fight (a flickering band that looks like a broken shadow). The rows' nosing stands `seating.PROUD` out from its riser.
- Each shot is a pure function of song time: no simulation, no unseeded random. A frame can be rendered alone.
- A shot starts from an empty file; nothing carries over between shots.
- What is drawn on the slate is a mask in its material, never a mesh in front of it: a mesh slides with the camera.
- `Person.put(at)` and `crowd()` take the floor under someone. Whatever the stance, the mesh's upper body is at standing height, and
  `put` sinks the root by `drop`.
- `Person.reach(side, wrist, way, palm, pole, hand)` takes world points and clamps at arm's length instead of stretching. Assert contact in
  `tests/physical`: a clamped arm looks almost right. `Person.bring` puts a point of the hand, not the wrist, on a world point: use it for every touch.
- `put(lean=)` leans forward about the person's own hips line, whichever way they face.
- `Person(loose=True)` has glasses that come off (`person.glasses`), with small eyes behind them.
- A held thing is parented to its holder's root, so tests can tell whose hands must be on it.
- `hall(written=("scribble", "bars"))` adds layers to the proof. Projected layers add light (emission) to the slate, blind to lamps and shadows: `Slate.projector(share)` dims it, and a shot that darkens the hall turns it out (C2, with its first lamp). `Slate.at(frame)` moves them;
  the scribble shows its last picture unless told otherwise, so later shots keep it.
- `casting.laugh` depends only on `t`: the same `t` is the same laugh. Hands stay on the desk.
- A shot's `show.blur` lists (start, end, samples) in seconds: shutter samples at 180 degrees (`render_film.py`). 8 for a slow move, 32 for a whip, or it strobes.
- `hall(written=True)` shows the proof. Shots that still draw v1 strokes keep the board wiped until they are rebuilt.
- A camera that rests uses `clock.moves(t, *paths)`: it holds between paths. Equal keys inside one `path` do not.
- `show()` moves things; building (materials, meshes) happens once, when the shot opens.
- Pass the absolute frames folder to `render_film.py`. Blender resolves a relative output path from the drive root.
- The hall's floor centre is the origin, the board is at y = 5, the rows climb toward -Y. People and the bird face -Y at yaw 0.
- City towers keep their corners on the window grid (`facade.BAY`, `FLOOR`), in the city's own space. Off it, windows get cut by edges.
- C3-C5 are one take: `shots_c2.Take` builds the set and is one function of `t`, so a cut between them can't show. C6 cuts to the ground on the S of "Stochastic".
- C2's dolly zoom: distance = `NEAR` x lens x a correction that grows to 1.28, as a deep head swells when the lens is near it.
- `city/Private/blackout.py`: `city_dark` is a picture over the streets that holds when the dark gets to each place, so a blackout is a picture plus one clock
  (`dark`: 0 none, 1 the wings are whole, 1.7 all out). Every city material multiplies its light by it, and the haze too, or the dark wouldn't read from above.
- D8's eyes are decided per window by its direction from `city.GAZE`: they are only eyes from there, so the camera must end there (tested).
- A person who goes from standing to kneeling swaps legs only (`shots_d2.legs`): the upper body is the same mesh at the same height.
- A height that grows from centimetres to hundreds of metres is keyed as its logarithm (D2's `RISE`).
- `shots_c.medal` is only kept for `shots_l`, until L1 is rebuilt with `prize.disc`.
- G3-G4 are one take: `shots_g3.Take`, one function of `t`. The grey `drone_take` blocking is no longer used by the film.
- G3's paperclip slides to the window and stands against its frame on the desk (`study.STANDS`); it never climbs the glass, which is clear from outside, so the climb read as floating in the air (`test_the_paperclip_never_leaves_the_desk`).
- G2 and G2B are one camera path in the board's units; G2B multiplies it by `Chessmen.scale`. Move the path, never one of the two.
- The lids' places are along the slit's own edge and relative to the lens, so they can't leak however the camera drifts. `gap(t)` is their only clock.
- The sky in H3 and the great head in H7 do what he does because they are given his pose (a beat late, or twice the jaw). Never key them apart.
- H5's crown exists only from `frame_at(FAR)`: moving that lens moves the drones' places with it. `Crown.at` takes the drones' own time, which stands still in the hush.
- H6's letters: `render_portrait.py` (Blender) makes `assets/film/portrait.png`, then `node render-pictures.mjs banner hem`; H8's billboards (`gaze/0`) use the same portrait.
- H2's height and H7's distance are keyed as logarithms. In H8 `lit(t)` is the only switch of the city, sky, drones and billboards.
- `plaza`: the form's share of the tick decides everything. Someone in `plan.FRONT` is an `Actor`, so the tick must stay off the front.
- The bridge has two sets of axes. I1-I5B: H1's (throne at the origin facing +Y, pit at y = +3.2). I6 on: `Lair(docked=True)`, the hall un-turned, throne facing -Y, pit at y = -3.2. The same place, half a turn apart. The pit's radius is 1.32 (`revolve.PIT`): at 1.45 the bird could not reach the cage's lock from the edge. His place there is `captive.PERCH`, `FACING`.
- `Turning` takes everything that exists when it is made, except the camera. A new thing of the hall must be built before it, a thing on the disc after.
- I3's lenses show `textures/echo/` (`render_echo.py`, Blender): run it again if the throne, his pose or the hall's lamps change. Their mouths are one clock: `beak(t)` is `mouth(t - a beat)`.
- In I8 he reaches by leaning: `clawing.toward` knows nothing of `lean`, so its target is turned back by it first (`him`).
- J2-L4 stand in `arena`: the pit, the cage and the throne are where `arena.plan` says; `plan.PIT` must equal the bridge's `revolve` (`tests/physical/test_arena_pit.py`). A `*_set.py` that falls back to a stand-in hall when `arena` fails to open hides a broken arena: drop the fallbacks.
- G4 ends by turning every light off at once: city (`dark`), sky, drone lamps. A new light in that set must go off too.
- F8's pundits (`panel.py`, no bpy) never change pose together: the new speaker moves first, the others follow, each over 10 to 16 frames (`panel.timing`, `tests/test_panel.py`). At a few pixels a snap reads louder, not quieter.
- G2B's dark towers slide half a block a frame: `shots_g2.CRISP` exposes them for a quarter of the shutter, or the shutter samples smear their windows into streaks. A faster slide needs a smaller `CRISP` (`test_sliding_towers_keep_their_windows`).
- G2B's white side stays lit to the cut. Put out in its last 7 frames (the old `lit`), the towers read as losing their texture, not as lights going out (`test_the_white_side_stays_lit_to_the_cut`).
- I4: held up, his tail hangs along his back. `him` passes `floor` = his height over the seat (model metres) and `tail_lift` -1.0, so the seat is the tail's floor through the lift and the lowering.

## Deviations from STORYBOARD

Screens and charts other than the board are still Blender meshes (no Remotion PNG sequences). I5 covers I5-I6. A1-A2 is one camera. The C-D, F5-F6
and J1-J2 takes are cut. No haze. Motion blur only in A2-A4 and verse 1. v1 shots don't use the walk and the seat yet: he bobs and sways. L2 has no monitor (the user's call: it read as a second throne). K3: the bird dancing on the rim, not the drones' parrot; K7: inside the beak, but horn only (no mouth). L4: the caged professor is not reflected in the eyes.

## Commands

`node render-pictures.mjs [scribble bars slider box prints copy words0-words5 ticked banner hem earth gaze/0]` (from `video/`) renders the pictures Blender uses. Review helpers, from `blender/`: `tools/stills.py` (chosen frames, or `all` to see which shots still build), `tools/sheet.py` (contact sheet),
`tools/scan.py` (blanks, flashes, jumps). Physical tests: `blender -b --factory-startup -P tests/physical/test_intro.py`
(also `test_intro_bird.py`, `test_verse1.py` for B1-B2, `test_verse1_faces.py` for B3-B4, `test_verse1_later.py`, `test_prechorus1.py` for C1, `_turn` for C2, `_take` for C3-C4, `_flight` for C5-C6, `test_chorus1.py` for D1-D4, `test_chorus1_later.py` for D5-D8, `test_tag.py` for E1, `test_chorus2.py` for H1-H3, `test_chorus2_frowd.py` for H4, `_later` for H5-H6, `_sting` for H7 (10 min) and H8, `test_prechorus2_chess.py` for G1-G2 and `_drones.py` for G3-G4 (both one process, minutes), `test_verse2_f1.py` to `_f8.py` (F5's file covers F6) for verse 2; `-- B5` runs one shot). Each takes minutes: run shots in parallel.
`render_settings.py` is shared by the film and the stills.
Channel avatar ("doomer meat proxy", placeholder): `blender -b --factory-startup -P render_avatar.py -- [out.png] [look] [size]` renders one expert (default look 1, B4's newspaper reader; a panel index 0-5 or `chief`) posed for a photo on a portrait backdrop, square, to `assets/channel/avatar.png`. It builds `people.Person` alone, standing.
Thumbnail (`assets/thumbnail/thumbnail.png`, 1920x1080, and `thumbnail_1280.jpg` for YouTube's 2 MB limit): meek teal Stochastic on the bench,
the title chalked on the slate (`video/src/thumbnail/`, patch in `patch.json`), and his shadow a crowned king with wings mantled. The shadow is a second
bird that only shadows see (`visible_camera` and the rays off), thrown by one low lamp whose blocker collection excludes the meek bird; every other lamp's
excludes the king. `npx remotion still src/index.ts ThumbnailBoard ../blender/textures/thumbnail/title.png --overwrite` (from `video/`), then
`blender -b --factory-startup -P render_thumbnail.py -- <abs out.png> [width] [samples] [cycles|eevee]` (EEVEE 256 at 1920: 20 s). `tests/test_thumbnail.py`.

From `blender/`: `python -m unittest tests.test_film`, `python -m pyflakes film/Private/*.py`,
`blender -b --factory-startup -P render_film.py -- <abs frames dir> 1920 16 all` (add `mid` for three stills per shot, `draft` for every frame without motion blur: iterate with `960 8 <shots> draft`, 7 min for verse 1 in three processes; blur and full size only for the final),
`bash assemble_film.sh <frames dir> <new.mp4>`. `python check_frames.py <frames dir>`.
Measured (RTX 4050, 1080p, 16 samples, two or three processes at once): 1.44 s a frame per process, 5,654 frames in about an hour with two.

### Full render in clips

The final render is split into clips that render, encode and join separately (`docs/flows/render-the-film.md`). Clip plans are cut at
shot edges, so no clip holds half a shot. Full quality is `render_film.py ... 1920 16` with blur (the default mode); `draft` is for iterating only.

From `blender/`:
- `blender -b --factory-startup -P plan_clips.py -- <film root> [target frames]`: writes `<film root>/plan.json` (default target 360 frames). Refuses to overwrite it.
- `python clips.py show <film root>`: the plan. `names`, `span`, `all`: read by the scripts below.
- `bash render_clips.sh <film root> <first clip> <last clip>`: renders each clip's shots to `<film root>/frames`, then encodes it. Resumable; logs in `<film root>/logs`.
- `bash encode_clip.sh <film root> <k>`: ProRes 422 HQ, BT.709, one encode per clip (`<film root>/clips/clip_KK.mov`). Refuses on a missing frame.
- `bash join_clips.sh <film root> <out.mp4>`: decodes the clips in order and encodes once with the song. No stream copy.
- `python -m unittest tests.test_clips`: the plan's shots tile, and clips hold whole shots.

The film root is `renders/film/full/`. Clip files are ProRes (about 0.6 MB a frame): the whole film is about 3.3 GB.
