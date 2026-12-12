# Rendering a whole film in EEVEE from one module

- A relative `render.filepath` is resolved from the drive root, not the shell's folder. Frames go outside the project without an error.
  Always pass an absolute path.
- World volume haze at low samples renders as blocky noise over the whole frame. Leave it off, or raise volumetric samples first.
- EEVEE at 1080p and 16 samples: 1.44 s a frame per process with two or three processes sharing one GPU, so the film takes about an hour
  with two. Whether two beat one was not measured.
- Three stills per shot at 640 px (about 3 min for the film) found most problems: cameras inside geometry, walls in front of the lens,
  flat polygons with zero area. Look at them before any full render.
- A dark set reads as nothing when every face turned to the camera is unlit. Put a weak key on the camera's side of the subject.
- Those stills and the blank/pop scan pass a film full of impossible things. The v1 audit (`docs/live/film-v1-audit.md`) found over 200 faults
  in a render every check had passed: they were hands that touch nothing, levitating props, missing walls, clips through solids.
  Watch the full-resolution render shot by shot, and ask of every object: what holds it, what moves it, what is behind it.
- Every second frame at 480 px without blur (`tools/stills.py`, two processes) takes 4 min for 29 s of film and showed faults no test did.
- Shutter samples: shapes that swap (hand poses) ghost unless there are many in-betweens; a whip at 10-12 samples combs, at 28-32 it doesn't, at
  45 s a frame. Put the slow shot alone in its process, or split it from both ends.
- Where a blurred frame's time goes (B5, 32 samples, measured with the GPU shared): each sample is about 2.6 s. About 1.2 s is
  `show()` rebuilding the bird in Python (`stochastic` pose → feathers, small numpy calls point by point, one core, GPU idle), about
  0.7 s is EEVEE's fixed cost per render plus about 0.08 s per TAA sample, and 0.35 s is the PNG write. The ffmpeg mix is about 2 %, and
  `use_persistent_data` did not help. The GPU sits idle while Python runs, so it reads as "Blender is not using the GPU".
  The bird's build is now arrays (see `speed-up-without-changing-the-picture.md`): `show()` there went from 1.25 s to 0.37 s.
- Focus racked linearly in distance snaps at the near end. Blend 1/distance.
- A picture laid by object coordinates needs `extension = CLIP`, or EXTEND where the surface is larger than the picture.
- A frame sheet made by ffmpeg's `tile` to JPEG at default quality adds 8x8 blocks that look like render artefacts. Check the PNG first.
- A projection made as emission on the surface (the slate's bars and box) is blind to lamps and shadows: when a shot dims the room or throws a
  shadow over it, it glows on top and reads as a mistake. Turn the projector out in code with the lamps (`Slate.projector`, C2).
