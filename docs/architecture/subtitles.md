# Subtitles (`video/src/subtitles/`, `video/scripts/subtitles/`)

Karaoke lyrics burned over the finished film: the phrase of the moment, its sung word gold. Drawn alone on transparent frames and laid
over the unsubbed clips, so the film is never re-rendered and the subtitles can be redrawn at will.

## Pipeline

| # | Step | File | Writes |
|---|------|------|--------|
| 1 | Time every word | `scripts/subtitles/time_words.py` | `src/subtitles/words.json` |
| 2 | Pick each phrase's place from the unsubbed frames | `scripts/subtitles/place_cues.py <frames> <sheets>` | `scripts/subtitles/places.json`, contact sheets |
| 3 | Group words into cues (phrases), show/hide times | `scripts/subtitles/make_cues.py` | `src/subtitles/cues.json` |
| 4 | Draw (Remotion composition `Subtitles`) | `node render-subtitles.mjs <name>` (concurrency 4, checks 5655 frames) | `renders/subtitles/<name>/0000.png…` |
| 5 | Lay over the clips, add the song | `blender/join_subbed.sh <film root> <subs dir> <out>` | `renders/film/full/film_subbed_vN.mp4` |

Step 2 reads frames written before step 3 groups again: run 3, 2, 3 after changing the grouping. Steps 1–3 are Python (numpy, Pillow), no Blender.

## Inputs (hand-edited)

| File | Holds |
|------|-------|
| `scripts/subtitles/lines.json` | Every sung line: text (from `docs/specs/song.md`, curly quotes), measured onset, measured word anchors, `copy` (a chorus takes another chorus's anchors moved by whole beats on the song map's grid). `'|'` splits two words with no space (`Q-|E-|D`). No long dashes on screen: where the lyric sheet has one, the text drops it and `overrides.json` keeps the split it marked |
| `scripts/subtitles/overrides.json` | Per line: `breaks` (word indices where a cue starts), `place` (one, or one per cue). Beats everything automatic |
| `scripts/subtitles/whisper/q7.json`, `q10.json` | ffmpeg `whisper` output (`ggml-base.en.bin`, `max_len=1`, queue 7 and 10 s, mid channel high-passed). Regenerate only if the song changes |

## Review

Two frames per cue from the subbed film, as contact sheets, checked by eye: overrides came from faces in close-up (V7), the bird landing centre (C1.1, C1.3), a head at the frame edge (W1), the stamped seal (W7). Faces filling the frame (B3) cannot be cleared.

## Rules

- **Word times.** Anchors (line onsets from `docs/specs/song-map.md` §3, words from `blender/film/Private/tempo*.py`) are kept exactly. Whisper finds which word is where;
  its times drift 0.1–0.6 s, so they are warped piecewise-linearly between the anchors on either side (the next line's onset is one). A whisper time that
  leaves under 0.08 s a syllable is dropped (misheard line); dropped and unmatched words are spread by syllables. Leave-one-out on 149 anchors: median 0.12 s.
- **Cues.** Cut after punctuation; a chunk over 5 words or 32 letters is halved, never after a weak word (the, a, your…); a lone word joins a neighbour unless held 1.2 s
  (`Stochastic!`). Shown 250 ms before the first word, 500 ms after the last, never over the next; gaps under 300 ms are closed.
- **Places** (`PLACES` in `cues.ts`, mirrored in `place_cues.py`): bottom row 64 px up (centre, ±170 px; `wide-left`/`wide-right` ±330 px, override only, for a subject that fills the centre), high row 210 px up. Automatic choice is centre or ±170, by least
  blurred-gradient detail under the text's box; a side place must be 20 % calmer, and a cue keeps the previous place within 10 %. The high row is an override:
  the score can't tell a hand or face from texture.
- **Look.** Segoe UI semibold 52 px, white, thin dark outline (eight 2 px shadows) plus a soft glow, no box (a plain shadow was unreadable on white shirts and paper). Coming words 60 % opacity; the sung word gold `#F2BF3A`, lifted 3 px, scaled 5 %, lit over 80 ms, cooling to
  white over 160 ms after its end. Cues fade 125 ms. The font is the Windows system font: render on Windows or change it in both files.
- **Unsubbed sources stay unsubbed.** Nothing here writes `renders/film/full/frames` or `clips`. A fix spliced into the clips is in the next subbed join without touching subtitles.
- `join_subbed.sh` meets film and PNGs in 10-bit 4:4:4 BT.709 (PNGs converted with the same matrix), then encodes as `join_clips.sh` (crf 17, BT.709 tags).
