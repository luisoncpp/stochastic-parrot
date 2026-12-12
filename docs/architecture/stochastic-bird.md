# Stochastic, the bird (`blender/stochastic/`)

3D body, flat feathers cut from SVG outlines. **Signed off by the user on 2026-11-30** (look pass 2, `renders/look/stochastic_a2/`):
don't redesign it. Later the same day, at the user's request: real size, no mask, no blindfold, a brow control, a feathered neck. The known gaps below were open at sign-off. Used in the intro and verse 1.

| Path | Role |
|------|------|
| `blender/stochastic/` | Deep module. `Pose`, `POSES`, `anatomy(pose)` (plain data, numpy only), `Bird` (bpy: built once, then `pose()` moves it) |
| `blender/stochastic/feathers.svg` | The five feather outlines. Edit here to change their shape; absolute M, C, L, Z only |
| `blender/stochastic/Private/wing_skeleton.py` | Open: bones and a fan. Shut: the arm tucked onto the torso's surface. `fold` blends them |
| `blender/stochastic/Private/palette.py` | Every tone as (daylight, ink) |
| `blender/stochastic/Private/wear.py`, `medal.py` | Medal, crown, chalk, named in `Pose.wear` |
| `blender/bird_studio/` | Deep module. Bare test rooms, look stills and `Clip`, a motion test on C4's timing. Not the film's sets or C4 |
| `blender/render_bird.py` | Renders stills, never overwrites. `blender/build_bird.py` writes `scenes/stochastic.blend` to orbit |
| `blender/render_bird_clip.py` | Renders the motion test as film frames, EEVEE. Skips frames that exist |
| `blender/tests/test_stochastic.py`, `test_bird_parts.py` | Storyboard sizes; no pops or shimmer; mouth, claw, wardrobe, motion (under 2 min) |
| `renders/look/` | Delivered stills, one new folder per pass |

## Invariants

- **Two units.** The module measures in the model's metres (1.27 m hunched). `stochastic.SCALE` (0.27) turns them into the film's: he is 34 cm.
  `Stage.bird` scales the root; `writing.touching` and `seen` convert. Everything in `Pose` (`reach`, `chalk`, `pace`) is the model's metres.
- The open beak is joined by `gape.py`: the mouth's lining over the skull and a fold of skin at each corner, both moving with `jaw`. Below 0.05 rad they stay
  inside the skull (drawn at 0.97 of RADII), so the shut beak keeps its signed-off look. Added 2026-12-01 at the user's request; it shows in B5, C1 and D7.
- Nothing covers his face. `brow` 0 is the harmless face (flat, lifted clear of the eye), 1 the signed-off one. Until C2 use the poses with 0:
  "meek", "writing", "medal".
- The neck has a collar of feathers rooted under the skull, so close-ups show no bare skin (`tests/physical/test_intro_bird.py`).
- **The pose is the rig.** There is no armature: every point is a pure function of `Pose`, so an animated frame is a rebuild,
  and every shutter sample is one too. About 0.25 s anatomy and 0.05 s mesh per pose (Blender's Python, 2026-12-03); `show()` in B5 takes 0.37 s.
- **Arrays, same arithmetic.** The torso's feathers (`Body.frames`, `_feathers`, `_covers`) and `feather_mesh.build` work on all feathers at
  once. They repeat the one-at-a-time code operation for operation, so the geometry is bit-identical to it; `Body.frame`, `surface` and `station`
  stay scalar for the head, legs, wing and medal. Change both paths together: `tests/test_bird_arrays.py` checks they agree.
- The number and order of feathers never depends on the pose. Hide a feather, don't drop it.
- Growth is `posture` only: same feathers, same skull.
- The bird faces -Y, feet on z = 0, its own left is +X. Only left wings and legs are built; the right are mirrored.
- `dark` is the shader value `feathers_dark`, shared by all plumage, so it can be keyed.
- `Pose.wear` is fixed for a whole shot (it adds meshes).
- `fold` below 0 is the wings overshooting. Only the left foot lifts and grips.
- `stride` is a walk's phase in steps and `pace` metres per step. A planted foot stays put in the world only if the root moves exactly
  `pace` per unit of `stride`. `sit` lowers the rump to z = 0, so z = 0 is the seat. The tail still points straight back.
- Feathers never go below `Feather.floor` (0.003, just above his feet). `Pose.floor` (default 0, model metres) is how far the floor is below his feet:
  the tail straightens (fully at a tail's length) and only the tail's floor drops with it. For a bird held off the ground (I4). At 0 the arithmetic is unchanged.
- `reach` (left, ahead, up), `foot_turn` and `foot_tip` move the lifted foot. `chalk_tip(pose)` is where the chalk writes; `reach` moves it exactly.
  The ankle is rigid in the foot's frame: `foot_turn` and `foot_tip` swing it round the sole. To turn what the foot holds without moving the leg, use `foot_roll` (a twist about the shank: ankle and ball stay).
  `pinch(pose)` is the middle of the four claw tips: they close on a small thing at a grip of 0.8, and point down at a `foot_tip` of 0.75.
- `chalk` makes the chalk longer, so the toes stay out of the board he writes on. The stick is as thick as a real one (10 mm in the film).
- The medal is a human's (6 cm in the film). A raised leg swings it to his right, further the more it crosses to that side (`medal.SWING`, `FURTHER`), or it goes through the thigh.
- **A lifted leg stretches without limit to reach anything.** Keep hip to ankle under 1.7 times its standing length (`opening.Shot.check_leg`): place what he
  reaches low and near, and bend the head to it. A1 (1.9-2.4, close up) and B5's stone (1.76) are above it and not covered by the test.
- `eye` 0 is shut: a line. The trousers' last rows close round the ankle.
- `medal_lift` holds the ribbon open round the front of the head, for hands to lower. `ribbon_spot(pose)` is where the left hand is; mirror x for
  the right. Nothing passes over the crest. A lifted leg crosses the ribbon's way: lower it before he reaches.
- `crest` below 0 presses it onto the nape (for whoever leans over him, or a crown).
- Feathers taper their arch with their width, or every tip grows a nub.
- Daylight colours are pushed to blue so they read teal in the hall's warm light. Retune them on the real hall set.
- Gold edges are metal, never emissive. Eyes are glossy and emit nothing.

## Measured (RTX 4050 laptop, 1080p, the bird alone in a bare room)

Cycles at 96 samples with denoise: 15-22 s. EEVEE at 64 samples with ray tracing: 1.7 s (23 s for the first frame,
which compiles shaders). No film set, swarm or haze included.

## Known gaps

The walk has no hip sway, start or stop, and no shot uses it yet. No motion blur:
shutter samples need several poses per frame. Beak colour is blotchy close up. The crest can fold (`crest` -1) but no crown shot uses it yet.

## Commands

From `blender/`: `blender -b --factory-startup -P render_bird.py -- <out dir> cycles|eevee <width> <samples> [name prefix ...]`
