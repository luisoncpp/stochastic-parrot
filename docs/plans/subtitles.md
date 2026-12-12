# Plan: karaoke subtitles burned over the finished film

Status: implemented (2026-12-04), awaiting the user's sign-off. Design as built: [subtitles.md](../architecture/subtitles.md).

## Goal

Lyrics on screen, the word being sung highlighted, never over anything that matters in the frame. Lower part of the
frame, near the horizontal centre, so the eye stays in the middle. No Blender re-render: the subtitles are drawn over
the frames that exist, and the unsubbed film stays as it is so the subtitles can be tweaked and redrawn any time.

## What exists

- Film: `renders/film/full/clips/clip_KK.mov` (ProRes 422 HQ, BT.709) → `join_clips.sh` → `film_full_vN.mp4`. 1920×1080, 24 fps, 5655 frames.
- Lyrics: `docs/specs/song.md`.
- Line onsets, measured, every sung line with a confidence: `docs/specs/song-map.md` §3 (and the beat grid, §1).
- About 120 single word times, measured: `blender/film/Private/tempo*.py` (`WATCH`, `BRING`, `KNEES`, `STING`, …).
- So only the remaining words (roughly two thirds of ~420) need timing, each boxed in between measured anchors.
- `ggml-base.en.bin` is already on disk in an old scratchpad; copy it somewhere durable (e.g. `tools/models/`), no download.
- ffmpeg has the `whisper` filter. Lesson `measure-the-song-before-timing.md`: whisper finds which word is where, but its times can be 0.4 s off, so take the onsets from the audio.

## Pipeline (unsubbed sources are never written)

```
song + lyrics ──► words.json (each word: text, start, end)        measured once, corrected by hand
words.json + cues.json (grouping, position) ──► Remotion "Subtitles" composition, transparent background
      └─► renders/subtitles/subs_vN.mov  (ProRes 4444 with alpha, text only)
clips/*.mov + subs_vN.mov + song ──► join_subbed.sh ──► renders/film/full/film_subbed_vN.mp4
```

- To tweak: edit `cues.json` / `words.json` → render the overlay again (text only, minutes) → join again. Clips are never touched.
- The overlay goes on the ProRes clips, not on an mp4, so the picture is encoded only once more (same settings as `join_clips.sh`: BT.709 tags, crf 17).
- Whatever fix lands in `clips/` later is picked up by the next subbed join without changing the subtitles.

## Steps

1. **Word timing** (the hard part). `video/src/subtitles/words.json`.
   - Text comes from the lyric sheet, never from the recogniser.
   - Anchors first: every line onset from the song map, every word already in `tempo*.py`. These are not re-measured.
   - Words between anchors: whisper (`max_len=1`) gives which word is roughly where; the onset comes from the vocal band
     of the mix (centre channel, as the song map did), constrained to lie between its neighbours. Syllable-spread
     fallback on the beat grid where nothing reads.
   - A word's end is the next word's start, capped by a held note's end or 0.6 s before a gap.
   - Check: a contact strip per line (spectrogram with word marks) and a draft render with the song, played back.
2. **Cues**: `video/src/subtitles/cues.json`, a list of word groups with a position preset each.
   - Default: half a lyric line (3–5 words), split at the comma or the breath. One word or two at fast or crowded moments, a whole short line on calm wide shots.
   - A cue shows a little before its first word and stays until the next cue or a gap of over 1 s.
3. **Placement**, limited to a box: bottom 30 % of the frame, centre ±20 % of width.
   - Presets: `low` (default, baseline about 88 % down), `mid-low` (about 75 %), plus a small left/right nudge.
   - Picked per cue: a script scores how busy (edges, faces, subject) each preset's box is over the cue's frames;
     a contact sheet per section with the boxes drawn shows the choice; overrides go into `cues.json`.
4. **Look** (Remotion), decided: the whole cue shows at once; the sung word is **gold** with a slight lift; sung words
   white, coming words slightly dimmed. One clean sans font, soft dark shadow, no box. 4-frame fades, nothing pops.
   The humans' lines keep their **quote marks**, same style otherwise.
5. **Render and join**: `video/render-subtitles.mjs` (overlay) and `blender/join_subbed.sh` (overlay + song, refuses an existing target).
6. **Review**: Remotion Studio preview composition with the film under the subtitles for quick checks; then the full subbed
   film watched shot by shot at full resolution before delivery.
7. **Docs**: architecture (Remotion doc, subtitles module), flow `add-or-tweak-subtitles.md`, lessons if timing surprises.

## Files

| Path | Role |
|------|------|
| `video/src/subtitles/` | Deep module: `Subtitles` component, cue timing, `words.json`, `cues.json` |
| `video/src/Root.tsx` | Registers `Subtitles` (transparent) and `SubtitlesPreview` (over the film) |
| `video/render-subtitles.mjs` | Renders the overlay with alpha |
| `blender/join_subbed.sh` | Joins clips + overlay + song |
| `tools/` or `video/scripts/` | Word timing and placement scoring scripts (Python, ffmpeg) |

## Decisions (2026-12-04)

- Timing from the existing song map and `tempo*.py`, no vocal stem.
- Phrase shown, sung word lit · gold · quote marks kept.
- Other work on `clips/` can run alongside: this plan writes only `video/src/subtitles/`, new scripts and `renders/subtitles/`, and the subbed join reads whatever clips exist when it runs.
