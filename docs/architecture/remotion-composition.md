# Remotion video project (`video/`)

Implemented. The board's pictures feed Blender. Blender's renders are not wired into the composition yet.

## Layout

| Path | Role |
|------|------|
| `video/src/song.ts` | `SONG` (fps, size, duration, audio file), `DURATION_IN_FRAMES`, `SECTIONS`, `sectionAt(seconds)` |
| `video/src/Root.tsx` | Registers the `Stochastic` composition |
| `video/src/Composition.tsx` | `StochasticComposition`: placeholder frame plus `<Audio>` |
| `video/src/index.ts` | `registerRoot` entry |
| `video/src/board/` | Deep module: `Board` (still), `Chart` (A1) and `Scribble` (verse 1), masks for the slate. `drawing.json`, `scribble.json` are generated |
| `video/src/light/` | Deep module: what the projector throws, one sequence per shot (`Bars`, `Slider`, `Box`). Black is no light. `lights.json` is generated |
| `video/src/thumbnail/` | Deep module: `ThumbnailBoard` (still), the thumbnail's chalked title, a mask laid on the slate by `render_thumbnail.py`. `patch.json`: where on the slate, and pixels a metre |
| `video/src/print/` | Deep module: stills of printed things (newspapers, proof, cover, form, tea) |
| `video/src/subtitles/` | Deep module: `Subtitles` composition, karaoke lyrics on a transparent frame. `words.json`, `cues.json` are generated. See [subtitles.md](subtitles.md) |
| `video/render-subtitles.mjs` | Renders the subtitle PNGs into `renders/subtitles/<name>/` |
| `video/scripts/subtitles/` | Python: word timing, cue grouping, placement |
| `video/render-pictures.mjs` | Renders scribble, light and print into `blender/textures/`, overwriting |
| `video/remotion.config.ts` | Remotion config, `setPublicDir("../assets")` |
| `assets/stochastic.mp3` | Song, 235.6 s, 48 kHz stereo. Read by Remotion via `staticFile` |
| `STORYBOARD.md` | Shot source of truth (root, not in `video/`) |

## Invariants

- Duration is `SONG.durationSeconds`. Frames are `ceil(235.6 * 24) = 5655`. Change the constant, not the frame count.
- Section times in `song.ts` come from STORYBOARD "Measured song structure". Change them there first, then here.
- Audio is referenced as `staticFile(SONG.audioFile)`. Do not copy the mp3 into `video/`.
- `video/` has its own `.git` from `create-video`. The parent folder is not a repo.

## Commands

Run from `video/`:

- `npm run dev`: Remotion Studio preview
- `npm run lint`: eslint and `tsc`
- `npx remotion compositions`: check the composition registers
- `npx remotion bundle src/index.ts --out-dir=<scratch>`: confirms the song is bundled
