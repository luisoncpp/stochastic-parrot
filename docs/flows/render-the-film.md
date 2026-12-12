# Rendering the film in clips

## Trigger

A full-quality render of `blender/film/` is wanted: all of it, or a batch of clips that will be joined later.

## Entry point

`blender/render_clips.sh <film root> <first clip> <last clip>` (film root: `renders/film/full/`).

## Sequence

| # | Step | Where | Produces |
|---|------|-------|----------|
| 1 | Plan once | `blender/plan_clips.py` (Blender) | `plan.json`: clips of whole shots, about 360 frames each |
| 2 | For each clip, render its shots | `render_film.py 1920 16 <shots>` via `tools/slot.sh` (one GPU slot) | JPEG frames in `frames/` |
| 3 | Refuse a failed shot | `render_clips.sh` greps `FAILED` in the log | stops the batch |
| 4 | Encode the clip | `encode_clip.sh` | `clips/clip_KK.mov`, ProRes 422 HQ, BT.709 |
| 5 | Join when all clips exist | `join_clips.sh` | one mp4 with the song |

## Splicing a fix into a finished film

1. Find the smallest safe frame range: every frame outside it must build an identical scene, or the edge must sit at a cut or where the change is out of frame.
2. Copy those frames to `frames_before_fix/`, delete them from `frames/`, run `render_film.py <frames> 1920 16 <shot>` through `tools/slot.sh`: it renders only the missing frames.
3. Delete the clip's `.mov` and run `encode_clip.sh <root> <k>`; then `join_clips.sh` to a new file name.
4. Compare the frames just outside the range with the new frames next to them (PSNR), and decode the whole join.

## Reads

- `plan.json` (clip edges, shot names), `clips.py` for the numbers.
- `film/Private/shots_*.py` through the registry, only at step 1.
- The frames of the clip's own span.

## Writes

- `frames/NNNNN.jpg`: one per frame, skipped if present (resume).
- `clips/clip_KK.mov`: written as `.part.mov`, renamed only when the frame count is right.
- `logs/clip_KK.render.log`, `logs/clip_KK.encode.log`.

## Side effects

- Each shot is a Blender process that builds its set from empty. Clips do not share state.
- Blender uses one GPU slot (6 GB, `tools/slot.sh`). Two batches in parallel take two slots.
- Disk: frames about 0.1 MB each, clips about 0.6 MB a frame (ProRes).

## Files to inspect

- `blender/clips.py`, `blender/plan_clips.py`, `blender/render_clips.sh`, `blender/encode_clip.sh`, `blender/join_clips.sh`
- `blender/render_film.py`: `render_shot` skips existing frames; `mode` `"1"` is full quality with blur.
- `blender/render_settings.py`: width, samples, JPEG quality.

## Common failure modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `plan exists` | plan already written | Keep it. Delete `plan.json` only if the shots changed, then re-render the clips whose shots moved |
| `FAILED <shot>` in a render log | a shot's builder raised | Read the log, fix the shot, delete its frames, run the batch again |
| `FAILED`, ffmpeg `exit status 3221225794` (0xC0000142) in `average` | the batch's shell was stopped but Blender kept going: ffmpeg can't start without the console | Not the shot. Stop `blender.exe` with its shells (stopping the task alone leaves it running), run the batch again |
| Both batches stop at once, ffmpeg `exit status 3221226091` (0xC000026B) | the app that launched the shells closed: its console went away | Launch each batch in its own window so it outlives the app: `cmd /c start "render A" /belownormal /min "C:\Program Files\Git\bin\bash.exe" -lc "<batch>"` |
| GPU at 0 % half the time | one process: the GPU waits while Python builds the next shutter sample | Run two batches on disjoint clips at BelowNormal (`start /belownormal`; Blender inherits it) so the machine stays usable |
| `missing frame N` from encode | render stopped mid-clip | Run the batch again: it resumes |
| `has N frames, expected M` | a bad encode | `encode_clip.sh` removes the part file; check the frames |
| Output has a green shift | untagged input | Keep the `setparams` in the filter chains |
| Wrong colours at a clip edge | a clip encoded with other flags | Re-encode every clip with the same script |
| Join decodes with thousands of `Invalid NAL unit size` errors, though ffprobe reports the right frame count | two ffmpeg wrote the same file (an `&` child in a backgrounded shell outlived the call) | Never start a join with `&`; check no ffmpeg runs; join to a new name; decode the whole file (`ffmpeg -v error -i out.mp4 -f null -`) |
