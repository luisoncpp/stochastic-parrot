# Tag and verse 2 rebuild (E1, F1-F8)

**Built and re-timed (2026-12-01, 05:40), waiting for the user's sign-off.** Started 2026-11-30, built in parallel with chorus 1 by another session. Faults to remove: [film-v1-audit.md](../live/film-v1-audit.md).

- One file per shot: `film/Private/shots_v2_*.py` (`shots_f.py` and `shots_f2.py` are gone, E1 left `shots_e.py`). v1 copies are in `renders/film/_backup_verse2/`.
- Clock: `film/Private/tempo2.py`. `START` 91.75 is a measured kick; that line 1 starts there is not measured (the voice gets clear near 92.15). **Open**: E1's start, 86.68 or 84.99 (`TAG_BEATS` 12 or 16). The chorus 1 session sets D8's end to the same number.
- Sets: `trading/` (F1-F2), `bunker/` (F5-F6), `parliament/` (F7-F8); pictures in `video/src/verse2/`. Stills in `renders/film/verse2_a/<shot>/`.
- Each shot's end and its neighbour's start must agree: check D8/E1 with chorus 1, and F8/G1.

## Timing measured, not applied (waiting for the user)

Source: [song-map.md](../specs/song-map.md) (read off the mix; nobody has listened to it). Recomputed from its downbeats here:

- Verse 2 beats: `START` 91.725, `BEAT` 0.4209. The file has 91.75 / 0.42262, which is 25 ms late at F1 and 121 ms late at F8.
- Line downbeats: 91.72, 95.09, 98.46, 101.83, 105.19, 108.56, 111.93, 115.30; pre-chorus 2 at 118.65.
- First words lead the downbeat from F2 on, by 0.4-0.7 s: "Lucky" 94.68, "Tuesday" 98.03, "Pundits" 101.39 (weakest),
  "Wednesday" 104.77, "Generals" 107.91, "Thursday" 111.50, "While" 114.86, "Checkmate" (G1) 117.95.
- Open: cuts on the downbeat or on the first word; whether F8 runs to 118.65 and G1 starts there. Frame-tuned tests and pictures move with any change:
  F2-F3's cut frames (2363/2364), `tagchart` (163), `crash1-3` and `webcam` (82), `panel` (41).
- The map calls the tag (84.97) "16 beats, no words"; the chorus session's recognizer heard words at 87.1-88.5. Not reconciled.

## Paused: state and next steps

- All nine shots have a version; notes per shot in [verse2/](verse2/). Nobody has watched any of them move. F7's crest (reads as a cannabis leaf) and the pale-blue
  disc behind the seal (frame 2724) were being fixed when work paused: read `verse2/F7.md` for how far it got.
- Agent reports, not rerun by the parent: E1 10/10, F1 13/13, F2 16/16 and 7/7, F3 10/10, F4 9/9, F5-F6 16/16, F7 11/11, F8 9/9.
  The E1 test was rerun by the parent once, before its second round. `tests.test_film` fails only at F8 to G1 (28 frames).
- The check that all 69 shots open in Blender after the chorus session's move (`tools/stills.py ... all`) was stopped before it finished: not done.
- Open for the user: the re-time (above); F2's falling camera instead of a held floor camera; F4's drone lifting 0.72 m instead of staying parked;
  F8's invented caption "LIVE BUT WHAT IS IT FOR?".
- Next: F7, open all shots, then a low-resolution draft with the song watched through. GPU scripts allow 3 slots at once; another session was rendering.

## The user's decisions (2026-12-01, 00:5x) for the night

- **Re-time approved**: measured beats (`START` 91.725, `BEAT` 0.4209) and every shot starts on its line's first sung word (list above). F8 ends on "Checkmate", 117.95;
  G1 starts there (its start in `shots_g.py` is the only change allowed outside verse 2; tell the chorus session). F1 starts on "Monday", 91.72.
- **Kept**: F2's falling camera, F4's drone lifting off, F8's caption.
- Work from 04:43, at most two subagents. Finished: full draft with the song, watched; then polish what it shows. Then `sleep_now.flag` (the watchdog in the
  session's scratchpad, folder `night`, holds the PC awake and sleeps it; `cancel.flag` stops it).
- F7 is past what "Paused" says: crest redrawn as his profile, blue disc was the dome's oculus and is fixed. F8 not rerun since.

## Finished overnight (2026-12-01)

- Draft: `renders/film/verse2_e/verse2_e.mp4` (84.97-117.95 s, 792 frames, 960 wide, no blur, with the song). Frame strips were looked at for every shot, plus one 1920
  still per shot; the sync was not heard by anyone. Earlier passes: `verse2_b`, `_c`, `_d`.
- Physical tests pass: E1 15, F1 16, F2 18, F3 12, F4 12, F5-F6 21, F7 14, F8 9. `test_film` and `test_coin` pass. All 69 shots opened in Blender before the last polish.
- Not done: final full-size render with blur; sign-off; G1 and everything after are still v1.
