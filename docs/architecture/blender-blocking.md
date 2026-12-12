# Blender blocking (`blender/`)

Grey-shape blocking, built headless from scripts. Covers the drone take only (STORYBOARD G3–G4, frames 3004–3209).

| Path | Role |
|------|------|
| `blender/song_clock.py` | 24 fps film frames |
| `blender/drone_take/` | Deep module. Pure functions of a frame: camera, hero drone, swarm, set boxes, people. numpy only, no bpy |
| `blender/stage/` | Deep module. Turns any take with that interface into a `.blend` (bpy) |
| `blender/build_drone_take.py` | Entry point run inside Blender |
| `blender/render_preview.sh` | Build + render + mux the song. Refuses existing targets, deletes nothing |
| `blender/probe.py`, `stats.py` | Camera limits and framing; swarm speeds, sizes in pixels, roofs launched |
| `blender/tests/` | Storyboard promises checked on the paths |
| `blender/scenes/` | Generated. Never edit the `.blend`: edit the paths and rebuild |
| `renders/blocking/` | Delivered previews, one new name per pass |

## Invariants

- `drone_take` is the only source of the paths. Later scene work imports them and never copies them.
- Every frame stands alone. The swarm is a PC2 point cache with the drone model instanced on it, not a simulation.
- Frames are song-clock frames: frame / 24 is the offset into `assets/stochastic.mp3`.
- Beats live in `drone_take/Private/beats.py`. "Every drone" (`LIFT_OFF`) is estimated until the vocal stem is measured.
- The swarm is three groups in this order: lids (close over the moon), city (rise in formation from every roof), squad (fly near the lens). One drone model for all, 1.3 m wide against the hero's 0.6 m, so it reads at distance.
- Lid drones keep to one side of the slit (`lids._keep_to_own_side`) and go round the moon, not over it. Only the squad may cross it.
- A drone is wider than a point: time the slit on `eye_gap`, which subtracts the drone's reach.
- Stage colours are a code, not a look: people cream or brown, lit rooms ochre, drones dark, headlights orange, tail lights and the hero's LED red.

## Commands

From `blender/`: `python -m unittest discover tests`, `python probe.py`,
`bash render_preview.sh <new.mp4> <new frames dir>` (about 45 s for 206 frames at 720p, Workbench).
