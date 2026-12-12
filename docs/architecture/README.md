# Architecture Docs

Canonical technical guides — the single source of truth for each subsystem's design, data model, and behavior rules.

Covers only what's already implemented. For architecture docs of not implemented yet, check `docs/plans`

| File | Subsystem | Notes |
|------|-----------|-------|
| [blender-blocking.md](blender-blocking.md) | Blender blocking (`blender/`) | Implemented: drone take G3–G4 |
| [stochastic-bird.md](stochastic-bird.md) | The bird's model (`blender/stochastic/`) | Implemented, look signed off |
| [remotion-composition.md](remotion-composition.md) | Remotion video project (`video/`) | Implemented: song timing, composition, audio serving |
| [subtitles.md](subtitles.md) | Karaoke subtitles (`video/src/subtitles/`, `video/scripts/subtitles/`) | Implemented, awaiting sign-off |
| [film.md](film.md) | The film (`blender/film/`) | v1 rejected; intro signed off, verse 1 to verse 2 rebuilt (awaiting sign-off), pre-chorus 2 signed off, chorus 2 and the bridge rebuilt (awaiting sign-off) |
