# Shot times are symbolic: list the shots from the registry, not from the source

Many `@shot(...)` lines take names, not numbers: `@shot("D2", cut("D2"), cut("D3"))`, `tempo2.cut(4)`, `CHECKMATE`, `TAG`. About 40 of the
73 are like that. A regex over `shots_*.py` finds the literal ones only, so it misses shots and gets the frame edges wrong.

- Anything that needs the film's shot list (clip plans, coverage, the frame range of a shot) must read `film.SHOTS` from Blender:
  `blender/plan_clips.py` does. Pure Python can read the plan it wrote, not the source.
- `check_frames.py` still uses the regex, so it only checks the literal shots. Do not rely on it for a shot with a symbolic time.
- The plan checks that the shots tile the film from frame 0 with no gap or overlap (`clips.check_tiling`). Run it after any change to a shot's times.
