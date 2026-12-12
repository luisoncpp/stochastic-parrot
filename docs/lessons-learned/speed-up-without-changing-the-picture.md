# Speeding up signed-off geometry without changing a pixel

The bird's per-pose build was 1.1 s of Python, mostly small numpy calls on single 3-vectors (about 900,000 calls a pose).
Rewriting the hot loops as arrays made it 3.5 times faster with **bit-identical** geometry.

- **Elementwise numpy gives the same bits as the scalar code** if every expression keeps the same operations in the same order:
  `a * b * c` stays `(a * b) * c`, a cross product is written out the same way (`vec.crosses`), and branches become `np.where` over both results.
  Sums replaced a few `@` dot products and still matched, but check: BLAS can round differently.
- **Prove it with a dump, not a render.** Dump every feather's fields, every solid and every mesh for many poses (named poses, 60 random ones,
  the edges of each blend) from the old copy and the new, and compare them exactly. All 16,275 float arrays were equal.
- **Two EEVEE renders of the same scene are not identical.** The same build rendered twice differs at about 71 dB PSNR. Compare a new render
  with that baseline (old against old), not against zero.
- **Swap code under a running render safely.** Each clip is a new Blender process that imports the module at its start. Work in a copy, then
  copy the files in, in dependency order (helpers first), while a clip is mid-render. Every mix of old and new files must still import.
- Profile the per-sample `show()`, not the shot's setup: B5's setup took 0.8 s once, while every shutter sample paid 1.2 s in `show()`.
