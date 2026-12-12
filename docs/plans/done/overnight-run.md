# Overnight full-video run (2026-11-30)

User asked for the whole video "as you understand it right now"; details get polished later. Sleep the PC when done (approved).

1. `blender/film/`: all 68 shots built in EEVEE, pure functions of the frame. Done. Review stills: `renders/film_test/`.
2. Fix pass from the stills, then render `renders/film/frames/%05d.jpg` at 1920x1080 with `blender/render_film.py` (resumable: it skips
   frames that exist; delete nothing, a fix re-renders into a new frames folder).
3. `renders/film/` assembly: ffmpeg with the song, `stochastic_v1.mp4`. Check 5655 frames, blank frames, sync.
4. Docs (architecture, status, lessons), then sleep: create the flag file
   `C:\Users\luiso\AppData\Local\Temp\claude\8d18e8eb99b39bc3\0efd58ee-3f32-4d54-ba94-9f16cffc167d\scratchpad\SLEEP_NOW.flag`.

Deviations from the storyboard: UI is built in Blender (no Remotion PNG screens), no haze, no motion blur, no walking legs.
Left behind: empty folder `C:\renders\film_test` (a relative path mishap; removal was blocked, the user should delete it).

## State 02:52

Main render done: `renders/film/frames` (5654). Scan: no missing, no blank, no unwanted pops except K7's long black.
Re-rendering into `renders/film/frames_b` (resumable): A2, D1, F3, G3, H2, K2 and, with a brighter throne light, K7, K5, K8, I1-J4, L1-L4.
Then: hard-link both into `renders/film/frames_final` (frames_b wins), `check_frames.py`, `assemble_film.sh`, sleep.

## Result 03:21

Done: `renders/film/stochastic_v1.mp4`. `frames_final` is hard links to `frames` and `frames_b`: deleting one set does not free its space
unless `frames_final` goes too. Next: the user's review.
