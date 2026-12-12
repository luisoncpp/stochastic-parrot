# Lessons Learned

Knowledge that helps future development: effective strategies, counter-intuitive facts, and patterns worth remembering across the codebase.

## When to Add

- When a strategy that seemed right turned out to be wrong or suboptimal.
- When something counter-intuitive was discovered through experimentation.
- When a workaround for external dependency behavior was needed and the reason isn't obvious from code.
- When a pattern proved effective and worth formalizing.

## How to Add

Create a new file in this directory named after the topic (e.g., `quill-bounds-always-relative-to-container.md`, `optimistic-ui-pattern-for-toggle-sync.md`). Then add it to the index below.

The entry should answer: **what is counter-intuitive or effective that I should know before starting similar work?**

Avoid: "bug description + fix". Prefer: "what I learned that applies to future work."

## Index

| File | Topic | Date |
|------|-------|------|
| [occluding-swarm-needs-sides.md](occluding-swarm-needs-sides.md) | Swarms that cover a shape: sides per drone, time the closing on pixels | 2026-11-29 |
| [posed-geometry-hides-bugs-in-stills.md](posed-geometry-hides-bugs-in-stills.md) | Per-pose geometry: shimmer and pops that stills hide, shut wings, plumage that looks knitted | 2026-11-29 |
| [remotion-public-dir-points-to-assets.md](remotion-public-dir-points-to-assets.md) | `staticFile` reads from `public/` by default; point it at `assets/` instead of copying media | 2026-11-29 |
| [physical-tests-for-shots.md](physical-tests-for-shots.md) | Testing a 3D shot's contacts in Blender; arms that clamp; what hides a hand | 2026-11-30 |
| [measure-the-song-before-timing.md](measure-the-song-before-timing.md) | The 140 BPM grid is wrong; reading beats and words off the mix | 2026-11-30 |
| [eevee-film-pass.md](eevee-film-pass.md) | Whole film in EEVEE: output paths, haze noise, stills first, parallel cost | 2026-11-30 |
| [live-blender-and-shared-gpu.md](live-blender-and-shared-gpu.md) | Fitting contacts in the live Blender (MCP); renders that die silently; a tolerance that hides a fault | 2026-12-01 |
| [retiming-a-section.md](retiming-a-section.md) | Moving a section to measured timing; splitting one section across agents | 2026-12-01 |
| [drones-crowds-and-type.md](drones-crowds-and-type.md) | Pictures made of drones, people or letters; Windows encoding; old shot files that re-register | 2026-12-01 |
| [a-small-actor-in-a-big-set.md](a-small-actor-in-a-big-set.md) | Reach across a gap, leaning, toes over an edge, who hides whom, turning a room under a still lens | 2026-12-02 |
| [glints-and-orbiting-lenses.md](glints-and-orbiting-lenses.md) | Placing a lens for a glint; shadowless glint lamps; screen glare; orbits through the set; lamps that strike off frame; joints that orbit; thumbs and wrists | 2026-12-02 |
| [charts-read-as-real.md](charts-read-as-real.md) | Charts on screen: real limits (IMO 42), no motion on a board before it is shown to be a screen | 2026-12-03 |
| [z-fighting-reads-as-a-shadow.md](z-fighting-reads-as-a-shadow.md) | A broken, flickering "shadow" that is coplanar faces; one lamp at a time and a ray-cast before shadow settings; the hall's sun lights nothing | 2026-12-03 |
| [an-absence-needs-a-cause-on-screen.md](an-absence-needs-a-cause-on-screen.md) | Empty seats that read as mistakes; show who left; fitting a near prop and a far figure | 2026-12-03 |
| [shot-times-are-symbolic.md](shot-times-are-symbolic.md) | Shot times that are names, not numbers: list shots from the registry, not the source | 2026-12-03 |
| [windows-python-output-is-crlf.md](windows-python-output-is-crlf.md) | Windows Python prints CRLF; bash keeps the carriage return in `$(...)` values | 2026-12-03 |
| [speed-up-without-changing-the-picture.md](speed-up-without-changing-the-picture.md) | Arrays with the same arithmetic give bit-identical geometry; EEVEE's run-to-run noise; swapping code under a running render | 2026-12-03 |
| [motion-blur-erases-fine-texture.md](motion-blur-erases-fine-texture.md) | Shutter samples smear fine texture on fast props; blur-free drafts can't show it | 2026-12-04 |
| [a-model-with-a-built-in-floor.md](a-model-with-a-built-in-floor.md) | Clamps to the feet's floor flatten a lifted bird's tail; opt-in fixes in shared models | 2026-12-04 |
| [karaoke-timing-and-placement.md](karaoke-timing-and-placement.md) | Word times from whisper warped onto measured anchors; edge detail is not saliency; subtitles kept apart from the film | 2026-12-04 |
| [a-shadow-from-something-unseen.md](a-shadow-from-something-unseen.md) | A shadow from a figure only shadows see; light and shadow linking in EEVEE; silhouettes that read | 2026-12-04 |
