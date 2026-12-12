# Current Status

## Implemented

- **First full pass of the film**, every shot, EEVEE 1080p: `renders/film/stochastic_v1.mp4` (2026-11-30, overnight).
  **Rejected by the user on 2026-11-30.** Every fault found is in [film-v1-audit.md](film-v1-audit.md). 
- **Shared parts and intro rebuilt** (2026-11-30, intro signed off by the user as the standard for the rest): humans with arms that reach, complete hall, Remotion board, the bird's
  walk and seat, physical tests, motion blur. `renders/film/intro_b4/intro_b4.mp4`. Next: verse 1 (B1-B8) to the same standard.
  Known and accepted in the intro: his body slides along the bench out of frame in A1, how he gets from the bench to the lectern is not
  shown, A4 is nearly centred. Timing against the song has not been judged by anyone watching with sound.
  See `docs/architecture/film.md`. Review stills: `renders/film_test*/`.

- **Verse 1 (B1-B8) rebuilt** (2026-11-30): draft `renders/film/verse1_d1/verse1_d1.mp4` (960 wide, no motion blur), waiting for the user's sign-off; then a final
  render at full size with blur. `verse1_b1` and `verse1_b3` (680 frames) are stopped passes, `verse1_b2` an earlier one. Next, only after sign-off: pre-chorus 1. Known: the raised leg leaves a ring of feathers (as in the
  intro); the medal goes into the lifted thigh (B1, B2, B5); jackets are grainy in B6; B8 zooms instead of sliding; timing not judged with sound.
  Shared fixes that show in the intro if it is re-rendered (only A3): brows lie on the forehead, glasses' arms are straight, no face through the lenses.
  Intro fault found and not touched: in A1 his toes are up to 5 cm inside the slate (hidden behind the foot). Verse 1 uses a longer chalk (`Pose.chalk`).

- **Real-size parrot, no mask** (2026-11-30, user's decision): 34 cm in the whole film, bare face, no blindfold in B5. Done: the bird, the storyboard, the
  intro (draft `renders/film/intro_c2/intro_c2.mp4`, 960 wide, no blur, **signed off by the user on 2026-11-30**; its full-size render with blur is not done; `intro_c1` is an earlier pass). His toes are now out of
  the slate in A1. Verse 1 is restaged too (B1, B2, B5, B8): draft `renders/film/verse1_e3/verse1_e3.mp4`, 960 wide, no blur, waiting for sign-off. Shots C-L build, but their cameras aim at a big bird until each is rebuilt.

- **Pre-chorus 1 (C1-C6) rebuilt** (2026-11-30): draft `renders/film/prechorus1_b1/prechorus1_b1.mp4` (960 wide, no blur, with the song), waiting for
  the user's sign-off. Plan: [prechorus1.md](../plans/prechorus1.md). Second round, on the user's notes: C2 is a dolly zoom, he leaps on "dark" and lands on
  the drop. The user doesn't mind the first round's known faults (the walk's claws 1.5 cm in the floor, the dark sky, the hall's day windows).
  From verse 2 on the film is still cut
  on a 140 BPM grid and the song runs at about 142 (STORYBOARD, "Measured song structure").

- **Tag and verse 2 (E1, F1-F8) rebuilt and re-timed** (2026-12-01, overnight): draft `renders/film/verse2_e/verse2_e.mp4` (960 wide, no blur, with the song,
  84.97-117.95 s), waiting for the user's sign-off. Plan and per-shot notes: [verse2.md](../plans/verse2.md). Cuts are on the first sung word of each line.
  Watched as frame strips and 1920 stills, not heard: nobody has judged the sync. F7's physical tests were rerun after its last change; the others before. Known faults: see each shot's note.
  Next: user sign-off, then a full-size render with blur. G1 (v1) starts at 117.95; its own events are still on the old grid.

- **Pre-chorus 2 (G1-G4) rebuilt** (2026-12-01): draft `renders/film/prechorus2_f/prechorus2_f.mp4` (960 wide, no blur, with the song, 117.96-133.08 s), **signed off
  by the user on 2026-12-01**; its full-size render with blur is not done. Plan: [prechorus2.md](../plans/done/prechorus2.md). 36 physical and 38 unit tests pass. Watched as strips and 1920 stills; the sync was not heard by anyone.
  Known: the lifted leg leaves a ring of feathers; between 128.9 and 130 the hero drone is over the frame; the Chief holds his pen up for a second after the nib snaps;
  the grandmaster's hand stays in one fist-like pinch. v1's `shots_g.py` is in `renders/film/_backup_prechorus2/`. Next: chorus 2 (H1-H8).

- **Chorus 1 (D1-D8) rebuilt** (2026-12-01): draft `renders/film/chorus1_a3/` (960 wide, no blur, with the song), waiting for the user's sign-off.
  Plan: [chorus1.md](../plans/chorus1.md). Chorus 1 ends at 84.97. The tag and verse 2 are being rebuilt in another session (`shots_v2_*`, `tempo2.py`), and
  `test_film` fails at F8/G1 until pre-chorus 2 is re-timed.

- **Chorus 2 (H1-H8) rebuilt** (2026-12-01): draft `renders/film/chorus2_f/chorus2_f.mp4` (960 wide, no blur, with the song, 133.08-160.54 s), **waiting for the user's
  sign-off**. Plan and what came out differently: [chorus2.md](../plans/chorus2.md). Watched as strips and 1920 stills; nobody has heard the sync. I1 starts at 160.53 now.
  v1's chorus 2 is in `renders/film/_backup_chorus2/`. Next: sign-off, then the bridge. Not mine: `shots_d3.py` was edited by somebody else at 11:18 that day (D5's hands, 6 mm).
  Known: in H6 he is a few pixels on the beam; in H7 two drones cross his lamps as the lens leaves (154.6-154.8); H2 is nearly black for a fifth of a second as the dark passes.

