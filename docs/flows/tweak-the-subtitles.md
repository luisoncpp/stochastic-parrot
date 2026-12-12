# Tweaking the subtitles

## Trigger

A subtitle is early or late, split badly, in the way of something, or the film's clips changed.

## Entry point

Edit one input, then run the steps after it. Design: [subtitles.md](../architecture/subtitles.md).

| Change | Edit | Then run (from `video/scripts/subtitles/`, last two from `video/` and `blender/`) |
|--------|------|------|
| A word's time | `lines.json`: add it to the line's `anchors` | `time_words.py`, `make_cues.py`, render, join |
| How a line is split | `overrides.json`: `"<line>": {"breaks": [0, 3]}` | `make_cues.py`, render, join |
| Where a phrase sits | `overrides.json`: `"place": "high"` or a list per cue | `make_cues.py`, render, join |
| Look (font, colour, size) | `src/subtitles/Subtitles.tsx` (size and font also in `place_cues.py`) | render, join |
| Places after regrouping | none | `make_cues.py`, `place_cues.py <frames> <sheets>`, `make_cues.py`, render, join |
| Clips fixed, subtitles not | none | join only |

Render: `node render-subtitles.mjs vN` (from `video/`, about 5 min, CPU, concurrency 4). Join: `./join_subbed.sh ../renders/film/full ../renders/subtitles/vN ../renders/film/full/film_subbed_vM.mp4`.

## Checks

- `python time_words.py --check`: leave-one-out error on the anchors. A new anchor that comes out far off is misplaced or in the wrong line.
- One still over a frame: `npx remotion still src/index.ts Subtitles out.png --frame=N`, composite over `frames/NNNNN.jpg`.
- Watch the subbed film shot by shot before handing it over.

## Failure modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `IndexError` in `anchor_index` | an anchor names a word the line doesn't have (keys are letters only: `coinflip`, `e`) | fix the name, `word#2` for a repeat |
| Highlight runs ahead or behind for a whole line | whisper misheard the line and the warp followed it | add one or two anchors in the middle of the line |
| Words crowd into one moment | a wrong anchor out of order | check the anchor against the song map |
| `no subtitle frames` from the join | render wrote another name pattern | the render must use `--image-sequence-pattern="[frame].[ext]"` (4 digits) |
| Text wrong font | rendered off Windows | Segoe UI is a system font |
| `has N frames, expected 5655` from the render | Chrome ran out of memory (Remotion still exits 0); Blender running alongside makes it likelier | delete the folder, lower `--concurrency` in `render-subtitles.mjs`, render again |
