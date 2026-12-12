# Remotion: point `publicDir` at `assets/` instead of copying media

- `staticFile()` resolves against Remotion's public directory. The default is `public/`.
- The song lives in the project-level `assets/`. Copying a 5.5 MB mp3 into `public/` creates a second copy to keep in sync.
- Fix: `Config.setPublicDir("../assets")` in `video/remotion.config.ts`. Then `staticFile("stochastic.mp3")` works.
- Verified: `remotion bundle` output contains `public/stochastic.mp3`.
- Gotcha: the path is relative to the Remotion project folder (`video/`), not the repo root.
- Gotcha: `create-video` also makes a `.git` inside `video/`. Keep that in mind before running `git init` at the repo root.