- **Bridge (I1-I8) rebuilt** (2026-12-02): draft `renders/film/bridge_b/bridge_b.mp4` (960 wide, no blur, with the song, 160.53-182.93), **waiting for the user's sign-off**. Plan, what came out differently and known faults: [bridge.md](../plans/bridge.md). J1-L4 and the cage are another session's ([finale.md](../plans/finale.md)).

- **Build-up, chorus 3 and outro (J1-L4)**: first versions of all 16 shots on measured timing, written in parallel on 2026-12-01. Draft `renders/film/finale_a/finale_a.mp4` (960, no blur, with the song), reviewed by main as contact sheets only; nothing signed off. Round 3 (2026-12-02) fixed K5, K4's faces, L1, K8, L2, J4 and K1 (the lens went through the throne): draft `renders/film/finale_b/`. Round 4, on the user's notes: L3, L1, L2 without its monitor, J1's hands, K3 with the real bird, K7 from the professor's eyes: draft `renders/film/finale_c/`. Round 5 (J1 hands, K3 dance, K7 back in the beak without a mouth, L2 leg): draft `renders/film/finale_d/`. Round 6 (J1 page on the palm, K7 open then shut into black): draft `renders/film/finale_e/`, waiting for the user. State and faults: [finale.md](../plans/finale.md), last section.

- Storyboard: the ban on letters and digits was lifted on 2026-11-30, at the user's request.

- Template scaffolding copied from `template.zip` (docs workflow, `AGENTS.md`, `CLAUDE.md`, skills).
- `video/`: Remotion project (blank template, no Tailwind). `npm run lint` passes; `npx remotion compositions` lists `Stochastic` (1920x1080, 24 fps, 5655 frames).
- Song is served through `Config.setPublicDir("../assets")`, so `staticFile("stochastic.mp3")` resolves without copying the audio. Verified by bundling.
- `STORYBOARD.md` rewritten for 3D: all 70 shots have a camera line (size, lens, height where it applies, move), an event and timed reads, and quote their lyric line. Depth layers are noted where they matter. Nothing is tested in Blender yet.
- `STORYBOARD.md`: in-world UI written into nine shots (B1, B3, B8, D1, D8, E1, F1, J2, L2), with a projected-on slate as
  the board. Camera moves unchanged; B3 gains a focus rack. Written only: no UI composition or screen material exists.
- Drone take (G3–G4) blocked in grey: `renders/blocking/drone_take_b2.mp4`, not signed off. Notes on pass 1 (user): the points "don't seem like drones", more "like ashes"; at f3110 they rise "from just a few buildings instead of the whole city". Both acted on in pass 2. See `docs/architecture/blender-blocking.md`.
- Stochastic modelled in 3D with SVG-cut feathers. Signed off by the user on 2026-11-30: pass 2, `renders/look/stochastic_a2/`. See
  `docs/architecture/stochastic-bird.md`.
- Song timing and section names live in `video/src/song.ts`, taken from `STORYBOARD.md`.
- Placeholder composition only: title, current section, timecode. No shots yet.

## Not yet done

- Final look and render pipeline. Blocking uses headless Workbench; EEVEE/Cycles cost is measured for the bird alone (`stochastic-bird.md`), not for a full shot.
- Word onsets not measured. Needs the Suno vocal stem; the mix alone was too dense to separate phrases.
- No shot is signed off. Deviations from the storyboard are listed in `docs/architecture/film.md`.
- Bird, open at sign-off: daylight colour pass on the real hall set, walking, motion blur, blotchy beak
  close up, and a flicker check with a still camera (the scan so far had a moving one).
- Remotion Studio not started yet (`cd video && npm run dev`).

- Screen pipeline (Remotion PNG sequence → Blender screen material) untested. F1 is the planned test.

## Open decisions

- Final line: `STORYBOARD.md` Q-E-D is a proof box (∎) scratched on the cage glass. Confirm or switch to letters.
- D1: slam at 61.77 (dive on the drop) or at 60.05 (no dive).
